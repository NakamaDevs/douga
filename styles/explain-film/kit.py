"""Scene kit for the explain film: the card film, plus balls and sticks."""
import html
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location("card_film_kit", Path(__file__).resolve().parent.parent / "card-film/kit.py")
_card = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_card)

CSS = """
.say{position:absolute;left:72px;right:72px;top:104px;font-size:68px;line-height:1.08;font-weight:700;letter-spacing:-.04em}
.net{position:absolute;left:0;top:0;width:1080px;height:1080px}
.net line{stroke:#b9b8b1;stroke-width:7;stroke-linecap:round}
.net .go{stroke:var(--ink)}
.ball{position:absolute;width:148px;height:148px;border-radius:50%;background:#fff;border:5px solid #b9b8b1;display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:700;letter-spacing:-.04em}
.name{position:absolute;width:290px;text-align:center;font-size:32px;line-height:1.15;font-weight:700;letter-spacing:-.025em}
.run{position:absolute;left:-20px;top:-20px;width:40px;height:40px;border-radius:50%;background:var(--blue)}
.list{position:absolute;left:72px;right:72px;top:330px;display:flex;flex-direction:column;gap:30px}
.list div{display:flex;gap:28px;align-items:flex-start;font-size:50px;line-height:1.15;font-weight:700;letter-spacing:-.035em}
.list i{flex:none;display:block;width:44px;height:44px;border-radius:50%;margin-top:6px}
.card .tt{overflow-wrap:anywhere}
"""


def read_time(text, least=1.8):
    """Seconds that a person needs for a text on the screen."""
    return max(least, round(0.9 + 0.3 * len(str(text).split()), 1))


class ExplainFilm(_card.Film):
    css = _card.CSS + CSS

    def fit(self, text, size, wide):
        """Make a long line smaller, so that it stays in the 936 px of the frame."""
        need = sum(.74 if c.isupper() or c in "mwMW" else .56 for c in html.unescape(text)) * size
        return text if need <= wide else f'<span style="font-size:{int(size * wide / need)}px;white-space:nowrap">{text}</span>'

    def logo(self, name, *args, **kw):
        super().logo(self.fit(name, 220, 960), *args, **kw)

    def big(self, a, b, **kw):
        super().big(self.fit(a, 128, 960), self.fit(b, 128, 960), **kw)

    def list(self, title, lines, color):
        """A title and up to four short lines, each with a ball."""
        head, js = self.top(title)
        rows, t = "", 0.7
        for k, line in enumerate(lines):
            rows += f'<div id="@l{k}"><i style="background:{color}"></i><span>{line}</span></div>'
            js += f'up("#@l{k}",T+{t:.2f});'
            t += read_time(line)
        self.scene(round(t + 0.8, 1), f'{head}<div class="list">{rows}</div>', js)

    def flow(self, title, nodes, beats, color):
        """nodes: (id, mark, label). beats: (from, to, text). One ball moves in each beat."""
        cols = 2 if len(nodes) in (2, 4) else 3
        rows = math.ceil(len(nodes) / cols)
        dx, at = 936 / cols, {}
        for i, (key, _, _) in enumerate(nodes):
            row, col = divmod(i, cols)
            col = cols - 1 - col if row % 2 else col
            at[key] = (72 + dx * (col + .5), (620 if rows == 1 else 420) + row * 360)
        out, js, lines = "", "", ""
        for i, (key, mark, label) in enumerate(nodes):
            x, y = at[key]
            out += f'<div class="ball" id="@n{i}" style="left:{x-74:.0f}px;top:{y-74:.0f}px">{mark}</div><div class="name" id="@m{i}" style="left:{x-145:.0f}px;top:{y+88:.0f}px">{label}</div>'
            js += f'tl.fromTo("#@n{i}",{{scale:0}},{{scale:1,duration:.45,ease:"back.out(1.7)"}},T+{.3+i*.12:.2f});tl.fromTo("#@m{i}",{{opacity:0}},{{opacity:1,duration:.3}},T+{.45+i*.12:.2f});'
        order = [key for key, _, _ in nodes]
        t = max(read_time(title), 1 + len(nodes) * .12)
        js += f'up("#@t",T+.1);tl.to("#@t",{{opacity:0,duration:.2}},T+{t:.2f});'
        out += f'<div class="say" id="@t">{title}</div>'
        light = f'{{backgroundColor:"{color}",borderColor:"{color}",color:"#fff",duration:.25}}'
        js += f'tl.to("#@n{order.index(beats[0][0])}",{light},T+{t:.2f});'
        for k, (a, b, text) in enumerate(beats):
            (x1, y1), (x2, y2) = at[a], at[b]
            d = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            # A stick that leaves downward starts below the label of its ball.
            s, e = 92 if uy < .3 else 176, 92 if uy > -.3 else 176
            p, q = (x1 + ux * s, y1 + uy * s), (x2 - ux * e, y2 - uy * e)
            pos = f'x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}"'
            long = math.hypot(q[0] - p[0], q[1] - p[1])
            lines += f'<line id="@e{k}" {pos}/><line class="go" id="@g{k}" {pos} stroke-dasharray="{long:.0f} {long + 40:.0f}"/>'
            out += f'<div class="say" id="@s{k}">{text}</div><div class="run" id="@r{k}"></div>'
            stay = read_time(text, 2.2)
            js += f'tl.fromTo("#@e{k}",{{opacity:0}},{{opacity:1,duration:.3}},T+{.6+len(nodes)*.12:.2f});'
            js += f'up("#@s{k}",T+{t+.2:.2f});tl.fromTo("#@g{k}",{{strokeDashoffset:{long:.0f},opacity:0}},{{strokeDashoffset:0,opacity:1,duration:.8,ease:"power2.inOut"}},T+{t+.5:.2f});'
            js += f'tl.fromTo("#@r{k}",{{x:{p[0]:.0f},y:{p[1]:.0f},opacity:0}},{{x:{q[0]:.0f},y:{q[1]:.0f},opacity:1,duration:.8,ease:"power2.inOut"}},T+{t+.5:.2f});tl.to("#@r{k}",{{opacity:0,duration:.15}},T+{t+1.3:.2f});'
            js += f'tl.to("#@n{order.index(b)}",{light},T+{t+1.25:.2f});'
            t += stay + .2
            if k < len(beats) - 1:
                js += f'tl.to("#@s{k}",{{opacity:0,duration:.18}},T+{t:.2f});'
        self.scene(round(t + 1, 1), f'<svg class="net" viewBox="0 0 1080 1080">{lines}</svg>{out}', js)
