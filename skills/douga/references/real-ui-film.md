# real-ui-film

The full rules are in `styles/real-ui-film/STYLE.md` of the douga repository.
This page is the short form for an agent that has only the skill.

## Form

15 to 20 seconds, 30 frames for each second, no sound. Two sizes from one
script: 1920x1080 and 1080x1080.

Scene order: the problem (3 s), the action in the real interface (4 s), the
result (4 s), the return or second action (4 s), the end card (3.5 s).

## Captures first

1. Capture the real states of the product from a release build, with example
   data, in a headless browser. One picture for each state: each typed
   letter, each hover, each page.
2. Save `states.json` with the size of the surface and the box of each
   control in CSS pixels.
3. Make the capture a test: it fails when the product does not do what the
   video shows.
4. Show no development mark, local address, token, or real data.

Do not draw a copy of the product. Do not copy the interface of the browser.

## Look

- Ground `#e9edf1`, ink `#09090b`, one accent from the product (`#006b82` in
  the Atode example).
- Font Inter, weights 500 and 600, from local files.
- Large text: weight 600, letter-spacing -0.045em, 150 px in the wide size
  and 112 px in the square size.
- The interface is in a white frame with a 34 px radius and a large soft
  shadow.

## Camera and cursor

- Put the pictures of one surface in one layer of the same size. Change the
  state with `tl.fromTo(el,{opacity:0},{opacity:1,duration:.001,ease:"none"},t)`.
- Move and scale the layer to put a control in the middle of the frame.
  Compute this from the box in `states.json`. Keep the layer inside the frame
  so that no empty edge shows.
- Cursor: an arrow with a white edge and a shadow. Move it in 0.55 to 0.7 s
  with `power3.inOut`.
- Click: scale the cursor to 0.82 in 0.09 s and back with `back.out(3)`. A
  ring of 120 px grows from 0.35 to 1.5 and fades in 0.45 s.
- Change the hover picture 0.3 s before the click.

## Checks

- Each large text stays 1.5 seconds or more.
- Look at two frames for each second around each click and each scene change.
- In the square size, a person can read the typed text and the button on a
  phone.
