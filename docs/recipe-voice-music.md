# Recipe: from a script to a video with voice and music

This page makes the example video "Shelf": the card-film demo, nine spoken
lines, and a piano track. It gives each command and each setting. The text
inputs are in [`recipes/shelf-voice-music`](../recipes/shelf-voice-music).

| Part | Setting |
|---|---|
| Film | The card-film demo: 9 scenes, 44.2 s, 1080x1080 |
| Voice of the example video | ElevenLabs text to speech, voice `JBFqnCBsd6RMkjVDRZzb` (George, a premade voice), model `eleven_v4`, seed 7, `mp3_44100_128`. 9 lines, 205 characters |
| Music | ElevenLabs music, model `music_v2_5`, seed 1, styles "warm" and "light piano", 9 chunks that follow the scenes. Volume 0.25 |
| Render | `--fps 30 --quality high --workers 2` |
| Tools | HyperFrames 0.10.75 |

ElevenLabs output can differ each time, also with the same seed. These inputs
reproduce the timing and the look. They do not give the same audio bytes.
No generated audio is in this repository: see [licences](licences.md).

Run each command from the root of the repository. `NAME` is a new folder name
in `out/`. Git ignores `out/`. Do not use a folder that exists.

## 0. Set up

You need Node.js 24, Python 3 and FFmpeg. `node` and `npx` must be on PATH. If
they are not, put `mise exec --` before each command of this page, as in
`mise exec -- npm ci`.

```sh
npm ci
python3 scripts/setup.py
```

`npm ci` prints a warning about install scripts (`esbuild`). That is expected.

The voice needs no key. For the paid steps (the music, or an ElevenLabs voice), set up the key one time: see
[elevenlabs-key.md](elevenlabs-key.md). The key is set up when the file `.env.op`
is in the root of the repository. Do not open that file.

## 1. Build the film

```sh
python3 styles/card-film/demo.py out/NAME
cp -R styles/card-film/demo/assets out/NAME/assets
```

For your own film, write your own build script from `styles/card-film/demo.py`.

## 2. The script: the cue sheet

One cue is one spoken line. Copy the cue sheet of this recipe, then let the
tool check it against the scenes:

```sh
cp recipes/shelf-voice-music/cues.json out/NAME/cues.json
python3 tools/voice.py cues out/NAME
```

The table must show 9 cues, and c9 must be "Shelf. Your next book.".
For your own film, start with `voice.py cues` only, then change each `text`
in `cues.json`.

## 3. The voice

Make the voice on this computer with Kokoro. It is free and needs no key. Set it
up one time: see [kokoro-voice.md](kokoro-voice.md).

```sh
python3 scripts/setup_voice.py
python3 tools/voice.py speak out/NAME
```

It must show 9 lines and 205 characters. A good run prints one line for each cue
(`c1: take 1 is take-1.wav`) and ends with "Done". The audio files go in
`out/NAME/takes/`, and `out/NAME/speech.json` records each line. A line that did not
change is not made again.

### Only to reproduce the example video: ElevenLabs

The voice of the example video "Shelf" came from ElevenLabs. To get that voice,
do this in place of the Kokoro run. First the dry run. It sends nothing. It must
show 9 lines and 205 characters:

```sh
python3 tools/voice.py speak out/NAME --engine elevenlabs
```

Then the paid run: 9 requests, one for each line.

```sh
python3 tools/keyed.py -- python3 tools/voice.py speak out/NAME --engine elevenlabs --pay
```

- The defaults are the settings of the table. Options: `--voice`, `--model`,
  `--seed`, and `--cue c3` for one line.
- The same input sends no second request.
- If a request fails, the run stops. Run the same command again: it makes only
  the lines that are missing.
- Use a premade voice. Do not use a cloned voice of the account unless the
  person asks for it.

For each engine: a take that a person recorded stays chosen and gets no made voice.
Only `--replace-recorded` changes that.

To record your own voice as an alternative, use `voice.py record`: see
[skills/douga-voice](../skills/douga-voice/SKILL.md).

## 4. Sync: put each line on its cue

```sh
python3 tools/voice.py fit out/NAME
```

Read the table. `offset` is where the speech started against the cue; the fit
removes it. With Kokoro, all nine lines fit. With the ElevenLabs
voice, c2 is about 0.1 s to 0.3 s over its slot ("over the slot"). That is accepted here: the slot ends 0.3 s before the scene
ends, and the line ends before the scene does. For a larger overrun, see
"When a take is too long" in the voice skill.

## 5. The music

If you have the track of this recipe as a file, place it. This sends nothing:

```sh
mkdir -p out/NAME/music
cp recipes/shelf-voice-music/music/plan.json out/NAME/music/plan.json
python3 tools/music.py place out/NAME path/to/the-track.mp3 --volume 0.25
```

If you have no file, make the track. The dry run shows the plan; the second
command is one paid request:

```sh
python3 tools/music.py generate out/NAME
python3 tools/keyed.py -- python3 tools/music.py generate out/NAME --pay --volume 0.25
```

`place` copies the track into `out/NAME/music/` and writes
`music/ledger.json` and `douga.audio.json`. For a soft track, it can print
"No beats found in this file". That is not an error: the track is placed, and
there is no beat report.

`place` and `generate` also make the music go down under the voice (the
voiceover carve of HyperFrames, strength 0.25). With this recipe the music
goes down about 6 dB in the speech: see [verification](verification.md).
Use `--carve-strength 0.5` for more, or `--no-carve` for none. Run `place`
again after you change a voice clip.

## 6. Look and listen in Studio

```sh
npx hyperframes preview out/NAME
```

Move or trim a clip by hand, or ask your agent. The tools keep a manual
change. See [studio-loop.md](studio-loop.md).

## 7. Check and render

```sh
npx hyperframes check out/NAME
npx hyperframes render out/NAME --fps 30 --quality high --workers 2 --output out/NAME.mp4
```

The check must end with "Check passed". It makes the folder
`out/NAME/.hyperframes/`. The render writes `out/NAME.mp4`, beside the folder.
The video must be 44.2 s long, with one video stream and one audio stream:

```sh
ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 out/NAME.mp4
```

## 8. Compare with a reference project

```sh
python3 tests/e2e/compare_films.py out/REFERENCE out/NAME
```

Run this after step 7: it reads `out/NAME.mp4` too. It compares the length,
the scenes, the texts, and where each voice starts.

A good result:

- The film length, the video length, the scenes and the text on screen are
  "same".
- Each voice starts less than 0.1 s after its cue (`ref_voice` and
  `new_voice` against `cue_start`).
- `length_change` can be up to some tenths of a second for a line. ElevenLabs
  does not give the same audio each time. This is not an error if the line
  ends before its scene does.

The lengths here are the lengths of the clips. A clip is 0.09 s longer than
the `speech` of the fit table, because it keeps a short edge before and after
the speech.

## Do not

- Do not put a recording, a generated voice or a generated track in Git.
- Do not send a paid request before the person saw the dry run and said yes.
- Do not use the macOS `say` voice for a video that a person will hear.
