#!/usr/bin/env python3
"""Set up the local voice (Kokoro) for `tools/voice.py speak`.

Run `python3 scripts/setup_voice.py` one time. It makes the folder `.venv-voice`
with the pinned Python packages, then speaks one test line. The first line also
gets the Kokoro model (about 350 MB); HyperFrames keeps it in its cache and
checks its SHA-256. After that, a line needs no network.
"""
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import lib

ENV = ROOT / ".venv-voice"


def main():
    if sys.version_info < (3, 10):
        sys.exit("setup_voice: Python 3.10 or later is necessary.")
    python = ENV / "bin" / "python"
    if not python.exists():
        venv.create(ENV, with_pip=True)
    done = subprocess.run([python, "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", ROOT / "scripts" / "voice-requirements.txt"])
    if done.returncode:
        sys.exit("setup_voice: pip did not install the packages. Read the message above.")
    print("setup_voice: packages are ready. Now one test line; the first time it gets the model (about 350 MB).", flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "test.wav"
        done = lib.hyperframes("tts", "The local voice is ready.", "--voice", "af_heart", "--output", out)
        if done.returncode or not out.exists():
            sys.exit(f"setup_voice: no test line. {(done.stderr or done.stdout).strip()[-600:]}")
        print(f"setup_voice: ready. The test line is {lib.duration(out):.1f} s long.")


if __name__ == "__main__":
    main()
