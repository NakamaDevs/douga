# Verification record

Date: 2026-12-30. Machine: macOS 27.3 on arm64, FFmpeg 9.1,
`chrome-headless-shell` 158.0.8127.107, Node.js 24.18.0, HyperFrames 0.10.75,
GSAP 3.15.0.

## Render check

Method: a new clone of this repository, `npm ci`, `python3 scripts/setup.py`,
then `python3 eval/render_check.py --twice --reference-dir <folder>`. Each
project was rendered two times. The renders ran one at a time.

"Reference" is the video of the first production.

### Two renders of the same source

| Project | Frames | Frames that are the same | Lowest SSIM | Same MP4 hash |
|---|---|---|---|---|
| atode-extension-0.17.0 wide | 585 | 585 | 1.000000 | Yes |
| atode-extension-0.17.0 square | 585 | 585 | 1.000000 | Yes |
| koba-0.20.1 | 1035 | 749 | 0.999644 | No |
| koba-0.22.0 | 885 | 443 | 0.999600 | No |

The Atode example is the same in each frame and each byte.

The card films are not the same in each frame. In koba-0.22.0 the different
frames are from 3.73 s to 11.87 s and from 22.93 s to 29.47 s. In koba-0.20.1
they are from 4.33 s to 7.47 s and from 28.13 s to 34.47 s. Each range starts
in a scene with very large type that moves (the product name, or the
two-line result). It continues to the next key frame of the encoder. We did
not find a visible difference. A test with `--workers 1` gave the same
result: 440 of 885 frames were different. The cause is not known.

### Render against the reference

| Project | Form | Frames that are the same | Mean SSIM | Lowest SSIM (at) | Lowest PSNR | Result |
|---|---|---|---|---|---|---|
| atode-extension-0.17.0 wide | Same | 484 of 585 | 0.999913 | 0.999808 (9.47 s) | 59.78 dB | Pass |
| atode-extension-0.17.0 square | Same | 585 of 585 | 0.999895 | 0.999754 (9.57 s) | 58.94 dB | Pass |
| koba-0.20.1 | Same | 0 of 1035 | 0.999221 | 0.996835 (23.5 s) | 45.15 dB | Pass |
| koba-0.22.0 | Same | 0 of 885 | 0.999341 | 0.996829 (22.6 s) | 46.00 dB | Pass |

"Form" is the width, the height, 30 frames for each second, the number of
frames, and no sound stream. No frame of a project has an SSIM below 0.99.

Notes:

- The square Atode render has the same pixels as the reference in each
  frame. Its MP4 file has a different size (3,669,621 against 3,669,780
  bytes), so the file hash is different.
- The wide Atode render is different from the reference only from 16.13 s to
  19.47 s, in the end card with the large product name.
- The Koba renders are different from the references in each frame by a small
  quantity. The first production got GSAP from a CDN and let HyperFrames get
  Inter from the network. This repository uses the local Inter TTF files. We
  compared the frame with the lowest SSIM (22.6 s of koba-0.22.0) side by
  side and found no visible difference.

## Prompt check

One run on `koba-0.22.0`. A new Claude Code session got only `PROMPT.md` and
the `skills/douga` folder, in an empty folder outside this repository. It
also used the HyperFrames skills of the machine. It worked for about 5
minutes and asked no question.

| Gate | Result |
|---|---|
| `hyperframes check` passes | Pass |
| Size is the same (1080x1080) | Pass |
| Duration within 15 % (29.5 s against 29.5 s) | Pass |
| No sound | Pass |
| Each scene stays 1.5 s or more | Pass |

| Score | Value |
|---|---|
| text | 1.000 (27 of 27 texts) |
| structure | 1.000 (7 of 7 scenes, in order) |
| style | 1.000 (5 of 5 colours, the font) |
| key frames | 0.817 (0.681 to 0.887) |
| overall | 0.954 |

What is different from the reference, from a look at the two contact sheets:

- the product name is in the middle, not at the left;
- the cards are higher on the page;
- the click has a drawn cursor;
- "Released." is green, and the address is in a dark pill;
- the steps have numbers, and the lines of scene 4 are in one card.

The agent used GSAP 3.14.2, because the skill did not give a version at that
time. The skill now gives 3.15.0.

The same check on the reference source gives 1.000 for text, structure, and
style, and 0.998 for key frames.

This is one run with one model. It is not a benchmark result.
