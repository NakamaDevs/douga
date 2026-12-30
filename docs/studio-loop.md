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

## WebMCP: works for picture and timeline, not for audio

Studio registers its WebMCP tools on `document.modelContext`. Do not test
`navigator.modelContext`: it is absent, and that result misleads.

| Test (Studio 0.10.75, Chrome 159) | Result |
|---|---|
| Normal Chrome, no flag | `document.modelContext` is present from the polyfill in Studio. `getTools()` gives 12 tools. |
| Test profile with the experimental web platform features switch | `document.modelContext` is native. `getTools()` gives the same 12 tools. |
| `studio_look` | Works in the two cases. It returns the project, the playhead, the duration and the elements. |
| `studio_seek` with `{time: 10}` | Works in the two cases. The playhead moved from 00:00 to 00:10. |
| Claude in Chrome, in the normal profile with no flag | It reaches the tools through its page script tool. It listed the 12 tools and ran `studio_look` and `studio_seek`. It has no WebMCP client of its own. |

The 12 tools: `studio_look`, `studio_inspect`, `studio_select`, `studio_seek`,
`studio_frame`, `studio_set_text`, `studio_set_style`, `studio_transform`,
`studio_add_animation`, `studio_update_animation`, `studio_delete_animation`,
`studio_add_keyframe`.

To call a tool from a page script, wait until the tool count stops changing,
then give the tool object and an object of arguments:

```js
const tools = await document.modelContext.getTools();
const seek = tools.find(t => t.name === "studio_seek");
await document.modelContext.executeTool(seek, { time: 10 });
```

Not tested: the tools that change the page (`studio_set_text`,
`studio_set_style`, `studio_transform`, and the animation and keyframe tools).

No tool is for audio. For a voice clip or the music, an agent uses the command
line: `tools/voice.py`, `tools/music.py`, `hyperframes timeline`, `hyperframes
audio`, `hyperframes beats`, and `hyperframes preview --context`. Studio shows
the result live. An agent can use `studio_seek` to put the playhead on a cue
for you.

The hosted HyperFrames MCP server runs at HeyGen and does not open a local
project.

## If a local MCP server is necessary later

Not built. It is necessary only for audio tools in an agent that has no
shell. The smallest useful server is a stdio server that calls the commands
above and holds no state of its own:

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
