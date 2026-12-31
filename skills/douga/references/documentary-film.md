# documentary-film

The full rules, the kit, and a demo with its facts and storyboard are in
`styles/documentary-film` of the douga repository. This page is the short form for an
agent that has only the skill. With no repository, tell the person that the kit is there:
to write the world and the camera again needs much time.

## Form

1920x1080, 30 frames for each second, 60 to 180 seconds, no sound. One night map in
isometric view: islands, buildings, roads or rails, lamps. The camera travels in it, with
no cut. One small object goes from start to end and visibly changes. Then the film steps
back: does it work, what are the limits, what comes next.

## Where the fixed rules are different

| Rule of the skill | In this style |
|---|---|
| One idea: the benefit | One question about how a system works. Limits are a necessary part |
| One short sentence for each scene | One line of about 12 words or fewer, 15 to 45 lines in the film |
| Each text stays 1.5 s or more | words / 3 + 0.6 s, and 2.1 s or more |
| Each scene is one clip | One clip for the full film. The camera makes the shots |
| Inter fonts | Literata for the words, Hanken Grotesk for the labels, from local files |

All other rules stay: example data only, no private data, clear with no sound, no upload.

## Process

1. Write who looks at the film, and what must not be in it.
2. Write `FACTS.md` before the first picture. Mark "not measured". Do not mix counts,
   measurements, estimates, and example values.
3. Write the question that opens the film, and the one case. Label an example.
4. List the places, what each place means, and the route. A road is a claim: draw no road
   between two actors that do not speak to each other.
5. Write the storyboard. Send it to the person when they asked to see it first.
6. Build the world, then the objects, then the camera, then the words.
7. Look at the frames. See below.
8. For a series, make one pilot film and stop for a review. Then use the same world parts
   with a different main picture for each film.
9. Report the claims with sources, what is simple on the screen, and what you did not
   check.

## Templates

```markdown
# Facts
| # | Claim in the film | Source |
| Number | Kind (real, count, measured, estimate, example) | Source |
## What the film makes simple
## Not measured

# Storyboard
The question: ...
The one case: ...
The object that changes: ...
| Place | What it means | Main picture |
| Time (s) | Shot (wide, travel, close-up, cutaway) | Camera | Picture | Narration | Source |
```

## Rules for the picture

- One colour has one meaning. Show a legend in the first 10 seconds. A label also has the
  word, so the colour is not the only sign.
- A limit is an object: a barrier with a dial, a missing road, a bridge for one actor.
- A number is a unit chart: one block is one real unit. A person must be able to count.
- A proposal has a dashed edge and the word "Proposal".
- The camera is still while a person must read a paper or a small label.
- Water or clouds move in each shot.
- Say on the screen that the case is an example. One case proves nothing about speed or
  quality.
- The picture is a pure function of time: one linear tween calls `draw(t)`. Keep no state
  between frames. Use a fixed seed.

## Build and review

```sh
mise run documentary -- <film.py> --out <folder>     # stops at a problem that a viewer can see
mise run film:check -- <folder>                      # 0 errors. Warnings: no sound, water behind text
hyperframes snapshot <folder> --no-end --at <times>  # the times are in <folder>/stills.json
mise run film:render -- <folder> --output <file>.mp4
ffmpeg -v error -y -i <file>.mp4 -vf "fps=1,scale=480:-1,tile=5x6" sheet%02d.png
```

For a voice, use the `douga-voice` skill on the folder. The build writes `cues.json`. Give
an address or a name its spoken words with `say(text, spoken=...)`. When the takes are
there, build again with `--voice`, then run `voice.py fit`. Do not use `--mode retime`.

Look at each still, and then at one frame for each 1 to 2 seconds of the MP4 file. Look at
the full size where the text is small. The automatic check does not find:

- text that runs out of a paper;
- a label on a thing that it does not name;
- a road or a sequence that is not in the facts file;
- a sign that a moving object hides at an important moment;
- a shot where nothing changes.
