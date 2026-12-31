"""The parts sheet: each part of the kit with the name of its function.

Build it and take one still to see what you can use:

    mise run documentary -- styles/documentary-film/films/parts-sheet/film.py --out out/parts
"""
import iso
from documentary import Documentary, World
from iso import Drawing


def make():
    w = World(seed=3)
    w.island("one", 0, 40, 1130, 560, rough=.03)
    w.road("road", [(-1000, 470), (-300, 470), (0, 560)])
    w.road("rail", [(1000, 470), (500, 440), (150, 590)], kind="rail")
    parts = {
        "house": (-760, -120, Drawing(-760, -120).house().svg()),
        "box, windows": (-420, -120, Drawing(-420, -120).box(-60, -60, 0, 120, 120, 130, iso.CREAM)
                         .windows(-48, 60, 24, 3, 2).svg()),
        "cylinder": (-120, -120, Drawing(-120, -120).cylinder(0, 0, 0, 52, 120, iso.STONE).svg()),
        "pyramid": (180, -120, Drawing(180, -120).pyramid(-60, -60, 0, 120, 120, 100, iso.SLATE).svg()),
        "stairs": (480, -120, Drawing(480, -120).stairs(-40, 50).svg()),
        "tree, lamp": (800, -120, Drawing(800, -120).tree(-40, 20).lamp(40, 0).svg()),
        "person": (-760, 250, iso.person(-760, 250)),
        "robot": (-420, 250, iso.robot(-420, 250, "robot")),
        "document": (-120, 250, iso.document(-120, 250, iso.PERSON, mark="?")),
        "barrier": (180, 250, iso.barrier(180, 250, "barrier", text="60")),
        "block_pile": (520, 250, iso.block_pile(480, 220, [iso.CODE] * 5 + [iso.PERSON] * 2, "pile", high=3)[0]),
    }
    f = Documentary("Parts of the documentary kit", w)
    f.camera(0, 60, .8)
    f.hide_map(0, 9)
    for name, (x, y, svg) in parts.items():
        w.draw(svg, y)
        f.label((x, y + 45), name, side="down", stem=14)
    f.label((-650, 470), "road", side="down", stem=14)
    f.label((650, 450), "rail", side="down", stem=14)
    f.count("barrier-count", 0, at=1, d=4, start=60)
    f.key("barrier-dial", "draw", 0, at=1, d=4, ease="linear")
    f.say("The parts of the kit, with the names of their functions.", hold=2)
    return f
