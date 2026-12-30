# Edit with Studio and an agent

This is the loop for a project with voice and music. It was tested with
HyperFrames 0.10.75 and Chrome 159 on 2026-12-30.

## The loop

1. Open Studio and keep it open:

   ```sh
   npx hyperframes preview DIR
   ```

2. Change something. There are two ways, and you can mix them:
   - By hand in Studio: move or trim a clip, change a level.
   - Ask your agent: "move the voice of scene 3 half a second later",
     "generate the music again with a calmer style".
3. Look and listen in Studio. The page updates when a file changes.
4. Run `npx hyperframes check DIR`, then render.

## What Studio shows

| Item | In Studio |
|---|---|
| The voice clips of `tools/voice.py` | One track, one clip for each cue, with its waveform |
| The music of `tools/music.py` | One track with its waveform |
| The beat file of `hyperframes beats` | Marks on the music track |
| The carve | The FX count on the music track |

## What appears live when an agent changes a file

Tested: an agent changed `data-start` of a voice clip in `index.html`.
The clip moved in the Studio timeline in less than 5 seconds. The page did
not load again, and the place in the timeline stayed.

The same is true for a change that `tools/voice.py`, `tools/music.py` or
`hyperframes timeline move` writes, because each of them changes the same
file.

A manual change in Studio is safe from the tools. `voice.py fit` and
`music.py place` report `manual edit kept` and do not change that clip.

Not tested: a change to an audio file with the same name, and two agents that
write at the same time.

## What an agent can read from Studio

```sh
npx hyperframes preview DIR --context --json     # server, selection, lint
npx hyperframes preview DIR --selection --json   # the element that you selected
```

So you can select a clip in Studio and tell the agent "this one".

## WebMCP: not usable today

Studio has WebMCP tools in the browser. They need `navigator.modelContext`.

| Test | Result |
|---|---|
| Chrome 159, normal profile, Studio open | `navigator.modelContext` is absent |
| Chrome 159 with the experimental web platform features switch | Absent |
| Claude in Chrome on the Studio page | It can open and read the page. It finds no WebMCP tool, because the API is absent. |

The documented tool list has no audio tool. The hosted HyperFrames MCP server
runs at HeyGen and does not open a local project.

For audio, an agent does not need MCP today. The command line does the work:
`tools/voice.py`, `tools/music.py`, `hyperframes timeline`, `hyperframes
audio`, `hyperframes beats`, and `hyperframes preview --context`.

## If a local MCP server is necessary later

Not built. The smallest useful server is a stdio server that calls the
commands above and holds no state of its own:

| Tool | Calls |
|---|---|
| `cues` | `voice.py cues` |
| `fit` | `voice.py fit`, with the mode |
| `music_plan` | `music.py plan` and the dry run |
| `music_place` | `music.py place`, with the shift |
| `clip_move` | `hyperframes timeline move` |
| `context` | `hyperframes preview --context --json` |

It must not have a tool for the paid generation. That stays a command that a
person approves.
