# Style: documentary film

A wide film that explains one actor of a complex system as a short documentary. The
camera travels in one night map and follows one case from start to end. Then the film
steps back: does it work, what are the limits, and what comes next. It has no sound. You
can add a voice.

Demo: [films/dns-resolver](films/dns-resolver), "How a web page finds its way: the DNS
resolver", with its [facts](films/dns-resolver/FACTS.md) and its
[storyboard](films/dns-resolver/STORYBOARD.md).

```sh
mise run documentary -- styles/documentary-film/films/dns-resolver/film.py --out out/dns
mise run film:check -- out/dns
mise run film:render -- out/dns --output out/dns.mp4
```

## When to use it

Use it when a person must understand **how** a system works, and where it stops.

- The system has places and a route between them.
- One case can go through it, and the case changes on its way.
- You have sources for the claims, also for the limits.

Do not use it for a release, a changelog, one ticket, or a feature of a product. This
style needs much more time than the other styles: a map, a facts file, and many looks at
the frames. If a flow of 2 to 6 nodes gives the answer, use
[explain film](../explain-film/STYLE.md).

| | explain film | documentary film |
|---|---|---|
| Question | What are the steps? | How does it work, and where does it stop? |
| Input | A JSON file | A Python script with its own world |
| Picture | Balls and sticks. One scene, then the next scene | One map. The camera travels, with no cut |
| Limits | A line of text | An object: a barrier, a missing road |
| Numbers | Text | A unit chart: one block is one real unit |
| Size | 1080x1080, 15 to 60 s | 1920x1080, 60 to 180 s |

## Form

- 1920x1080, 30 frames for each second, 60 to 180 seconds, no sound. A demo can be
  shorter.
- The film must be clear with no sound. The words are in the lower third.
- Order: the question, the case from start to end, "does it work?", the limits, what
  comes next.
- 3 to 6 chapters. A chapter has a large title. After about 3 seconds it becomes small.

## Look

| Item | Value |
|---|---|
| Sea | `#0c1d27`, shallow water `#16323f` |
| Land | `#24505b`, cliff `#15313b` |
| Text | `#f6f0e2` on `#0b1a22` |
| Buildings | Cream `#efe6d3`, slate `#5b7f8c`. The left wall is lighter than the right wall |
| Light | `#fff0c2`: windows and lamps |
| Narration and titles | Literata 700: 50 px and 96 px |
| Labels | Hanken Grotesk: 30 px, second line 25 px |
| Paper | `#fffaf0` with ink `#14262e` |
| Smallest text to read | 24 px, for the note at the lower left |

The projection is isometric. Light comes from the left. All land, roads, and solids come
from `iso.py`.

### One colour has one meaning

| Role | Word | Colour |
|---|---|---|
| `model` | AI model | `#b79cff` |
| `code` | Code | `#45d8a5` |
| `person` | Person | `#ffb450` |
| `blocked` | Blocked | `#ff6459` |
| `proposal` | Proposal | `#bfe3ff`, with a dashed edge |
| `info` | No word | `#5d808a` |

A film can give its own roles and words, as the demo does. Use five or fewer. Show the
legend in the first 10 seconds. The colour is never the only sign: the label also has the
word.

## Scene grammar

| Shot | Zoom | Use | Rule |
|---|---|---|---|
| Wide | 0.4 to 0.5 | Start, end, and "where are we?" | The first and the last frame can be the same |
| Travel | 0.6 to 1.1 | The object goes to the next place | The camera goes with the object. Use `dip` on a long way |
| Close-up | 0.95 to 1.3 | A paper, a sign, a decision | The camera is still. Put the place at the left and the paper at the right |
| Cutaway | 1.2 to 1.4 | A number or a limit away from the route | Return to the route after it |

| Idea | Object | Not this |
|---|---|---|
| A limit | A barrier with a dial | A card with "Limit: 1 hour" |
| A thing that does not exist | A missing part of a road or a rail | A text "not supported" |
| A right that only one actor has | A bridge that only this actor uses | A list of rights |
| A number | `block_pile`: one block is one real unit | A large number on a card |
| A document | A paper that fills line by line | A screen picture with small text |
| Time | A dial, or a lamp that goes on | A text "later" |
| Steps up to a better state | Stairs | A row of arrows |

## Motion

- The camera uses `inout`. A move is 1.7 to 3 seconds.
- A thing on a road goes at the same time as the camera.
- Water and clouds always move, so a still shot is not a still picture.
- A paper grows from the object that carries it, and goes back into it.
- The mini map shows the position of the camera. It is not there in a close-up.

## Narration

- About 12 words or fewer in a line, in plain English. The kit stops at 14.
- Time of a line: words / 3 + 0.6 s, and 2.1 s or more. `say` computes it.
- The camera is still while a person must read a paper. The kit finds an error here.
- Do not say what the picture shows. Say why.

### Add a voice

The build writes `cues.json`: one cue for each line, all in the one scene `film`. Then
follow the `douga-voice` skill from `voice.py speak` or `voice.py record`.

- The film script has the words. A new build writes `cues.json` again, so do not change
  the text there.
- For an address or a name, give the words that a person says: `say(text, spoken=...)`.
  The screen keeps `text`.
- A voice is slower than a reader. When the takes are there, build again with `--voice`:
  each line gets the time that its take needs, and the film becomes longer. Do not use
  `--mode retime`: it adds time to a scene, and this film has one scene.
- After a new build, run `voice.py fit` again. It puts the voice back in the page. The
  same words send no second request.
- The film must stay clear with no sound.

## Honesty

- Write the facts file first. Each claim has a source.
- Write "not measured" when there is no measurement. Do not put a figure in the film
  because it looks good.
- Do not mix figures of different kinds: a count, a measurement, an estimate, and an
  example value.
- Say on the screen that the case is an example, and that one case proves nothing about
  speed or quality.
- A proposal has the role `proposal`, and its own chapter. It must not look like a thing
  that exists.
- Write in the facts file what the film makes simple.

## Process

1. **Privacy and audience.** Who looks at it? What must not be in it?
2. **Facts.** A table: claim, source, kind of figure. Mark "not measured".
3. **Question and case.** One question opens the film. One case answers it. Label an
   example as an example.
4. **Map.** List the places, what each one means, and the route. Look for wrong roads: a
   road is a claim.
5. **Storyboard.** A table: time, shot, camera, picture, narration, source.
6. **Build** in this sequence: world, objects, camera, words.
7. **Look.** One still for each line (`stills.json` has the times), then one frame for
   each 1 to 2 seconds of the MP4 file. Use the full size where the text is small.
8. **Series.** Make one pilot film, and stop for a review. Then use the same world parts
   with a different main picture for each film. The last film can fly over all.
9. **Report.** Claims with sources, what is simple on the screen, and what you did not
   check.

## Known traps

| Trap | What to do |
|---|---|
| A label is under the mini map, on a title, or off the frame | `build.py` stops. The width of a label is an estimate, so look at it too |
| Text runs out of its box | The checks do not find this in a paper. Look at the full size |
| The camera moves while small text is open | `build.py` stops |
| One good case looks like a proof | Say on the screen that it is one example |
| A proposal looks like a feature | Dashed edge, the word "Proposal", its own chapter |
| Blocks of a unit chart look like one bar | `block_pile` has gaps. Count the blocks in the frame |
| A road between two places that do not speak to each other | Compare the map with the facts file |
| A dead shot | Do not remove the clouds and the water |
| A font of the system | Only fonts from `fonts/`. Do not use `local()` |
| A large file | A film of this style has motion in each frame. Write the size in the report |

`hyperframes check` gives warnings for this style: no sound, and lines behind text (the
water). Signs on walls are a part of the picture, so the check does not read them. Say
the words of a sign also in a label or a paper.

## Make a film

A film is a Python file with a function `make()` that gives a `Documentary`:

```python
from documentary import Documentary, World
from iso import Drawing, document


def make():
    world = World(seed=1)                          # the same seed gives the same trees
    world.island("harbour", 0, 0, 700, 380)
    world.place("door", -400, 60)
    world.place("quay", 420, 80)
    world.road("street", ["door", (0, 160), "quay"])
    world.draw(Drawing(-420, -40).house().svg(), y=-40)
    world.draw(document(0, 0, id="letter"), layer="movers")
    world.trees("harbour", 12)

    film = Documentary("A letter", world)
    film.camera(0, 0, .8)                          # the first call sets the start
    film.chapter("Where does the letter go?")
    film.look("quay", 1.1, d=3)                    # these three start at the same time
    film.ride("letter", "street", d=3)
    film.say("The letter goes from the door to the quay.")
    film.label("quay", "The quay", side="up")
    film.say("Here it waits for the boat.")
    return film
```

`say` and `wait` move the time. All other methods start at the time `film.now`, or at the
time `at`. The kit escapes all words. `overlay` is the only method that takes HTML.

### The world

| Method | Use |
|---|---|
| `island(name, x, y, rx, ry)`, `coast(name, points)` | Land with a natural coast, or with your own coast |
| `place(name, x, y)` | A name for a point |
| `road(name, points, kind)` | `road`, `rail`, or `none`. It gets a bridge where it crosses water |
| `draw(svg, y, layer)` | A thing. Layers: `ground`, `objects` (sorted by `y`), `movers`, `front` |
| `trees(island, count)`, `keep_clear(x, y, radius)` | Trees away from places, roads, and buildings |
| `part(road, place)` | How far along a road a place is, for `ride` |

A name of a place, road, label, role, or id that is not there stops the build. A thing
that moves needs an `id` in its SVG text.

`films/parts-sheet` shows each part of `iso.py` with its name.

## Files

- `iso.py`: the projection and the parts.
- `world.py`: islands, places, roads, trees, the mini map.
- `documentary.py`: time, camera, narration, labels, papers, and the checks.
- `engine.js`: draws one frame from a time. It keeps no state between frames.
- `base.css`: the look of the words.
- `build.py`: writes the HyperFrames project.

## Limits

- One size: 1920x1080. It is not clear on a phone in a vertical feed.
- The words are in English in the demo. The kit has no list of fixed words except the
  roles, which a film can change.
- The width of a label is an estimate from the number of letters.
- One film has about 20 lines. That is one question and one limit, not a full course.
