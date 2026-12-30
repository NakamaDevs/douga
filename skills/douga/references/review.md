# Review commands

Use the exact HyperFrames version of the project in place of `hyperframes`.

```sh
# 1. Lint, layout, motion, and contrast in one command
hyperframes check <dir>

# 2. One frame for each scene
hyperframes snapshot <dir> --no-end --at 3,6,11,15 --out <folder>

# 3. Render
hyperframes render <dir> --fps 30 --quality high --workers 2 --output <file>.mp4

# 4. Form of the file: size, frame rate, duration, and no sound stream
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size -of compact <file>.mp4

# 5. Contact sheet of the file: one frame each 2 seconds
ffmpeg -v error -y -i <file>.mp4 -vf "fps=1/2,scale=360:-1,tile=4x4" -frames:v 1 sheet.png

# 6. Frames around one moment, 10 for each second
ffmpeg -v error -y -ss 5.6 -t 1 -i <file>.mp4 -vf "fps=10,scale=360:-1,tile=5x2" -frames:v 1 moment.png
```

What to look for:

- text that is cut at an edge or by a different element;
- text on text during a scene change;
- text smaller than 28 px in a 1080 px frame;
- a text that stays less than 1.5 seconds;
- a cursor that is not on the control at the click;
- a frame that is empty or almost empty.

Report what you did not look at.
