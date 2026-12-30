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
- The person sets `ELEVENLABS_API_KEY` in their shell. Never print it, write
  it to a file, or put it in a command.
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
python3 tools/music.py generate DIR --pay    # one request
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

## 4. Carve under the voice

When the project has voice clips, make room for them in the music. Use the
voiceover carve of HyperFrames. Do not write the automation by hand.

- In Studio: select the music clip and use the voiceover carve control.
- From the command line: the `carve.mjs` script of the `hyperframes-audio`
  skill. It needs `@hyperframes/core` of the same version as the CLI.

```sh
node <hyperframes-audio skill>/scripts/carve.mjs --comp DIR/index.html --bed music --core <folder with @hyperframes/core>
```

Run `place` again after a carve when you must: it keeps the carve attributes.

## 5. Edit by hand, then run again

`#music` is a normal clip. Move it, trim it, or change `data-volume` in
Studio. `place` does not change a clip that a person changed
(`manual edit kept`). Use `--force` to place it again.

Then run `npx hyperframes check DIR` and render.
