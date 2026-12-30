# Koba 0.20.1

A 34.5 second product film. It is the first film in the `card-film` style,
and the other card films take their look from it.
Video: <https://www.youtube.com/watch?v=_3hBkfwmzyU>.

| File | Purpose |
|---|---|
| `PROMPT.md` | A reconstructed prompt. The first request was not kept |
| `BRIEF.md` | The brief of the first production |
| `index.html` | The composition. It was written by hand, with no build script |
| `reference.json` | Form, texts, scenes, key frames, and the hash of the reference video |

Changes from the first production: GSAP is a local file, not a CDN link, and
the Inter fonts are local files. The first production let HyperFrames get
Inter from the network.

Render command of the reference, with `--workers 2` added:

```sh
npx hyperframes render examples/koba-0.20.1 --fps 30 --quality high --workers 2 --output out/koba-0.20.1.mp4
```
