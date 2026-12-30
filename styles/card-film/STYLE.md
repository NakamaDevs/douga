# Style: card film

A square product film for people who do not write code. Large type, drawn
cards with example data, one idea in each scene, no sound.

Examples: `examples/koba-0.20.1`, `examples/koba-0.22.0`, and `demo.py` here.

## Form

- 1080x1080, 30 frames for each second, 20 to 60 seconds, no sound.
- Order: the problem, the product name, the new way in 3 to 6 scenes, the
  result in two large lines, the end card with the name and the address.

## Look

| Item | Value |
|---|---|
| Ground | `#f3f2ee` |
| Ink | `#17171a` |
| Muted text | `#62626a` |
| Line | `#d9d8d2` |
| Accent | `#1d5fe0` blue, `#04744f` green, `#e08a00` amber |
| Font | Inter, weights 400 and 700 |
| Title | 92 px, weight 700, letter-spacing -0.045em, at left 72 px, top 92 px |
| Product name | 220 px, weight 700 |
| Two-line result | 178 px, weight 700 |
| Card | White, 36 px radius, 2 px line, soft shadow, 72 px from each side |
| Smallest text | 28 px |
| Progress | 20 marks at the bottom, 10 px high |

## Motion

- Text comes up 70 px with `power4.out` in 0.5 s.
- A card arrives with a small scale change and `back.out`.
- A scene leaves up 40 px in 0.28 s, 0.3 s before the next scene.
- A click is a short scale down and back, and the button changes colour.
- One motion at a time. No motion for decoration only.

## Text

- One short sentence for each scene. A second line can be in blue.
- Each text stays long enough to read: 1.5 seconds or more.
- Use example data. Use plain words, not the words of developers.

## Files

- `base.css`: the rules of the look.
- `kit.py`: the class `Film`. Scenes: `hook`, `logo`, `cards`, `idea`,
  `steps`, `ask`, `big`. `write` makes the project folder.
- `demo.py`: a small film that uses each scene, with example text.
