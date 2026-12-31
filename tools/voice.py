#!/usr/bin/env python3
"""Record a voice in pieces and place each piece on the film.

  voice.py cues   DIR      make or refresh DIR/cues.json
  voice.py record DIR      open the recorder page (this computer only)
  voice.py add    DIR CUE FILE   use an audio file as a take (a made voice, a phone recording)
  voice.py speak  DIR      make a voice for each cue on this computer with Kokoro (free, no key)
  voice.py speak  DIR --engine elevenlabs   the same with ElevenLabs (paid: dry run; --pay sends requests)
  voice.py fit    DIR      trim, measure, and place the chosen takes

Takes go in DIR/takes, fitted files go in DIR/voice. Git ignores both.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import lib

LEAD, TAIL = 0.3, 0.3            # quiet time at the start and the end of a scene
PAD_IN, PAD_OUT = 0.03, 0.06     # kept before and after the speech
TRACK = 20


# ---- cue sheet ------------------------------------------------------------
def make_cues(folder):
    """One cue for each scene. Text and lead that a person changed are kept."""
    folder = Path(folder)
    film = lib.Film(folder)
    path = folder / "cues.json"
    old = {c["id"]: c for c in json.loads(path.read_text())["cues"]} if path.exists() else {}
    scenes = {s["id"]: s for s in film.scenes}
    cues = [dict(id=f"c{n}", scene=s["id"], text=s["headline"], lead=LEAD) for n, s in enumerate(film.scenes, 1)]
    cues = [dict(c, **{k: old[c["id"]][k] for k in ("text", "lead", "scene", "fit") if k in old[c["id"]]}) if c["id"] in old else c for c in cues]
    cues += [c for i, c in old.items() if i not in {x["id"] for x in cues}]        # cues that a person added
    cues = [c for c in cues if c["scene"] in scenes]
    cues.sort(key=lambda c: scenes[c["scene"]]["start"] + c["lead"])
    for n, cue in enumerate(cues):
        scene = scenes[cue["scene"]]
        cue["start"] = round(scene["start"] + cue["lead"], 3)
        end = scene["start"] + scene["duration"] - TAIL
        if n + 1 < len(cues) and cues[n + 1]["scene"] == cue["scene"]:
            end = scenes[cue["scene"]]["start"] + cues[n + 1]["lead"]
        cue["available"] = round(end - cue["start"], 3)
    keys = ("id", "scene", "text", "lead", "start", "available", "fit")          # fit: report, speed or retime, for this cue only
    return [{k: c[k] for k in keys if k in c} for c in cues]


# ---- measure and fit ------------------------------------------------------
def sounds(path, level=-35.0, gap=0.25):
    """The (start, end) of each sound in the file, from the silence detector of FFmpeg."""
    log = lib.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", f"silencedetect=noise={level}dB:d={gap}", "-f", "null", "-"]).stderr
    total = lib.duration(path)
    quiet = list(zip(map(float, re.findall(r"silence_start: (-?[\d.]+)", log)), map(float, re.findall(r"silence_end: (-?[\d.]+)", log))))
    starts = re.findall(r"silence_start: (-?[\d.]+)", log)
    if len(starts) > len(quiet):
        quiet.append((float(starts[-1]), total))
    out, at = [], 0.0
    for a, b in quiet:
        if a - at > 0.02:
            out.append((max(at, 0.0), a))
        at = b
    if total - at > 0.02:
        out.append((at, total))
    return out


def silence_level(path, seconds=1.0):
    """A silence level from the room noise at the start of the take, where nobody speaks."""
    log = lib.run(["ffmpeg", "-hide_banner", "-nostats", "-t", seconds, "-i", path, "-af", "volumedetect", "-f", "null", "-"]).stderr
    found = re.search(r"mean_volume: (-?[\d.]+) dB", log)
    return min(-30.0, max(-50.0, float(found[1]) + 12)) if found else -40.0


def fit_take(cue, take, offset, out, mode="report", max_rate=1.15, level=None):
    """Place one take. `offset` is the time in the take at which the cue starts.

    The speech is never cut. A take that is too long is reported, made a
    little faster (mode `speed`), or gets more scene time (mode `retime`).
    """
    out = Path(out)
    (out / "voice").mkdir(parents=True, exist_ok=True)
    wav = out / "voice" / f"{cue['id']}.wav"
    lib.run(["ffmpeg", "-v", "error", "-y", "-i", take, "-ar", "48000", "-ac", "1", wav], check=True)
    level = silence_level(wav, min(1.0, max(0.2, offset - 0.2))) if level is None else level
    parts = [(a, b) for a, b in sounds(wav, level) if not (b < offset - 0.3 and b - a < 0.2)]   # drop a count-in beep that the microphone heard
    if not parts:
        return dict(cue=cue["id"], action="no speech found", element=None, offset=None, overrun=0.0, speech=0.0)
    first, last = parts[0][0], parts[-1][1]
    speech, slot = last - first, cue["available"]
    over = round(max(0.0, speech - slot), 3)
    begin = max(0.0, first - PAD_IN)
    element = dict(src=f"voice/{wav.name}", start=cue["start"], media_start=round(begin, 3), duration=round(last + PAD_OUT - begin, 3),
                   volume=1.0, track=TRACK, kind="voice", scene=cue["scene"])
    result = dict(cue=cue["id"], offset=round(first - offset, 3), speech=round(speech, 3), overrun=over, element=element, action="fits")
    if over > 0.05:
        rate = (speech + PAD_IN + PAD_OUT) / slot
        result["action"] = "over the slot"
        if mode == "retime":
            result["retime"] = over
            result["action"] = f"scene {cue['scene']} needs {over:.1f} s more"
        elif mode == "speed" and rate <= max_rate:
            fast = out / "voice" / f"{cue['id']}.fast.wav"
            lib.run(["ffmpeg", "-v", "error", "-y", "-ss", begin, "-t", element["duration"], "-i", wav, "-af", f"atempo={rate:.4f}", fast], check=True)
            element.update(src=f"voice/{fast.name}", media_start=0.0, duration=round(min(lib.duration(fast), slot), 3))
            result["action"] = f"speed {rate:.1f}x"
        elif mode == "speed":
            result["action"] = f"over the slot: needs {rate:.1f}x, the limit is {max_rate:g}x"
    return result


NUMBERS = dict(zip("zero one two three four five six seven eight nine ten eleven twelve".split(), map(str, range(13))))


def words_of(text):
    """Words in lower case. A small number is the same as a digit or as a word."""
    return [NUMBERS.get(w, w) for w in re.findall(r"[a-z0-9']+", text.lower().replace("\u2019", "'"))]


def word_diff(script, heard):
    """The words that differ: `a -> b` changed, `-a` not said, `+b` added."""
    want, got, out = words_of(script), words_of(" ".join(heard)), []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
        a, b = want[a1:a2], got[b1:b2]
        if op == "equal":
            continue
        pairs = min(len(a), len(b))
        out += [f"{x} -> {y}" for x, y in zip(a, b)] + [f"-{x}" for x in a[pairs:]] + [f"+{y}" for y in b[pairs:]]
    return out


def heard_words(wav, cue, align, language, model):
    """Word times of one fitted file: local transcribe, or ElevenLabs forced alignment."""
    if align == "elevenlabs":
        import elevenlabs
        reply = elevenlabs.forced_alignment(wav, cue["text"])
        return [w["text"] for w in reply["words"] if w["text"].strip()], f"loss {reply['loss']:.2f}"
    with tempfile.TemporaryDirectory() as tmp:
        copy = lib.copy_in(wav, Path(tmp))
        done = lib.hyperframes("transcribe", copy, "--json", "--model", model, *(["--language", language] if language else []), cwd=tmp)
    words = []
    for line in (done.stderr + done.stdout).splitlines():
        if line.startswith('{"type":"words"'):
            words += [w["text"] for w in json.loads(line)["words"]]
    if done.returncode:
        return None, "transcribe failed"
    return words, ""


def add_take(folder, cue_id, file, offset=0.0, source=None, choose=True):
    """Use an audio file as a take. `offset` is the time in the file at which the cue starts."""
    folder = Path(folder)
    if cue_id not in {c["id"] for c in make_cues(folder)}:
        raise SystemExit(f"No cue {cue_id}. Run `cues` to see the cue sheet.")
    path = folder / "takes" / "takes.json"
    log = json.loads(path.read_text()) if path.exists() else {}
    entry = log.setdefault(cue_id, dict(chosen=None, takes=[]))
    n = max([t["n"] for t in entry["takes"]], default=0) + 1
    name = f"take-{n}{Path(file).suffix.lower()}"
    (folder / "takes" / cue_id).mkdir(parents=True, exist_ok=True)
    (folder / "takes" / cue_id / name).write_bytes(Path(file).read_bytes())
    entry["takes"].append(dict(n=n, offset=offset, seconds=round(lib.duration(file), 3), file=name, **({"source": source} if source else {})))
    if choose or entry["chosen"] is None:
        entry["chosen"] = n
    path.write_text(json.dumps(log, indent=1) + "\n")
    print(f"{cue_id}: take {n} is {name}")
    return n


# ---- a made voice (Kokoro on this computer, or ElevenLabs) ----------------
KOKORO_VOICE, KOKORO_SPEED = "af_heart", 1.0
VOICE, SPEECH_MODEL, SPEECH_SEED, SPEECH_FORMAT = "JBFqnCBsd6RMkjVDRZzb", "eleven_v4", 7, "mp3_44100_128"   # George, a premade voice
ENGINES = ("kokoro", "elevenlabs")


def _kokoro(text, voice, speed, lang, out):
    """Run the local text to speech of the pinned HyperFrames. The text goes to no service."""
    script = out.with_suffix(".txt")
    script.write_text(text)
    done = lib.hyperframes("tts", "--text-file", script, "--voice", voice, "--speed", speed, *(["--lang", lang] if lang else []), "--output", out, "--json")
    if done.returncode or not out.exists():
        reason = (done.stderr.strip() or done.stdout.strip() or "no output file")[-600:]
        raise SystemExit(f"Stopped: Kokoro made no voice. {reason}\nTo set up the local voice, run `python3 scripts/setup_voice.py`. See docs/kokoro-voice.md.")


def speak(folder, engine="kokoro", voice=None, model=SPEECH_MODEL, seed=SPEECH_SEED, speed=KOKORO_SPEED, lang=None, only=None, pay=False, replace_recorded=False):
    """Make a voice for each cue and add it as a take.

    Kokoro runs on this computer and is the default. An ElevenLabs request goes
    out only with `engine="elevenlabs"` and `pay`. A take that the person
    recorded stays chosen, and its cue gets no made voice, unless
    `replace_recorded` is set. The recording itself is never deleted.
    """
    folder, paid = Path(folder), engine == "elevenlabs"
    voice = voice or (VOICE if paid else KOKORO_VOICE)
    cues = [c for c in make_cues(folder) if only in (None, c["id"])]
    if not cues:
        raise SystemExit(f"No cue {only}. Run `cues` to see the cue sheet.")
    if not (folder / "cues.json").exists():
        (folder / "cues.json").write_text(json.dumps(dict(cues=make_cues(folder)), indent=1) + "\n")
    path, ledger_path = folder / "takes" / "takes.json", folder / "speech.json"
    log = json.loads(path.read_text()) if path.exists() else {}
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else []
    settings = dict(voice=voice, model=model, seed=seed, output_format=SPEECH_FORMAT) if paid else dict(engine=engine, voice=voice, speed=speed, lang=lang)
    rows, todo = [], []
    for cue in cues:
        key = hashlib.sha256(json.dumps(dict(text=cue["text"], **settings), sort_keys=True).encode()).hexdigest()
        entry = log.get(cue["id"], dict(chosen=None, takes=[]))
        chosen = next((t for t in entry["takes"] if t["n"] == entry["chosen"]), None)
        old = next((e for e in ledger if e["request_sha256"] == key and e["cue"] == cue["id"] and (folder / e["file"]).exists()
                    and lib.sha256(folder / e["file"]) == e["sha256"]), None)
        if chosen and chosen.get("source") not in ENGINES and not replace_recorded:
            state = f"skipped: your take {chosen['n']} stays chosen (--replace-recorded makes and chooses a voice)"
        elif old:
            state = f"Reused {old['file']}"
            take = next((t for t in entry["takes"] if f"takes/{cue['id']}/{t.get('file')}" == old["file"]), None)
            if take and entry["chosen"] != take["n"] and (replace_recorded or (chosen or {}).get("source") in ENGINES):
                entry["chosen"] = take["n"]
                path.write_text(json.dumps(log, indent=1) + "\n")
        else:
            state = "to make"
            todo.append((cue, key))
        rows.append(dict(cue=cue["id"], characters=len(cue["text"]), text=cue["text"], state=state))
    lib.table(rows, ["cue", "characters", "state", "text"])
    total = sum(len(c["text"]) for c, _ in todo)
    if paid:
        print(f"ElevenLabs voice {voice}, model {model}, seed {seed}. To make: {len(todo)} lines, {total} characters.")
    else:
        print(f"Kokoro voice {voice}, speed {speed:g}, on this computer. To make: {len(todo)} lines, {total} characters. Free: the text goes to no service.")
    if not todo:
        return 0
    if paid:
        import elevenlabs
        if not pay:
            print("Dry run: no request was sent and no credits were used.\nTo make these lines, run the same command with --pay.")
            return 0
        if not os.environ.get(elevenlabs.KEY, "").strip():
            raise elevenlabs.MissingKey(f"{elevenlabs.KEY} is not set. See docs/elevenlabs-key.md.")
        print(f"This run spends ElevenLabs credits: {len(todo)} requests, {total} characters. No retry.")
    for cue, key in todo:
        with tempfile.TemporaryDirectory() as tmp:
            file, request_id = Path(tmp) / f"speech.{'mp3' if paid else 'wav'}", None
            if paid:
                data, headers = elevenlabs.speak(cue["text"], voice, model, seed, SPEECH_FORMAT)
                file.write_bytes(data)
                request_id = next((v for k, v in headers.items() if k.lower() == "request-id"), None)
            else:
                _kokoro(cue["text"], voice, speed, lang, file)
            digest, size = lib.sha256(file), file.stat().st_size
            n = add_take(folder, cue["id"], file, source=engine)
        ledger.append(dict(created=time.strftime("%Y-%m-%d %H:%M:%S"), cue=cue["id"], text=cue["text"], characters=len(cue["text"]), engine=engine, **{k: v for k, v in settings.items() if k != "engine"},
                           request_sha256=key, **({"request_id": request_id} if paid else {}), file=f"takes/{cue['id']}/take-{n}{file.suffix}", sha256=digest, bytes=size))
        ledger_path.write_text(json.dumps(ledger, indent=1) + "\n")          # after each line, so that a later error loses nothing
    print("Done. Run `fit` to place the lines.")
    return 0


def fit(folder, mode="report", max_rate=1.15, align="local", language="en", model="base.en", force=False, level=None):
    folder = Path(folder)
    cues = make_cues(folder)
    log = json.loads((folder / "takes" / "takes.json").read_text())
    rows, want, retime = [], {}, {}
    plan = folder / "retime.json"
    if plan.exists() and plan.stat().st_mtime > (folder / "index.html").stat().st_mtime:
        raise SystemExit("retime.json is newer than index.html. Build the page again first, then run `fit` again.")
    for cue in cues:
        entry = log.get(cue["id"])
        if not entry or not entry["takes"]:
            rows.append(dict(cue=cue["id"], action="no take"))
            continue
        take = next(t for t in entry["takes"] if t["n"] == entry["chosen"])
        r = fit_take(cue, folder / "takes" / cue["id"] / take.get("file", f"take-{take['n']}.webm"), take["offset"], folder, cue.get("fit", mode), max_rate, level)
        row = dict(cue=cue["id"], take=take["n"], slot=f"{cue['available']:.2f}", action=r["action"])
        if r["element"]:
            want[f"voice-{cue['id']}"] = r["element"]
            row.update(offset=f"{r['offset']:+.2f}", speech=f"{r['speech']:.2f}", overrun=f"{r['overrun']:.2f}")
            if "retime" in r:
                retime[cue["scene"]] = max(retime.get(cue["scene"], 0), r["retime"])
            if align != "none":
                heard, note = heard_words(folder / "voice" / f"{cue['id']}.wav", cue, align, language, model)
                row["words that differ"] = note if heard is None else ", ".join(word_diff(cue["text"], heard)) or (note or "none")
        rows.append(row)
    status = lib.Film(folder).sync(want, force=force)
    for row in rows:
        row["page"] = status.get(f"voice-{row['cue']}", "")
    (folder / "cues.json").write_text(json.dumps(dict(cues=cues), indent=1) + "\n")
    lib.table(rows, ["cue", "take", "offset", "speech", "slot", "overrun", "action", "words that differ", "page"])
    print("\noffset: where the speech started against the cue, in seconds. The fit puts the start of the speech on the cue.")
    if any(v == "manual edit kept" for v in status.values()):
        print("A clip that you moved or trimmed stays as you left it. Use --force to place it again.")
    if retime:
        path = folder / "retime.json"
        old = json.loads(path.read_text()) if path.exists() else {}
        new = {k: round(old.get(k, 0) + v + PAD_IN + PAD_OUT, 2) for k, v in retime.items()}   # room for the kept edges too
        path.write_text(json.dumps({**old, **new}, indent=1) + "\n")
        if new:
            (folder / "index.html").touch()        # the guard above compares the two times
            path.touch()
            print(f"Wrote {path.name}: {new}. Build the page again, then run `fit` again. See the skill for a page with no build script.")
    return rows


# ---- recorder page --------------------------------------------------------
def serve(folder, port=4173):
    """A server for the recorder page. It listens on 127.0.0.1 only."""
    folder = Path(folder)
    takes = folder / "takes"
    lock = threading.Lock()

    def log():
        path = takes / "takes.json"
        return json.loads(path.read_text()) if path.exists() else {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def allowed(self):
            here = {f"127.0.0.1:{self.server.server_address[1]}", f"localhost:{self.server.server_address[1]}"}
            origin = self.headers.get("Origin")
            return self.headers.get("Host") in here and (origin is None or urlsplit(origin).netloc in here)

        def send(self, status, body=b"", kind="application/json", extra=None):
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def file(self, path, kind):
            if not path.is_file():
                return self.send(404, dict(error="not found"))
            data, rng = path.read_bytes(), re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
            if not rng:
                return self.send(200, data, kind, {"Accept-Ranges": "bytes"})
            a, b = int(rng[1]), min(int(rng[2] or len(data) - 1), len(data) - 1)
            self.send(206, data[a:b + 1], kind, {"Accept-Ranges": "bytes", "Content-Range": f"bytes {a}-{b}/{len(data)}"})

        def do_GET(self):
            if not self.allowed():
                return self.send(403, dict(error="this page works on this computer only"))
            url = urlsplit(self.path)
            take = re.fullmatch(r"/take/([\w-]+)/(\d+)", url.path)
            if url.path == "/":
                self.send(200, (Path(__file__).parent / "recorder.html").read_bytes(), "text/html; charset=utf-8")
            elif url.path == "/api/state":
                film = lib.Film(folder)
                self.send(200, dict(cues=json.loads((folder / "cues.json").read_text())["cues"], takes=log(), duration=film.duration))
            elif url.path == "/video":
                self.file(takes / "preview.mp4", "video/mp4")
            elif take:
                entry = next((t for t in log().get(take[1], {}).get("takes", []) if t["n"] == int(take[2])), {})
                self.file(takes / take[1] / entry.get("file", f"take-{take[2]}.webm"), "application/octet-stream")
            else:
                self.send(404, dict(error="not found"))

        def do_POST(self):
            if not self.allowed():
                return self.send(403, dict(error="this page works on this computer only"))
            url = urlsplit(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            cues = {c["id"]: c for c in json.loads((folder / "cues.json").read_text())["cues"]}
            cue = cues.get(q.get("cue"))
            if cue is None:
                return self.send(400, dict(error="no such cue"))
            with lock:
                state = log()
                entry = state.setdefault(cue["id"], dict(chosen=None, takes=[]))
                if url.path == "/api/take":
                    n = max([t["n"] for t in entry["takes"]], default=0) + 1
                    (takes / cue["id"]).mkdir(parents=True, exist_ok=True)
                    path = takes / cue["id"] / f"take-{n}.webm"
                    path.write_bytes(body)
                    take = dict(n=n, offset=round(float(q["offset"]), 3), seconds=round(float(q["seconds"]), 3))
                    try:                                         # measure now, so that the page can show an overrun at once
                        with tempfile.TemporaryDirectory() as tmp:
                            r = fit_take(cue, path, take["offset"], tmp)
                        if r["element"]:
                            take.update(late=r["offset"], speech=r["speech"], overrun=r["overrun"])
                    except Exception:
                        pass
                    entry["takes"].append(take)
                    entry["chosen"] = n
                elif url.path == "/api/choose" and any(t["n"] == int(q.get("take", 0)) for t in entry["takes"]):
                    entry["chosen"] = int(q["take"])
                else:
                    return self.send(400, dict(error="bad request"))
                (takes / "takes.json").write_text(json.dumps(state, indent=1) + "\n")
            self.send(200, dict(takes=state))

    takes.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def preview(folder):
    """Render a small draft video for the recorder, when the page is newer than the last one."""
    video = folder / "takes" / "preview.mp4"
    if video.exists() and video.stat().st_mtime >= (folder / "index.html").stat().st_mtime:
        return
    print("Rendering a draft video for the recorder...")
    video.parent.mkdir(exist_ok=True)
    done = lib.hyperframes("render", folder, "--quality", "draft", "--fps", "30", "--output", video)
    if done.returncode or not video.exists():
        raise SystemExit("The draft render failed:\n" + (done.stderr or done.stdout)[-800:])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("cues", "record", "fit"):
        s = sub.add_parser(name)
        s.add_argument("dir", type=Path)
    s = sub.add_parser("add")
    s.add_argument("dir", type=Path)
    s.add_argument("cue")
    s.add_argument("file", type=Path)
    s.add_argument("--offset", type=float, default=0.0, help="the time in the file at which the cue starts")
    s = sub.add_parser("speak")
    s.add_argument("dir", type=Path)
    s.add_argument("--engine", choices=ENGINES, default="kokoro", help="kokoro (default): on this computer, free. elevenlabs: an online paid service, it gets the text")
    s.add_argument("--voice", help=f"a Kokoro voice (default {KOKORO_VOICE}), or an ElevenLabs voice id (default George, a premade voice)")
    s.add_argument("--speed", type=float, help="Kokoro only: the speed of the speech (default 1.0)")
    s.add_argument("--lang", help="Kokoro only: the language, for example es; default: from the voice")
    s.add_argument("--model", help=f"ElevenLabs only (default {SPEECH_MODEL})")
    s.add_argument("--seed", type=int, help=f"ElevenLabs only (default {SPEECH_SEED})")
    s.add_argument("--cue", help="make one cue only")
    s.add_argument("--pay", action="store_true", help="ElevenLabs only: send the requests; this spends credits")
    s.add_argument("--replace-recorded", action="store_true", help="also make a voice for a cue that has a recorded take, and choose the made voice")
    sub.choices["record"].add_argument("--port", type=int, default=4173)
    sub.choices["record"].add_argument("--no-open", action="store_true")
    f = sub.choices["fit"]
    f.add_argument("--mode", choices=["report", "speed", "retime"], default="report", help="what to do with a take that is too long")
    f.add_argument("--max-rate", type=float, default=1.15, help="the largest speed change (default 1.15)")
    f.add_argument("--align", choices=["local", "elevenlabs", "none"], default="local", help="where the word check runs (elevenlabs needs the key and sends your voice to ElevenLabs)")
    f.add_argument("--language", default="en")
    f.add_argument("--model", default="base.en", help="the Whisper model of `hyperframes transcribe`; use `small` for a language that is not English")
    f.add_argument("--silence-db", type=float, help="sound under this level is silence; default: from the room noise of each take")
    f.add_argument("--force", action="store_true", help="place each clip again, also a clip that you edited")
    a = p.parse_args(argv)
    if a.cmd == "cues":
        cues = make_cues(a.dir)
        (a.dir / "cues.json").write_text(json.dumps(dict(cues=cues), indent=1) + "\n")
        lib.table(cues, ["id", "scene", "start", "available", "text"])
    elif a.cmd == "add":
        add_take(a.dir, a.cue, a.file, a.offset)
    elif a.cmd == "speak":
        import elevenlabs
        paid = a.engine == "elevenlabs"
        wrong = [f"--{n}" for n in (("speed", "lang") if paid else ("pay", "model", "seed")) if getattr(a, n) not in (None, False)]
        if wrong:
            print(f"{', '.join(wrong)}: not for the engine {a.engine}. Nothing was made. "
                  + ("Remove it, or use Kokoro." if paid else "For the paid service, add --engine elevenlabs."), file=sys.stderr)
            return 2
        try:
            return speak(a.dir, a.engine, a.voice, a.model or SPEECH_MODEL, SPEECH_SEED if a.seed is None else a.seed, KOKORO_SPEED if a.speed is None else a.speed,
                         a.lang, a.cue, a.pay, a.replace_recorded)
        except SystemExit as error:
            print(error, file=sys.stderr)
            return 1
        except elevenlabs.ApiError as error:
            print(f"Stopped: {error}", file=sys.stderr)
            return 1
    elif a.cmd == "record":
        if not (a.dir / "cues.json").exists():
            main(["cues", str(a.dir)])
        preview(a.dir)
        server = serve(a.dir, a.port)
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        print(f"Recorder: {url}\nUse headphones. Press Ctrl+C here when you are done.")
        if not a.no_open:
            webbrowser.open(url)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            server.shutdown()
    else:
        fit(a.dir, a.mode, a.max_rate, a.align, a.language, a.model, a.force, a.silence_db)


if __name__ == "__main__":
    sys.exit(main())
