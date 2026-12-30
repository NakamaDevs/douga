"""The world of a documentary film: islands, places, roads, and the things on them.

A film makes one `World`, and the camera travels in it. All positions are map pixels.

    world = World(seed=4)
    world.island("home", 0, 0, 400, 260)          # a coast with a natural form
    world.place("door", -120, 40)                  # a name for a point
    world.place("quay", 300, 60)
    world.road("street", ["door", (80, 120), "quay"])   # also the path of a mover
    world.draw(Drawing(-120, -40).house().svg(), y=-40)
    world.trees("home", 12)

The film finds places and roads by name. A name that is not there stops the build.
"""
import math
import random

import iso


class FilmError(Exception):
    """A film that cannot be correct. The text says what to change."""


# Layers from back to front. `objects` is sorted by y, so that near things hide far things.
LAYERS = ("ground", "objects", "movers", "front")

# The clouds repeat after this distance, so that they can move for the full film.
CLOUD_PERIOD = 2400
CLOUDS = ((200, -700, 420, 150), (560, -640, 300, 110), (1500, -260, 460, 170), (1880, -330, 320, 120),
          (700, 260, 480, 175), (1120, 320, 330, 125), (1900, 640, 440, 160), (150, 900, 460, 170),
          (520, 960, 300, 110), (1350, 1240, 440, 165))


class World:
    def __init__(self, seed=1):
        self.random = random.Random(seed)
        self.islands, self.places, self.roads = {}, {}, {}
        self.kept_clear = []
        self.layers = {name: [] for name in LAYERS}

    # ---- the map

    def island(self, name, mx, my, rx, ry, rough=.09):
        """Land with a coast. `rough` is the size of the bays: 0 gives an ellipse."""
        self._new(name, self.islands, "island")
        turn = self.random.uniform(0, math.tau)
        ring = []
        for i in range(11):
            angle = turn + i * math.tau / 11
            far = 1 + self.random.uniform(-rough, rough)
            ring.append((mx + math.cos(angle) * rx * far, my + math.sin(angle) * ry * far))
        self.islands[name] = iso.smooth(ring, closed=True, steps=9)

    def coast(self, name, ps):
        """Land with the coast that you give, as a list of map points."""
        self._new(name, self.islands, "island")
        self.islands[name] = iso.smooth(ps, closed=True, steps=9)

    def place(self, name, mx, my):
        self._new(name, self.places, "place")
        self.places[name] = (mx, my)

    def road(self, name, through, kind="road"):
        """A line through places and points. A mover can ride it.

        `kind` is `road`, `rail`, or `none` (a path with no picture, for example for a boat).
        """
        self._new(name, self.roads, "road")
        if kind not in ("road", "rail", "none"):
            raise FilmError(f"the road '{name}' has the kind '{kind}'. Use road, rail, or none")
        ps = [self.point(p) for p in through]
        self.roads[name] = {"points": iso.even(iso.smooth(ps), 12), "kind": kind}

    def point(self, where):
        """The map point of a place name or of a pair of numbers."""
        if isinstance(where, str):
            return self._find(where, self.places, "place")
        return tuple(where)

    def path(self, name):
        return self._find(name, self.roads, "road")["points"]

    def part(self, road, where):
        """How far along a road a place is, from 0 to 1. Use it with `ride`."""
        x, y = self.point(where)
        path = self.path(road)
        near = min(range(len(path)), key=lambda i: math.hypot(path[i][0] - x, path[i][1] - y))
        return near / (len(path) - 1)

    # ---- the things on the map

    def draw(self, svg, y=0, layer="objects"):
        """Put SVG text in the world. In `objects`, a thing with a larger y is in front."""
        if layer not in LAYERS:
            raise FilmError(f"no layer '{layer}'. Use one of: {', '.join(LAYERS)}")
        self.layers[layer].append((y, svg))

    def keep_clear(self, mx, my, radius):
        """No tree at this point, for example because a building is there."""
        self.kept_clear.append((mx, my, radius))

    def trees(self, island, count, clear=95):
        """Trees at random points of an island, `clear` pixels away from places and roads."""
        ring = self._find(island, self.islands, "island")
        busy = list(self.places.values()) + [p for r in self.roads.values() for p in r["points"][::4]]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        found = tries = 0
        while found < count and tries < count * 80:
            tries += 1
            x, y = self.random.uniform(min(xs), max(xs)), self.random.uniform(min(ys), max(ys))
            size = self.random.uniform(.75, 1.25)
            edge = min(math.hypot(x - a, (y - b) * 1.6) for a, b in ring)
            free = (all(math.hypot(x - a, (y - b) * 1.6) > clear for a, b in busy)
                    and all(math.hypot(x - a, (y - b) * 1.6) > r for a, b, r in self.kept_clear))
            if edge > 34 and free and iso.inside((x, y), ring):
                self.draw(iso.Drawing(x, y).tree(0, 0, size).svg(), y)
                busy.append((x, y + clear * .35))
                found += 1

    # ---- output

    def svg(self):
        """The full world as SVG text. The engine moves `ripple1`, `ripple2`, and `clouds`."""
        ordered = {name: "".join(svg for _, svg in sorted(items, key=lambda item: item[0]))
                   for name, items in self.layers.items()}
        return (self._sea() + self._land() + self._roads() + ordered["ground"] + self._clouds()
                + ordered["objects"] + ordered["movers"] + ordered["front"])

    def bounds(self, edge=0):
        """Left, top, right, and bottom of the land."""
        every = [p for ring in self.islands.values() for p in ring]
        if not every:
            raise FilmError("the world has no island")
        xs, ys = [p[0] for p in every], [p[1] for p in every]
        return min(xs) - edge, min(ys) - edge, max(xs) + edge, max(ys) + edge

    def mini_map(self):
        """A small map: land, roads, and the rectangle `view` that the engine moves."""
        x0, y0, x1, y1 = self.bounds(380)
        land = "".join(f'<path d="{iso.line_path(ring[::3])}" fill="#35616d"/>' for ring in self.islands.values())
        roads = "".join(f'<path d="{iso.line_path(r["points"][::3] + r["points"][-1:], False)}" fill="none" '
                        f'stroke="#c9d6d3" stroke-width="26"/>' for r in self.roads.values() if r["kind"] != "none")
        view = ('<rect id="view" data-layout-allow-overflow fill="#ffffff" fill-opacity=".16" stroke="#ffffff" '
                'stroke-width="50" rx="60"/>')
        return (f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" width="308" height="146">'
                f'{land}{roads}{view}</svg>')

    def _sea(self):
        x0, y0, x1, y1 = self.bounds(900)
        rand = random.Random(11)
        groups = []
        for k in (1, 2):
            lines = []
            for _ in range(70):
                x, y, w = rand.uniform(x0, x1), rand.uniform(y0, y1), rand.uniform(30, 90)
                lines.append(f"M{x:.0f},{y:.0f}q{w / 4:.0f},-7 {w / 2:.0f},0t{w / 2:.0f},0")
            groups.append(f'<g id="ripple{k}"><path d="{"".join(lines)}" fill="none" stroke="#2a5563" '
                          f'stroke-width="4" stroke-linecap="round" opacity=".7"/></g>')
        return "".join(groups)

    def _land(self):
        out = []
        for ring in self.islands.values():
            shape = iso.line_path(ring)
            out.append(f'<path d="{shape}" transform="translate(0 26)" fill="{iso.SHALLOW}" stroke="{iso.SHALLOW}" '
                       'stroke-width="70" stroke-linejoin="round"/>')
        for ring in sorted(self.islands.values(), key=lambda r: max(p[1] for p in r)):
            shape = iso.line_path(ring)
            out += [f'<path d="{shape}" transform="translate(0 {down})" fill="{iso.CLIFF}"/>' for down in (30, 20, 10)]
            out.append(f'<path d="{shape}" fill="{iso.LAND}" stroke="{iso.LAND_LIGHT}" stroke-width="5"/>')
        return "".join(out)

    def _roads(self):
        """First all bridges, then all roads, so that no pier is on top of a road."""
        shown = [r for r in self.roads.values() if r["kind"] != "none"]
        bridges = []
        for r in shown:
            run = []
            for p in r["points"] + [None]:
                if p and not any(iso.inside(p, ring) for ring in self.islands.values()):
                    run.append(p)
                elif run:
                    if len(run) > 3:
                        bridges.append(iso.bridge(run, 12))
                    run = []
        layers = [(iso.rail if r["kind"] == "rail" else iso.road)(r["points"]) for r in shown]
        return "".join(bridges) + "".join("".join(layer) for layer in zip(*layers))

    def _clouds(self):
        """Shadows of clouds. They move, so that a still shot is not a still picture."""
        x0, _, x1, _ = self.bounds(900)
        first, last = math.floor(x0 / CLOUD_PERIOD) - 1, math.ceil(x1 / CLOUD_PERIOD)
        shapes = "".join(f'<ellipse cx="{x + CLOUD_PERIOD * k}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#cloud)"/>'
                         for k in range(first, last + 1) for x, y, rx, ry in CLOUDS)
        return f'<g id="clouds">{shapes}</g>'

    @staticmethod
    def _new(name, kept, kind):
        if name in kept:
            raise FilmError(f"the {kind} '{name}' is there already")

    @staticmethod
    def _find(name, kept, kind):
        if name not in kept:
            raise FilmError(f"no {kind} '{name}'. There is: {', '.join(kept) or 'nothing'}")
        return kept[name]
