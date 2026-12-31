#!/usr/bin/env python3
"""Build one self-contained HTML page from a JSON spec.

Usage: build.py <spec.json> --out <file.html>

The page has a sidebar, status steps, ball and stick diagrams, images, and
videos. It has no JavaScript, because some viewers (GitHub pull request
artifacts, for example) do not run it. See pages/README.md for the spec.
Standard library only.
"""
import argparse
import base64
import html
import json
import math
import mimetypes
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = HERE.parent / "fonts/hanken-grotesk/HankenGrotesk-latin.woff2"
STATES = ("done", "live", "you", "wait", "todo")
WORDS = {
    "en": {"done": "Done", "live": "Live, with something left", "you": "Needs you", "wait": "Waits", "todo": "To do",
           "count": "{n} of {all} done", "before": "Before", "after": "After", "watch": "Watch on YouTube",
           "ask": "Decision", "contents": "Contents"},
    "es": {"done": "Listo", "live": "En producción, falta algo", "you": "Te toca", "wait": "En espera", "todo": "Pendiente",
           "count": "{n} de {all} listos", "before": "Antes", "after": "Después", "watch": "Ver en YouTube",
           "ask": "Decisión", "contents": "Contenido"},
}


class SpecError(Exception):
    pass


def esc(text):
    return html.escape(str(text), quote=True)


def url(value):
    if not re.match(r"https?://[^\s]+$", str(value)):
        raise SpecError(f"not an http or https address: {value}")
    return esc(value)


def inline(text):
    """Escape the text, then allow [links](https://...), **bold** and `code`."""
    t = esc(text)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)


def md(text):
    out, items = [], []
    for line in [*str(text or "").split("\n"), ""]:
        if line.startswith("- "):
            items.append(f"<li>{inline(line[2:])}</li>")
            continue
        if items:
            out.append(f"<ul>{''.join(items)}</ul>")
            items = []
        if line.strip():
            out.append(f"<p>{inline(line.strip())}</p>")
    return "".join(out)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "part"


def wrap(text, width):
    lines = [""]
    for word in str(text).split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > width:
            lines.append(word)
        else:
            lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


class Page:
    def __init__(self, spec, base):
        self.spec, self.base, self.flows = spec, Path(base), 0
        self.lang = spec.get("lang", "en")
        if self.lang not in WORDS:
            raise SpecError(f"lang must be one of {', '.join(WORDS)}")
        unknown = set(spec.get("labels", {})) - set(WORDS["en"])
        if unknown:
            raise SpecError(f"unknown labels: {', '.join(sorted(unknown))}")
        self.words = {**WORDS[self.lang], **spec.get("labels", {})}

    def state(self, thing, default="todo"):
        value = thing.get("state", default)
        if value not in STATES:
            raise SpecError(f"unknown state '{value}'. Use one of: {', '.join(STATES)}")
        return value

    def pill(self, state, text=None):
        return f'<span class="pill {state}">{esc(text or self.words[state])}</span>'

    def data(self, ref):
        path = Path(ref).expanduser()
        path = path if path.is_absolute() else self.base / path
        if not path.is_file():
            raise SpecError(f"file not found: {path}")
        kind = mimetypes.guess_type(path.name)[0] or ""
        if not kind.startswith(("image/", "video/")):
            raise SpecError(f"not an image or a video: {path}")
        return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"

    def count(self, steps):
        n = sum(self.state(s) == "done" for s in steps)
        return n, len(steps)

    # Blocks. Each method makes the HTML of one block type.
    def b_text(self, b):
        return md(b["md"])

    def b_path(self, b):
        n, total = self.count(b["steps"])
        states = [self.state(s) for s in b["steps"]]
        look = "done" if n == total else "you" if "you" in states else "todo"
        label = self.words["done"] if n == total else self.words["count"].format(n=n, all=total)
        steps = "".join(f'<li class="{st}"><span>{inline(s["text"])}</span><small>{inline(s.get("note", self.words[st]))}</small></li>'
                        for s, st in zip(b["steps"], states))
        note = f'<div class="dim">{inline(b["note"])}</div>' if b.get("note") else ""
        return f'<div class="top"><h3>{inline(b["title"])}</h3>{self.pill(look, label)}</div>{note}<ol class="steps">{steps}</ol>'

    def b_item(self, b):
        st = self.state(b)
        links = " · ".join(f'<a href="{url(x["url"])}">{esc(x["text"])}</a>' for x in b.get("links", []))
        facts = "".join(f"<dt>{inline(k)}</dt><dd>{inline(v)}</dd>" for k, v in b.get("facts", []))
        if b.get("ask"):
            facts += f'<dt>{esc(self.words["ask"])}</dt><dd><mark>{inline(b["ask"])}</mark></dd>'
        pill = self.pill(st, b.get("tag"))
        fold = b.get("fold", st == "done")
        head = "" if fold else f'<h3>{inline(b["title"])}</h3>{pill}'
        body = f'<div class="item"><div>{head}<p>{links}</p></div><dl>{facts}</dl></div>'
        if fold:
            return f'<details class="fold"><summary>{pill}{inline(b["title"])}</summary><div class="body">{body}</div></details>'
        return body

    def b_steps(self, b):
        """Step by step. One step is open at a time, with no script."""
        self.flows += 1
        name = f"walk{self.flows}"
        return "".join(
            f'<details class="fold" name="{name}"{" open" if i == 0 else ""}><summary>{i + 1}. {inline(s["title"])}</summary>'
            f'<div class="body">{md(s.get("md"))}{self.blocks(s.get("blocks", []))}</div></details>'
            for i, s in enumerate(b["steps"]))

    def figure(self, inner, b, cls="media"):
        cap = f'<figcaption>{inline(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="{cls}{" small" if b.get("small") else ""}">{inner}{cap}</figure>'

    def b_image(self, b):
        return self.figure(f'<img src="{self.data(b["src"])}" alt="{esc(b["alt"])}">', b)

    def b_compare(self, b):
        cells = "".join(f'<div><b>{esc(self.words[k])}</b><img src="{self.data(b[k]["src"])}" alt="{esc(b[k]["alt"])}"></div>'
                        for k in ("before", "after"))
        return self.figure(f'<div class="pair">{cells}</div>', b)

    def b_video(self, b):
        """A file in the page, a YouTube link, or both. A YouTube player does not work in a local file."""
        if not b.get("src") and not b.get("youtube"):
            raise SpecError("a video needs 'src' or 'youtube'")
        poster = self.data(b["poster"]) if b.get("poster") else ""
        link = f'<a href="{url(b["youtube"])}">{esc(self.words["watch"])}</a>' if b.get("youtube") else ""
        if b.get("src"):
            at = f' poster="{poster}"' if poster else ""
            inner = f'<video controls playsinline preload="metadata" aria-label="{esc(b["title"])}"{at} src="{self.data(b["src"])}"></video>{link}'
        else:
            img = f'<img src="{poster}" alt="">' if poster else ""
            inner = f'<a class="yt" href="{url(b["youtube"])}">{img}<span>▶ {esc(b["title"])}. {esc(self.words["watch"])}</span></a>'
        return self.figure(inner, b)

    def b_flow(self, b):
        """Balls and sticks. A small ball follows the sticks in the order of `edges`."""
        self.flows += 1
        me, nodes = f"f{self.flows}", b["nodes"]
        cols = b.get("columns", min(len(nodes), 5))
        dx, dy, r = 190, 180, 36
        at = {}
        for i, n in enumerate(nodes):
            if n["id"] in at:
                raise SpecError(f"two nodes have the id '{n['id']}'")
            row, col = divmod(i, cols)
            col, row = n.get("at", [cols - 1 - col if row % 2 else col, row])
            at[n["id"]] = (dx / 2 + col * dx, 56 + row * dy)
        w, h = max(x for x, _ in at.values()) + dx / 2, max(y for _, y in at.values()) + 118
        lines, runs, total = [], [], len(b.get("edges", []))
        for i, e in enumerate(b.get("edges", [])):
            for end in e[:2]:
                if end not in at:
                    raise SpecError(f"the edge {e[:2]} names an unknown node '{end}'")
            (x1, y1), (x2, y2) = at[e[0]], at[e[1]]
            d = math.hypot(x2 - x1, y2 - y1)
            if not d:
                raise SpecError(f"the edge {e[:2]} has no length")
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            start = r + 4 if uy <= 0.2 else r + 62  # a stick that goes down starts below the label
            bend = 0
            if [e[1], e[0]] in [x[:2] for x in b["edges"]]:
                bend = 22  # two directions: two separate sticks
            a, z = (x1 + ux * start - uy * bend / 2, y1 + uy * start + ux * bend / 2), (x2 - ux * (r + 12) - uy * bend / 2, y2 - uy * (r + 12) + ux * bend / 2)
            mid = ((a[0] + z[0]) / 2 - uy * bend, (a[1] + z[1]) / 2 + ux * bend)
            path = f"M{a[0]:.0f} {a[1]:.0f}Q{mid[0]:.0f} {mid[1]:.0f} {z[0]:.0f} {z[1]:.0f}"
            lines.append(f'<path d="{path}" marker-end="url(#{me}a)"/>')
            if len(e) > 2:
                lines.append(f'<text class="say" x="{mid[0]:.0f}" y="{mid[1] + (22 if bend and ux > 0 else -10):.0f}">{esc(e[2])}</text>')
            runs.append(f'<circle class="run" r="7" style="offset-path:path(\'{path}\');animation:{me} {total * 1.1:.1f}s {i * 1.1:.1f}s infinite"/>')
        balls = []
        for i, n in enumerate(nodes):
            x, y = at[n["id"]]
            tx = "".join(f'<text x="{x:.0f}" y="{y + r + 22 + k * 18:.0f}">{esc(t)}</text>' for k, t in enumerate(wrap(n["label"], 20)))
            below = y + r + 22 + len(wrap(n["label"], 20)) * 18
            tx += "".join(f'<text class="note" x="{x:.0f}" y="{below + k * 16:.0f}">{esc(t)}</text>' for k, t in enumerate(wrap(n.get("note", ""), 24)))
            balls.append(f'<g class="{self.state(n)}"><circle class="ball" cx="{x:.0f}" cy="{y:.0f}" r="{r}"/><text class="in" x="{x:.0f}" y="{y + 6:.0f}">{esc(n.get("icon", i + 1))}</text>{tx}</g>')
        part = 100 / max(total, 1)
        move = (f"<style>@keyframes {me}{{0%{{offset-distance:0%;opacity:1}}{part * .85:.1f}%{{offset-distance:100%;opacity:1}}"
                f"{part * .95:.1f}%,100%{{offset-distance:100%;opacity:0}}}}</style>") if total else ""
        svg = (f'<svg viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{esc(b.get("alt") or ", ".join(n["label"] for n in nodes))}">'
               f'<defs><marker id="{me}a" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L8 4L0 8z"/></marker></defs>'
               f'{"".join(lines)}{"".join(balls)}{"".join(runs)}</svg>')
        return move + self.figure(svg, b, "flow")

    def blocks(self, blocks):
        out = []
        for b in blocks:
            make = getattr(self, f"b_{b.get('type')}", None)
            if not make:
                names = ", ".join(n[2:] for n in dir(self) if n.startswith("b_"))
                raise SpecError(f"unknown block type '{b.get('type')}'. Use one of: {names}")
            try:
                out.append(f'<div class="block">{make(b)}</div>')
            except KeyError as e:
                raise SpecError(f"a '{b['type']}' block needs the field {e}") from e
        return "".join(out)

    def section_state(self, s):
        """The state of a section, and its count, from its path steps and items."""
        steps = [x for b in s.get("blocks", []) for x in (b.get("steps", []) if b.get("type") == "path" else [b] if b.get("type") == "item" else [])]
        if s.get("state") or not steps:
            return (self.state(s) if s.get("state") else None), ""
        n, total = self.count(steps)
        states = {self.state(x) for x in steps}
        st = next(x for x in ("you", "live", "wait", "todo", "done") if x in states)
        return st, f"{n}/{total}"

    def html(self):
        s = self.spec
        for need in ("title", "sections"):
            if not s.get(need):
                raise SpecError(f"the spec needs '{need}'")
        nav, main, used, group = [], [], set(), None
        for sec in s["sections"]:
            if not sec.get("title"):
                raise SpecError("each section needs 'title'")
            name = key = slug(sec["title"])
            i = 2
            while key in used:
                key, i = f"{name}-{i}", i + 1
            used.add(key)
            if sec.get("group") and sec["group"] != group:
                group = sec["group"]
                nav.append(f'<p class="grp">{esc(group)}</p>')
            st, n = self.section_state(sec)
            dot = f'<span class="dot {st}" title="{esc(self.words[st])}"></span>' if st else "<span></span>"
            nav.append(f'<a href="#{key}">{dot}<span>{esc(sec.get("short", sec["title"]))}</span><span class="n">{n}</span></a>')
            main.append(f'<section id="{key}"><h2>{inline(sec["title"])}</h2>{md(sec.get("intro"))}{self.blocks(sec.get("blocks", []))}</section>')
        css = (HERE / "page.css").read_text()
        font = base64.b64encode(FONT.read_bytes()).decode()
        dim = f'<p class="dim">{inline(s["updated"])}</p>' if s.get("updated") else ""
        return (f'<!DOCTYPE html>\n<html lang="{self.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{esc(s["title"])}</title><style>@font-face{{font-family:"Hanken Grotesk";font-weight:400 600;src:url(data:font/woff2;base64,{font}) format("woff2")}}\n{css}</style></head><body>'
                f'<nav aria-label="{esc(self.words["contents"])}"><p class="name">{esc(s.get("name", s["title"]))}</p>{"".join(nav)}</nav>'
                f'<main><header><h1>{inline(s["title"])}</h1>{md(s.get("intro"))}{dim}</header>{"".join(main)}</main></body></html>\n')


def main(argv=None):
    p = argparse.ArgumentParser(description="Build one self-contained HTML page from a JSON spec.")
    p.add_argument("spec", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        page = Page(json.loads(a.spec.read_text()), a.spec.resolve().parent).html()
    except (SpecError, json.JSONDecodeError, OSError) as e:
        sys.exit(f"page: {e}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page)
    size = a.out.stat().st_size / 1e6
    print(f"page: {a.out} ({size:.1f} MB)")
    if size > 10:
        print("page: warning: some chat apps refuse files above 10 MB. Use a YouTube link for the long videos.", file=sys.stderr)


if __name__ == "__main__":
    main()
