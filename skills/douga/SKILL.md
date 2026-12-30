---
name: douga
description: Make a short product video in a proven NakamaDevs style with HyperFrames. Use when a person asks for a release video, a product film, a demo video, a changelog video, a video that explains a ticket or how a thing works, a short documentary about one part of a complex system, a release tracker page, or a video "like the Koba or Atode videos". Gives four styles (card-film, real-ui-film, explain-film, and documentary-film), the brief form, the fixed rules, and the review loop.
license: MIT
---

# douga: product videos in a known style

This skill adds a style and a work loop to HyperFrames. It does not replace
the HyperFrames skills. HyperFrames makes a video from an HTML page with a
timeline that the renderer can seek.

## 1. Before you start

1. Load the `hyperframes` skill, then `hyperframes-cli` and `hyperframes-core`.
   If they are not installed, tell the person. Do not install them yourself.
2. Use an exact HyperFrames version. Do not use `latest`:
   `npx --yes hyperframes@0.10.75 <command>`.
3. Make the project outside a product repository, or in a folder that Git
   ignores. Put no video file in Git.

## 2. Choose the style

| Style | Use it when | Read |
|---|---|---|
| `card-film` | The audience does not write code, and drawn cards with example data explain the benefit. Square. | `references/card-film.md` |
| `real-ui-film` | The real interface must be on the screen, with a cursor and clicks. Wide and square. | `references/real-ui-film.md` |
| `explain-film` | A changelog of many tickets, one ticket to understand, or how a thing works. Balls and sticks, made from JSON. Square. | `references/explain-film.md` |
| `documentary-film` | One actor of a complex system: how it works, and where it stops. A camera travels in one drawn world and follows one case. Wide, 60 to 180 seconds. It needs much more time to make. | `references/documentary-film.md` |

If the person gives no style, use `card-film` for a release with a benefit to
explain, and `real-ui-film` when one action in the interface is the message.
Use `documentary-film` only when a person asks how a system works and the limits
are a part of the answer. If 2 to 6 steps give the answer, use `explain-film`.

## 3. Write the brief

Write `BRIEF.md` in the project before the first scene:

```markdown
---
workflow: general-video
flow: automation
storyboard: no
message: "<the one idea, as one sentence>"
destination: <social | youtube | store>
aspect: "<1:1 | 16:9 and 1:1>"
language: en
audience: <who looks at it>
length: <seconds>
---
<What the video must show. What it must not show.>
```

Then write the scene table: number, seconds, large text, picture. Use the
form of the `PROMPT.md` files in the `examples` folder of the douga
repository. Send the table to the person when they asked to see it first.

## 4. Fixed rules

These rules are for short product videos. `documentary-film` changes some of them: it has
one question in place of one benefit, it shows limits, and it is longer. Its reference
page has the list. The rules about private data, sound, and upload have no exception.

- One idea for each video: the benefit. No code. Only the `release` format of
  `explain-film` can show a list of changes.
- One short sentence for each scene, in large type.
- Each text stays on the screen 1.5 seconds or more.
- The video is clear with no sound. Add no music unless the person asks.
- Example data only. No private data, real names, tokens, or local addresses.
- Show only what the released version does.
- Do not copy the media, layout, or text of a video of another party.
- Do not upload, publish, or post the video. The owner does that.

## 5. Build

- Write the composition with a small script (Python is sufficient) that
  writes `index.html`. A script keeps the times and the text in one place,
  and it can write more than one size.
- Use GSAP 3.15.0 and the Inter fonts as local files, in the `assets` folder. Do not
  load them from a network address. A render must give the same frames each
  time.
- Each scene is one `<section class="clip">` with `data-start`,
  `data-duration`, and `data-track-index`. The scenes fill the root duration
  with no hole.
- Register one paused GSAP timeline as `window.__timelines["main"]`.

## 6. Review loop

Do these steps in sequence. Do not render before the frames are correct.

1. `hyperframes check <dir>`. Correct each error. A warning about no sound is
   expected.
2. `hyperframes snapshot <dir> --no-end --at <one time for each scene>`.
   Look at the contact sheet. Look for cut text, text on text, and small
   text.
3. For each click or scene change, take snapshots at two times for each
   second around it.
4. Render: `hyperframes render <dir> --fps 30 --quality high --workers 2 --output <file>`.
5. Make a contact sheet of the MP4 file with FFmpeg and look at it one more
   time. Check the size, the duration, and that there is no sound stream.
6. Report the path, the size in bytes, the duration, and what you did not
   check.

See `references/review.md` for the commands.

## 7. Reproduce or score

In the douga repository, `eval/render_check.py` proves that an example
source gives its reference video. `eval/prompt_check.py` scores a new
composition against an example.
