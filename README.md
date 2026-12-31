# douga

Reusable video styles for [HyperFrames](https://github.com/heygen-com/hyperframes),
with examples that you can reproduce and a skill for coding agents.

`douga` (動画) is Japanese for "video".

## What you get

- **Styles.** A look with its rules and a scene kit. See [styles](styles).
- **Examples.** Each example has a prompt, the source, and a reference video.
- **A skill.** [skills/douga](skills/douga/SKILL.md) tells an agent how to make a
  new video in one of the styles. It works in Claude Code, Codex, and other
  agents that read `SKILL.md` or `AGENTS.md`.
- **Voice and music.** [skills/douga-voice](skills/douga-voice/SKILL.md) records
  your voice line by line against the picture and places it.
  [skills/douga-music](skills/douga-music/SKILL.md) adds music that follows the
  scenes, from ElevenLabs or from a file. See [Voice and music](#voice-and-music).
- **Pages.** One JSON file becomes one HTML file: a release tracker, a changelog, or
  an explanation. See [pages](pages).
- **Two checks.** The render check proves that the source gives the reference
  video. The prompt check scores a video that an agent made from a prompt.

## Examples

| Example | Style | Size | Length | Video |
|---|---|---|---|---|
| [atode-extension-0.17.0](examples/atode-extension-0.17.0) | real-ui-film | 1920x1080 and 1080x1080 | 19.5 s | [YouTube](https://youtu.be/64buMAjbJwk) |
| [koba-0.22.0](examples/koba-0.22.0) | card-film | 1080x1080 | 29.5 s | [YouTube](https://www.youtube.com/watch?v=HaxSWWPl-q4) |
| [koba-0.20.1](examples/koba-0.20.1) | card-film | 1080x1080 | 34.5 s | [YouTube](https://www.youtube.com/watch?v=_3hBkfwmzyU) |

The videos have no sound. The reference videos are release assets, not Git
files. See [docs/hosting.md](docs/hosting.md).

## Set up

You need Node.js 24, Python 3, and FFmpeg. [mise](https://mise.jdx.dev) can
install Node.js and Python from `mise.toml`.

```sh
npm ci
python3 scripts/setup.py
```

`npm ci` installs the exact versions of `package-lock.json`.
`scripts/setup.py` checks the hashes of `toolchain.lock.json`. Then it copies
GSAP, the fonts, and the captures into the `assets` folder of each example.

## Render one example

```sh
npx hyperframes render examples/koba-0.22.0 --fps 30 --quality high --output out/koba-0.22.0.mp4
```

## Run the checks

```sh
python3 eval/render_check.py --reference-dir <folder with the reference MP4 files>
python3 eval/render_check.py --twice
python3 eval/prompt_check.py --example koba-0.22.0 --candidate <project folder>
python3 -m unittest discover -s tests
```

See [eval/README.md](eval/README.md) for the method and the limits.
See [docs/verification.md](docs/verification.md) for measured results.

## Make a new video

Give your agent the skill and a prompt in the form of an example `PROMPT.md`.
The skill gives the work loop: brief, scenes, build, check, look at frames,
render.

## Voice and music

Both tools write normal `<audio>` elements, so HyperFrames Studio can move and
trim the clips. `DIR` is a project folder that holds `index.html`.

```sh
python3 tools/voice.py cues DIR      # the cue sheet: one line for each scene
python3 tools/voice.py record DIR    # the recorder page, on this computer only
python3 tools/voice.py speak DIR     # or a made voice, on this computer with Kokoro (free)
python3 tools/voice.py fit DIR       # place the takes, print the offsets

python3 tools/music.py plan DIR --style "warm" --style "light piano"
python3 tools/music.py generate DIR  # dry run; --pay sends one paid request
python3 tools/music.py place DIR path/to/music.mp3
```

To try it, make a copy of the card-film demo in `out/` (Git ignores it):

```sh
python3 styles/card-film/demo.py out/voice-try
cp -R styles/card-film/demo/assets out/voice-try/assets
python3 tools/voice.py record out/voice-try
```

- Recordings and generated audio stay out of Git (`takes/`, `voice/`, `music/`).
- The made voice is Kokoro. It runs on your computer, free and with no key. Set it up
  one time with `python3 scripts/setup_voice.py`: see
  [docs/kokoro-voice.md](docs/kokoro-voice.md).
- ElevenLabs is optional: `voice.py speak --engine elevenlabs` for a voice, and
  `music.py generate` for music. A paid request goes out only with
  `--pay`. The key stays in 1Password: `tools/keyed.py` gives it to one command
  at a time. See [docs/elevenlabs-key.md](docs/elevenlabs-key.md).
- [docs/recipe-voice-music.md](docs/recipe-voice-music.md) is the full recipe,
  from a script to a finished video, with each setting.
- The music goes down under the voice automatically.
- [docs/studio-loop.md](docs/studio-loop.md) gives the edit loop with Studio and
  an agent.

## Make a page, an explain film, or a documentary film

```sh
mise run page -- pages/demo/tracker.json --out out/tracker.html
mise run film -- styles/explain-film/specs/release.json --out out/release
mise run film:check -- out/release
mise run film:render -- out/release --output out/release.mp4
```

The documentary film is a Python script with its own world. The demo explains the DNS
resolver, with its facts and its storyboard:

```sh
mise run documentary -- styles/documentary-film/films/dns-resolver/film.py --out out/dns
mise run film:check -- out/dns
mise run film:render -- out/dns --output out/dns.mp4
```

Watch the demo with a made voice (1 min 29 s): [YouTube](https://youtu.be/iw_5SPhW0_0).
The build writes one voice cue for each line. See
[Add a voice](styles/documentary-film/STYLE.md#add-a-voice).

These tasks do not read tickets or pull requests, and they do not upload. Your own
tool collects the facts and writes the JSON. See [pages/README.md](pages/README.md),
[the explain film](styles/explain-film/STYLE.md), and
[the documentary film](styles/documentary-film/STYLE.md).

## Licences

The code and the prompts are MIT. The fonts, HyperFrames, and GSAP have their
own licences. GSAP is not open source. Music from ElevenLabs has its own terms:
do not put a generated file in a public repository. See [NOTICE](NOTICE) and
[docs/licences.md](docs/licences.md).
