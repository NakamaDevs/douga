# card-film

The full rules are in `styles/card-film/STYLE.md` of the douga repository.
This page is the short form for an agent that has only the skill.

## Form

1080x1080, 30 frames for each second, 20 to 60 seconds, no sound.

Scene order: the problem (4 s), the product name (3 s), 3 to 6 scenes for the
new way (4 to 6 s each), the result in two large lines (3 s), the end card
(3.5 s).

## Look

- Ground `#f3f2ee`, ink `#17171a`, muted `#62626a`, line `#d9d8d2`.
- Accents: blue `#1d5fe0`, green `#04744f`, amber `#e08a00`.
- Font Inter, weights 400 and 700, from local files.
- Title: 92 px, weight 700, letter-spacing -0.045em, left 72 px, top 92 px.
  A second line can be blue.
- Product name: 220 px. Two-line result: 178 px.
- Cards: white, radius 36 px, 2 px line, soft shadow, 72 px side margin.
- Dark rows or windows: `#1b1b1f` with light text.
- Smallest text: 28 px.
- Bottom: a row of 20 marks, 10 px high. Each becomes dark as the film moves,
  and all become green at the result.

## Scene types

| Type | Content |
|---|---|
| hook | Title of two lines, and five dark windows in a loose pile |
| logo | The product name, one sentence, an optional address |
| cards | A title and 2 or 3 cards, each with a title, a detail, and a tag |
| idea | A title and a card where a text is typed, then a button is pressed |
| steps | A title and a work card: spinner, progress bar, steps that get a check mark |
| ask | A title and a decision card with a recommended option that gets a check mark |
| big | Two very large lines that arrive from the left and the right |

## Motion

```js
const up=(s,t,d=.5)=>tl.fromTo(s,{y:70,opacity:0},{y:0,opacity:1,duration:d,ease:"power4.out"},t);
const out=(s,t)=>tl.to(s,{opacity:0,y:-40,duration:.28,ease:"power2.in"},t);
const pop=(s,t)=>tl.fromTo(s,{scale:.86,opacity:0},{scale:1,opacity:1,duration:.5,ease:"back.out(1.7)"},t);
```

- A scene leaves with `out` 0.3 s before its end.
- A click: scale to 0.92 in 0.12 s, then back with `back.out(3)`, and the
  button changes colour.
- Typed text: one element for each letter, shown with a stagger.

`styles/card-film/kit.py` in the douga repository has each scene type as one
Python method.
