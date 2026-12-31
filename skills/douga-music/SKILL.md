---
name: douga-music
description: Add music to a HyperFrames video, matched to its scenes and keyframes. Use when a person wants music made with ElevenLabs for a video, wants to use a music file that they have, or wants the beats of the music to agree with scene changes. Gives a plan from the scenes, a dry run by default, one paid call with a ledger, a beat report, and the carve under a voice.
license: MIT
---

# douga-music: music that follows the scenes

`tools/music.py` makes a plan from the scenes of a project, gets one music
track from ElevenLabs or takes a file, and places it as a normal `<audio>`
element (`#music`). It uses `hyperframes beats` for the beat grid. Studio
shows that grid on the track.

Run each command from the root of the douga repository. `DIR` is the project
folder that holds `index.html`.

## Rules

- A generation spends ElevenLabs credits. It runs only with `--pay`, and only
  after the person saw the plan and said yes.
- The key comes from 1Password through `tools/keyed.py`: see
  `docs/elevenlabs-key.md`. Never print it, write it to a file, put it in a
  command, or read `.env.op`.
- Do not put a generated music file in a public repository. See
  `docs/licences.md`. Git ignores `music/` except the plan and the ledger.
- Do not name an artist, a songwriter, a song, an album, a label or a
  publisher in a style, and do not use the words of a song. The ElevenLabs
  music terms prohibit these prompts.

## 1. Make and show the plan

```sh
python3 tools/music.py plan DIR --style "warm" --style "light piano" --mark 12.4
```

- One chunk for each scene. The chunk has the length of the scene.
- A scene under 3 s joins the scene before it. The API accepts 3 s to 120 s for
  each chunk.
- `--mark` adds an important keyframe, in film seconds. The scene starts are
  marks by default.
- The model is `music_v2_5`. `music_v1` is removed on 2027-01-31.

The plan is `DIR/music/plan.json`. The person can edit the styles and the text
of each chunk. Show the table to the person before you generate.

## 2. Generate

```sh
python3 tools/music.py generate DIR          # dry run: no request, no credits
python3 tools/keyed.py -- python3 tools/music.py generate DIR --pay    # one request
```

The dry run is the default. With `--pay`, the tool says that the call spends
credits, sends one request, and does not try again after an error.

`DIR/music/ledger.json` records the styles, the plan, the model, the seed, the
song id, and the SHA-256 of the file. The same plan, model and seed use the
file again and send no request. A new seed (`--seed 2`) makes a new track.
ElevenLabs does not guarantee the same audio for the same seed.

## 3. Place, and read the beat report

```sh
python3 tools/music.py place DIR                 # the last generated file
python3 tools/music.py place DIR path/to/file    # a music file that you have
```

The report gives, for each mark, the closest beat and the distance.
A positive distance means that the picture is after the beat.

| To do this | Use |
|---|---|
| Shift the music start when that puts the marks on beats | `--snap` (limit 0.15 s, `--limit`) |
| Shift the music start by a value that you choose | `--shift 0.05` |
| Move one scene to a beat | Change the scene length in the build script, or move the clip |

A positive shift cuts the start of the file. A negative shift starts the music
later. With `music_v2_5`, the length of each chunk is always enforced, so the
music changes with the scenes. The beats inside a chunk are not controlled.

## 4. The music goes down under the voice

When the page has voice clips, `place` and `generate` make room for them in
the music. They run the voiceover carve of HyperFrames (the script in the
pinned `hyperframes` package). Nothing is written by hand.

| Option | Result |
|---|---|
| none | Strength 0.25: the music goes down about 6 dB in the speech |
| `--carve-strength 0.5` | About 12 dB in the speech |
| `--no-carve` | No change to the music |

The carve also makes the music a little lower between the lines (about 3 dB
at strength 0.25), because a part of it is a fixed filter. The measured
numbers are in `docs/verification.md`.

Run `place` again after a voice clip changes. It makes the carve again.

## 5. Edit by hand, then run again

`#music` is a normal clip. Move it, trim it, or change `data-volume` in
Studio. `place` does not change a clip that a person changed
(`manual edit kept`). Use `--force` to place it again.

Then run `npx hyperframes check DIR` and render.
