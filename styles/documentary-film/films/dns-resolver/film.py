"""How a web page finds its way: the DNS resolver.

The demo of the documentary film. FACTS.md gives the source of each claim, and
STORYBOARD.md gives the shots. The case is an example: one resolver with an empty cache,
reserved names (RFC 2606), and documentation addresses (RFC 5737).
"""
import iso
from documentary import Documentary, World
from iso import CREAM, GLOW, INK, SLATE, STONE, Drawing, dark

RECORD = "#7fb2ff"
ROLES = {
    "person": ("You", iso.PERSON),
    "code": ("Resolver", iso.CODE),
    "record": ("Name server", RECORD),
    "blocked": ("Limit", iso.BLOCKED),
}
NAME = "www.example.com"
OLD, NEW = "192.0.2.10", "192.0.2.20"
SPOKEN_NAME, SPOKEN_OLD = "w w w dot example dot com", "one nine two, dot zero, dot two, dot ten"     # for a voice
COUNTS = (("first", -1240, -350), ("second", -1040, -350))
GATE = (265, 345)  # the post of the barrier
OPEN = -58  # degrees: the arm of the barrier points up


def make_world():
    w = World(seed=5)
    w.island("home", -1330, 270, 350, 240)
    w.island("resolver", 0, 70, 500, 350)
    w.island("root", -420, -650, 330, 215)
    w.island("com", 900, -560, 380, 240)
    w.island("example", 1420, 330, 370, 250)
    w.island("sites", 520, 890, 430, 225)
    w.island("count", -1150, -380, 310, 200)

    w.place("browser", -1240, 330)
    w.place("yard", 0, 120)
    w.place("root", -400, -560)
    w.place("com", 860, -470)
    w.place("example", 1390, 420)
    w.place("old-site", 420, 960)
    w.place("new-site", 690, 960)

    w.road("home", ["browser", (-900, 330), (-520, 170), (-240, 110), "yard"])
    w.road("root", ["yard", (-230, 60), (-370, -100), (-400, -330), "root"])
    w.road("com", ["yard", (260, 40), (480, -180), (680, -400), "com"])
    w.road("example", ["yard", (180, 175), (350, 262), (700, 400), (1050, 440), "example"])
    w.road("web", ["browser", (-1130, 520), (-700, 830), (-100, 960), "old-site", "new-site"])

    browser(w)
    resolver(w)
    root(w)
    com(w)
    example(w)
    site(w, "old", 400, 850, OLD, lit=True)
    site(w, "new", 700, 850, NEW, lit=False)
    for name, x, y in COUNTS:
        w.draw(Drawing(x, y).flat(-52, -52, 104, 104, dark(STONE, .45)).svg(), layer="ground")
    message(w)

    for x, y in ((-1130, 400), (-1430, 330), (-330, 220), (60, 330), (-600, -620), (1010, -400), (1240, 470),
                 (250, 1010)):
        w.draw(Drawing(x, y).lamp(0, 0).svg(), y)
    for x, y, r in ((-1370, 230, 210), (0, -90, 260), (-150, 330, 190), (*GATE, 130), (-420, -640, 150), (-530, -500, 130),
                    (-290, -500, 130), (850, -580, 270), (1390, 310, 230), (400, 890, 130), (700, 890, 130), (-1140, -340, 250)):
        w.keep_clear(x, y, r)
    for island, count in (("count", 4), ("home", 9), ("resolver", 11), ("root", 6), ("com", 8), ("example", 9),
                          ("sites", 5)):
        w.trees(island, count)
    return w


def browser(w):
    w.draw(Drawing(-1370, 230).house(190, 150, 96, roof=dark(iso.PERSON, .35)).svg(), 230)
    w.draw(iso.person(-1275, 335, size=1.05), 335)


def resolver(w):
    """An office, and a shelf in front of it for the copies."""
    d = Drawing(0, -90).shadow(-130, -90, 260, 180).box(-130, -90, 0, 260, 180, 110, CREAM)
    d.windows(-112, 90, 34, 6, 2, size=(24, 26), gap=(18, 12))
    d.windows(130, 70, 34, 4, 2, face="right", size=(22, 26))
    d.box(-70, -50, 118, 140, 100, 56, dark(iso.CODE, .25)).left(-56, 50, 130, 112, 30, GLOW)
    w.draw(d.svg(), -20)
    shelf = Drawing(-150, 285).shadow(-95, -20, 190, 40, 40).box(-95, -20, 0, 190, 40, 132, SLATE)
    for row in range(2):
        for column in range(3):
            shelf.left(-86 + column * 60, 20, 10 + row * 62, 52, 52, INK)
    w.draw(shelf.svg(), 300)
    x, y = shelf.at(0, 20, 10)
    w.draw(iso.document(x, y + 2, RECORD, .66, id="copy"), 301)
    w.draw(iso.barrier(*GATE, "gate", text="3,600"), GATE[1])


def root(w):
    """A tower with 13 lamps: one lamp for each of the 13 names of root servers."""
    d = Drawing(-420, -660).disc(0, 0, 0, 104, dark(STONE, .5))
    d.cylinder(0, 0, 0, 62, 34, STONE).cylinder(0, 0, 34, 44, 190, CREAM).cylinder(0, 0, 224, 56, 14, SLATE)
    d.cylinder(0, 0, 238, 34, 40, GLOW).cylinder(0, 0, 278, 44, 10, dark(RECORD, .35))
    w.draw(d.svg(), -640)
    lamps = Drawing(-420, -512)
    for i in range(13):
        x, y = lamps.at(0, 0)
        x += (i - 6.5) * 27 + (40 if i > 5 else -30)  # 6 and 7, with the road between them
        lamps.add(f'<rect x="{x - 2:.1f}" y="{y - 26:.1f}" width="4" height="26" fill="#6d8d93"/>'
                  f'<circle cx="{x:.1f}" cy="{y - 30:.1f}" r="17" fill="url(#halo)"/>'
                  f'<circle cx="{x:.1f}" cy="{y - 30:.1f}" r="7" fill="{RECORD}"/>')
    w.draw(lamps.svg(), -512)


def com(w):
    d = Drawing(850, -610).shadow(-160, -100, 320, 200).box(-160, -100, 0, 320, 200, 124, CREAM)
    d.windows(-140, 100, 18, 8, 1, size=(24, 40), gap=(13, 0))
    d.windows(160, 82, 18, 5, 1, face="right", size=(20, 40), gap=(14, 0))
    d.left(-70, 100, 74, 140, 40, dark(RECORD, .55)).text(0, 100, 82, ".com", 34, CREAM)
    w.draw(d.pyramid(-160, -100, 124, 320, 200, 90, dark(RECORD, .4)).svg(), -540)


def example(w):
    d = Drawing(1390, 270).shadow(-120, -80, 240, 160).box(-120, -80, 0, 240, 160, 150, CREAM, top=dark(CREAM, .5))
    d.windows(120, 60, 30, 3, 2, face="right", size=(24, 32), gap=(18, 20))
    d.left(-108, 80, 26, 216, 104, INK).text(0, 80, 92, "www", 34, RECORD)
    d.text(0, 80, 46, OLD, 34, CREAM, id="board-old").text(0, 80, 46, NEW, 34, CREAM, id="board-new")
    w.draw(d.gable(-120, -80, 150, 240, 160, 70, dark(RECORD, .4)).svg(), 330)


def site(w, id, x, y, address, lit):
    """A web server: a dark tower whose windows go on and off."""
    d = Drawing(x, y).shadow(-60, -50, 120, 100).box(-60, -50, 0, 120, 100, 130, SLATE)
    d.left(-52, 50, 98, 104, 24, INK).text(0, 50, 104, address, 17, CREAM)
    w.draw(d.svg(), y)
    glass = Drawing(x, y).windows(-46, 50, 16, 3, 2, size=(22, 28), gap=(13, 12))
    glass.windows(60, 40, 16, 3, 3, face="right", size=(20, 24), gap=(10, 12))
    w.draw(iso.group(glass.svg(), f"{id}-light"), y + 1)


def message(w):
    """The small object of the film. A question becomes an answer."""
    disc = Drawing(0, 0).disc(0, 0, 0, 34, dark(STONE, .7)).disc(0, 0, 6, 34, STONE).disc(0, 0, 8, 26, CREAM).svg()
    glow = '<circle cx="0" cy="-34" r="95" fill="url(#halo)" opacity=".6"/>'
    question = iso.document(0, -6, iso.PERSON, 1.15, "?", "question")
    hint = iso.document(0, -6, RECORD, 1.15, "→", "hint")
    answer = iso.document(0, -6, RECORD, 1.15, "✓", "answer")
    w.draw(iso.group(glow + disc + question + hint + answer, "message"), layer="movers")


def become(film, state, at=None):
    """Change what the message carries: question, hint, or answer."""
    for name in ("question", "hint", "answer"):
        if name == state:
            film.show(name, at, .2)
        elif film.carries == name:
            film.hide(name, at, .2)
    film.carries = state


def make():
    w = make_world()
    f = Documentary("How a web page finds its way: the DNS resolver", w, ROLES)
    f.carries = None
    for id in ("copy", "board-new", "new-light"):
        f.key(id, "opacity", 0, at=0, d=.001, start=0)
    pivot = iso.barrier_pivot(*GATE)
    f.turn("gate-arm", OPEN, pivot, at=0, d=.001)
    f.key("gate-dial", "draw", 0, at=0, d=.001, start=0)
    f.count("gate-count", 0, at=0, d=.001)
    # One block is one question: the colour tells who asks.
    asked = {"first": [iso.PERSON] + [iso.CODE] * 3, "second": [iso.PERSON]}
    pivots = {}
    for name, x, y in COUNTS:
        blocks, pivots[name] = iso.block_pile(x, y, asked[name], name, 66)
        w.draw(blocks, y)
        for i in range(len(asked[name])):
            f.key(f"{name}-{i}", "opacity", 0, at=0, d=.001, start=0)

    # 1. The question
    f.camera(50, 110, .41)
    f.chapter("How does a name become a place?", 3.3)
    f.note("Example: reserved names and addresses. The times are not real.", until=69.6)
    f.camera(50, 90, .425, d=3.4, ease="sine")
    become(f, "question")
    f.ride("message", "home", 0, .001, d=.1)
    f.say("You type a name. The network needs an address.")
    f.look("browser", 1.15, dx=330, dy=-40, d=2)
    f.legend("person", "code", "record", "blocked", at=f.now + 1.2, until=f.now + 5.3)
    f.label((-1370, 90), "Your browser", "person", stem=30, at=f.now + 1.2)
    f.paper("form", f"Where is {NAME}?", [
        ("Root server", "ask a .com server", "record"),
        (".com server", "ask the example.com server", "record"),
        ("example.com server", OLD, "record"),
        ("Keep it for", "3,600 s = 1 hour", "blocked")], x=1090, y=310, w=740, grow_from="on:message", shown=0,
        at=f.now + 1.5)
    f.wait(1.2)
    f.say(f"The browser asks: where is {NAME}?", hold=.5, spoken=f"The browser asks: where is {SPOKEN_NAME}?")
    f.end_labels()
    f.close("form")

    # 2. The resolver
    f.wait(.3)
    f.ride("message", "home", 0, 1, d=2.9, at=f.now + .2)
    f.camera(-60, 30, 1.0, d=3, dip=.25)
    f.say("It asks a resolver: a program that finds answers.")
    f.label((0, -240), "Resolver", "code", stem=30, sub="it asks for you", at=f.now - .4)
    f.label((-150, 200), "Shelf for copies", "code", side="left", stem=110, sub="empty")
    f.say("Its shelf is empty, so it must ask others.")
    f.end_labels()

    # 3. Three stops
    f.chapter("Three servers, three questions", 2.2)
    f.look("root", 1.0, dx=370, dy=-80, d=2.2)
    f.ride("message", "root", 0, 1, d=2.2)
    f.say("First stop: a root server.")
    f.label((-370, -880), "Root server", "record", side="right", stem=70)
    f.label((-272, -500), "13 root server names", "info", side="down", stem=40, sub="1 lamp = 1 name")
    become(f, "hint", f.now + .5)
    f.open("form", f.now + .1)
    f.row("form", 0, f.now + .9)
    f.say("It does not know. It points to the .com servers.", hold=.4)
    f.end_labels()
    f.close("form", d=.4)
    f.wait(.3)
    f.camera(230, -240, .62, d=1.7, at=f.now + .1)
    f.ride("message", "root", 1, 0, d=1.2)
    become(f, "question", f.now + 1.3)
    f.ride("message", "com", 0, 1, d=1.4, at=f.now + 1.3)
    f.label((850, -800), ".com server", "record", stem=20, at=f.now + 1.7)
    become(f, "hint", f.now + 2.8)
    f.say("Back to the resolver. Then .com gives the next clue.", hold=.1)
    f.end_labels()
    f.ride("message", "com", 1, 0, d=1)
    become(f, "question", f.now + 1.05)
    f.ride("message", "example", 0, 1, d=1.6, at=f.now + 1.05)
    f.look("example", 1.0, dx=360, dy=-120, d=2.6)
    f.say("The last server holds the record.", hold=.1)
    f.label((1432, 66), "example.com server", "record", side="right", stem=66)
    become(f, "answer", f.now + .5)
    f.open("form", f.now + .1)
    f.key("form-row1", "opacity", 1, d=.01, start=0)
    f.row("form", 2, f.now + .8)
    f.row("form", 3, f.now + 1.7)
    f.say(f"The address is {OLD}. Keep it for one hour.", hold=.3,
          spoken=f"The address is {SPOKEN_OLD}. Keep it for one hour.")
    f.end_labels()
    f.close("form", d=.4)
    f.wait(.3)

    # 4. The way back
    f.camera(60, 90, .98, d=2, at=f.now + .1)
    f.ride("message", "example", 1, 0, d=1.9)
    f.show("copy", f.now + 2)
    f.turn("gate-arm", 0, pivot, f.now + 2.3)
    f.key("gate-dial", "draw", 1, f.now + 2, .8)
    f.count("gate-count", 3600, f.now + 2, .8)
    f.say("The resolver keeps a copy, and starts a timer.", hold=.2)
    f.camera(-420, 400, .5, d=1.8)
    f.ride("message", "home", 1, 0, d=1.5)
    f.ride("message", "web", 0, w.part("web", "old-site"), d=2, at=f.now + 1.6)
    f.label((400, 700), "Web server", "info", sub=OLD, stem=20, at=f.now + 1.8)
    f.say("The browser gets the address, and goes to the page.")
    f.end_labels()
    f.hide("message")

    # 5. Does it work?
    f.chapter("Does it work?", 2.2)
    f.camera(-1130, -400, 1.3, d=2)
    f.wait(.7)
    for i in range(4):
        f.pop(f"first-{i}", pivots["first"][i], f.now + .6 + i * .35)
    f.label((-1240, -300), "First visit", "info", sub="4 questions", side="down", stem=30, at=f.now + 1.1)
    f.say("First visit: four questions. One block is one question.")
    f.pop("second-0", pivots["second"][0], f.now + .3)
    f.label((-1040, -300), "Same hour", "info", sub="1 question", side="down", stem=30, at=f.now + .5)
    f.say("Same hour, next visit: one. The shelf has the answer.")
    f.end_labels()

    # 6. The limit
    f.chapter("The limit: old copies", 2.1)
    f.camera(1000, 470, .68, d=2.2)
    f.hide("board-old", f.now + 2.1, .2)
    f.show("board-new", f.now + 2.3)
    f.hide("old-light", f.now + 2.5)
    f.show("new-light", f.now + 2.6)
    f.label((1390, 20), "New record", "record", sub=NEW, stem=10, at=f.now + 2.2)
    f.label((700, 690), "Web server", "info", sub=NEW, stem=20, at=f.now + 2.4)
    f.say("Now the owner moves the page to a new address.", hold=.2)
    f.end_labels()
    f.camera(60, 90, .98, d=2)
    f.key("gate-dial", "draw", .35, d=.5)
    f.count("gate-count", 1260, d=.5, start=0)
    f.label((-185, 258), "Old copy", "blocked", sub=OLD, side="left", stem=110, at=f.now + 1.9)
    f.say("The resolver does not know. Its copy has time left.")
    f.label((187, 172), "Time to live", "blocked", sub="time runs fast here", stem=25)
    f.key("gate-dial", "draw", 0, d=5, ease="linear")
    f.count("gate-count", 0, d=5)
    f.say("Until the timer ends, you can get the old address.")
    end = f.now + 1.1
    f.end_labels(at=end)
    f.hide("copy", end)
    f.turn("gate-arm", OPEN, pivot, end)
    f.say("At zero, the copy goes, and the road opens.")

    # 7. The end
    become(f, "question")
    f.show("message", d=.2)
    f.camera(50, 90, .42, d=2.4)
    f.ride("message", "example", 0, 1, d=1.5)
    become(f, "answer", f.now + 1.5)
    f.ride("message", "example", 1, 0, d=1.5, at=f.now + 1.7)
    f.show("copy", f.now + 3.2)
    f.turn("gate-arm", 0, pivot, f.now + 3.2)
    f.key("gate-dial", "draw", 1, f.now + 3.2, .8)
    f.count("gate-count", 3600, f.now + 3.2, .8)
    f.say("The next question brings the new address.", hold=.3)
    f.note("Sources: RFC 1034, RFC 1035, IANA. One example does not measure speed.")
    f.say("Fast, because it remembers. Sometimes late, for the same reason.", hold=.3)
    f.wait(.3)
    return f
