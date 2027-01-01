# douga agent instructions

This repository holds video styles, examples, and checks for HyperFrames.

## Before you make a video

1. Read `skills/douga/SKILL.md`. It gives the styles, the rules, and the work loop.
2. Load the HyperFrames skills first (`hyperframes`, then `hyperframes-cli`).

## Rules for this repository

- Use the pinned tools. Run `npm ci`, then `python3 scripts/setup.py`.
- Put no video file in Git. Reference videos are release assets.
- Put no GSAP file in Git. `scripts/setup.py` copies it from `node_modules`.
- Use example data only. Use no private data, real customer names, or secrets.
- Write all text in English, in Simplified Technical English.
- Do not publish, upload, or post a video. The owner does that.
- Put no recording and no generated audio in Git (`takes/`, `voice/`, `music/`).
- Do not call a paid ElevenLabs endpoint unless the owner said yes to that call.
  Never print, write, or pass `ELEVENLABS_API_KEY`. Never read `.env.op`. Use
  `tools/keyed.py` for a paid command: see `docs/elevenlabs-key.md`.
- For a voice without a key, use `tools/local_voice.py`: Kokoro for English,
  Chatterbox for Spanish. Do not use Kokoro for Spanish. See
  `docs/local-voices.md`.
- Never use the macOS `say` voice for a video that a person will hear. Do not
  use a cloned voice of an account unless the owner asks for it.
- Run `python3 eval/render_check.py` before you change an example or a pin.

## Layout

| Path | Holds |
|---|---|
| `skills/douga/` | The portable skill |
| `skills/douga-voice/`, `skills/douga-music/` | Skills for a recorded voice and for music |
| `tools/` | `voice.py` (cue sheet, recorder, made voice, fit), `music.py` (plan, generate, place), `keyed.py` (the key from 1Password), `local_voice.py` (a voice made on this computer: see `docs/local-voices.md`) |
| `recipes/` | Text inputs that reproduce a video with voice and music; `docs/recipe-voice-music.md` is the recipe |
| `styles/` | One folder for each look, with its rules and its scene kit |
| `pages/` | The page builder: JSON to one HTML file |
| `examples/` | One folder for each example: prompt, source, reference data |
| `eval/` | The render check and the prompt check |
| `tests/` | Tests of the checks |
| `scripts/setup.py` | Tool checks and asset copies |
| `toolchain.lock.json` | The pinned tools and their hashes |
