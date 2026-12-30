# Prompt: Atode Chrome extension 0.17.0 product film

Use the `douga` skill. Make a video in the `real-ui-film` style.

## The product

Atode is an open-source read-later application. Its Chrome extension saves
all the tabs of a window as one session. It closes the saved tabs and keeps
the links. Later, one click opens all of them again.
Project page: nakamadevs.com/projects/atode.

## The video

- Two sizes from one script: 1920x1080 and 1080x1080.
- 30 frames for each second, 15 to 20 seconds, no sound.
- Audience: people who keep many tabs open.
- One idea: save all tabs as one session, and open them again later.
- Large text on a plain background. The real interface is large on the
  screen, with a visible cursor.
- Each large text stays 1.5 seconds or more.

## Inputs

The `capture` folder has real pictures of the extension and the web
application, with example data:

- `popup-name-00.png` to `popup-name-18.png`: the popup while the session name
  "Reading for Sunday" is typed, one picture for each letter;
- `popup-save-hover.png`: the pointer on "Save all tabs";
- `popup-sessions.png` and `popup-open-hover.png`: the list of sessions, and
  the pointer on "Open 12 tabs";
- `web-wide.png` and `web-square.png`: the web application with the session;
- `atode-128.png`: the icon;
- `states.json`: the size of the popup, the 12 tabs (title and host), and the
  boxes of the controls in CSS pixels.

Use these pictures for the interface. Do not draw a copy of Atode or of the
Chrome interface. Show the 12 tabs as plain cards with the title and the host
from `states.json`.

## Scenes and on-screen text

| # | Seconds | Large text | Picture |
|---|---|---|---|
| 1 | 0.0 to 3.0 | Too many tabs? | 12 plain cards arrive in a fast cascade |
| 2 | 3.0 to 7.0 | Save them all. | The popup. The name is typed. The cursor clicks "Save all tabs" |
| 3 | 7.0 to 11.4 | The tabs close. / The links stay. | The cards leave. The web application shows the session |
| 4 | 11.4 to 15.9 | Open them again. | The popup on "Sessions". The cursor clicks "Open 12 tabs". The cards return |
| 5 | 15.9 to 19.5 | Atode / Read it later / nakamadevs.com/projects/atode | The icon beside the name |

## Result

Write one project folder for each size, `wide` and `square`. Each has
`index.html` and an `assets` folder. Run the check and look at the frames
around each click before you say that it is done.
