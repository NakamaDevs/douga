"""Writes wide/index.html and square/index.html from capture/states.json.

Run `python3 build.py`. Then `python3 scripts/setup.py` (repository root)
copies the captures, the fonts, and GSAP into each `assets` folder.

The captures come from `mise run extension:video-states` in NakamaDevs/atode.
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).parent
CAPTURE = HERE / "capture"
STATES = json.loads((CAPTURE / "states.json").read_text())
TABS, BOXES, NAME = STATES["tabs"], STATES["boxes"], STATES["session"]
POPUP_W, POPUP_H = STATES["popup"]
TOTAL = 19.5
S1, S2, S3, S4, S5 = 0.0, 3.0, 7.0, 11.4, 15.9
HUES = ["#8c54c3", "#2482b7", "#bc6b16", "#248369", "#bc5071", "#568b38", "#616acc", "#a1694a"]

LAYOUTS = {
    "wide": dict(
        w=1920, h=1080, cols=4, card=(410, 200), gap=(28, 26), grid=(98, 330), title=27, host=22,
        tile=52, h1=150, h1_at=(110, 92, 1700), side=132, side_at=(110, 330, 700),
        frame=(880, 90, 930, 900), name_zoom=1.2, list_top=127, web=("web-wide", 110, 290, 1700, 958),
        web_h1=(110, 78, 1700), logo=230, sub=64, url=44, end_top=330, icon=210, cursor=62,
    ),
    "square": dict(
        w=1080, h=1080, cols=2, card=(456, 116), gap=(24, 14), grid=(72, 252), title=25, host=20,
        tile=48, h1=112, h1_at=(72, 72, 936), side=112, side_at=(72, 72, 936),
        frame=(72, 270, 936, 738), name_zoom=1.35, list_top=174, web=("web-square", 72, 270, 936, 811),
        web_h1=(72, 72, 936), logo=190, sub=58, url=38, end_top=330, icon=170, cursor=60,
    ),
}


def camera(frame, focus, zoom):
    """The x, y, and scale that put `focus` (CSS px) in the middle of the
    frame, with no empty edge."""
    _, _, fw, fh = frame
    base = fw / POPUP_W
    k = base * zoom
    cx, cy = focus[0] + focus[2] / 2, focus[1] + focus[3] / 2
    x = min(0, max(fw - POPUP_W * k, fw / 2 - cx * k))
    y = min(0, max(fh - POPUP_H * k, fh / 2 - cy * k))
    return dict(x=round(x, 2), y=round(y, 2), scale=zoom)


def point(frame, cam, box, dx=0.5, dy=0.62):
    """Where the point (dx, dy) of `box` is on the screen under `cam`."""
    k = frame[2] / POPUP_W * cam["scale"]
    return (
        round(frame[0] + cam["x"] + (box[0] + box[2] * dx) * k, 1),
        round(frame[1] + cam["y"] + (box[1] + box[3] * dy) * k, 1),
    )


def cards(prefix, g):
    out = []
    for i, tab in enumerate(TABS):
        x = g["grid"][0] + (i % g["cols"]) * (g["card"][0] + g["gap"][0])
        y = g["grid"][1] + (i // g["cols"]) * (g["card"][1] + g["gap"][1])
        hue = HUES[sum(map(ord, tab["host"])) % len(HUES)]
        out.append(
            f'<div class="card" id="{prefix}{i}" style="left:{x}px;top:{y}px">'
            f'<div class="tile" style="color:{hue};background:color-mix(in srgb,{hue} 14%,#fff)">{tab["host"][0].upper()}</div>'
            f'<div class="words"><div class="title">{html.escape(tab["title"])}</div>'
            f'<div class="host">{html.escape(tab["host"])}</div></div></div>'
        )
    return "".join(out)


def page(kind):
    g = LAYOUTS[kind]
    fx, fy, fw, fh = g["frame"]
    n = len(NAME)
    typed = [f"popup-name-{i:02d}" for i in range(n + 1)]
    popup_h = round(fw * POPUP_H / POPUP_W, 2)

    def shot(name, ident):
        return f'<img class="state" id="{ident}" src="assets/{name}.png" alt="">'

    save_states = "".join(shot(name, f"n{i}") for i, name in enumerate(typed)) + shot("popup-save-hover", "nh")
    open_states = shot("popup-sessions", "o0") + shot("popup-open-hover", "o1")

    whole = dict(x=0, y=0, scale=1)
    name_box, save_box, open_box = BOXES["name"], BOXES["saveTabs"], BOXES["openTabs"]
    # The left part of the field holds the typed name.
    name_cam = camera(g["frame"], [name_box[0], name_box[1], name_box[2] * 0.7, name_box[3]], g["name_zoom"])
    save_cam = camera(g["frame"], save_box, 1)  # the whole name and the button
    # The top edge falls between two controls, so the frame cuts none.
    list_cam = dict(x=0, y=round(-g["list_top"] * fw / POPUP_W, 2), scale=1)
    # The left edge falls between the icon and the name of the session, and the
    # top edge falls below the heading, so the frame cuts no word.
    k = fw / POPUP_W * 1.18
    open_cam = dict(x=round(fw - POPUP_W * k, 2), y=round(-252 * k, 2), scale=1.18) if kind == "square" else list_cam
    save_at, open_at = point(g["frame"], save_cam, save_box), point(g["frame"], open_cam, open_box)
    rest = (round(fx + fw * 0.62), round(g["h"] + 80))
    web, wx, wy, ww, wh = g["web"]

    def at(pos, size):
        return f"left:{pos[0]}px;top:{pos[1]}px;width:{pos[2]}px;font-size:{size}px"

    css = f"""
@font-face{{font-family:"Inter";font-weight:500;src:url("assets/Inter-Medium.ttf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("assets/Inter-SemiBold.ttf")}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{g['w']}px;height:{g['h']}px;overflow:hidden;background:#e9edf1;font-family:"Inter",sans-serif;color:#09090b}}
#root{{position:relative;width:{g['w']}px;height:{g['h']}px;overflow:hidden}}
#ground{{position:absolute;inset:0;background:#e9edf1}}
.clip,.in{{position:absolute;inset:0}}
h1{{position:absolute;font-weight:600;letter-spacing:-.045em;line-height:1.02}}
.accent{{color:#006b82}}
.card{{position:absolute;width:{g['card'][0]}px;height:{g['card'][1]}px;display:flex;align-items:center;gap:20px;padding:0 24px;border-radius:24px;background:#fff;box-shadow:0 10px 28px rgb(9 9 11 / 9%)}}
.tile{{flex:none;display:flex;align-items:center;justify-content:center;width:{g['tile']}px;height:{g['tile']}px;border-radius:15px;font-size:{round(g['tile']*.46)}px;font-weight:600}}
.words{{min-width:0}}
.title{{font-size:{g['title']}px;font-weight:600;line-height:1.22;letter-spacing:-.015em}}
.host{{margin-top:6px;font-size:{g['host']}px;font-weight:500;color:#59636f}}
.frame{{position:absolute;left:{fx}px;top:{fy}px;width:{fw}px;height:{fh}px;overflow:hidden;border-radius:34px;background:#fff;box-shadow:0 30px 80px rgb(9 9 11 / 20%)}}
.cam{{position:absolute;left:0;top:0;width:{fw}px;height:{popup_h}px;transform-origin:0 0}}
.state{{position:absolute;left:0;top:0;width:{fw}px;height:{popup_h}px;display:block}}
.web{{position:absolute;left:{wx}px;top:{wy}px;width:{ww}px;height:{wh}px;overflow:hidden;border-radius:30px 30px 0 0;background:#fff;box-shadow:0 30px 80px rgb(9 9 11 / 20%)}}
.web img{{display:block;width:{ww}px;height:auto}}
.cursor{{position:absolute;left:0;top:0;width:{g['cursor']}px;height:{g['cursor']}px}}
.cursor svg{{display:block;width:100%;height:100%;filter:drop-shadow(0 4px 8px rgb(9 9 11 / 35%))}}
.ring{{position:absolute;width:120px;height:120px;border:6px solid #006b82;border-radius:50%}}
.end{{position:absolute;left:0;top:{g['end_top']}px;width:100%;text-align:center}}
.lock{{display:flex;align-items:center;justify-content:center;gap:{round(g['icon']*.2)}px}}
.lock img{{display:block;width:{g['icon']}px;height:{g['icon']}px}}
.logo{{font-size:{g['logo']}px;font-weight:600;letter-spacing:-.055em;line-height:1}}
.sub{{margin-top:36px;font-size:{g['sub']}px;font-weight:500;letter-spacing:-.025em}}
.url{{margin-top:22px;font-size:{g['url']}px;font-weight:500;color:#006b82;letter-spacing:-.01em}}
"""
    arrow = '<svg viewBox="0 0 24 24"><path d="M3 2l7.2 18.6 2.7-7.7 7.7-2.7z" fill="#09090b" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>'

    def ring(ident, pos):
        return f'<div class="ring" id="{ident}" style="left:{pos[0]-60}px;top:{pos[1]-60}px"></div>'

    def scene(ident, start, end, inner, track=1):
        return (f'<section class="clip" id="{ident}" data-start="{start}" data-duration="{round(end-start,3)}" '
                f'data-track-index="{track}"><div class="in" id="in-{ident}">{inner}</div></section>\n')

    # The side text leaves in the wide layout, so the top text takes its place.
    again = "" if kind == "square" else f'<h1 id="k2" style="{at(g["h1_at"], g["h1"])}">Open them again.</h1>'
    body = (
        scene("s1", S1, S2, f'<h1 id="a" style="{at(g["h1_at"], g["h1"])}">Too many tabs?</h1>' + cards("c", g))
        + scene("s2", S2, S3, f'<h1 id="b" style="{at(g["side_at"], g["side"])}">Save them all.</h1>'
                f'<div class="frame" id="f2"><div class="cam" id="cam2">{save_states}</div></div>'
                + ring("r2", save_at) + f'<div class="cursor" id="u2">{arrow}</div>')
        + scene("s3", S3, S4, f'<h1 id="d1" style="{at(g["web_h1"], g["h1"])}">The tabs close.</h1>'
                f'<h1 id="d2" class="accent" style="{at(g["web_h1"], g["h1"])}">The links stay.</h1>' + cards("e", g)
                + f'<div class="web" id="w3"><img src="assets/{web}.png" alt=""></div>')
        + scene("s4", S4, S5, f'<h1 id="k" style="{at(g["side_at"], g["side"])}">Open them again.</h1>'
                f'<div class="frame" id="f4"><div class="cam" id="cam4">{open_states}</div></div>'
                + ring("r4", open_at) + f'<div class="cursor" id="u4">{arrow}</div>' + again + cards("p", g))
        + scene("s5", S5, TOTAL, '<div class="end"><div class="lock" id="l1"><img src="assets/atode-128.png" alt="">'
                '<div class="logo">Atode</div></div><p class="sub" id="l2">Read it later</p>'
                '<p class="url" id="l3">nakamadevs.com/projects/atode</p></div>')
    )

    j = json.dumps
    type_at, type_step = S2 + 0.95, 0.052
    js = f"""
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
const up=(s,t,d=.5)=>tl.fromTo(s,{{y:70,opacity:0}},{{y:0,opacity:1,duration:d,ease:"power4.out"}},t);
const out=(s,t)=>tl.to(s,{{opacity:0,y:-40,duration:.25,ease:"power2.in"}},t);
const rise=(s,t)=>tl.fromTo(s,{{y:{g['h']},opacity:1}},{{y:0,opacity:1,duration:.7,ease:"expo.out"}},t);
const move=(s,p,t,d=.55)=>tl.to(s,{{x:p[0],y:p[1],duration:d,ease:"power3.inOut"}},t);
const press=(s,r,t)=>{{tl.to(s,{{scale:.82,duration:.09,ease:"power2.in"}},t).to(s,{{scale:1,duration:.28,ease:"back.out(3)"}},t+.09);
tl.fromTo(r,{{scale:.2,opacity:0}},{{scale:.35,opacity:.9,duration:.06,ease:"none"}},t+.05).to(r,{{scale:1.5,opacity:0,duration:.45,ease:"power2.out"}},t+.11);}};
// 1: the cards arrive in a cascade.
up("#a",{S1+.1});
for(let i=0;i<{len(TABS)};i++)tl.fromTo("#c"+i,{{y:60,scale:.8,opacity:0}},{{y:0,scale:1,opacity:1,duration:.45,ease:"back.out(1.5)"}},.45+i*.085);
out("#in-s1",{S2-.25});
// 2: the popup, a typed name, one click.
up("#b",{S2+.05});rise("#f2",{S2+.05});
tl.fromTo("#cam2",{j(whole)},{{...{j(name_cam)},duration:.6,ease:"power3.inOut"}},{S2+.5});
for(let i=1;i<={n};i++)tl.fromTo("#n"+i,{{opacity:0}},{{opacity:1,duration:.001,ease:"none"}},{type_at}+(i-1)*{type_step});
tl.fromTo("#nh",{{opacity:0}},{{opacity:1,duration:.001,ease:"none"}},{S2+2.68});
tl.to("#cam2",{{...{j(save_cam)},duration:.5,ease:"power3.inOut"}},{S2+2.1});
tl.fromTo("#u2",{{x:{rest[0]},y:{rest[1]},scale:1}},{{x:{save_at[0]},y:{save_at[1]},duration:.65,ease:"power3.inOut"}},{S2+2.1});
press("#u2","#r2",{S2+3.0});
out("#in-s2",{S3-.25});
// 3: the cards leave, and the web app rises.
up("#d1",{S3+.05},.4);
for(let i=0;i<{len(TABS)};i++){{tl.fromTo("#e"+i,{{opacity:0}},{{opacity:1,duration:.2,ease:"none"}},{S3+.05});
tl.to("#e"+i,{{scale:.3,opacity:0,duration:.32,ease:"back.in(1.6)"}},{S3+.75}+i*.055);}}
out("#d1",{S3+1.75});up("#d2",{S3+2.0},.45);rise("#w3",{S3+1.75});
out("#in-s3",{S4-.25});
// 4: one click, and the cards return.
up("#k",{S4+.05});rise("#f4",{S4+.05});
tl.fromTo("#cam4",{j(list_cam)},{{...{j(open_cam)},duration:.6,ease:"power3.inOut"}},{S4+.75});
tl.fromTo("#u4",{{x:{rest[0]},y:{rest[1]},scale:1}},{{x:{open_at[0]},y:{open_at[1]},duration:.7,ease:"power3.inOut"}},{S4+.75});
tl.fromTo("#o1",{{opacity:0}},{{opacity:1,duration:.001,ease:"none"}},{S4+1.4});
press("#u4","#r4",{S4+1.75});
tl.to(["#f4","#u4"],{{opacity:0,duration:.25,ease:"power2.in"}},{S4+2.25});
{'' if kind == 'square' else f'tl.to("#k",{{opacity:0,duration:.2,ease:"power2.in"}},{S4+2.25});up("#k2",{S4+2.5},.4);'}
for(let i=0;i<{len(TABS)};i++)tl.fromTo("#p"+i,{{y:50,scale:.6,opacity:0}},{{y:0,scale:1,opacity:1,duration:.4,ease:"back.out(1.5)"}},{S4+2.4}+i*.045);
out("#in-s4",{S5-.25});
// 5: the end card.
tl.fromTo("#l1",{{y:90,opacity:0}},{{y:0,opacity:1,duration:.6,ease:"expo.out"}},{S5+.05});up("#l2",{S5+.4});up("#l3",{S5+.65});
window.__timelines["main"]=tl;
"""
    doc = (
        f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width={g["w"]}, height={g["h"]}">'
        f'<title>Atode</title><script src="assets/gsap.min.js"></script><style>{css}</style></head><body>\n'
        f'<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{g["w"]}" data-height="{g["h"]}">\n'
        f'<div id="ground"></div>\n{body}</div><script>{js}</script></body></html>\n'
    )
    folder = HERE / kind
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(doc)
    (folder / "meta.json").write_text(json.dumps({"id": f"atode-extension-{kind}", "name": f"atode-extension-{kind}"}, indent=2) + "\n")
    print(folder / "index.html")


if __name__ == "__main__":
    for kind in LAYOUTS:
        page(kind)
