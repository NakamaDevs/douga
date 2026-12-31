# Verification record

Date: 2026-12-30. Machine: macOS 27.3 on arm64, FFmpeg 9.1,
`chrome-headless-shell` 158.0.8127.107, Node.js 24.18.0, HyperFrames 0.10.75,
GSAP 3.15.0.

## Render check

Method: a new clone of this repository, then the mise tasks `setup`, `test`,
`render-check:twice`, and `render-check`. Each task passed. Each project was
rendered two times in `render-check:twice`. The renders ran one at a time.

"Reference" is the video of the first production. The numbers below are from
the `render-check:twice` run.

### Tags and encoder

The reference videos have `chroma_location=left` and the encoder
`Lavc63.1.102 libx264`. New renders have `chroma_location=center` and the
encoder `Lavc63.24.100 libx264` (FFmpeg 9.1). The reference videos came from
an older FFmpeg build than the one in `toolchain.lock.json`.

The chroma location is a tag. It is not a pixel difference. The check gives
both videos the same tag before it measures SSIM and PSNR. A first version of
the check did not do this, and its SSIM values against the references were
too low.

### Two renders of the same source

| Project | Frames | Frames that are the same | Lowest SSIM | Same MP4 hash | Result |
|---|---|---|---|---|---|
| atode-extension-0.17.0 wide | 585 | 585 | 1.000000 | Yes | Pass |
| atode-extension-0.17.0 square | 585 | 585 | 1.000000 | Yes | Pass |
| koba-0.20.1 | 1035 | 610 | 0.999650 | No | Pass |
| koba-0.22.0 | 885 | 447 | 0.999611 | No | Pass |

The gate is a lowest SSIM of 0.999 or more.

The Atode example is the same in each frame and each byte.

The card films are not the same in each frame, and the number of frames that
are the same changes from run to run (749 and 443 in an earlier run). In that
earlier run, the different frames of koba-0.22.0 were from 3.73 s to 11.87 s
and from 22.93 s to 29.47 s. Each range starts in a scene with very large
type that moves (the product name, or the two-line result). It continues to
the next key frame of the encoder. We did not find a visible difference. A
test with `--workers 1` gave the same result: 440 of 885 frames were
different. The cause is not known.

### Render against the reference

| Project | Form | Frames that are the same | Mean SSIM | Lowest SSIM (at) | Lowest PSNR | Result |
|---|---|---|---|---|---|---|
| atode-extension-0.17.0 wide | Same | 484 of 585 | 0.999989 | 0.999931 (16.8 s) | 63.62 dB | Pass |
| atode-extension-0.17.0 square | Same | 585 of 585 | 1.000000 | 1.000000 | No finite value | Pass |
| koba-0.20.1 | Same | 0 of 1035 | 0.999325 | 0.997178 (23.5 s) | 45.79 dB | Pass |
| koba-0.22.0 | Same | 0 of 885 | 0.999443 | 0.997332 (22.6 s) | 46.53 dB | Pass |

"Form" is the width, the height, 30 frames for each second, the number of
frames, and no sound stream. No frame of a project has an SSIM below 0.99.
The gates are a mean SSIM of 0.995 or more and a lowest SSIM of 0.97 or more.

Notes:

- The square Atode render has the same pixels as the reference in each
  frame. Its MP4 file is not the same in each byte (3,669,621 against
  3,669,780 bytes), so the file hash is different.
- The wide Atode render is different from the reference only from 16.13 s to
  19.47 s, in the end card with the large product name.
- The Koba renders are different from the references in each frame by a small
  quantity. We compared the frame with the lowest SSIM (22.6 s of
  koba-0.22.0) side by side and found no visible difference.

### What explains the Koba difference against the references

The first production got GSAP from a CDN and let HyperFrames get Inter from
the network. This repository uses local files. **This change is not the
cause.** Test: we rendered the first source of koba-0.22.0, with no change,
with the tools of this record.

| Comparison | Frames that are the same | Mean SSIM | Lowest SSIM |
|---|---|---|---|
| First source, tools of today, against the reference | 0 of 885 | 0.999443 | 0.997332 (22.6 s) |
| First source against the source of this repository, both with the tools of today | 443 of 885 | 0.999959 | 0.999591 |

The first source gives the same numbers against the reference as the source
of this repository. The two sources are as near to each other as two renders
of one source. Thus the difference comes from the tools of the machine, which
changed after the first production, and not from the source.

The older FFmpeg build is not sufficient as the cause. The square Atode
reference came from the same older build, and its pixels are the same as the
new render in each frame. We did not find which tool change is the cause. The
browser version of the first Koba renders was not recorded.

## Prompt check

One run on `koba-0.22.0`. A new Claude Code session got only `PROMPT.md` and
the `skills/douga` folder, in an empty folder outside this repository. It
also used the HyperFrames skills of the machine. It worked for about 5
minutes and asked no question.

| Gate | Result |
|---|---|
| `hyperframes check` passes | Pass |
| Size is the same (1080x1080) | Pass |
| Duration within 15 % (29.5 s against 29.5 s) | Pass |
| No sound | Pass |
| Each scene stays 1.5 s or more | Pass |

| Score | Value |
|---|---|
| text | 1.000 (27 of 27 texts) |
| structure | 1.000 (7 of 7 scenes, in order) |
| style | 1.000 (5 of 5 colours, the font) |
| key frames | 0.817 (0.681 to 0.887) |
| overall | 0.954 |

What is different from the reference, from a look at the two contact sheets:

- the product name is in the middle, not at the left;
- the cards are higher on the page;
- the click has a drawn cursor;
- "Released." is green, and the address is in a dark pill;
- the steps have numbers, and the lines of scene 4 are in one card.

The agent used GSAP 3.14.2, because the skill did not give a version at that
time. The skill now gives 3.15.0.

The same check on the reference source gives 1.000 for text, structure, and
style, and 0.998 for key frames.

This is one run with one model. It is not a benchmark result.

## Voice and music

Run on 2026-12-30 with HyperFrames 0.10.75, Chrome 159, FFmpeg 9.1, macOS 27.3.
The project was a copy of the card-film demo outside the repository.

### Unit tests

`python3 -m unittest discover -s tests`: 30 tests, all pass. They cover the
scene reader, the audio elements and manual edits, the cue sheet, the fit, the
word check, the recorder server, the music plan, the beat report, and the
ElevenLabs client against a local fake server (no key, an error reply, a rate
limit, one request for one paid call, reuse of a file).

### Recorder and fit, end to end

Nine test takes came from a local macOS voice (`say`), with planned errors.
Chrome got each take as its microphone (fake audio capture), and the keyboard
drove the recorder page. Scripts: `tests/e2e/`.

| Cue | Planned | The fit reported | Action |
|---|---|---|---|
| c1 | On time | offset +0.02 s | fits |
| c2 | 0.22 s too long | overrun 0.22 s | speed 1.1x (cue set to `speed`) |
| c3 | 0.29 s early | offset -0.29 s | fits |
| c4 | 0.60 s late | offset +0.61 s | fits |
| c5 | One wrong word | `progress -> process` | fits |
| c8 | 0.37 s too long | overrun 0.37 s | `speed`: refused, needs 1.2x. `retime`: scene s8 got 0.37 s |
| c6, c7, c9 | On time | offset +0.01 s | fits |

The recorder measured the length of each take within 0.01 s of the source
file. The word check gave one wrong result: for c7 it heard "content" where
the voice said "counts it" (model `base.en`, synthetic voice).

### Offsets in the rendered file

The film was rendered with the nine clips, and the sound of the MP4 file was
measured (`tests/e2e/measure.py`).

| Measure | Result |
|---|---|
| Start of each voice against its cue | +0.010 s to +0.031 s (one frame at 30 fps is 0.033 s) |
| Voice after the end of its slot | 0 s for eight cues; 0.035 s for c8, before the retime got its margin |

The +0.03 s is by design: the clip keeps 0.03 s before the speech.

### Manual edits

A clip that was moved in the page (voice-c4, to 14.4 s) stayed there after a
`fit` (`manual edit kept`) and after a rebuild of the page
(`manual edit restored`). The same was true for a move with
`hyperframes timeline move`.

### Music

The test music was a synthetic file with a beat each 0.5 s. `hyperframes
beats` found 92 beats at 120 BPM. The report gave the distance of each scene
start to a beat (mean 0.073 s). The command line ran against the fake server:
dry run, no key, one paid call that wrote the file and the ledger, reuse with
no second request, HTTP 429, and HTTP 422. The key was in no output and in no
file.

### The music under the voice

`music.py place` runs the voiceover carve when the page has voice clips. It
uses the `carve.mjs` script inside the pinned `hyperframes` package. That
script needs no other package, so `@hyperframes/core` was not added.

Measured on 2026-12-31 with `tests/e2e/measure_dip.py` on the example with the
ElevenLabs voice and the piano track (music volume 0.25). The script exports
the mix two times with the voice silent, with the carve and with none, and
compares the music level. Change of the music level, in dB:

| Strength | In the 9 spoken lines | In the 6 gaps | Speech against gap |
|---|---|---|---|
| 0.25 (default) | -5.8 (from -5.5 to -6.0) | -2.6 (from -2.0 to -3.8) | -3.2 |
| 0.5 | -11.9 | -5.0 | -6.9 |
| 0.8 (default of the script) | -20.2 | -7.5 | -12.7 |

The music also goes down in the gaps, because a part of the carve is a fixed
filter. Two rendered MP4 files of the same film, one with no carve and one
with strength 0.25, agree: in five gaps the level changed by -1.9 to -2.7 dB
(mean -2.2 dB).

Not measured: how it sounds. A person must listen and choose the strength.

### The made voice and the recipe

`voice.py speak` and `tools/keyed.py` have unit tests against a local fake
server and a fake `op` program: dry run, one request for each line, reuse, one
cue, a recorded take that stays chosen, an error that stops the run, no key,
and a stop when 1Password does not answer.

Proof of `docs/recipe-voice-music.md`, on 2026-12-31: a new Claude Code session
in its own terminal got only the repository and that page, and made the video
in a new folder. It sent one paid voiceover run (9 requests, 205 characters,
voice George, model `eleven_v4`, seed 7) and used the piano track that was
there. Each step ended with exit code 0. `tests/e2e/compare_films.py` against
the first example video gave:

| Item | First video | Proof video |
|---|---|---|
| Film and video length | 44.2 s | 44.2 s |
| Scenes, starts and lengths | 9 | same |
| Text on screen and the 9 lines | | same |
| Voice start after its cue | 0.04 s to 0.08 s | 0.04 s to 0.08 s, each within 0.01 s of the first video |
| Clip length of each line | | within 0.01 s for 8 lines; c6 is 0.25 s longer |
| c2 over its slot | 0.13 s | 0.13 s |
| Music under the voice | no carve | carve, strength 0.25 |

The c6 difference shows that ElevenLabs does not give the same audio each
time with the same seed. The new session listed 11 places where the page was
not clear. No step was wrong. The page now covers them. The session did not
listen to the video or look at it.

### Studio and WebMCP

An agent changed `data-start` of a voice clip in the file. The clip moved in
the open Studio timeline in less than 5 seconds, with no new page load.

Studio 0.10.75 registers 12 WebMCP tools on `document.modelContext`: with the
polyfill in normal Chrome 159, and with the native API in a test profile with
the experimental web platform features switch. `studio_look` returned the
project state, and `studio_seek` moved the playhead to 10 s, in the two cases.
Claude in Chrome reached the same tools in the normal profile through its page
script tool. No tool is for audio. The tools that change the page were not
tested.

A first test looked for `navigator.modelContext` and reported that WebMCP was
absent. That test was wrong.

### Kokoro as the default voice

Run on 2026-12-31 on macOS (Apple M4 Max) with Python 3.14.7, `kokoro-onnx` 0.7.0 and
HyperFrames 0.10.75.

- `tests/test_speak.py`: 16 tests. All 16 fail on the code before this change and
  pass now. A test makes sure that the default run sends no request to ElevenLabs, also
  when a key is set, and that `--pay` with no `--engine elevenlabs` sends nothing.
- `scripts/setup_voice.py` made a new `.venv-voice` and a test line in 27 s. The
  model was in the cache of the computer, so its download was not part of this run.
- The Shelf demo with the cue sheet of the recipe, voice `af_heart`: 9 lines in 14 s,
  all in their slots, and the word check found no different word. A second run made no
  line again.

### Not verified

- A real microphone, a real room, and a person who reads the lines.
- The sound of the result: the voice, the music, and the dip, by ear.
- Real ElevenLabs error replies, and whether `music_v2_5` holds the chunk
  lengths. The owner made one music track by hand before this record.
- The speed change by ear.
- A language that is not English.
