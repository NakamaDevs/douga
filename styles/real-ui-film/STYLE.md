# Style: real-interface film

A short product film that shows the real interface, large on the screen, with
a visible cursor. Large text on a plain ground, no sound.

Example: `examples/atode-extension-0.17.0`. Its `build.py` is the kit for this
style: one script writes each size.

## Form

- 15 to 20 seconds, 30 frames for each second, no sound.
- Two sizes from one script: 1920x1080 and 1080x1080.
- Order: the problem, the action, the result, the return, the end card.

## Pictures of the interface

- Capture the real states from a build of the release, with example data.
  Do not draw a copy of the product.
- Capture one picture for each state: each typed letter, each hover, each
  page. Save the boxes of the controls in CSS pixels in `states.json`.
- Show no development mark, local address, token, or real data.
- Do not copy the interface of the browser or of the operating system. Use
  plain cards for things such as tabs.

## Look

| Item | Value |
|---|---|
| Ground | `#e9edf1` |
| Ink | `#09090b` |
| Accent | `#006b82` |
| Font | Inter, weights 500 and 600 |
| Large text | 150 px wide, 112 px square, weight 600, letter-spacing -0.045em |
| Interface frame | White, 34 px radius, large soft shadow |

## Camera and cursor

- Put the pictures of one screen in one layer. Change the state with an
  opacity step of 0.001 s, not with a fade.
- Move the camera to the control before the action. Compute the position from
  the box of the control, so that no word is cut at an edge.
- The cursor moves in 0.55 to 0.7 s with `power3.inOut`.
- A click is a small scale down of the cursor, and a ring that grows and
  fades at the click point.
- Typed text: one picture for each letter, about 0.05 s for each letter.

## Checks before the render

- Look at two frames for each second around each click and each scene change.
- Each large text stays 1.5 seconds or more.
- A person can read the typed text and the button text on a phone, in the
  square size.
