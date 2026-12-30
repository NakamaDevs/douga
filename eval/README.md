# The two checks

The two checks answer different questions. Keep their results apart.

## Render check: is the source the video?

`eval/render_check.py` renders the committed source of each example with the
pinned tools. Then it compares the frames with the reference video.

It reports for each project:

- the form: width, height, frames for each second, number of frames, sound;
- with `--twice`: the number of frames that are the same in two renders;
- against the reference: mean SSIM, lowest SSIM, the frame with the lowest
  SSIM, and PSNR.

A project passes when the form is correct, the mean SSIM is 0.995 or more,
and the lowest SSIM is 0.97 or more. With `--twice`, the lowest SSIM between
the two renders must be 0.999 or more. The report also gives the number of
frames that are the same.

The check gives both videos the same chroma location tag before it measures
SSIM and PSNR. When the tags are different, FFmpeg converts one video, and
the same pixels give an SSIM below 1. The check reports a tag difference and
an encoder difference on a line of their own. `tests/test_render_check.py`
protects this.

The check records the SHA-256 of each MP4 file. It does not fail when that
hash changes. The encoder can change bytes and keep the picture.

Limits:

- Two renders are not always the same in each frame. In the card films, the
  frames of scenes with very large type that moves can be different by a
  very small quantity. The cause is not known. See
  [docs/verification.md](../docs/verification.md).
- The references come from macOS on arm64. A different operating system can
  draw the type in a different way. Then the SSIM values go down.
- `toolchain.lock.json` names the browser and the FFmpeg version of the
  verification record. The reference videos came from an older FFmpeg build. `npm ci` does not install them. `scripts/setup.py` gives a
  warning when FFmpeg is different.
- `hyperframes render --docker` gives one fixed environment. It will need new
  reference videos, because the pictures will not be the same as on macOS.

## Prompt check: can an agent make it from the prompt?

`eval/prompt_check.py` scores a composition that an agent made from the
`PROMPT.md` of an example and the skill. The agent must not see the source of
the example.

Gates (pass or fail):

- `hyperframes check` passes;
- the size is the same as the reference;
- the duration is within 15 % of the reference;
- there is no sound when the reference has none;
- each scene stays 1.5 seconds or more.

Scores (0 to 1):

| Score | Weight | Method |
|---|---|---|
| text | 0.40 | The part of the reference texts that are in the page. |
| structure | 0.20 | The number of scenes, and the order of the scenes. |
| style | 0.15 | The colours of the palette and the font that are in the page. |
| key frames | 0.25 | Mean SSIM of snapshots at the key times against the reference video. |

Read the key-frame score with care. A good video with a different layout
gets a low value. It is a soft signal, not a gate.

Then a person or a model looks at a contact sheet with [rubric.md](rubric.md).
Record that result apart from the measured scores.

How to run one prompt check:

1. Make an empty folder outside this repository.
2. Give a new agent session only `PROMPT.md`, the `skills/douga` folder, and
   for an example with captures, the `capture` folder.
3. Tell the agent to write the project into the folder.
4. Run `eval/prompt_check.py` on the folder.
