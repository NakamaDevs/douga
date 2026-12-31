#!/usr/bin/env python3
"""Write a HyperFrames project for an explain film from a JSON spec.

Usage: build.py <spec.json> --out <project folder>

Formats: release (what changed), ticket (what a person asks for), and
how (how a thing works, step by step). See STYLE.md for the fields.
"""
import argparse
import html
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from kit import ExplainFilm, read_time  # noqa: E402

GREEN, AMBER = "#04744f", "#a85f00"
WORDS = {
    "en": {"release": "What changed", "ticket": "Understand the ticket", "how": "How it works", "today": "Today", "wanted": "What we want", "done": "Done when"},
    "es": {"release": "Qué cambió", "ticket": "Entender el ticket", "how": "Cómo funciona", "today": "Hoy", "wanted": "Lo que queremos", "done": "Está listo cuando"},
}
TAGS = {"new": "b", "fixed": "g", "better": "a"}
TAG_WORDS = {"en": {"new": "new", "fixed": "fixed", "better": "better"}, "es": {"new": "nuevo", "fixed": "corregido", "better": "mejor"}}


class SpecError(Exception):
    pass


def clean(value):
    """Escape each text of the spec. The kit writes text as HTML."""
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return html.escape(value) if isinstance(value, str) else value


def short(text, limit, where):
    if len(html.unescape(text)) > limit:
        raise SpecError(f"{where} has more than {limit} characters: '{html.unescape(text)}'. Use a shorter text.")
    return text


def add_flow(film, flow, title, color):
    nodes = [(n["id"], n.get("mark", str(i + 1)), short(n["label"], 34, "a node label")) for i, n in enumerate(flow["nodes"])]
    keys = [n[0] for n in nodes]
    if not 2 <= len(nodes) <= 6 or len(set(keys)) != len(keys):
        raise SpecError("a flow needs 2 to 6 nodes, each with its own id")
    beats = [(b["from"], b["to"], short(b["say"], 80, "the text of a beat")) for b in flow["beats"]]
    if not beats:
        raise SpecError("a flow needs one beat or more")
    for a, b, _ in beats:
        if a not in keys or b not in keys or a == b:
            raise SpecError(f"the beat {a} to {b} must join two different nodes of the flow")
    film.flow(short(title, 80, "a flow title"), nodes, beats, color)


def make(spec):
    kind, lang = spec.get("format"), spec.get("lang", "en")
    if lang not in WORDS:
        raise SpecError(f"lang must be one of {', '.join(WORDS)}")
    if kind not in ("release", "ticket", "how"):
        raise SpecError("format must be release, ticket, or how")
    s, w = clean(spec), WORDS[lang]
    name = short(s["name"], 14, "name")
    film = ExplainFilm(name, s.get("pill", w[kind]), s.get("color", GREEN), lang)
    film.logo(name, short(s["message"], 70, "message"), dur=max(3.4, read_time(s["message"]) + 1))
    if kind == "release":
        changes = s["changes"]
        if not changes:
            raise SpecError("a release needs one change or more")
        for i in range(0, len(changes), 3):
            cards = []
            for c in changes[i:i + 3]:
                tag = c.get("tag", "new")
                if tag not in TAGS:
                    raise SpecError(f"unknown tag '{tag}'. Use one of: {', '.join(TAGS)}")
                cards.append((short(c["title"], 44, "the title of a change"), short(c.get("detail", ""), 60, "the detail of a change"), TAG_WORDS[lang][tag], TAGS[tag]))
            need = 1.5 + sum(read_time(c[0] + " " + c[1]) for c in cards)
            title = s.get("title", w["release"])
            film.cards(short(title, 40, "title"), cards, round(need, 1))
    if kind == "ticket":
        add_flow(film, s["today"], s["today"].get("title", w["today"]), AMBER)
        add_flow(film, s["wanted"], s["wanted"].get("title", w["wanted"]), film.color)
        lines = s["done_when"]
        if not 1 <= len(lines) <= 4:
            raise SpecError("done_when needs 1 to 4 lines")
        film.list(w["done"], [short(x, 70, "a line of done_when") for x in lines], film.color)
    for flow in s.get("flows", []) if kind != "ticket" else []:
        add_flow(film, flow, flow["title"], film.color)
    if kind == "how" and not s.get("flows"):
        raise SpecError("the format how needs 'flows'")
    if s.get("result"):
        a, b = s["result"]
        film.big(short(a, 16, "a result line"), short(b, 16, "a result line"))
    film.logo(name, short(s.get("end", s["message"]), 70, "end"), short(s.get("link", ""), 50, "link"), 3.8, True)
    return film


def main(argv=None):
    p = argparse.ArgumentParser(description="Write a HyperFrames project for an explain film.")
    p.add_argument("spec", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    gsap = ROOT / "node_modules/gsap/dist/gsap.min.js"
    if not gsap.exists():
        sys.exit("film: node_modules is missing. Run `npm ci`.")
    try:
        film = make(json.loads(a.spec.read_text()))
    except KeyError as e:
        sys.exit(f"film: the spec needs the field {e}")
    except (SpecError, json.JSONDecodeError, OSError) as e:
        sys.exit(f"film: {e}")
    film.write(a.out)
    assets = a.out / "assets"
    assets.mkdir(exist_ok=True)
    for f in (gsap, ROOT / "fonts/inter/Inter-Regular.ttf", ROOT / "fonts/inter/Inter-Bold.ttf"):
        shutil.copy(f, assets / f.name)
    print("film: scene starts:", " ".join(str(x) for x in film.starts))


if __name__ == "__main__":
    main()
