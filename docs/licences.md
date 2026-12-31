# Licences of the parts

| Part | Licence | In this repository | Note |
|---|---|---|---|
| Code, prompts, skill, documents | MIT | Yes | See `LICENSE`. |
| Hanken Grotesk font | SIL Open Font License 1.1 | Yes, `fonts/hanken-grotesk/` | `OFL.txt` is beside the file. |
| Inter fonts | SIL Open Font License 1.1 | Yes, `fonts/inter/` | `OFL.txt` is beside the files. |
| Literata font | SIL Open Font License 1.1 | Yes, `fonts/literata/` | `OFL.txt` is beside the file. The Latin file of Google Fonts, version 40, downloaded on 2026-12-30. |
| Atode captures and icon | MIT | Yes | Pictures of Atode with example data. |
| HyperFrames 0.10.75 | Apache-2.0 | No, npm | Checked on 2026-12-30: `npm view hyperframes@0.10.75 license` gives `Apache-2.0`. |
| Kokoro-82M model and voices | Apache-2.0 | No, HyperFrames downloads them | The default voice. See below. |
| GSAP 3.15.0 | Standard "No Charge" GSAP License | No, npm | Not open source. See below. |

## GSAP

Read on 2026-12-30 at <https://gsap.com/standard-license>. The page gives
"Effective date: April 30, 2025" and "Last modified date: May 30, 2025".

How this repository uses GSAP:

- `package.json` pins `gsap` 3.15.0. `package-lock.json` holds its integrity hash.
- `scripts/setup.py` copies `gsap.min.js` from `node_modules` into the `assets`
  folders and checks its SHA-256. Git ignores these folders.
- A composition is an HTML page. A headless browser runs it, and HyperFrames
  records the frames. The MP4 file contains no GSAP code.

What the licence says:

- "Permitted Uses" are "the implementation and/or use of GSAP Products on any
  website, web application, or digital interface by any person or entity".
- "Prohibited Uses" are uses "in tools that allow users to build visual
  animations without code" that compete with the visual animation tools of
  Webflow.
- The page says that code which an AI tool generates "is not a 'Prohibited
  Use'".
- You must not "remove or alter any proprietary notices or branding".

Result: **this use is not a prohibited use.** This repository is code. It is
not a visual tool that makes animations without code. The copied file keeps
its notice.

One limit: the licence does not name video rendering. We read a composition
page in a browser as a "digital interface". If you need a firm answer, ask
GSAP through the contact link on the licence page. Webflow can change the
licence. Read it again before you change the GSAP version.

Do not commit a GSAP file to this repository.

## Kokoro, the default voice

Read on 2026-12-31 at <https://huggingface.co/hexgrad/Kokoro-82M>. The model card
gives Apache-2.0, and says that the author welcomes the use of the model "in real use
cases". `scripts/setup_voice.py` installs `kokoro-onnx` and its packages in
`.venv-voice`, which Git ignores. One of them, `phonemizer`, is GPL-3.0 or later.
This repository does not contain or import it: HyperFrames starts it as a separate
program. No generated voice is in this repository.

## ElevenLabs music

Read on 2026-12-30: the ElevenLabs Music Terms at
<https://elevenlabs.io/music-terms>, "Last updated: 09 October 2026". This is a
reading for this repository, not legal advice. The terms can change, and the
plan of the account decides the rights.

| Question | Reading | Source in the terms |
|---|---|---|
| Can the music be in a video that is published online? | Yes, on each plan. "All online and offline commercial use permitted, except film, TV, radio, and Studio Games." Media Rights include the right "to synchronize Output in timed relation to audiovisual content". | Exhibit A, section 4.8 (d) |
| Is a credit necessary? | Only on the Free plan: "Attribution Required (denote Eleven Music when distributing)". | Exhibit A |
| Can the API be used on each plan? | No. The Free plan has no API access. | Exhibit A |
| Can the audio file be in a public repository? | No, keep it out. A "Music Library" is "any collection of Output, in whole or in part, made available to third parties for those third parties to use, license, download, or incorporate into their content". It is prohibited on each plan without a custom agreement. A public repository with an MIT licence lets other persons download and use the file. | Sections 4.2 and 4.8 (f) |
| What must not be in a prompt? | The name of an artist or a songwriter, a song or album title, a publisher, a record label, or a large part of the words of a song. | Section 2.1 |
| What is necessary on a video platform? | Obey the rules of the platform for AI-made content, such as labels. | Section 4.4 |

Result for this repository: `tools/music.py` writes generated files to
`music/`, and Git ignores that folder except the plan and the ledger. A
rendered video with the music is not a music file, and the terms permit it.
The reference videos of this repository have no music.

Not read: the rules for film, TV and radio, and the terms for generated
voices. `tools/voice.py speak --engine elevenlabs` makes a voice with a premade
ElevenLabs voice. Git ignores its files (`takes/`, `voice/`), and no generated voice is in this
repository. Read the ElevenLabs terms for your plan before you publish a video
with a generated voice.
Its option `--align elevenlabs` sends a recording to ElevenLabs and is off by
default.
