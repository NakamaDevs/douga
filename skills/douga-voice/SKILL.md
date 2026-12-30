---
name: douga-voice
description: Record a person's own voice in short pieces and place each piece on a HyperFrames video, as in dubbing. Use when a person wants to narrate a video with their voice, record line by line against the picture, or match voice clips to the text on screen. Gives a cue sheet, a recorder page for the browser, and a fit step that writes normal audio clips.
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

To use a file as a take (a made voice, a phone recording):

```sh
python3 tools/voice.py add DIR c3 path/to/file.wav
```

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

- Recordings stay on this computer. `--align elevenlabs` is the only option
  that sends a voice to a service, and it needs the person's agreement.
- Never print, write or pass `ELEVENLABS_API_KEY`. The person sets it.
- Run `npx hyperframes check DIR` before each render.
- For music under the voice, use the `douga-music` skill.
