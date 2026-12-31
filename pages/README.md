# Pages

`build.py` makes one HTML file from one JSON file. The page has a sidebar with the
state of each section, status steps, ball and stick diagrams, images, and videos.

```sh
mise run page -- <spec.json> --out <file.html>
```

The page has no JavaScript and loads nothing from the network. Pictures, videos, and
the font are inside the file. Thus it also works where scripts do not run, for
example in GitHub pull request artifacts (public preview, checked on 2026-12-30).

## Spec

Paths of files are relative to the spec. Text accepts `[links](https://...)`,
`**bold**`, `` `code` ``, and lines that start with `- `. See `demo/tracker.json`.

| Field | Use |
|---|---|
| `title`, `sections` | Necessary |
| `name`, `intro`, `updated` | Sidebar name, first text, date of the facts |
| `lang` | `en` (default) or `es`, for the fixed words |
| `labels` | Your own words for the states, for example `{"you": "Ana acts"}` |

A section has `title`, and can have `group`, `short` (sidebar text), `intro`, `state`,
and `blocks`. With no `state`, the section takes it from its paths and items.

States: `done`, `live` (live, with something left), `you` (the reader must act),
`wait`, `todo`.

| Block | Fields |
|---|---|
| `text` | `md` |
| `path` | `title`, `steps` (`text`, `note`, `state`), `note` |
| `item` | `title`, `state`, `tag`, `links` (`text`, `url`), `facts` (pairs), `ask`, `fold` |
| `flow` | `nodes` (`id`, `label`, `note`, `icon`, `state`, `at`), `edges` (`[from, to, text]`), `columns`, `caption`, `alt` |
| `steps` | `steps` (`title`, `md`, `blocks`). One step is open at a time. |
| `image` | `src`, `alt`, `caption`, `small` |
| `compare` | `before` and `after` (`src`, `alt`), `caption` |
| `video` | `title`, and `src` or `youtube` or both, `poster`, `caption`, `small` |

## Videos

- A short video goes in the page with `src`. Give a `poster`, because the first frame
  of a film is frequently empty.
- A long video goes on YouTube. The page shows a link and not a player, because the
  YouTube player does not work from a local file.
- An unlisted video is not private. Each person with the link can see it. Do not put
  internal data in it.
