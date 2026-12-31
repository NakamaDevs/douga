"""Isometric drawing kit for the documentary film. Each function gives SVG text.

Two kinds of coordinates:

- **Map pixels** `(mx, my)`: the flat picture at zoom 1. Places, roads, and the camera
  use them.
- **Ground units** `(x, y, z)`: x goes to the lower right, y goes to the lower left, z
  goes up. A `Drawing` has its origin at one map point and draws in ground units.

`project` changes ground units to map pixels. `unproject` does the opposite for z = 0.
"""
import math
from html import escape

COS, SIN = math.sqrt(3) / 2, 0.5
# A circle on the ground becomes an ellipse with these factors.
WIDE, FLAT = 1.2247, 0.7071

SEA, SHALLOW = "#0c1d27", "#16323f"
LAND, LAND_LIGHT, CLIFF = "#24505b", "#2d5e69", "#15313b"
PAVING, STONE = "#2f5d67", "#8fa9ab"
CREAM, WOOD, SLATE, INK = "#efe6d3", "#a58c6c", "#5b7f8c", "#0b1a22"
SHADOW, GLOW = "#071318", "#fff0c2"

# Colours with a meaning. See ROLES in documentary.py.
MODEL, CODE, PERSON = "#b79cff", "#45d8a5", "#ffb450"
BLOCKED, PROPOSAL, NEUTRAL = "#ff6459", "#bfe3ff", "#5d808a"

# Gradients that lamps, robots, and clouds use. Each page has them one time.
DEFS = (
    f'<radialGradient id="pool"><stop offset="0" stop-color="{GLOW}" stop-opacity=".3"/>'
    f'<stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>'
    f'<radialGradient id="halo"><stop offset="0" stop-color="{GLOW}" stop-opacity=".75"/>'
    f'<stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>'
    f'<radialGradient id="modelglow"><stop offset="0" stop-color="{MODEL}" stop-opacity=".45"/>'
    f'<stop offset="1" stop-color="{MODEL}" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="cloud"><stop offset="0" stop-color="#04121a" stop-opacity=".5"/>'
    '<stop offset=".6" stop-color="#04121a" stop-opacity=".32"/>'
    '<stop offset="1" stop-color="#04121a" stop-opacity="0"/></radialGradient>'
)


# ---- coordinates and colours

def project(x, y, z=0):
    return (x - y) * COS, (x + y) * SIN - z


def unproject(mx, my):
    a, b = mx / COS, my / SIN
    return (a + b) / 2, (b - a) / 2


def mix(a, b, part):
    """The colour between a and b. `part` 0 gives a, 1 gives b."""
    pairs = ((int(a[i:i + 2], 16), int(b[i:i + 2], 16)) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(round(p + (q - p) * part) for p, q in pairs)


def dark(color, part):
    return mix(color, SHADOW, part)


def light(color, part):
    return mix(color, "#ffffff", part)


# ---- basic SVG

def points(ps):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)


def polygon(ps, fill, extra=""):
    return f'<polygon points="{points(ps)}" fill="{fill}" {extra}/>'


def polyline(ps, color, width=3, extra=""):
    return (f'<polyline points="{points(ps)}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')


def group(inner, id=None, extra=""):
    name = f' id="{id}"' if id else ""
    return f"<g{name} {extra}>{inner}</g>"


def line_path(ps, close=True):
    """The `d` text of a path through map points."""
    return "M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in ps) + ("Z" if close else "")


# ---- solids

class Drawing:
    """Draws in ground units from an origin in map pixels. Draw far things first."""

    def __init__(self, mx, my):
        self.origin = unproject(mx, my)
        self.parts = []

    def at(self, x, y, z=0):
        """The map point of a ground point of this drawing."""
        return project(self.origin[0] + x, self.origin[1] + y, z)

    def add(self, svg):
        self.parts.append(svg)
        return self

    def svg(self):
        return "".join(self.parts)

    def flat(self, x, y, w, d, color, z=0, extra=""):
        """A horizontal panel."""
        q = self.at
        return self.add(polygon([q(x, y, z), q(x + w, y, z), q(x + w, y + d, z), q(x, y + d, z)], color, extra))

    def left(self, x, y, z, w, h, color, extra=""):
        """A vertical panel that faces the lower left. It starts at x and goes right."""
        q = self.at
        return self.add(polygon([q(x, y, z), q(x + w, y, z), q(x + w, y, z + h), q(x, y, z + h)], color, extra))

    def right(self, x, y, z, w, h, color, extra=""):
        """A vertical panel that faces the lower right. It starts at y and goes right: y becomes less."""
        q = self.at
        return self.add(polygon([q(x, y, z), q(x, y - w, z), q(x, y - w, z + h), q(x, y, z + h)], color, extra))

    def box(self, x, y, z, w, d, h, color, top=None):
        self.left(x, y + d, z, w, h, dark(color, .16))
        self.right(x + w, y + d, z, d, h, dark(color, .42))
        return self.flat(x, y, w, d, top or light(color, .08), z + h)

    def gable(self, x, y, z, w, d, h, color, wall=CREAM, eave=10):
        """A roof with two slopes. The ridge goes along x."""
        x, y, w, d = x - eave, y - eave, w + 2 * eave, d + 2 * eave
        mid, q = y + d / 2, self.at
        self.add(polygon([q(x, y, z), q(x + w, y, z), q(x + w, mid, z + h), q(x, mid, z + h)], dark(color, .3)))
        end = x + w - eave
        self.add(polygon([q(end, y + d - eave, z), q(end, y + eave, z), q(end, mid, z + h - 4)], dark(wall, .45)))
        return self.add(polygon([q(x, y + d, z), q(x + w, y + d, z), q(x + w, mid, z + h), q(x, mid, z + h)], color))

    def pyramid(self, x, y, z, w, d, h, color, eave=8):
        x, y, w, d = x - eave, y - eave, w + 2 * eave, d + 2 * eave
        q, top = self.at, self.at(x + w / 2, y + d / 2, z + h)
        # The two far sides show when the roof is low.
        self.add(polygon([q(x, y, z), q(x + w, y, z), top], dark(color, .2)))
        self.add(polygon([q(x, y, z), q(x, y + d, z), top], light(color, .08)))
        self.add(polygon([q(x, y + d, z), q(x + w, y + d, z), top], dark(color, .1)))
        return self.add(polygon([q(x + w, y + d, z), q(x + w, y, z), top], dark(color, .4)))

    def cylinder(self, x, y, z, r, h, color, top=None):
        a, b = self.at(x, y, z)
        rx, ry = r * WIDE, r * FLAT
        self.add(f'<path d="M{a - rx:.1f},{b - h:.1f} V{b:.1f} A{rx:.1f},{ry:.1f} 0 0 0 {a + rx:.1f},{b:.1f} '
                 f'V{b - h:.1f}Z" fill="{dark(color, .2)}"/>')
        self.add(f'<path d="M{a + rx * .15:.1f},{b + ry * .98 - h:.1f} V{b + ry * .98:.1f} '
                 f'A{rx:.1f},{ry:.1f} 0 0 0 {a + rx:.1f},{b:.1f} V{b - h:.1f}Z" fill="{dark(color, .42)}"/>')
        return self.add(f'<ellipse cx="{a:.1f}" cy="{b - h:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                        f'fill="{top or light(color, .08)}"/>')

    def disc(self, x, y, z, r, color, extra=""):
        """A flat circle on the ground."""
        a, b = self.at(x, y, z)
        return self.add(f'<ellipse cx="{a:.1f}" cy="{b:.1f}" rx="{r * WIDE:.1f}" ry="{r * FLAT:.1f}" '
                        f'fill="{color}" {extra}/>')

    def shadow(self, x, y, w, d, length=60):
        """The shadow of a box, on the ground to its right."""
        q, s = self.at, length * .15
        ps = [q(x + w, y), q(x + w + length, y + s), q(x + w + length, y + d + s), q(x + w, y + d)]
        return self.add(polygon(ps, SHADOW, 'opacity=".28"'))

    def text(self, x, y, z, words, size, color=INK, face="left", id=None):
        """Text that lies on a wall. The point is the middle of its base line.

        A sign is a part of the picture, and it is small in a wide shot. The layout check
        does not read it. Say the same words in a label, a paper, or the narration.
        """
        a, b = self.at(x, y, z)
        skew = SIN if face == "left" else -SIN
        name = f' id="{id}"' if id else ""
        return self.add(f'<text{name} transform="matrix({COS:.4f} {skew} 0 1 {a:.1f} {b:.1f})" '
                        'text-anchor="middle" data-layout-ignore '
                        f'font-size="{size}" font-weight="700" fill="{color}">{escape(words)}</text>')

    # ---- ready parts

    def windows(self, x, y, z, columns, rows, color=GLOW, size=(18, 24), gap=(16, 18), face="left"):
        """A grid of windows on a wall."""
        w, h = size
        for row in range(rows):
            for column in range(columns):
                step, up = column * (w + gap[0]), z + row * (h + gap[1])
                if face == "left":
                    self.left(x + step, y, up, w, h, color)
                else:
                    self.right(x, y - step, up, w, h, color)
        return self

    def house(self, w=150, d=120, h=80, wall=CREAM, roof=SLATE, lit=True):
        """A simple building with a roof, a door, and windows. The origin is its middle."""
        x, y = -w / 2, -d / 2
        glass = GLOW if lit else dark(wall, .6)
        self.shadow(x, y, w, d).box(x, y, 0, w, d, h, wall, top=dark(wall, .5))
        self.left(x + w * .42, y + d, 0, w * .17, h * .56, dark(WOOD, .35))
        self.left(x + w * .12, y + d, h * .36, w * .18, h * .3, glass)
        self.left(x + w * .7, y + d, h * .36, w * .18, h * .3, glass)
        self.right(x + w, y + d * .62, h * .36, d * .26, h * .3, dark(glass, .12))
        return self.gable(x, y, h, w, d, h * .62, roof, wall)

    def tree(self, x, y, size=1.0):
        a, b = self.at(x, y)
        k = size
        self.add(f'<ellipse cx="{a:.0f}" cy="{b:.0f}" rx="{24 * k:.0f}" ry="{12 * k:.0f}" fill="{SHADOW}" '
                 f'opacity=".3"/><rect x="{a - 3 * k:.1f}" y="{b - 16 * k:.1f}" width="{6 * k:.1f}" height="{16 * k:.1f}" fill="#4d4a44"/>')
        for half, base, high in ((22, 12, 34), (18, 32, 32), (13, 52, 30)):
            low, tip = b - base * k, b - (base + high) * k
            self.add(f'<path d="M{a - half * k:.1f},{low:.1f} Q{a:.1f},{low + 9 * k:.1f} {a + half * k:.1f},{low:.1f} '
                     f'L{a:.1f},{tip:.1f}Z" fill="#2f626a"/>'
                     f'<path d="M{a:.1f},{low + 4.5 * k:.1f} Q{a + half * .5 * k:.1f},{low + 5 * k:.1f} '
                     f'{a + half * k:.1f},{low:.1f} L{a:.1f},{tip:.1f}Z" fill="#214a53"/>')
        return self

    def lamp(self, x, y, h=92):
        """A street lamp with a pool of light."""
        a, b = self.at(x, y)
        return self.add(
            f'<ellipse cx="{a:.0f}" cy="{b:.0f}" rx="80" ry="42" fill="url(#pool)"/>'
            f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{a:.1f}" y2="{b - h:.1f}" stroke="#6d8d93" stroke-width="5" '
            f'stroke-linecap="round"/><circle cx="{a:.1f}" cy="{b - h:.1f}" r="26" fill="url(#halo)"/>'
            f'<circle cx="{a:.1f}" cy="{b - h:.1f}" r="8" fill="{GLOW}"/>')

    def stairs(self, x, y, steps=5, w=80, depth=20, rise=14, color=STONE):
        """Stairs that go up from the front (large y) to the back."""
        for i in range(steps):
            self.box(x, y - (i + 1) * depth, 0, w, depth, (i + 1) * rise, color)
        return self


# ---- figures. The origin of each figure is at its feet, in map pixels.

def _figure(inner, mx, my, size, id):
    """The outer group moves. The inner group holds the position, so that keys can move the figure."""
    return group(group(inner, extra=f'transform="translate({mx:.1f},{my:.1f}) scale({size})"'), id)


def person(mx, my, color=PERSON, size=1.0, face=1, id=None):
    """A person who stands. `face` is 1 (looks right) or -1 (looks left)."""
    shade = dark(color, .3)
    return _figure(
        f'<ellipse cx="0" cy="0" rx="24" ry="11" fill="{SHADOW}" opacity=".4"/>'
        '<path d="M-13,-2 L-11,-34 L11,-34 L13,-2 Q7,2 2,-2 L0,-24 L-2,-2 Q-7,2 -13,-2Z" fill="#33505c"/>'
        f'<path d="M-17,-30 Q-20,-70 0,-73 Q20,-70 17,-30 Q0,-24 -17,-30Z" fill="{color}"/>'
        f'<path d="M4,-73 Q20,-70 17,-30 Q12,-28 6,-27 Q10,-50 4,-73Z" fill="{shade}"/>'
        f'<circle cx="{2 * face}" cy="-88" r="15" fill="#e3b48f"/>'
        '<path d="M-15,-86 Q-18,-106 2,-105 Q19,-104 17,-90 Q8,-98 -4,-96 Q-10,-94 -10,-82Z" fill="#3a2a22"/>',
        mx, my, size, id)


def robot(mx, my, id, size=1.0):
    """An AI agent. The group `<id>-on` holds its lights: hide it when no model runs."""
    side = dark(CREAM, .25)
    lights = (
        '<rect x="-21" y="-91" width="42" height="24" rx="11" fill="#1b1533"/>'
        f'<circle cx="-2" cy="-34" r="4.5" fill="{MODEL}"/><circle cx="0" cy="-114" r="5" fill="{MODEL}"/>'
        f'<circle cx="-9" cy="-79" r="5.5" fill="{MODEL}"/><circle cx="9" cy="-79" r="5.5" fill="{MODEL}"/>'
        '<circle cx="0" cy="-79" r="46" fill="url(#modelglow)"/>')
    return _figure(
        f'<ellipse cx="0" cy="0" rx="26" ry="11" fill="{SHADOW}" opacity=".35"/>'
        f'<path d="M-20,-10 Q-24,-52 -14,-56 H14 Q24,-52 20,-10 Q0,-1 -20,-10Z" fill="{CREAM}"/>'
        f'<path d="M6,-56 H14 Q24,-52 20,-10 Q14,-7 8,-6.5 Q13,-30 6,-56Z" fill="{side}"/>'
        f'<circle cx="-2" cy="-34" r="7" fill="{side}"/>'
        f'<line x1="0" y1="-98" x2="0" y2="-112" stroke="{side}" stroke-width="3.5"/>'
        f'<circle cx="0" cy="-114" r="5" fill="{dark(CREAM, .45)}"/>'
        f'<rect x="-27" y="-100" width="54" height="42" rx="16" fill="{CREAM}"/>'
        f'<path d="M12,-100 Q27,-99 27,-84 V-74 Q27,-59 12,-58 Q19,-78 12,-100Z" fill="{side}"/>'
        '<rect x="-21" y="-91" width="42" height="24" rx="11" fill="#1b1533"/>'
        '<path d="M-13,-78 h8 M5,-78 h8" stroke="#574d7d" stroke-width="3" stroke-linecap="round"/>'
        + group(lights, f"{id}-on"), mx, my, size, id)


def document(mx, my, color=NEUTRAL, size=1.0, mark="", id=None):
    """A small sheet of paper that stands up, with an optional mark in its corner."""
    corner = f'<circle cx="15" cy="-15" r="13" fill="{color}"/>' if mark else ""
    letter = (f'<text x="15" y="-8" text-anchor="middle" data-layout-ignore font-size="20" font-weight="750" fill="{INK}">'
              f'{escape(mark)}</text>' if mark else "")
    return _figure(
        '<path d="M-26,-74 H14 L28,-60 V0 H-26Z" fill="#fffaf0"/><path d="M14,-74 V-60 H28Z" fill="#d8cfbb"/>'
        f'<rect x="-26" y="-74" width="7" height="74" fill="{color}"/>'
        '<path d="M-11,-54 H9 M-11,-42 H18 M-11,-30 H14" stroke="#7d8f92" stroke-width="5" stroke-linecap="round"/>'
        + corner + letter, mx, my, size, id)


# ---- limits and numbers as objects

def barrier(mx, my, id, arm=(150, -86), color=BLOCKED, text=""):
    """A road barrier, and a dial on a pole at its left.

    Keys to move it: `<id>-arm` `turn` (0 is closed; the tip must go up),
    `<id>-dial` `draw` (1 is full, 0 is empty), and `<id>-count` `count` (the number).
    `arm` is the way from the post to the tip in map pixels. Put the post on the near
    side of the road, about 100 pixels below its middle, so that the arm goes across.
    The turn point of the arm is `barrier_pivot(mx, my)`.
    """
    dx, dy = arm
    px, py = barrier_pivot(mx, my)
    under = polyline([(mx, my), (mx + dx, my + dy)], SHADOW, 9, 'opacity=".35"')
    post = Drawing(mx, my).disc(0, 0, 0, 26, SHADOW, 'opacity=".35"').box(-14, -14, 0, 28, 28, 62, SLATE).svg()
    bar = (polyline([(px, py), (px + dx, py + dy)], CREAM, 15)
           + polyline([(px, py), (px + dx, py + dy)], color, 15, 'stroke-dasharray="20 26" stroke-linecap="butt"')
           + f'<circle cx="{px:.1f}" cy="{py:.1f}" r="13" fill="{dark(SLATE, .3)}"/>')
    cx, cy = mx - 78, my - 112
    dial = (f'<ellipse cx="{cx}" cy="{my - 6}" rx="24" ry="11" fill="{SHADOW}" opacity=".35"/>'
            f'<rect x="{cx - 5}" y="{cy}" width="10" height="106" fill="{dark(SLATE, .2)}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="58" fill="{INK}" stroke="{SLATE}" stroke-width="4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="{dark(color, .7)}" stroke-width="12"/>'
            f'<circle id="{id}-dial" cx="{cx}" cy="{cy}" r="46" fill="none" stroke="{color}" stroke-width="12" '
            f'pathLength="1" stroke-dasharray="1" stroke-dashoffset="0" transform="rotate(-90 {cx} {cy})"/>'
            f'<text id="{id}-count" x="{cx}" y="{cy + 9}" text-anchor="middle" font-size="26" font-weight="700" '
            f'fill="#f6f0e2">{escape(text)}</text>')
    return group(under + dial + post + group(bar, f"{id}-arm"), id)


def barrier_pivot(mx, my):
    """The point that the arm of a barrier turns around."""
    return mx, my - 52


def cube(mx, my, color, size=52, id=None):
    """One block. The origin is the middle of its base."""
    h = size / 2
    return group(Drawing(mx, my).box(-h, -h, 0, size, size, size * .82, color).svg(), id)


def block_pile(mx, my, colors, id, size=52, high=5):
    """A unit chart: one block is one real unit. Gives the SVG text and the pivots of the blocks.

    `colors` has one colour for each block, so that a block can also show whose unit it is.

    The blocks go up in columns of `high`, and a new column starts to the lower right.
    A gap between two blocks makes them easy to count.
    The ids are `<id>-0`, `<id>-1`, and so on, so that a film can count them.
    """
    svg, pivots = [], []
    for i, color in enumerate(colors):
        column, level = divmod(i, high)
        x, y = project(column * (size + 14), 0, level * (size * .82 + 9))
        svg.append(cube(mx + x, my + y, color, size, f"{id}-{i}"))
        pivots.append((mx + x, my + y))
    return "".join(svg), pivots


# ---- lines on the map

def smooth(ps, closed=False, steps=14):
    """A smooth line through the points (Catmull-Rom)."""
    size, out = len(ps), []

    def curve(a, b, c, d, t):
        return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)

    for i in range(size if closed else size - 1):
        four = [ps[(i + k) % size] if closed else ps[min(max(i + k, 0), size - 1)] for k in (-1, 0, 1, 2)]
        for j in range(steps):
            out.append(tuple(curve(*(p[axis] for p in four), j / steps) for axis in (0, 1)))
    return out if closed else out + [tuple(ps[-1])]


def even(ps, step=8):
    """The same line with one point each `step` pixels, so that a position is a constant speed."""
    out, need = [tuple(ps[0])], step
    for (x1, y1), (x2, y2) in zip(ps, ps[1:]):
        length, at = math.hypot(x2 - x1, y2 - y1), 0
        while length - at >= need:
            at += need
            out.append((x1 + (x2 - x1) * at / length, y1 + (y2 - y1) * at / length))
            need = step
        need -= length - at
    return out


def inside(point, ring):
    """True when the point is in the closed line."""
    x, y = point
    result = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            result = not result
    return result


def _offsets(ps):
    """A function that gives the line moved to its side by a number of ground units."""
    ground, normals = [unproject(*p) for p in ps], []
    for i in range(len(ground)):
        (x1, y1), (x2, y2) = ground[max(i - 1, 0)], ground[min(i + 1, len(ground) - 1)]
        length = math.hypot(x2 - x1, y2 - y1) or 1
        normals.append((-(y2 - y1) / length, (x2 - x1) / length))
    return lambda side: [project(x + a * side, y + b * side) for (x, y), (a, b) in zip(ground, normals)]


def road(ps):
    """A road along map points: a list of layers (edge, kerb, surface, lines).

    `World` draws one layer of all roads before the next layer, so that roads join.
    """
    side = _offsets(ps)
    return [polygon(side(32) + side(-32)[::-1], "#17343d"), polygon(side(28.5) + side(-28.5)[::-1], "#6f8f95"),
            polygon(side(26) + side(-26)[::-1], "#3b5b63"),
            polyline(side(0), "#9fb7b9", 3, 'stroke-dasharray="16 20"')]


def rail(ps):
    """A railway along map points: a list of layers (edge, bed, sleepers, rails)."""
    side = _offsets(ps)
    sleepers = "".join(f'<path d="M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}" stroke="#6b5a48" stroke-width="6"/>'
                       for a, b in list(zip(side(21), side(-21)))[1:-1:2])
    return [polygon(side(34) + side(-34)[::-1], "#17343d"), polygon(side(29) + side(-29)[::-1], "#345058"),
            sleepers, "".join(polyline(side(w), "#c3d2d2", 3.2) for w in (13, -13))]


def bridge(ps, step=9):
    """The deck side and the piers below a road that crosses water."""
    side = _offsets(ps)
    near = [max(a, b, key=lambda p: p[1]) for a, b in zip(side(31), side(-31))]
    low = [(x, y + 15) for x, y in near]
    out = []
    for x, y in near[4::max(1, round(108 / step))]:
        out.append(f'<ellipse cx="{x:.1f}" cy="{y + 54:.1f}" rx="19" ry="8" fill="{SHALLOW}"/>'
                   f'<rect x="{x - 8:.1f}" y="{y + 6:.1f}" width="16" height="48" fill="#2a444d"/>')
    return "".join(out) + polygon(near + low[::-1], "#0f262e") + polyline(near, "#6f8f95", 3)
