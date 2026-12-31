"""Scene kit for the card film: square, large type, drawn cards, no sound.

Each method of `Film` adds one scene and its animation. `write` makes a
HyperFrames project folder. See demo.py for an example and STYLE.md for the
rules of the look.
"""
import json, pathlib
HERE = pathlib.Path(__file__).parent
CSS = (HERE/"base.css").read_text()
HYPERFRAMES = {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}
CSS += """
.pill{position:absolute;left:72px;top:32px;font-size:28px;font-weight:700;letter-spacing:-.015em;color:#fff;border-radius:22px;padding:7px 20px}
.stack{position:absolute;left:72px;right:72px;top:350px;display:flex;flex-direction:column;gap:22px}
.stack .card{position:relative;left:0;right:0;top:0;padding:28px 38px;display:flex;align-items:center;justify-content:space-between;gap:24px}
.stack .tt{font-size:38px}.stack .mt{font-size:30px;margin-top:8px}
.tag{flex:none;font-size:28px;font-weight:700;border-radius:20px;padding:10px 20px;background:#eceae5;color:var(--ink)}
.tag.g{background:var(--green);color:#fff}.tag.b{background:var(--blue);color:#fff}.tag.a{background:#fff6df;color:#7a3b00}
.hd{font-size:32px;font-weight:700;color:var(--mut);letter-spacing:-.02em}
h1.top{top:112px}
.stack,.card:not(.stack .card){margin-top:10px}
.wide{white-space:normal;line-height:1.25}
.sub.s{font-size:48px;line-height:1.25}
.ck path{fill:none}.big.m{font-size:128px;line-height:1.06}
"""
CK = '<svg class="ck" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5"/></svg>'
class Film:
    css = CSS  # a style that extends this kit adds its own rules
    def __init__(s, name, pill, color, lang="en", retime=None):
        s.lang = lang
        s.retime = retime or {}  # scene id -> more seconds; the scene holds its last picture (see skills/douga-voice)
        s.name, s.pill, s.color, s.t, s.n, s.html, s.js, s.starts = name, pill, color, 0.0, 0, [], [], []
    def scene(s, dur, html, js, last=False):
        s.n += 1; i, T = s.n, round(s.t, 2)
        f = lambda x: x.replace("@", f"k{i}")
        dur = round(dur + s.retime.get(f"s{i}", 0), 2)
        s.html.append(f'<section class="clip" id="s{i}" data-start="{T}" data-duration="{dur}" data-track-index="1"><div class="in" id="in{i}">{f(html)}</div></section>')
        s.js.append("{const T=%s;%s%s}" % (T, f(js), "" if last else f'out("#in{i}",T+{dur-.3:.2f});'))
        s.starts.append(T); s.t += dur
    def top(s, a, b=""):
        return f'<h1 class="top"><span id="@a">{a}</span>' + (f'<span id="@b" style="color:var(--blue)">{b}</span>' if b else "") + "</h1>", 'up("#@a",T+.1);' + ('up("#@b",T+1.2);' if b else "")
    def hook(s, a, b, labels, dur=4.6):
        h, j = s.top(a, b)
        w = "".join(f'<div class="win" id="@w{k}" style="left:{x}px;top:{y}px"><div class="bar"><b></b><b></b><b></b><span>{l}</span></div>' + "".join(f'<div class="ln" style="width:{p}%"></div>' for p in (80-k*7, 48+k*6, 66)) + "</div>" for k, (l, (x, y)) in enumerate(zip(labels, [(60,30),(550,0),(300,150),(80,300),(570,290)])))
        j += "".join(f'tl.fromTo("#@w{k}",{{y:420,opacity:0,rotation:0}},{{y:0,opacity:1,rotation:{[-5,4,-2,3,-4][k]},duration:.7,ease:"back.out(1.3)"}},T+{.45+k*.16:.2f});' for k in range(len(labels)))
        s.scene(dur, h+f'<div class="stage">{w}</div>', j)
    def logo(s, name, sub, url="", dur=3.4, last=False):
        s.scene(dur, f'<div class="mid"><div class="logo" id="@a">{name}</div><p class="sub s" id="@b">{sub}</p>' + (f'<p class="url" id="@c">{url}</p>' if url else "") + "</div>",
          'tl.fromTo("#@a",{scale:.7,opacity:0},{scale:1,opacity:1,duration:.6,ease:"back.out(1.6)",transformOrigin:"0% 60%"},T+.1);up("#@b",T+.55);' + ('up("#@c",T+.9);' if url else ""), last)
    def big(s, a, b, dur=3.2):
        s.scene(dur, f'<div class="mid big m"><div id="@a">{a}</div><div id="@b">{b}</div></div>',
          'tl.fromTo("#@a",{x:-260,opacity:0},{x:0,opacity:1,duration:.55,ease:"expo.out"},T+.1);tl.fromTo("#@b",{x:260,opacity:0},{x:0,opacity:1,duration:.55,ease:"expo.out"},T+.6);')
    def idea(s, title, label, text, btn, dur=5.8):
        h, j = s.top(title); st = 2.6/len(text)
        chars = " ".join('<span style="display:inline-block;white-space:nowrap">' + "".join(f'<span class="ch">{c}</span>' for c in w) + "</span>" for w in text.split(" "))
        h += f'<div class="card" id="@c"><div class="lab">{label}</div><div class="box wide">{chars}</div><div class="btn" id="@d">{btn}</div></div>'
        j += f'tl.fromTo("#@c",{{x:320,opacity:0}},{{x:0,opacity:1,duration:.6,ease:"expo.out"}},T+.3);tl.fromTo("#in{s.n+1} .ch",{{opacity:0}},{{opacity:1,duration:.01,stagger:{st:.4f}}},T+1);tl.to("#@d",{{scale:.93,duration:.12}},T+4).to("#@d",{{scale:1,backgroundColor:"#1d5fe0",duration:.3,ease:"back.out(3)"}},T+4.12);'
        s.scene(dur, h, j)
    def cards(s, title, items, dur=5.4, sub="", gap=.45):
        """items: (title, detail, tag, tag class, tag after or None)"""
        h, j = s.top(title, sub); h += '<div class="stack">'
        for k, it in enumerate(items):
            tt, mt, tag, cl = it[:4]; after = it[4] if len(it) > 4 else None
            t2 = f'<span class="tag g" id="@y{k}" style="position:absolute;right:38px">{after}</span>' if after else ""
            h += f'<div class="card" id="@i{k}"><div><div class="tt">{tt}</div>' + (f'<div class="mt">{mt}</div>' if mt else "") + "</div>" + (f'<span class="tag {cl}" id="@x{k}">{tag}</span>' if tag else "") + t2 + "</div>"
            j += f'tl.fromTo("#@i{k}",{{scale:.86,opacity:0}},{{scale:1,opacity:1,duration:.5,ease:"back.out(1.7)"}},T+{(1.5 if sub else .45)+k*gap:.2f});'
            if after:
                a = dur-2.9+k*.55
                j += f'tl.to("#@x{k}",{{opacity:0,duration:.15}},T+{a:.2f});tl.fromTo("#@y{k}",{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.35,ease:"back.out(2.4)"}},T+{a+.05:.2f});'
        s.scene(dur, h+"</div>", j)
    def steps(s, title, state, items, start=4, dur=6.4, work="works"):
        h, j = s.top(title)
        h += f'<div class="card" id="@c"><div class="row"><span class="spin" id="@s"></span><span class="wk">{work}</span><span>{state}</span></div><div class="pb"><div id="@f" style="width:100%;height:16px;border-radius:8px;background:var(--ink);transform-origin:0 50%"></div></div><div class="grid">' + "".join(f'<div class="st" id="@q{k}"><span class="ring"></span>{CK}<span>{x}</span></div>' for k, x in enumerate(items)) + "</div></div>"
        j += f'tl.fromTo("#@c",{{y:260,opacity:0}},{{y:0,opacity:1,duration:.6,ease:"expo.out"}},T+.3);tl.fromTo("#@s",{{rotation:0}},{{rotation:{int(dur*320)},duration:{dur-.4},ease:"none"}},T+.2);tl.fromTo("#@f",{{scaleX:.25}},{{scaleX:1,duration:{dur-2.4:.1f},ease:"none"}},T+1.2);'
        for k in range(len(items)):
            a = .5 if k < start else 1.2+(k-start+1)*(dur-2.6)/(len(items)-start)
            j += f'tl.fromTo("#@q{k} .ck",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.35,ease:"back.out(2.4)"}},T+{a:.2f});tl.to("#@q{k} .ring",{{opacity:0,duration:.15}},T+{a:.2f});'
        s.scene(dur, h, j)
    def ask(s, title, head, q, rec, other, dur=5.6, rtag="Recommended"):
        h, j = s.top(title)
        h += f'<div class="card ask" id="@c"><div class="ah">{head}</div><div class="ab"><div class="q">{q}</div><div class="op rec" id="@r"><div><div class="tt">{rec[0]} <em>{rtag}</em></div><div class="mt">{rec[1]}</div></div><svg class="ck2" id="@k" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5"/></svg></div><div class="op" id="@o"><div><div class="tt">{other[0]}</div><div class="mt">{other[1]}</div></div></div></div></div>'
        a = dur-2
        j += f'tl.fromTo("#@c",{{scale:.9,opacity:0}},{{scale:1,opacity:1,duration:.5,ease:"back.out(1.5)"}},T+.35);tl.to("#@r",{{scale:.97,duration:.12}},T+{a:.2f}).to("#@r",{{scale:1,duration:.3,ease:"back.out(3)"}},T+{a+.12:.2f});tl.fromTo("#@k",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.4,ease:"back.out(2.4)"}},T+{a+.1:.2f});tl.to("#@o",{{opacity:.35,duration:.3}},T+{a+.15:.2f});'
        s.scene(dur, h, j)
    def write(s, folder):
        D = round(s.t, 2); N = 20
        ticks = "".join(f'<i id="t{n}"></i>' for n in range(1, N+1))
        lit = "".join(f'lit({n},{D*n/(N+1):.2f},"{s.color}");' for n in range(1, N+1))
        body = f'''<!doctype html><html lang="{s.lang}"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1080"/><title>{s.name}</title>
<script src="assets/gsap.min.js"></script>
<style>{s.css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1080">
<div id="ground"></div>
{chr(10).join(s.html)}
<div class="clip" id="track" data-start="0" data-duration="{D}" data-track-index="2"><div class="pill" style="background:{s.color}">{s.pill}</div><div id="ticks">{ticks}</div></div>
</div><script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
const up=(s,t,d=.5)=>tl.fromTo(s,{{y:70,opacity:0}},{{y:0,opacity:1,duration:d,ease:"power4.out"}},t);
const out=(s,t)=>tl.to(s,{{opacity:0,y:-40,duration:.28,ease:"power2.in"}},t);
const lit=(n,t,c)=>tl.to("#t"+n,{{backgroundColor:c,duration:.25}},t);
{chr(10).join(s.js)}
{lit}
window.__timelines["main"]=tl;
</script></body></html>'''
        d = pathlib.Path(folder); d.mkdir(parents=True, exist_ok=True)
        (d/"index.html").write_text(body)
        (d/"hyperframes.json").write_text(json.dumps(HYPERFRAMES, indent=2) + "\n")
        (d/"meta.json").write_text(json.dumps({"id": d.name, "name": s.name}))
        print(d.name, D, "s", s.n, "scenes"); return s.starts
