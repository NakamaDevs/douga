# Voices that run on this computer, and a good voice in Spanish

This page tells you how to make a voice for a film without a key and without a
paid request. It gives the result of each engine for Spanish, and the steps
from an empty computer to a film with a voice.

The owner listened to each voice and made the decisions of this page on
2026-12-31. A tool cannot judge a voice: a person must listen.

## Which engine for which language

| Language | Engine | Result |
|---|---|---|
| English | Kokoro, voice `af_heart` | Good. Use it. |
| Spanish (Mexico, Latin America) | Chatterbox Multilingual, Latin American pack | The best of the three. It copies the voice of a reference clip. |
| Spanish | Piper, `es_MX-claude-high` | The voice is clear, but the intonation is flat and the words do not join well. Use it only for a fast draft. |
| Spanish | Kokoro | Do not use. See the list below. |

What did not work for Spanish with Kokoro:

- `af_heart` with `--lang es`: an English voice that reads Spanish. The accent
  is from the United States.
- The Spanish voices `ef_dora`, `em_alex`, `em_santa`: noise, and a strained
  sound.
- The language code `es-419` in place of `es`, a mix of two voices, and a lower
  speed: no change that helps.

## 1. Install

`mise install` installs Node.js, Python and `uv`. `mise run setup` installs the
pinned HyperFrames tools. The voice engines are large, so each one has its own
task:

```sh
mise install
mise run setup
mise run setup:voice:kokoro        # English, about 340 MB
mise run setup:voice:chatterbox    # Spanish, about 5 GB, some minutes
mise run setup:voice:piper         # Spanish drafts, about 180 MB
mise run setup:voices              # all three
```

Without mise, install `uv`, then run `python3 scripts/setup_voices.py kokoro`,
`chatterbox`, `piper` or `all`.

| Engine | What the task installs | Where |
|---|---|---|
| Kokoro | Python 3.12, `kokoro-onnx`, the model Kokoro-82M | `.voices/kokoro`, `~/.cache/hyperframes/tts` |
| Piper | Python 3.12, `piper-tts`, the voices `es_MX-claude-high` and `es_MX-ald-medium` | `.voices/piper` |
| Chatterbox | Python 3.11, PyTorch, the loader code of the demo Space at a pinned commit, two reference clips, the model (about 3 GB) | `.voices/chatterbox`, `~/.cache/huggingface` |

Git ignores `.voices/`. The package versions are in `tools/voices/*.txt`. The
commit of the loader code is in `scripts/setup_voices.py`. The model files
come from the `main` revision of their Hugging Face repositories: the loader
does not pin them. A second run of a task installs only what is missing.

## 2. Compare voices first

Make one short sample for each voice, with the same text, and listen:

```sh
python3 tools/local_voice.py sample "Importa un audio, y la aplicación separa las voces." out/s1.wav --engine chatterbox --ref mujer-mx-f1
python3 tools/local_voice.py sample "Importa un audio, y la aplicación separa las voces." out/s2.wav --engine chatterbox --ref hombre-es-m1
python3 tools/local_voice.py sample "Importa un audio, y la aplicación separa las voces." out/s3.wav --engine piper --voice es_MX-claude-high
```

Use sentences from the real script, with the product name and one long
sentence. A short greeting hides the problems.

## 3. Make the voice of a film

The film must have a cue sheet: see
[recipe-voice-music.md](recipe-voice-music.md), step 2. Then:

```sh
python3 tools/local_voice.py speak out/NAME --engine chatterbox --ref mujer-mx-f1
python3 tools/voice.py fit out/NAME --language es --model small
```

For English: `python3 tools/local_voice.py speak out/NAME --engine kokoro`.

Each line becomes a take of its cue, as with `voice.py add`. A line that was
made before is not made again. To make one line again with a different
result, give its cue and a seed: `--cue c7 --seed 11`.

The length of each line is not known before the voice exists. Make the voice
first, then give each scene the length of its lines. `voice.py fit` shows each
line that is longer than its scene.

## 4. Make the Spanish voice better

Chatterbox copies the voice, the accent and the rhythm of the reference clip.
The clip has more effect than each setting.

- **Reference clip.** Use about 10 seconds of one person with the accent that
  you want. No music, no noise, no second voice. A calm clip gives a calm
  voice. `--ref` accepts a name from `.voices/chatterbox/refs` or a file.
  The two clips there are the demo clips of Resemble AI. Do not use a clip of
  a person who did not agree to it.
- **Language pack.** The task installs the Latin American pack
  (`ResembleAI/Chatterbox-Multilingual-es-mx-latam`). The general
  multilingual model was not tested here.
- **Script.** Write numbers as words ("treinta minutos", not "30 min"). Write
  an English product word as it sounds if the voice says it wrong. Use a comma
  where the voice must make a pause. Keep one line under 280 characters: the
  tool cuts a longer line at the end of each sentence.
- **Settings.** The tool uses `exaggeration=0.5`, `temperature=0.8`,
  `cfg_weight=0.5`, seed 7. They are in `tools/voices/chatterbox_lines.py`.
  More `exaggeration` gives more emotion and more speed. Less `cfg_weight`
  gives a slower rhythm.
- **Bad lines.** The model can add sounds or stop too early. The tool measures
  each line: if the length does not agree with the number of characters, it
  tries the seeds 11, 23 and 42. A line marked `seeds=['odd']` failed all
  four: listen to it.
- **A wrong word.** The length check does not find a wrong word. On
  2026-12-31, 2 of 97 lines had one ("regla" became "ley la"). Make that line
  again with a different seed: `local_voice.py speak out/NAME --engine
  chatterbox --cue c34 --seed 11`. Seed 11 gave the correct words for the two
  lines.
- **Word check.** `voice.py fit --language es --model small` compares the
  spoken words with the script. It finds a wrong word. It does not find a bad
  accent or a bad rhythm.

## Speed and limits

Measured on the Mac of the owner (Apple Silicon, `mps`), 2026-12-31:

| Engine | Time |
|---|---|
| Chatterbox | About 2 seconds of work for each second of audio. The first load of the model took about 5 minutes. |
| Piper, Kokoro | Faster than the audio that they make. |

- The model card of Chatterbox says that its output has a watermark that a
  person cannot hear.
- The output of Chatterbox can change between computers, also with the same
  seed.
- Do not use the macOS `say` voice. Do not put generated audio in Git.

## Licences

| Part | Licence |
|---|---|
| Kokoro-82M | Apache-2.0 |
| Piper (`piper-tts`) | GPL-3.0. Douga starts it as a separate program. |
| Piper voice `es_MX-claude-high` | Its model card gives Apache-2.0 for the data |
| Piper voice `es_MX-ald-medium` | Its model card gives the Unlicense for the data |
| Chatterbox, and its Latin American pack | MIT |

Read each model card again before you publish a film: a licence can change.
