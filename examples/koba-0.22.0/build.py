"""Writes index.html. The look comes from the Koba 0.20.1 example.

Run `python3 build.py`.
"""
from pathlib import Path

HERE = Path(__file__).parent
src = (HERE.parent / "koba-0.20.1" / "index.html").read_text()
css=src[src.index('<style>')+7:src.index('</style>')]
css+='''
.tab{display:flex;align-items:center;gap:20px;background:#1b1b1f;color:#f3f2ee;border-radius:22px;padding:26px 32px;font-size:36px;letter-spacing:-.02em;position:absolute;left:72px;right:72px;height:96px}
.tab .n{color:#a9a9b3;width:250px;margin-left:auto;text-align:right;font-size:30px}.tab .dot{display:block;width:22px;height:22px;border-radius:50%;background:#5fd6a8}
.line{position:absolute;left:72px;right:72px;height:150px;background:#fff;border:3px solid var(--line);border-radius:30px;padding:0 40px;display:flex;align-items:center;gap:28px;font-size:44px;font-weight:700;letter-spacing:-.03em}
.line svg{width:60px;height:60px;flex:none}.bad path{stroke:#c42b1c}.fixp path{stroke:var(--blue)}
'''
ck='<svg class="ck2" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
tabs=['Plan','Tests and code','Local checks','Review','Release']
scenes=[
(0,3.6,'<h1 class="top"><span id="a1">Start one ticket.</span><span id="a2">Then walk away.</span></h1><div class="card" id="a3" style="top:440px"><div class="tt">Add a search to the list of orders</div><div class="mt">Ready to start</div><div class="btn" id="a4">Start work</div></div>'),
(3.6,2.6,'<div class="mid"><div class="logo" id="b1">Koba</div><p class="sub" id="b2">Now it does every step by itself.</p></div>'),
(6.2,5.8,'<h1 class="top" id="c1">Each step is small.</h1>'+''.join(f'<div class="tab" id="p{i}" style="top:{350+i*116}px"><i class="dot"></i>{t}<span class="n">own tab</span></div>' for i,t in enumerate(tabs))),
(12,5.6,'<h1 class="top" id="d1">It corrects its own mistakes.</h1><div class="line" id="l1" style="top:380px"><svg class="bad" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>A test fails</div><div class="line" id="l2" style="top:560px"><svg class="fixp" viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.4-5.7M20 3v4.5h-4.5"/></svg>Koba corrects the code</div><div class="line rec" id="l3" style="top:740px">'+ck+'All tests pass</div>'),
(17.6,5.2,'<h1 class="top" id="e1">It asks only when it matters.</h1><div class="card ask" id="f2" style="top:370px"><div class="ah">Your decision is needed</div><div class="ab"><div class="q">Remove the old orders?</div><div class="op rec" id="f3"><div class="tt">Keep them<em>Recommended</em></div><span id="f5">'+ck+'</span></div><div class="op" id="f4"><div class="tt">Remove them</div></div></div></div>'),
(22.8,3.2,'<div class="mid big"><div id="g1">One ticket.</div><div id="g2">Released.</div></div>'),
(26,3.5,'<div class="mid"><div class="logo" id="h1">Koba</div><p class="sub" id="h2">Free and open source.</p><p class="url" id="h3">github.com/NakamaDevs/koba</p></div>'),
]
T=29.5
body=''.join(f'<section class="clip" id="s{i+1}" data-start="{a}" data-duration="{d}" data-track-index="1"><div class="in" id="in{i+1}">{h}</div></section>\n' for i,(a,d,h) in enumerate(scenes))
ticks=''.join(f'<i id="t{n}"></i>' for n in range(1,21))
js='''
window.__timelines=window.__timelines||{};
const tl=gsap.timeline({paused:true});
const up=(s,t,d=.5)=>tl.fromTo(s,{y:70,opacity:0},{y:0,opacity:1,duration:d,ease:"power4.out"},t);
const out=(s,t)=>tl.to(s,{opacity:0,y:-40,duration:.28,ease:"power2.in"},t);
const lit=(n,t,c="#17171a")=>tl.to("#t"+n,{backgroundColor:c,duration:.25},t);
const pop=(s,t)=>tl.fromTo(s,{scale:.86,opacity:0},{scale:1,opacity:1,duration:.5,ease:"back.out(1.7)"},t);
up("#a1",.1);pop("#a3",.35);tl.to("#a4",{scale:.92,duration:.12},1.35).to("#a4",{scale:1,backgroundColor:"#1d5fe0",duration:.3,ease:"back.out(3)"},1.47);
up("#a2",1.8);lit(1,1.5);out("#in1",3.3);
tl.fromTo("#b1",{scale:.7,opacity:0},{scale:1,opacity:1,duration:.6,ease:"back.out(1.6)",transformOrigin:"0% 60%"},3.7);up("#b2",4.1);lit(2,4);lit(3,4.6);lit(4,5.2);out("#in2",5.9);
up("#c1",6.3);
[0,1,2,3,4].forEach(i=>{tl.fromTo("#p"+i,{x:320,opacity:0},{x:0,opacity:1,duration:.5,ease:"expo.out"},6.6+i*.75);lit(5+i,6.7+i*.75);});
out("#in3",11.7);
up("#d1",12.1);pop("#l1",12.9);pop("#l2",14.1);tl.fromTo("#l2 svg",{rotation:0},{rotation:720,duration:1.4,ease:"power2.inOut",transformOrigin:"50% 50%"},14.3);pop("#l3",15.6);
lit(10,13);lit(11,14.2);lit(12,15.7);lit(13,16.2);out("#in4",17.3);
up("#e1",17.7);tl.fromTo("#f2",{scale:.9,opacity:0},{scale:1,opacity:1,duration:.5,ease:"back.out(1.5)"},18.1);
tl.to("#f3",{scale:.97,duration:.12},20.6).to("#f3",{scale:1,duration:.3,ease:"back.out(3)"},20.72);
tl.fromTo("#f5",{scale:0,opacity:0},{scale:1,opacity:1,duration:.4,ease:"back.out(2.4)"},20.7);tl.to("#f4",{opacity:.35,duration:.3},20.75);
lit(14,21.2);out("#in5",22.5);
tl.fromTo("#g1",{x:-260,opacity:0},{x:0,opacity:1,duration:.55,ease:"expo.out"},22.9);tl.fromTo("#g2",{x:260,opacity:0},{x:0,opacity:1,duration:.55,ease:"expo.out"},23.5);
for(let n=15;n<=20;n++)lit(n,23+(n-15)*.16);
for(let n=1;n<=20;n++)tl.to("#t"+n,{backgroundColor:"#04744f",duration:.25},24.3+(n-1)*.02);
out("#in6",25.7);
tl.fromTo("#h1",{y:120,opacity:0},{y:0,opacity:1,duration:.6,ease:"expo.out"},26.1);up("#h2",26.5);up("#h3",26.8);
window.__timelines["main"]=tl;
'''
html=src[:src.index('<style>')]+'<style>'+css+f'</style></head><body>\n<div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1080">\n<div id="ground"></div>\n'+body+f'<div class="clip" id="track" data-start="0" data-duration="{T}" data-track-index="2"><div id="ticks">{ticks}</div></div>\n</div><script>{js}</script></body></html>'
(HERE / "index.html").write_text(html)
