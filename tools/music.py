#!/usr/bin/env python3
"""Make or take a music track that follows the scenes, and place it on the film.

  music.py plan     DIR --style "warm" --style "light piano"    write and show DIR/music/plan.json
  music.py generate DIR [--pay]                                 dry run, or one paid ElevenLabs call
  music.py place    DIR [FILE] [--snap]                         place a track, report the beats, dip under the voice

A generation spends ElevenLabs credits. It runs only with --pay.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

import elevenlabs
import lib

MODEL = "music_v2_5"                 # music_v1 is removed on 2027-01-31
CHUNK_MS = (3000, 120000)            # limits of one chunk in the ElevenLabs API
TOTAL_MS = (3000, 600000)
TRACK = 21


# ---- plan -----------------------------------------------------------------
def chunks_for(scenes, style):
    """One chunk for each scene. A scene under 3 s joins the scene before it."""
    spans = []
    for scene in scenes:
        a, b = round(scene["start"] * 1000), round((scene["start"] + scene["duration"]) * 1000)
        if spans and (b - a < CHUNK_MS[0] or spans[-1][1] - spans[-1][0] < CHUNK_MS[0]):
            spans[-1][1] = b
        else:
            spans.append([a, b])
    out = []
    for a, b in spans:
        parts = -(-(b - a) // CHUNK_MS[1])                                        # a scene over 120 s becomes equal parts
        out += [[a + (b - a) * k // parts, a + (b - a) * (k + 1) // parts] for k in range(parts)]
    return [dict(text=f"[Part {n}]", duration_ms=b - a, positive_styles=list(style) + (["instrumental", "no vocals"] if n == 1 else []))
            for n, (a, b) in enumerate(out, 1)]


def make_plan(film, style, marks=(), seed=1, model=MODEL):
    chunks = chunks_for(film.scenes, style)
    return dict(model_id=model, seed=seed, marks=sorted({round(s["start"], 3) for s in film.scenes} | {round(m, 3) for m in marks}),
                composition_plan=dict(chunks=chunks))


def check_plan(plan):
    chunks = plan["composition_plan"]["chunks"]
    bad = [n for n, c in enumerate(chunks, 1) if not CHUNK_MS[0] <= c["duration_ms"] <= CHUNK_MS[1]]
    total = sum(c["duration_ms"] for c in chunks)
    if bad or not TOTAL_MS[0] <= total <= TOTAL_MS[1]:
        raise SystemExit(f"The plan is outside the limits: each chunk 3 to 120 s, the track 3 to 600 s. Bad chunks: {bad}, total {total / 1000} s.")


def show_plan(plan):
    at, rows = 0, []
    for n, c in enumerate(plan["composition_plan"]["chunks"], 1):
        rows.append(dict(chunk=n, start=f"{at / 1000:.1f}", seconds=f"{c['duration_ms'] / 1000:.1f}", text=c["text"], styles=", ".join(c["positive_styles"])))
        at += c["duration_ms"]
    lib.table(rows, ["chunk", "start", "seconds", "text", "styles"])
    print(f"Model {plan['model_id']}, seed {plan['seed']}, total {at / 1000:.1f} s. Marks (s): {', '.join(f'{m:g}' for m in plan['marks'])}")


def plan_of(folder, style, marks, seed, model):
    """The plan in DIR/music/plan.json. With --style, make it again from the scenes."""
    path = Path(folder) / "music" / "plan.json"
    if style or not path.exists():
        if not style:
            raise SystemExit("No plan yet. Give one or more --style values.")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(make_plan(lib.Film(folder), style, marks, seed if seed is not None else 1, model or MODEL), indent=1) + "\n")
    plan = json.loads(path.read_text())
    if seed is not None:
        plan["seed"] = seed
    check_plan(plan)
    return plan


# ---- ledger and generation ------------------------------------------------
def ledger(folder, add=None):
    path = Path(folder) / "music" / "ledger.json"
    entries = json.loads(path.read_text()) if path.exists() else []
    if add:
        entries.append(add)
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(entries, indent=1) + "\n")
    return entries


def generate(folder, plan, pay):
    folder = Path(folder)
    request = dict(model_id=plan["model_id"], seed=plan["seed"], composition_plan=plan["composition_plan"])
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    for entry in ledger(folder):
        file = folder / entry["file"]
        if entry.get("request_sha256") == key and file.exists() and lib.sha256(file) == entry["sha256"]:
            print(f"Reused {entry['file']}: the same plan, model and seed made it on {entry['created']}. No request was sent.")
            return file
    if not pay:
        print("Dry run: no request was sent and no credits were used.\nTo generate this track, run the same command with --pay.")
        return None
    if not os.environ.get(elevenlabs.KEY, "").strip():
        raise elevenlabs.MissingKey(f"{elevenlabs.KEY} is not set. Set it in your shell. Do not put it in a file or in a command.")
    print("This call spends ElevenLabs credits. One request, no retry.")
    data, headers = elevenlabs.compose(request["composition_plan"], request["model_id"], request["seed"])
    file = folder / "music" / f"music-{key[:10]}.mp3"
    file.write_bytes(data)
    song = next((v for k, v in headers.items() if "song" in k.lower()), None)
    ledger(folder, dict(created=time.strftime("%Y-%m-%d %H:%M:%S"), source="elevenlabs", model=request["model_id"], seed=request["seed"],
                        prompt=sorted({s for c in request["composition_plan"]["chunks"] for s in c["positive_styles"]}),
                        plan=request["composition_plan"], request_sha256=key, song_id=song, file=f"music/{file.name}",
                        sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)))
    print(f"Wrote {file.relative_to(folder)} ({len(data)} bytes). The ledger has the plan, the seed and the file hash.")
    return file


# ---- beats and placement --------------------------------------------------
def beat_report(marks, beats, shift=0.0):
    """For each mark, the closest beat. distance = mark - beat: positive means the picture is late."""
    rows = []
    for mark in marks:
        beat = min((b - shift for b in beats), key=lambda b: abs(b - mark))
        rows.append(dict(mark=mark, beat=round(beat, 3), distance=round(mark - beat, 3)))
    return rows


def mean_distance(marks, beats, shift):
    return sum(abs(r["distance"]) for r in beat_report(marks, beats, shift)) / len(marks)


def best_shift(marks, beats, limit=0.15, close=0.04):
    """The start shift of the music, inside the limit, that puts the marks on beats. 0.0 when no shift does it."""
    steps = [round(k * 0.01, 2) for k in range(-round(limit * 100), round(limit * 100) + 1)]
    shift = min(steps, key=lambda s: (round(mean_distance(marks, beats, s), 4), abs(s)))
    return shift if shift and mean_distance(marks, beats, shift) <= close else 0.0


CARVE = lib.ROOT / "node_modules/hyperframes/dist/skills/media-use/audio/scripts/carve.mjs"


def carve_command(folder, strength=0.25):
    """The command of the HyperFrames voiceover carve, or None when the page has no voice clips or no music."""
    clips = lib.Film(folder).audio()
    voices = sorted(i for i, c in clips.items() if c.get("kind") == "voice")
    if "music" not in clips or not voices:
        return None
    cmd = ["node", str(CARVE), "--comp", str(Path(folder) / "index.html"), "--bed", "music"]
    for voice in voices:
        cmd += ["--voice", voice]
    return cmd + ["--strength", f"{strength:g}"]


def carve(folder, strength=0.25):
    """Make room for the voice in the music. The analysis is the HyperFrames one; nothing is written by hand."""
    cmd = carve_command(folder, strength)
    if cmd is None:
        return
    if not CARVE.exists() or not shutil.which("node"):
        print("Carve skipped: the pinned tools are missing. Run `npm ci` in the repository root, and put Node on PATH.")
        return
    done = lib.run(cmd)
    if done.returncode:
        print("Carve failed:\n" + (done.stderr or done.stdout)[-600:])
        return
    lines = [l for l in done.stdout.splitlines() if l.startswith(("carve", "bands", "level"))]
    print("Carve under the voice: " + "; ".join(" ".join(l.split()) for l in lines))


def place(folder, file=None, snap=False, limit=0.15, volume=0.5, do_carve=True, force=False, marks=None, shift=None, strength=0.25):
    folder = Path(folder)
    film = lib.Film(folder)
    if file:
        local = lib.copy_in(file, folder / "music")
        if not any(e["sha256"] == lib.sha256(local) for e in ledger(folder)):
            ledger(folder, dict(created=time.strftime("%Y-%m-%d %H:%M:%S"), source="file", file=f"music/{local.name}", sha256=lib.sha256(local), bytes=local.stat().st_size))
    else:
        entries = [e for e in ledger(folder) if (folder / e["file"]).exists()]
        if not entries:
            raise SystemExit("No music file. Give a file, or run `generate --pay` first.")
        local = folder / entries[-1]["file"]
    plan = folder / "music" / "plan.json"
    marks = marks or (json.loads(plan.read_text())["marks"] if plan.exists() else [s["start"] for s in film.scenes])
    done = lib.hyperframes("beats", local, "--json")
    beats = json.loads(done.stdout).get("beatTimes", []) if done.returncode == 0 else []
    if not beats:
        print("No beats found in this file. The track is placed with no beat report.")
    asked = shift is not None
    shift = shift if asked else best_shift(marks, beats, limit) if snap and beats else 0.0
    length = lib.duration(local)
    element = dict(src=f"music/{local.name}", start=max(0.0, -shift), media_start=max(0.0, shift), volume=volume, track=TRACK, kind="music")
    element["duration"] = round(min(film.duration - element["start"], length - element["media_start"]), 3)
    status = lib.Film(folder).sync({"music": element}, force=force)["music"]
    if beats:
        rows = beat_report(marks, beats, shift)
        lib.table([dict(mark=f"{r['mark']:.2f}", beat=f"{r['beat']:.2f}", distance=f"{r['distance']:+.2f}") for r in rows], ["mark", "beat", "distance"])
        print(f"Mean distance to a beat: {mean_distance(marks, beats, shift):.3f} s. Music start shift: {shift:+.2f} s.")
        if not snap and not asked:
            better = best_shift(marks, beats, limit)
            near = min((round(k * 0.01, 2) for k in range(-round(limit * 100), round(limit * 100) + 1)), key=lambda x: (round(mean_distance(marks, beats, x), 4), abs(x)))
            if better:
                print(f"A shift of {better:+.2f} s puts the marks on beats (mean {mean_distance(marks, beats, better):.3f} s). Run again with --snap to use it.")
            else:
                print(f"No shift inside {limit:g} s puts all marks on beats. The best one is {near:+.2f} s (mean {mean_distance(marks, beats, near):.3f} s): use --shift {near:g}, move a scene start, or accept the distances.")
    print(f"Element #music: {status}. File {element['src']}, {element['duration']:g} s, volume {volume:g}.")
    lib.hyperframes("beats", folder)                         # the beat file that Studio shows
    if length < film.duration - 0.5:
        print(f"The track ({length:.1f} s) is shorter than the film ({film.duration:.1f} s).")
    if do_carve:
        carve(folder, strength)
    return element


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "generate"):
        s = sub.add_parser(name)
        s.add_argument("dir", type=Path)
        s.add_argument("--style", action="append", default=[], help="a style of the music, in English; repeat for more")
        s.add_argument("--mark", action="append", type=float, default=[], help="an important keyframe, in film seconds")
        s.add_argument("--seed", type=int)
        s.add_argument("--model")
    g = sub.choices["generate"]
    g.add_argument("--pay", action="store_true", help="send the request; this spends ElevenLabs credits")
    g.add_argument("--no-place", action="store_true")
    s = sub.add_parser("place")
    s.add_argument("dir", type=Path)
    s.add_argument("file", type=Path, nargs="?", help="a music file that you have; default: the last generated file")
    for parser in (g, s):
        parser.add_argument("--snap", action="store_true", help="shift the music start to put the marks on beats")
        parser.add_argument("--limit", type=float, default=0.15, help="the largest shift, in seconds")
        parser.add_argument("--shift", type=float, help="shift the music start by this many seconds; positive cuts the start of the file")
        parser.add_argument("--volume", type=float, default=0.5)
        parser.add_argument("--no-carve", action="store_true", help="do not make room for the voice in the music")
        parser.add_argument("--carve-strength", type=float, default=0.25, help="how much the music gives way to the voice, 0 to 1 (default 0.25)")
        parser.add_argument("--force", action="store_true", help="place the element again, also when you edited it")
    a = p.parse_args(argv)
    try:
        if a.cmd == "place":
            place(a.dir, a.file, a.snap, a.limit, a.volume, not a.no_carve, a.force, None, a.shift, a.carve_strength)
            return 0
        plan = plan_of(a.dir, a.style, a.mark, a.seed, a.model)
        show_plan(plan)
        if a.cmd == "generate":
            file = generate(a.dir, plan, a.pay)
            if file and not a.no_place:
                place(a.dir, None, a.snap, a.limit, a.volume, not a.no_carve, a.force, plan["marks"], a.shift, a.carve_strength)
    except elevenlabs.ApiError as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
