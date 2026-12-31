"""The film: narration, camera, chapters, labels, papers, and keys for the things in the world.

`Documentary` has a time pointer, `now`. `say` and `wait` move it forward. All other
methods start at `now`, or at the time `at`, and do not move it. Thus a film script reads
as a storyboard: start the camera, start the things that move, then say the line.

All words that you give are plain text. The kit escapes them.
"""
import json
import math
import re
from html import escape
from pathlib import Path
from typing import NamedTuple

import iso
from world import FilmError, World

__all__ = ["Documentary", "FilmError", "Line", "ROLES", "World"]

HERE = Path(__file__).resolve().parent
# The camera looks at this point of the frame. It is above the middle, because the words are below.
CENTER = (960, 470)
# The mini map goes out when the zoom is more than this. At .05 less, it is fully there.
MAP_ZOOM = .77
MAP_BOX = (1560, 44, 1872, 194)
WORDS_TOP = 905
VOICE_LEAD = .25     # a voice starts when the words are on the screen
VOICE_REST = .2      # quiet time after the voice, before the next line
MOST_WORDS = 14
LONGEST_SILENCE = 3
EASES = ("linear", "inout", "sine", "out", "in", "back", "hold")
START = {"opacity": 1, "scale": 1, "draw": 1, "grow": 1}

# One colour has one meaning in a film: the word on the label, and the colour.
ROLES = {
    "model": ("AI model", iso.MODEL),
    "code": ("Code", iso.CODE),
    "person": ("Person", iso.PERSON),
    "blocked": ("Blocked", iso.BLOCKED),
    "proposal": ("Proposal", iso.PROPOSAL),
    "info": ("", iso.NEUTRAL),
}


class Line(NamedTuple):
    """One line of narration."""
    start: float
    end: float
    text: str
    spoken: str     # what a voice says: the text, or other words for a name or an address


def seconds(text):
    """The time that a person needs to read a line."""
    return max(2.1, len(text.split()) / 3 + .6)


class Documentary:
    voice_seconds = {}       # the length of the speech for a line number; the build sets it

    def __init__(self, title, world, roles=None):
        self.title, self.world, self.roles = title, world, {**ROLES, **(roles or {})}
        self.now = 0.0
        self.lines, self.moves, self.chapters, self.stills = [], [], [], []
        self._actors, self._labels, self._papers = {}, [], {}
        self._overlays, self._hidden_map = [], []

    @property
    def length(self):
        return round(self.now, 2)

    # ---- time and words

    def say(self, text, hold=0.0, spoken=None):
        """Show one line of narration, and move `now` to its end. Gives the start time.

        `spoken` is for a voice only: write an address or a name as a person says it.
        """
        if len(text.split()) > MOST_WORDS:
            raise FilmError(f"a line has more than {MOST_WORDS} words: '{text}'. Make two lines")
        speech = self.voice_seconds.get(len(self.lines) + 1, 0)
        needed = VOICE_LEAD + speech + VOICE_REST if speech else 0
        start, end = round(self.now, 2), round(self.now + max(seconds(text) + hold, needed), 2)
        self.lines.append(Line(start, end, text, spoken or text))
        self.stills.append(round(end - .3, 2))
        self.now = round(end + .12, 2)
        return start

    def wait(self, d):
        if d < 0:
            raise FilmError("wait needs a positive time. Use `at` to start a thing before `now`")
        self.now = round(self.now + d, 2)

    def chapter(self, title, d=2.8, at=None):
        """A large title for `d` seconds. Then the small title stays until the next chapter."""
        at = self._time(at)
        number = len(self.chapters) + 1
        self.chapters.append((at, d, title))
        large, small = f"chapter{number}", f"chapter{number}-small"
        self._overlays.append(f'<div class="chapter" id="{large}">{escape(title)}</div>')
        self._overlays.append(f'<div class="chapter-small" id="{small}"><b>{number}</b>{escape(title)}</div>')
        self.show(large, at + .1, .5)
        self.key(large, "x", 0, at + .1, .8, "out", start=-50)
        self.hide(large, at + d, .35)
        self.show(small, at + d + .1, .4)
        if number > 1:
            self.hide(f"chapter{number - 1}-small", at, .2)
        self.stills.append(round(at + d - .2, 2))

    def note(self, text, at=None, until=None):
        """Small text at the lower left, for example that the case is an example."""
        number = sum('class="note"' in o for o in self._overlays) + 1
        self._overlays.append(f'<div class="note" id="note{number}">{escape(text)}</div>')
        self.show(f"note{number}", at)
        if until is not None:
            self.hide(f"note{number}", until)

    # ---- camera

    def camera(self, x, y, zoom, d=2.4, at=None, ease="inout", dip=0):
        """Move the camera to a map point. The first call sets where the film starts.

        `dip` (0 to .5) makes a long move go up in its middle, to show the way.
        """
        target = [round(x, 1), round(y, 1), round(zoom, 4)]
        self._ease(ease)
        if not self.moves:
            self.moves.append({"start": 0, "end": 0, "from": target, "to": target, "ease": "linear", "dip": 0})
            return 0
        at, last = self._time(at), self.moves[-1]
        if at < last["end"] - .001:
            raise FilmError(f"a camera move starts at {at:.2f} s, before the last move ends at {last['end']:.2f} s")
        end = round(at + d, 3)
        self.moves.append({"start": round(at, 3), "end": end, "from": last["to"], "to": target,
                           "ease": ease, "dip": dip})
        return end

    def look(self, place, zoom, dx=0, dy=0, **move):
        """Move the camera to a place. See `camera`."""
        x, y = self.world.point(place)
        return self.camera(x + dx, y + dy, zoom, **move)

    def hide_map(self, start, end):
        """No mini map in this time."""
        self._hidden_map.append([round(start, 2), round(end, 2)])

    # ---- keys of things. An id is an element of the world or of an overlay.

    def key(self, id, name, value, at=None, d=.4, ease="inout", start=None):
        """Change one value of a thing, from the value that it has. Gives the end time.

        Names: opacity, x, y, scale, turn (degrees), draw (0 to 1 of a line), count.
        `start` is the value before the first key.
        """
        self._ease(ease)
        at = self._time(at)
        keys = self._actor(id)["keys"].setdefault(name, [])
        if not keys:
            keys.append([0, START.get(name, 0) if start is None else start])
        if at < keys[-1][0] - .001:
            raise FilmError(f"'{id}': a key for {name} at {at:.2f} s starts before the last one ends "
                            f"at {keys[-1][0]:.2f} s")
        end = round(at + max(d, .001), 3)
        keys += [[round(at, 3), keys[-1][1], "hold"], [end, value, ease]]
        return end

    def show(self, id, at=None, d=.35):
        return self.key(id, "opacity", 1, at, d, "out", start=0)

    def hide(self, id, at=None, d=.3):
        return self.key(id, "opacity", 0, at, d)

    def pop(self, id, pivot, at=None, d=.45):
        """A thing of the world that grows from the point `pivot`."""
        self._actor(id)["pivot"] = [round(v, 1) for v in pivot]
        self.show(id, at, .12)
        return self.key(id, "scale", 1, at, d, "back", start=.2)

    def turn(self, id, degrees, pivot, at=None, d=.8, ease="inout"):
        """Turn a thing of the world around the point `pivot`."""
        self._actor(id)["pivot"] = [round(v, 1) for v in pivot]
        return self.key(id, "turn", degrees, at, d, ease)

    def count(self, id, value, at=None, d=1.0, start=0, unit="", ease="linear"):
        """Change the number in a text element."""
        self._actor(id)["unit"] = unit
        return self.key(id, "count", value, at, d, ease, start=start)

    def ride(self, id, road, start=0.0, stop=1.0, at=None, d=2.0, ease="inout"):
        """Move a thing along a road, from the part `start` to the part `stop` (0 to 1)."""
        self.world.path(road)
        self._ease(ease)
        at = self._time(at)
        rides = self._actor(id)["rides"]
        if rides and at < rides[-1]["end"] - .001:
            raise FilmError(f"'{id}': a ride at {at:.2f} s starts before the last ride ends "
                            f"at {rides[-1]['end']:.2f} s")
        end = round(at + d, 3)
        rides.append({"start": round(at, 3), "end": end, "path": road, "a": start, "b": stop, "ease": ease})
        return end

    # ---- words that point at a thing

    def label(self, where, text, role="info", sub="", side="up", stem=70, dx=0, dy=0, at=None, until=None):
        """A label with a stem. `where` is a place, a map point, or `on:<id>` for a thing that rides.

        When the camera moves at the start time, the label waits for the end of the move.
        A label stays until `end_labels`, or until the time `until`. Gives the id.
        """
        tag, _ = self._role(role)
        tag = "" if tag == text else tag
        if side not in ("up", "down", "left", "right"):
            raise FilmError(f"no side '{side}'. Use up, down, left, or right")
        at = self._time(at)
        for m in self.moves:
            if m["start"] <= at < m["end"]:
                at = m["end"] - .25
        id = f"label{len(self._labels) + 1}"
        spot = {"id": id, "start": round(at, 2), "end": until, "dx": dx, "dy": dy, "text": text,
                "size": self._label_size(tag, text, sub), "side": side, "stem": stem, "role": role, "tag": tag, "sub": sub}
        if isinstance(where, str) and where.startswith("on:"):
            spot["on"] = where[3:]
        else:
            spot["x"], spot["y"] = (round(v, 1) for v in self.world.point(where))
        self._labels.append(spot)
        return id

    def end_labels(self, *ids, at=None):
        """End the labels with these ids. With no id, end all labels that are open."""
        known = {l["id"] for l in self._labels}
        for id in ids:
            if id not in known:
                raise FilmError(f"no label '{id}'")
        for l in self._labels:
            if l["id"] in ids or (not ids and l["end"] is None):
                l["end"] = round(self._time(at), 2)

    def legend(self, *roles, at=None, until=None):
        """What each colour means, at the upper right. The mini map is not there in this time."""
        rows = "".join(f'<div><i style="background:{color}"></i>{escape(tag)}</div>' for tag, color in map(self._role, roles))
        at = self._time(at)
        self._overlays.append(f'<div class="legend" id="legend">{rows}</div>')
        self.show("legend", at)
        if until is not None:
            self.hide("legend", until)
        self.hide_map(at, 9999 if until is None else until + .3)

    # ---- papers

    def paper(self, id, title, rows, x=1130, y=170, w=640, grow_from=None, shown=None, at=None):
        """Open a paper card. `rows` is a list of (name, value) or (name, value, role).

        `grow_from` is `on:<id>` of a thing that rides, a place, or a map point: the paper
        grows from there. `shown` is the number of values at the start. The other rows have
        a name and no value, like a form, until `row` shows the value.
        """
        out = []
        for i, (name, value, *role) in enumerate(rows):
            color = self._role(role[0])[1] if role else iso.NEUTRAL
            out.append(f'<div class="row"><i style="background:{color}"></i><span>{escape(name)}</span>'
                       f'<b id="{id}-row{i}">{escape(value)}</b></div>')
            if shown is not None and i >= shown:
                self._actor(f"{id}-row{i}")["keys"]["opacity"] = [[0, 0]]
        h = 104 + 84 * len(rows)
        self._overlays.append(f'<div class="paper" id="{id}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
                              f'<h2>{escape(title)}</h2>{"".join(out)}</div>')
        self._papers[id] = {"open": []}
        if grow_from is not None:
            actor = self._actor(id)
            actor["middle"] = [x + w / 2, y + h / 2]
            if isinstance(grow_from, str) and grow_from.startswith("on:"):
                actor["from"] = {"on": grow_from[3:]}
            else:
                actor["from"] = {"at": list(self.world.point(grow_from))}
        self.open(id, at)

    def open(self, id, at=None, d=.7):
        """Open a paper one more time."""
        at = self._time(at)
        self._paper(id)["open"].append([at + d, None])
        self.show(id, at, .2)
        if "from" in self._actor(id):
            self.key(id, "grow", 1, at, d, "out", start=0)
        return at + d

    def row(self, id, number, at=None):
        """Show the value of one row of a paper."""
        self._paper(id)
        self.show(f"{id}-row{number}", at)

    def close(self, id, at=None, d=.5):
        at = self._time(at)
        times = self._paper(id)["open"]
        if times[-1][1] is not None:
            raise FilmError(f"the paper '{id}' is not open")
        times[-1][1] = at
        if "from" in self._actor(id):
            self.key(id, "grow", 0, at, d, "in")
            return self.hide(id, at + d - .15, .15)
        return self.hide(id, at)

    def overlay(self, html):
        """Your own HTML on top of the world. This text is not escaped: use no data from outside."""
        self._overlays.append(html)

    # ---- checks

    def problems(self):
        """What a viewer cannot read, and what the automatic check of HyperFrames does not find."""
        out = []
        for a, b in zip(self.lines, self.lines[1:]):
            if b.start - a.end > LONGEST_SILENCE:
                out.append(f"no words from {a.end} s to {b.start} s")
        for id, paper in self._papers.items():
            for start, end in paper["open"]:
                end = self.length if end is None else end
                for m in self.moves:
                    if m["start"] < end and m["end"] > start + .01:
                        out.append(f"the camera moves while the paper '{id}' is open ({m['start']} s)")
        for start, end, camera in self._still_times():
            seen = []
            for l in self._labels:
                stop = self.length if l["end"] is None else l["end"]
                if "on" in l or min(end, stop) - max(start, l["start"]) < .4:
                    continue
                box, name = self._label_box(l, camera), f"the label '{l['text']}'"
                if box[0] < 10 or box[1] < 10 or box[2] > 1910 or box[3] > 1070:
                    out.append(f"{name} is off the frame at {max(start, l['start'])} s")
                elif box[3] > WORDS_TOP:
                    out.append(f"{name} is on the narration at {max(start, l['start'])} s")
                if camera[2] < MAP_ZOOM and _touch(box, MAP_BOX) and not self._map_is_hidden(max(start, l["start"])):
                    out.append(f"{name} is under the mini map at {max(start, l['start'])} s")
                if any(_touch(box, title) for title in self._titles(max(start, l["start"]), min(end, stop))):
                    out.append(f"{name} is on the chapter title at {max(start, l['start'])} s")
                for other, other_start, other_stop, text in seen:
                    if _touch(box, other) and min(stop, other_stop, end) - max(l["start"], other_start, start) > .4:
                        out.append(f"{name} is on the label '{text}'")
                seen.append((box, l["start"], stop, l["text"]))
        return out

    def _still_times(self):
        """(start, end, camera) for each time when the camera does not move."""
        ends = [m["start"] for m in self.moves[1:]] + [self.length]
        return [(m["end"], end, m["to"]) for m, end in zip(self.moves, ends) if end > m["end"]]

    def _map_is_hidden(self, time):
        return any(a <= time <= b for a, b in self._hidden_map)

    def _titles(self, start, end):
        """The boxes of the chapter titles, large and small, in this time. The width is an estimate."""
        out = []
        for i, (at, d, title) in enumerate(self.chapters):
            last = self.chapters[i + 1][0] if i + 1 < len(self.chapters) else self.length
            if start < at + d and end > at + .2:
                wide = len(title) * 50
                out.append((72, 96, 72 + min(wide, 1150), 96 + 100 * math.ceil(wide / 1150)))
            if start < last and end > at + d + .2:
                out.append((60, 46, 130 + 15 * len(title), 96))
        return out

    @staticmethod
    def _label_size(tag, text, sub):
        """The width and the height of a label in frame pixels. The width is an estimate."""
        w = max(len(tag) * 13, len(text) * 16.5, len(sub) * 13.5) + 42
        return [round(w), 60 + (28 if tag else 0) + (30 if sub else 0)]

    @staticmethod
    def _label_box(l, camera):
        x = CENTER[0] + (l["x"] + l["dx"] - camera[0]) * camera[2]
        y = CENTER[1] + (l["y"] + l["dy"] - camera[1]) * camera[2]
        (w, h), stem = l["size"], l["stem"]
        left, top = {"up": (x - w / 2, y - stem - h), "down": (x - w / 2, y + stem),
                     "right": (x + stem, y - h / 2), "left": (x - stem - w, y - h / 2)}[l["side"]]
        return left, top, left + w, top + h

    # ---- output

    def cues(self):
        """The cue sheet for `tools/voice.py`: one cue for each line, all in the one scene."""
        return {"cues": [{"id": f"c{n}", "scene": "film", "text": l.spoken, "lead": round(l.start + VOICE_LEAD, 2)}
                         for n, l in enumerate(self.lines, 1)]}

    def data(self):
        """What the engine reads: numbers only, and no text of the film."""
        length = self.length
        actors = [self._engine_actor(a) for a in self._actors.values()]
        for i, line in enumerate(self.lines):
            actors.append(self._engine_actor({"id": f"line{i}", "rides": [], "keys": {"opacity": [
                [0, 0], [line.start, 0, "hold"], [round(line.start + .25, 3), 1, "out"],
                [round(line.end - .12, 3), 1, "hold"], [round(line.end + .08, 3), 0, "linear"]]}}))
        labels = [{"id": l["id"], "start": l["start"], "end": length - .3 if l["end"] is None else l["end"],
                   "dx": l["dx"], "dy": l["dy"], **({"on": l["on"]} if "on" in l else {"x": l["x"], "y": l["y"]})}
                  for l in self._labels]
        used = {r["path"] for a in actors for r in a["rides"]}
        paths = {name: [[round(x, 1), round(y, 1)] for x, y in self.world.path(name)] for name in sorted(used)}
        return {"length": length, "center": CENTER, "mapZoom": MAP_ZOOM, "hideMap": self._hidden_map,
                "moves": self.moves, "paths": paths, "actors": actors, "labels": labels}

    def html(self):
        """The full page. The same film gives the same text each time."""
        if not self.moves or not self.lines:
            raise FilmError("a film needs a camera and one line or more")
        lines = "\n".join(f'<div class="line" id="line{i}">{escape(l.text)}</div>' for i, l in enumerate(self.lines))
        page = PAGE.format(
            title=escape(self.title), css=(HERE / "base.css").read_text(), length=self.length, sea=iso.SEA,
            defs=iso.DEFS, world=self.world.svg(), mini=self.world.mini_map(),
            labels="\n".join(map(self._label_html, self._labels)), overlays="\n".join(self._overlays), lines=lines,
            data=json.dumps(self.data(), separators=(",", ":")).replace("</", "<\\/"),
            engine=(HERE / "engine.js").read_text())
        ids = re.findall(r'(?<![-\w])id="([^"]+)"', page)
        twice = sorted({i for i in ids if ids.count(i) > 1})
        if twice:
            raise FilmError(f"these ids are used two times: {', '.join(twice)}")
        needed = set(self._actors) | {l["on"] for l in self._labels if "on" in l}
        needed |= {a["from"]["on"] for a in self._actors.values() if "on" in a.get("from", {})}
        missing = sorted(needed - set(ids))
        if missing:
            raise FilmError(f"these ids have keys, but they are not in the page: {', '.join(missing)}")
        return page

    def _label_html(self, l):
        tag, color = l["tag"], self._role(l["role"])[1]
        stem, side = l["stem"], l["side"]
        place = {"up": f"bottom:{stem}px;left:0;transform:translateX(-50%)",
                 "down": f"top:{stem}px;left:0;transform:translateX(-50%)",
                 "right": f"left:{stem}px;top:0;transform:translateY(-50%)",
                 "left": f"right:{stem}px;top:0;transform:translateY(-50%)"}[side]
        line = {"up": f"bottom:0;left:-1.5px;width:3px;height:{stem}px",
                "down": f"top:0;left:-1.5px;width:3px;height:{stem}px",
                "right": f"left:0;top:-1.5px;height:3px;width:{stem}px",
                "left": f"right:0;top:-1.5px;height:3px;width:{stem}px"}[side]
        kind = " dashed" if l["role"] == "proposal" else ""
        name = f'<span class="tag" style="color:{color}">{escape(tag)}</span>' if tag else ""
        sub = f'<span class="sub">{escape(l["sub"])}</span>' if l["sub"] else ""
        return (f'<div class="label" id="{l["id"]}"><div class="stem" style="{line};background:{color}"></div>'
                f'<div class="dot" style="background:{color}"></div><div class="chip{kind}" '
                f'style="{place};border-color:{color}">{name}{escape(l["text"])}{sub}</div></div>')

    @staticmethod
    def _engine_actor(a):
        moves = bool(a["rides"]) or any(k in a["keys"] for k in ("x", "y", "scale", "turn", "grow"))
        out = {"id": a["id"], "keys": a["keys"], "rides": a["rides"], "moves": moves,
               "pivot": a.get("pivot", [0, 0]), "unit": a.get("unit", "")}
        return {**out, **{k: a[k] for k in ("from", "middle") if k in a}}

    # ---- small helpers

    def _actor(self, id):
        return self._actors.setdefault(id, {"id": id, "keys": {}, "rides": []})

    def _paper(self, id):
        if id not in self._papers:
            raise FilmError(f"no paper '{id}'")
        return self._papers[id]

    def _role(self, role):
        if role not in self.roles:
            raise FilmError(f"no role '{role}'. There is: {', '.join(self.roles)}")
        return self.roles[role]

    def _time(self, at):
        at = self.now if at is None else at
        if not math.isfinite(at) or at < 0:
            raise FilmError(f"{at} is not a time in the film")
        return at

    @staticmethod
    def _ease(ease):
        if ease not in EASES:
            raise FilmError(f"no ease '{ease}'. Use one of: {', '.join(EASES)}")


def _touch(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/>
<title>{title}</title>
<script src="assets/gsap.min.js"></script>
<style>
{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{length}" data-width="1920" data-height="1080">
<section class="clip" id="film" data-start="0" data-duration="{length}" data-track-index="1">
<svg id="stage" viewBox="0 0 1920 1080"><defs>{defs}</defs><rect width="1920" height="1080" fill="{sea}"/>
<g id="world">{world}</g></svg>
<div id="shade" data-layout-allow-occlusion></div>
<div id="mini">{mini}</div>
{labels}
{overlays}
{lines}
</section></div>
<script>window.FILM={data};</script>
<script>
{engine}</script></body></html>
"""
