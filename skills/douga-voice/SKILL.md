---
name: douga-voice
description: Add a voice to a HyperFrames video, line by line, matched to the text on screen. Use when a person wants a voiceover, wants to narrate a video with their own voice as in dubbing, or wants to match voice clips to scenes. The made voice is Kokoro on this computer, free and with no key; ElevenLabs is optional. Gives a cue sheet, a made voice, a recorder page for the browser, and a fit step that writes normal audio clips.
license: MIT
---

# douga-voice: your voice, one line at a time

This skill adds a voice to a HyperFrames project. The person records each line
while the picture plays. A fit step puts the start of the speech on its cue.
The result is one normal `<audio>` element for each line, on one track.
HyperFrames Studio can move and trim these clips.

HyperFrames 0.10.75 has no microphone recorder and no automatic sync of a
waveform. `tools/voice.py` adds the recorder and the fit. It uses HyperFrames
for the draft render and for the word check (`hyperframes transcribe`).

Run each command from the root of the douga repository. `DIR` is the project
folder that holds `index.html`.

## 1. Make the cue sheet

```sh
python3 tools/voice.py cues DIR
```

This writes `DIR/cues.json`: one cue for each scene.

| Field | Meaning | Who sets it |
|---|---|---|
| `id` | The name of the cue: `c1`, `c2` | The tool |
| `scene` | The scene of the cue | The tool; you can change it |
| `text` | The line to say | You. The default is the headline of the scene |
| `lead` | Quiet seconds from the scene start to the cue | You. The default is 0.3 |
| `start`, `available` | Film time of the cue, and the seconds for the line | The tool |
| `fit` | `report`, `speed` or `retime`, for this cue only | You, optional |

Change `text` to the words that the person will say. To put two lines in one
scene, add a cue with the same `scene` and a larger `lead`. Run `cues` again
after each change. The tool keeps your text.

## 2. Record

```sh
python3 tools/voice.py record DIR
```

The command renders a draft video, then opens the recorder page. The page
works on this computer only (`127.0.0.1`). Tell the person:

- Use headphones. Then the microphone does not hear the count-in.
- `R` starts a take. You hear three beeps. Speak on the fourth beat.
- The line moves from right to left. Say each word when it is at the marker.
- The bar shows the slot. It becomes red when the take is too long.
- `Space` plays the take with the picture. `1` to `9` choose a take.
- `Down` or `Enter` goes to the next cue. `Up` goes back. `Esc` stops.

Takes go in `DIR/takes`. Git ignores this folder. Never commit a recording.

To use a file as a take (a phone recording, a voice from a different tool):

```sh
python3 tools/voice.py add DIR c3 path/to/file.wav
```

## 2b. Or make the voice on this computer with Kokoro (default)

Use this for each made voice, unless the person asks for ElevenLabs. It is free,
it needs no key, and the text goes to no service.

```sh
python3 scripts/setup_voice.py          # one time: packages and model
python3 tools/voice.py speak DIR        # one take for each line
```

- Defaults: the voice `af_heart`, speed 1.0. Options: `--voice`, `--speed`,
  `--lang`, `--cue c3`. `docs/kokoro-voice.md` gives the voices and the set-up.
- `DIR/speech.json` is the ledger. A line that did not change is not made again.
- A take that the person recorded stays chosen, and its cue gets no made voice.
  `--replace-recorded` makes and chooses a voice for those cues too. The
  recording stays in `takes/`.
- You cannot hear the result. Read the word check of `fit`, then ask the person
  to listen.
- Never use the macOS `say` voice for a video that a person will hear.

## 2c. Or use ElevenLabs, only when the person asks

ElevenLabs is an online, paid service, and it gets the text of each line. Do not
propose it for private or customer text.

```sh
python3 tools/voice.py speak DIR --engine elevenlabs                                   # dry run: lines and characters
python3 tools/keyed.py -- python3 tools/voice.py speak DIR --engine elevenlabs --pay   # one request for each line
```

- The dry run is the default of this engine and sends nothing. Show it to the
  person. Send the paid run only after the person said yes.
- Defaults: the premade voice George (`JBFqnCBsd6RMkjVDRZzb`), model
  `eleven_v4`, seed 7. Options: `--voice`, `--model`, `--seed`, `--cue c3`.
- The same text, voice, model and seed send no second request. ElevenLabs output
  can differ each time.
- Do not use a cloned voice of the account unless the person asks for it.
- The key comes from 1Password through `tools/keyed.py`: see
  `docs/elevenlabs-key.md`. If it does not answer in 60 seconds, stop and tell
  the person to approve 1Password.

## 3. Fit

```sh
python3 tools/voice.py fit DIR
```

For each chosen take, the fit:

1. Finds the start and the end of the speech.
2. Puts the start of the speech on the cue.
3. Compares the words with the script (local `hyperframes transcribe`).
4. Writes the `<audio>` element, and prints a table.

Read the table to the person:

| Column | Meaning |
|---|---|
| `offset` | Where the speech started against the cue. The fit removes this. |
| `overrun` | Seconds of speech that do not fit in the slot. |
| `words that differ` | `a -> b` changed, `-a` not said, `+b` added. |
| `page` | What the tool did with the clip on the page. |

The word check can be wrong, most of all with a small model. Listen before
you record a line again. For a language that is not English, use
`--language es --model small`.

### When a take is too long

The fit never cuts a word. It gives three choices. Ask the person.

| Choice | Command | Result |
|---|---|---|
| Record again | `R` in the recorder | A shorter take |
| A small speed change | `fit DIR --mode speed` | A faster copy, same pitch. The limit is 1.15 (`--max-rate`). |
| More scene time | `fit DIR --mode retime` | `DIR/retime.json` gives the seconds that each scene needs. |

To choose for one cue only, set `"fit": "speed"` or `"fit": "retime"` on
that cue in `cues.json`.

After `retime`, build the page again, then run `fit` again:

- A card film reads `retime.json`: `Film(..., retime=...)` in
  `styles/card-film/kit.py`. The scene holds its last picture for the added
  time, and the later scenes move.
- A page with no build script: make the scene and the scenes after it later by
  hand. Change `data-duration` and `data-start`, and the positions in the GSAP
  timeline. Then run `npx hyperframes check DIR`.

## 4. Edit by hand, then run again

The clips are normal clips. Move or trim one in Studio, or with
`npx hyperframes timeline move '#voice-c3' +0.5 --dir DIR`.

`fit` does not change a clip that a person changed. The table says
`manual edit kept`. If a build script writes the page again, `fit` puts your
edit back (`manual edit restored`). To place a clip again from its take, use
`fit DIR --force`. The record of this is `DIR/douga.audio.json`.

## Rules

- Recordings and Kokoro takes stay on this computer. Only `--engine elevenlabs --pay`
  sends text to a service, and only `--align elevenlabs` sends a voice. Each needs the
  person's agreement.
- Never print, write or pass `ELEVENLABS_API_KEY`, and never read `.env.op`.
- Run `npx hyperframes check DIR` before each render.
- For music under the voice, use the `douga-music` skill.
- `docs/recipe-voice-music.md` is the full recipe with each setting.
