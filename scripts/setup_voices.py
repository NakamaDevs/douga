#!/usr/bin/env python3
"""Install the voice engines that run on this computer, and download their models.

  setup_voices.py kokoro       English. About 340 MB.
  setup_voices.py piper        Spanish (Mexico), fast, flat intonation. About 180 MB.
  setup_voices.py chatterbox   Spanish (Latin America), copies a reference voice. About 5 GB.
  setup_voices.py all

Each engine gets its own Python environment in `.voices/`. Git ignores that
folder. `uv` makes the environments: `mise install` installs `uv`. Run
`npm ci` first: the Kokoro step uses the HyperFrames CLI. A second run
installs only what is missing.
"""
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOICES = ROOT / ".voices"
PINS = ROOT / "tools/voices"
PIPER_VOICES = ["es_MX-claude-high", "es_MX-ald-medium"]
SPACE = "https://huggingface.co/spaces/ResembleAI/Chatterbox-Multilingual-TTS-es-mx-latam"
SPACE_COMMIT = "0d2648c4c1637eccfa8d45c7e192a0ad8d5b1fca"
REFS = {   # the demo clips of Resemble AI; replace them with your own clip of about 10 seconds
    "mujer-mx-f1.wav": "https://storage.googleapis.com/chatterbox-demo-samples/mtl-v3-single-language-prompts/es-latam/es_mx_f1.wav",
    "hombre-es-m1.flac": "https://storage.googleapis.com/chatterbox-demo-samples/mtl_prompts/es_m1.flac",
}


def run(*command, **more):
    print("setup-voices:", " ".join(str(c) for c in command), flush=True)
    subprocess.run([str(c) for c in command], check=True, **more)


def venv(name, python):
    """Make the environment of one engine and install its pinned packages."""
    folder = VOICES / name / "venv"
    if not (folder / "bin/python").exists():
        run("uv", "venv", "--python", python, folder)
    run("uv", "pip", "install", "--python", folder / "bin/python", "-r", PINS / f"{name}.txt")
    return folder / "bin/python"


def kokoro():
    python = venv("kokoro", "3.12")
    cli = ROOT / "node_modules/.bin/hyperframes"
    if not cli.exists():
        sys.exit("setup-voices: node_modules is missing. Run `npm ci`.")
    out = VOICES / "kokoro/check.wav"      # one short line makes HyperFrames download the model
    run(cli, "tts", "Ready.", "--voice", "af_heart", "--output", out,
        env=dict(os.environ, HYPERFRAMES_PYTHON=str(python), HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1"), cwd=VOICES / "kokoro")


def piper():
    python = venv("piper", "3.12")
    models = VOICES / "piper/models"
    models.mkdir(parents=True, exist_ok=True)
    missing = [v for v in PIPER_VOICES if not (models / f"{v}.onnx").exists()]
    if missing:
        run(python, "-m", "piper.download_voices", "--download-dir", models, *missing)


def chatterbox():
    python = venv("chatterbox", "3.11")
    space = VOICES / "chatterbox/space"
    if not space.exists():
        run("git", "clone", SPACE, space, env=dict(os.environ, GIT_LFS_SKIP_SMUDGE="1"))
    run("git", "-C", space, "checkout", "--quiet", SPACE_COMMIT)
    refs = VOICES / "chatterbox/refs"
    refs.mkdir(exist_ok=True)
    for name, url in REFS.items():
        if not (refs / name).exists():
            print("setup-voices: download", name, flush=True)
            urllib.request.urlretrieve(url, refs / name)
    # Loading the model one time downloads it (about 3 GB) to the Hugging Face cache.
    code = "import sys; sys.path.insert(0, sys.argv[1]); from chatterbox.src.chatterbox.tts import ChatterboxTTS; ChatterboxTTS.from_pretrained('cpu'); print('setup-voices: the Chatterbox model is ready')"
    run(python, "-c", code, space, env=dict(os.environ, HF_HUB_DISABLE_TELEMETRY="1"))


def main():
    engines = dict(kokoro=kokoro, piper=piper, chatterbox=chatterbox)
    names = sys.argv[1:] or ["all"]
    if names == ["all"]:
        names = list(engines)
    if any(n not in engines for n in names):
        sys.exit(__doc__)
    for name in names:
        engines[name]()
        print(f"setup-voices: {name} is ready", flush=True)


if __name__ == "__main__":
    main()
