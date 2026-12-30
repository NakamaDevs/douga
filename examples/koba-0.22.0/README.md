# Koba 0.22.0

A 29.5 second release film in the `card-film` style.
Video: <https://www.youtube.com/watch?v=HaxSWWPl-q4>.

| File | Purpose |
|---|---|
| `PROMPT.md` | The prompt for the prompt check |
| `build.py` | Writes `index.html`. It takes the look from `../koba-0.20.1/index.html` |
| `index.html` | The composition |
| `reference.json` | Form, texts, scenes, key frames, and the hash of the reference video |

Changes from the first production: GSAP is a local file, not a CDN link, and
the Inter fonts are local files. The first production let HyperFrames get
Inter from the network.

Render command of the reference, with `--workers 2` added:

```sh
npx hyperframes render examples/koba-0.22.0 --fps 30 --quality high --workers 2 --output out/koba-0.22.0.mp4
```
