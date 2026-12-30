# Atode Chrome extension 0.17.0

A 19.5 second product film in the `real-ui-film` style, in two sizes.
Public video: <https://youtu.be/64buMAjbJwk>.

| File | Purpose |
|---|---|
| `PROMPT.md` | The prompt for the prompt check |
| `BRIEF.md`, `STORYBOARD.md` | The brief and the storyboard of the first production |
| `build.py` | Writes `wide/index.html` and `square/index.html` from `capture/states.json` |
| `capture/` | Real pictures of Atode 0.17.0 with example data |
| `reference.json` | Form, texts, scenes, key frames, and the hashes of the reference videos |

The captures come from `mise run extension:video-states` in
[NakamaDevs/atode](https://github.com/NakamaDevs/atode). That task loads the
release build in headless Chrome against a local server with example data.
The spec with the acceptance criteria is
`docs/specs/gh-170-extension-video.md` in that repository.

Render command of the reference:

```sh
npx hyperframes render examples/atode-extension-0.17.0/wide --fps 30 --quality delivery --workers 2 --no-best-effort --output out/wide.mp4
```
