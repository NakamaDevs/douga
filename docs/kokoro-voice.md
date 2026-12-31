# The local voice: Kokoro

Kokoro is the default voice of douga. It runs on your computer. It is free, it
needs no key, and the text of your film goes to no service. Use ElevenLabs
only when the owner of the film asks for it: see
[When to use ElevenLabs](#when-to-use-elevenlabs).

## Set up, one time

You need Python 3.10 or later, and the tools of `npm ci`.

```sh
python3 scripts/setup_voice.py        # or: mise run voice:setup
```

This makes the folder `.venv-voice` with the packages of
`scripts/voice-requirements.txt`, then speaks one test line. The first line gets
the model (about 350 MB) from GitHub. HyperFrames checks its SHA-256 and keeps it in
`~/.cache/hyperframes/tts/models`. After that, a line needs no network.

If you have a Python with `kokoro-onnx` and `soundfile`, you can use it as an
alternative: set `HYPERFRAMES_PYTHON` to its path.

## Make the voice

```sh
python3 tools/voice.py cues DIR       # the cue sheet: write the spoken lines in cues.json
python3 tools/voice.py speak DIR      # one take for each line
python3 tools/voice.py fit DIR        # put the takes on their cues
```

| Option of `speak` | Default | Meaning |
|---|---|---|
| `--voice` | `af_heart` | The voice, see below |
| `--speed` | `1.0` | The speed of the speech. Stay between 0.9 and 1.1 |
| `--lang` | From the voice | The language, for example `es` or `en-gb` |
| `--cue c3` | All cues | Make one line only |

`DIR/speech.json` records each line. A line with the same text, voice, speed and
language is not made again, so you can change one line and run `speak` again.
A take that a person recorded stays chosen.

## Choose a voice

The first letter is the language, the second is `f` (female) or `m` (male). The
grades come from the author of Kokoro. They are estimates of the training data, not a
listening test.

| Voice | Language | Grade |
|---|---|---|
| `af_heart` | American English | A |
| `bf_emma` | British English | B- |
| `am_michael` | American English | C+ |
| `bm_george` | British English | C |

All voices and grades: <https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md>.
Let the person hear two or three voices before you make a long film:

```sh
npx hyperframes tts "One line of the film." --voice af_heart --output out/af_heart.wav
```

This command uses the first `python3` on PATH. To use the Python of this
repository, put `HYPERFRAMES_PYTHON=.venv-voice/bin/python` before it.

## Write lines that sound good

- Write one idea for each line. Use the words that a person says.
- Write a short form or an address as you say it. For a different text on the
  screen, use `spoken=` in the documentary film.
- Read the column "words that differ" of `fit`. Then listen. If a word is wrong,
  use a different word. For example, a possessive name can sound like another word.
- An agent cannot hear the result. Ask the person to listen before you publish.

## When to use ElevenLabs

ElevenLabs is an online, paid service. It gets the text of each line. Use it only
when the owner said yes to that film. Do not use it for private or customer text
without that yes.

```sh
python3 tools/voice.py speak DIR --engine elevenlabs           # dry run: lines and characters
python3 tools/keyed.py -- python3 tools/voice.py speak DIR --engine elevenlabs --pay
```

See [elevenlabs-key.md](elevenlabs-key.md). `--pay` with no `--engine elevenlabs` is an
error and sends nothing. If you change the engine, the new take is chosen and the
old take stays in `takes/`.

## Links

- Model and author: <https://huggingface.co/hexgrad/Kokoro-82M> (Apache-2.0)
- The package that runs it: <https://github.com/thewh1teagle/kokoro-onnx>
- The author says that a website with "kokoro" in its root domain is not theirs and is
  probably a scam. Use the links above only.
