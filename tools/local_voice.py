#!/usr/bin/env python3
"""Make a voice for each cue on this computer. No key, no paid request.

  local_voice.py speak DIR --engine kokoro                      English
  local_voice.py speak DIR --engine chatterbox --ref mujer-mx-f1    Spanish, Latin America
  local_voice.py speak DIR --engine piper --voice es_MX-claude-high Spanish, Mexico
  local_voice.py sample TEXT OUT.wav --engine ...               one line, to compare voices

Install an engine first: `mise run setup:voice:<engine>`. Each line becomes a
take of its cue, as with `voice.py add`. Then run `voice.py fit DIR`.
A line that was made before is not made again (`DIR/takes/local/`).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import voice as voice_tool

ROOT = Path(__file__).resolve().parent.parent
VOICES = ROOT / ".voices"
DEFAULTS = dict(kokoro="af_heart", piper="es_MX-claude-high", chatterbox="mujer-mx-f1")


def python_of(engine):
    python = VOICES / engine / "venv/bin/python"
    if not python.exists():
        raise SystemExit(f"The engine {engine} is not installed. Run `mise run setup:voice:{engine}`.")
    return python


def reference(name):
    """A name in `.voices/chatterbox/refs`, or the path of your own clip."""
    if Path(name).exists():
        return Path(name).resolve()
    found = sorted((VOICES / "chatterbox/refs").glob(f"{name}.*"))
    if not found:
        raise SystemExit(f"No reference clip {name}. Give a file, or a name from .voices/chatterbox/refs.")
    return found[0]


def make(engine, voice, language, speed, jobs, seed=None):
    """jobs: a list of (text, out). Makes each file that is missing."""
    jobs = [(t, Path(o).resolve()) for t, o in jobs if not Path(o).exists()]
    if not jobs:
        return
    python = python_of(engine)
    if engine == "chatterbox":
        sheet = jobs[0][1].parent / "jobs.json"
        sheet.write_text(json.dumps([dict(text=t, out=str(o)) for t, o in jobs], ensure_ascii=False))
        subprocess.run([str(python), str(ROOT / "tools/voices/chatterbox_lines.py"), str(sheet), str(reference(voice)), language[:2]] + ([str(seed)] if seed is not None else []),
                       check=True, env=dict(os.environ, PYTORCH_ENABLE_MPS_FALLBACK="1", HF_HUB_DISABLE_TELEMETRY="1"))
    for text, out in jobs:
        if engine == "piper":
            model = VOICES / "piper/models" / f"{voice}.onnx"
            done = subprocess.run([str(python), "-m", "piper", "-m", str(model), "-f", str(out), "--length-scale", str(round(1 / speed, 3)), "--sentence-silence", "0.25"],
                           input=text, text=True, capture_output=True, cwd=str(out.parent))
        elif engine == "kokoro":
            done = subprocess.run([str(ROOT / "node_modules/.bin/hyperframes"), "tts", text, "--voice", voice, "--lang", language, "--speed", str(speed), "--output", str(out), "--json"],
                           capture_output=True, text=True, cwd=str(out.parent),
                           env=dict(os.environ, HYPERFRAMES_PYTHON=str(python), HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1"))
        if not out.exists():
            raise SystemExit(f"{engine} made no file for: {text}\n{(done.stdout + done.stderr)[-400:]}")


def speak(folder, engine, voice, language, speed, only=None, seed=None):
    folder = Path(folder)
    cues = [c for c in voice_tool.make_cues(folder) if only in (None, c["id"])]
    if not cues:
        raise SystemExit(f"No cue {only}. Run `voice.py cues` to see the cue sheet.")
    cache = folder / "takes/local" / f"{engine}-{Path(voice).stem}-{speed}{'' if seed is None else f'-seed{seed}'}"
    cache.mkdir(parents=True, exist_ok=True)
    files = {c["id"]: cache / (hashlib.sha1(c["text"].encode()).hexdigest()[:14] + ".wav") for c in cues}
    make(engine, voice, language, speed, [(c["text"], files[c["id"]]) for c in cues], seed)
    for cue in cues:
        voice_tool.add_take(folder, cue["id"], files[cue["id"]], source=f"{engine} {Path(voice).stem}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("speak")
    s.add_argument("dir", type=Path)
    s.add_argument("--cue", help="make one cue only")
    t = sub.add_parser("sample")
    t.add_argument("text")
    t.add_argument("out", type=Path)
    for p in (s, t):
        p.add_argument("--engine", choices=sorted(DEFAULTS), required=True)
        p.add_argument("--voice", "--ref", dest="voice", help="Kokoro: a voice id. Piper: a model name. Chatterbox: a reference clip (a name or a file)")
        p.add_argument("--language", help="default: en-us for Kokoro, es for the others")
        p.add_argument("--seed", type=int, help="Chatterbox only: use this seed first, to make a bad line again")
        p.add_argument("--speed", type=float, default=1.0, help="Kokoro and Piper only")
    a = parser.parse_args(argv)
    voice = a.voice or DEFAULTS[a.engine]
    language = a.language or ("en-us" if a.engine == "kokoro" else "es")
    if a.command == "sample":
        a.out.parent.mkdir(parents=True, exist_ok=True)
        make(a.engine, voice, language, a.speed, [(a.text, a.out.resolve())], a.seed)
        print(a.out)
    else:
        speak(a.dir, a.engine, voice, language, a.speed, a.cue, a.seed)


if __name__ == "__main__":
    main()
