# Style: explain film

A square film that explains with balls and sticks. It uses the look of
[card film](../card-film/STYLE.md) and adds two scenes: `flow` and `list`. It has no
sound. A JSON file gives the content, and the length of each scene comes from the
number of words.

```sh
mise run film -- <spec.json> --out <folder>
```

## Formats

| Format | Use | Necessary fields | Example |
|---|---|---|---|
| `release` | A changelog of one or many tickets | `changes` (`title`, `detail`, `tag`: `new`, `fixed`, `better`) | `specs/release.json` |
| `ticket` | Understand a ticket before the work | `today`, `wanted` (flows), `done_when` (1 to 4 lines) | `specs/ticket.json` |
| `how` | How a finished thing works, step by step | `flows` | `specs/how.json` |

All formats need `name` (14 characters) and `message` (70). Optional: `lang` (`en`,
`es`), `pill`, `color`, `end`, `link`, `result` (two lines of 16 characters), and
`title` and `flows` for a release.

A flow has `title`, `nodes` (2 to 6, with `id`, `label`, `mark`), and `beats`
(`from`, `to`, `say`). In each beat one ball moves, and the text changes.

The build stops when a text is too long. Make the text shorter. Do not make the type
smaller.

## Rules

- One flow answers one question. Use a second film for a second question.
- A ball is a person, a screen, or a system. A stick is one action.
- Write the facts first, with their sources. The film shows only these facts.
