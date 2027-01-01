"""Make one WAV for each job with Chatterbox. Runs in the Chatterbox environment only.

  chatterbox_lines.py JOBS.json REFERENCE [LANGUAGE] [SEED]

JOBS.json is a list of {"text": ..., "out": ...}. REFERENCE is the audio clip
whose voice the model copies. `local_voice.py` starts this script.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[0]).resolve().parents[2] / ".voices/chatterbox/space"))
import soundfile as sf  # noqa: E402
import torch  # noqa: E402
from chatterbox.src.chatterbox.tts import ChatterboxTTS  # noqa: E402

LIMIT = 280          # the model accepts 300 characters for each call
SEEDS = (7, 11, 23, 42)


def pieces(text):
    return [text] if len(text) <= LIMIT else [s for s in re.split(r"(?<=[.?!])\s+", text) if s]


def say(model, text, ref, language, seeds=SEEDS):
    """Speak one piece. A length that does not agree with the text gets a new seed."""
    best = None
    for seed in seeds:
        torch.manual_seed(seed)
        wav = model.generate(text, audio_prompt_path=ref, exaggeration=0.5, temperature=0.8, cfg_weight=0.5, language_id=language).squeeze(0).cpu()
        seconds = len(wav) / model.sr
        if len(text) / 25 <= seconds <= len(text) / 9 + 1.5:
            return wav, seed
        if best is None or abs(seconds - len(text) / 15) < abs(len(best) / model.sr - len(text) / 15):
            best = wav
    return best, "odd"


def main():
    jobs = json.loads(Path(sys.argv[1]).read_text())
    ref = sys.argv[2]
    language = sys.argv[3] if len(sys.argv) > 3 else "es"
    seeds = (int(sys.argv[4]),) + SEEDS if len(sys.argv) > 4 else SEEDS
    model = ChatterboxTTS.from_pretrained("mps" if torch.backends.mps.is_available() else "cpu")
    for n, job in enumerate(jobs, 1):
        parts, used = [], []
        for piece in pieces(job["text"]):
            wav, seed = say(model, piece, ref, language, seeds)
            used.append(seed)
            parts += [wav, torch.zeros(int(model.sr * 0.25))]
        audio = torch.cat(parts[:-1]).numpy()
        sf.write(job["out"], audio, model.sr)
        print(f"LINE {n}/{len(jobs)} {len(audio) / model.sr:.1f}s seeds={used} {job['text'][:50]}", flush=True)
    print("LINES-DONE")


if __name__ == "__main__":
    main()
