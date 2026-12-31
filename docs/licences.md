# Licences of the parts

| Part | Licence | In this repository | Note |
|---|---|---|---|
| Code, prompts, skill, documents | MIT | Yes | See `LICENSE`. |
| Hanken Grotesk font | SIL Open Font License 1.1 | Yes, `fonts/hanken-grotesk/` | `OFL.txt` is beside the file. |
| Inter fonts | SIL Open Font License 1.1 | Yes, `fonts/inter/` | `OFL.txt` is beside the files. |
| Atode captures and icon | MIT | Yes | Pictures of Atode with example data. |
| HyperFrames 0.10.75 | Apache-2.0 | No, npm | Checked on 2026-12-30: `npm view hyperframes@0.10.75 license` gives `Apache-2.0`. |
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
