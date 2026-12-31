import importlib.util, ipaddress, json, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "styles/documentary-film"
sys.path[:0] = [str(HERE), str(ROOT / "tests")]
_spec = importlib.util.spec_from_file_location("documentary_build", HERE / "build.py")
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)
from documentary import Documentary, FilmError  # noqa: E402
from world import World  # noqa: E402

DEMO = HERE / "films/dns-resolver/film.py"
DOCUMENTATION = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]


def small():
    """A film with one island, two places, one road, and one mover."""
    world = World(seed=1)
    world.island("one", 0, 0, 500, 300)
    world.place("a", -300, 0)
    world.place("b", 300, 0)
    world.road("ab", ["a", "b"])
    world.draw('<g id="ball"><circle r="20" fill="#fff"/></g>', layer="movers")
    film = Documentary("Small", world)
    film.camera(0, 0, 1)
    return film


class DemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.film = build.load(DEMO)
        cls.html = cls.film.html()

    def test_length_and_problems(self):
        self.assertTrue(45 <= self.film.length <= 75, self.film.length)
        self.assertEqual([], self.film.problems())

    def test_narration_has_no_hole_and_no_overlap(self):
        lines = self.film.lines
        self.assertGreater(len(lines), 10)
        self.assertLess(lines[0].start, 1.5)
        for a, b in zip(lines, lines[1:]):
            self.assertGreaterEqual(b.start, a.end, b.text)
            self.assertLess(b.start - a.end, 1.6, b.text)
        self.assertLess(self.film.length - lines[-1].end, 3)

    def test_each_line_stays_long_enough(self):
        for line in self.film.lines:
            words = len(line.text.split())
            self.assertLessEqual(words, 12, line.text)
            self.assertGreaterEqual(line.end - line.start + .01, max(2.1, words / 3 + .6), line.text)

    def test_camera_is_one_continuous_move(self):
        for a, b in zip(self.film.moves, self.film.moves[1:]):
            self.assertEqual(a["to"], b["from"])
            self.assertGreaterEqual(b["start"], a["end"])

    def test_each_id_is_used_one_time(self):
        ids = re.findall(r'(?<![-\w])id="([^"]+)"', self.html)
        self.assertEqual(sorted(set(ids)), sorted(ids))

    def test_no_network_and_no_system_font(self):
        self.assertNotRegex(self.html, r"(?i)https?:|//[a-z]|local\(|@import")
        for name in set(re.findall(r"assets/([\w.-]+)", self.html)):
            self.assertIn(name, [f.name for f in build.ASSETS])

    def test_same_source_gives_the_same_page(self):
        self.assertEqual(self.html, build.load(DEMO).html())

    def test_only_reserved_names_and_addresses(self):
        for text in (self.html, DEMO.read_text()):
            for address in re.findall(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])", text):
                self.assertTrue(any(ipaddress.ip_address(address) in n for n in DOCUMENTATION), address)
            for name in re.findall(r"\b[\w-]+\.(?:com|net|org)\b", text):
                self.assertEqual("example", name.split(".")[0], name)


class KitTest(unittest.TestCase):
    def test_a_missing_path_place_or_label_stops_the_build(self):
        film = small()
        for call, text in ((lambda: film.ride("ball", "none"), "no road 'none'"),
                           (lambda: film.look("none", 1), "no place 'none'"),
                           (lambda: film.label("none", "x"), "no place 'none'"),
                           (lambda: film.label("a", "x", role="none"), "no role 'none'"),
                           (lambda: film.end_labels("lb99"), "no label 'lb99'"),
                           (lambda: film.world.road("r", ["a", "none"]), "no place 'none'")):
            with self.subTest(text), self.assertRaisesRegex(FilmError, text):
                call()

    def test_a_key_for_an_id_that_is_not_in_the_page_stops_the_build(self):
        film = small()
        film.show("ghost")
        film.say("One line.")
        with self.assertRaisesRegex(FilmError, "ghost"):
            film.html()

    def test_an_id_that_is_used_two_times_stops_the_build(self):
        film = small()
        film.overlay('<div id="ball"></div>')
        film.say("One line.")
        with self.assertRaisesRegex(FilmError, "ball"):
            film.html()

    def test_keys_of_one_thing_do_not_overlap(self):
        film = small()
        film.key("ball", "scale", 2, at=1, d=1)
        with self.assertRaisesRegex(FilmError, "ball"):
            film.key("ball", "scale", 1, at=1.5)
        film.ride("ball", "ab", at=1, d=2)
        with self.assertRaisesRegex(FilmError, "ball"):
            film.ride("ball", "ab", at=2, d=2)

    def test_text_is_escaped(self):
        bad = "<script>x</script>"
        film = Documentary(bad, small().world)
        film.camera(0, 0, 1)
        film.chapter(bad)
        film.legend("person")
        film.label("a", bad, sub=bad)
        film.paper("page", bad, [(bad, bad)])
        film.say(bad)
        out = film.html()
        self.assertNotIn(bad, out)
        self.assertEqual(3, out.count("<script"))
        self.assertGreater(out.count("&lt;script&gt;"), 5)

    def test_the_length_of_a_line_comes_from_its_words(self):
        film = small()
        film.say("one two three four five six")
        film.say("one")
        self.assertAlmostEqual(2.6, film.lines[0].end - film.lines[0].start, places=2)
        self.assertAlmostEqual(2.1, film.lines[1].end - film.lines[1].start, places=2)
        with self.assertRaisesRegex(FilmError, "words"):
            film.say("word " * 15)

    def test_the_camera_must_be_still_while_a_paper_is_open(self):
        film = small()
        film.paper("page", "Title", [("a", "b")])
        film.say("Read this.")
        film.close("page")
        self.assertEqual([], film.problems())
        film.camera(50, 0, 1, at=1, d=.5)
        self.assertIn("moves while the paper 'page'", " ".join(film.problems()))

    def test_a_label_under_the_mini_map_or_off_the_frame_is_a_problem(self):
        film = small()
        film.camera(0, 0, .5, d=.5)
        film.world.place("corner", 1500, -700)
        film.world.place("far", 3000, 0)
        film.label("corner", "Under the map", at=.5)
        film.label("far", "Off the frame", at=.5)
        film.say("Look at the labels now.")
        text = " ".join(film.problems())
        self.assertIn("'Under the map' is under the mini map", text)
        self.assertIn("'Off the frame' is off the frame", text)

    def test_a_label_on_a_large_title_is_a_problem(self):
        film = small()
        film.world.place("title", -500, -200)
        film.chapter("A long title of a chapter")
        film.label("title", "On the title", stem=10, at=1)
        film.say("Look at the title now.")
        self.assertIn("'On the title' is on the chapter title", " ".join(film.problems()))

    def test_the_parts_sheet_shows_each_part_of_the_kit(self):
        film = build.load(HERE / "films/parts-sheet/film.py")
        self.assertEqual([], film.problems())
        self.assertIn("block_pile", film.html())

    def test_the_voice_tool_gets_one_cue_for_each_line(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import voice
        film = small()
        film.say("The address is 192.0.2.10.", spoken="The address is one nine two.")
        film.wait(1)
        film.say("Two words.")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "small"
            build.write(film, folder)
            cues = voice.make_cues(folder)
            self.assertEqual(["The address is one nine two.", "Two words."], [c["text"] for c in cues])
            self.assertEqual([round(l.start + .25, 3) for l in film.lines], [c["start"] for c in cues])
            self.assertEqual(film.lines[1].start - film.lines[0].start, cues[0]["available"])
            self.assertIn("The address is 192.0.2.10.", (folder / "index.html").read_text())
            build.write(film, folder)
            self.assertEqual(cues, voice.make_cues(folder))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_a_line_gets_the_time_that_its_voice_needs(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import voice
        from helpers import tone
        silent = build.load(DEMO)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "dns"
            build.write(silent, folder)
            voice.add_take(folder, "c2", tone(Path(tmp) / "long.wav", .5, 6), source="test")
            voiced = build.load(DEMO, build.voice_seconds(folder))
            build.write(voiced, folder)
            cue = voice.make_cues(folder)[1]
        self.assertGreaterEqual(cue["available"], 6)
        self.assertLess(cue["available"], 7.5)
        self.assertEqual(silent.lines[0], voiced.lines[0])
        self.assertEqual([], voiced.problems())
        self.assertEqual(silent.length, build.load(DEMO).length, "the next build without a voice is not changed")

    def test_the_voice_of_the_demo_says_the_words_on_the_screen(self):
        film = build.load(DEMO)
        said = [l for l in film.lines if l.spoken != l.text]
        self.assertTrue(said)
        for line in said:
            self.assertRegex(line.text, r"\d|\.com", "only an address or a name needs different spoken words")

    def test_write_makes_a_project_with_its_assets(self):
        film = small()
        film.say("One line.")
        with tempfile.TemporaryDirectory() as tmp:
            build.write(film, Path(tmp) / "p")
            files = {f.name for f in (Path(tmp) / "p").rglob("*") if f.is_file()}
            stills = json.loads((Path(tmp) / "p/stills.json").read_text())
        self.assertLessEqual({"index.html", "hyperframes.json", "meta.json", "stills.json", "gsap.min.js",
                              "Literata-latin.woff2", "HankenGrotesk-latin.woff2"}, files)
        self.assertTrue(all(0 <= t <= film.length for t in stills))

    @unittest.skipUnless(shutil.which("node"), "node is not found")
    def test_a_frame_does_not_depend_on_the_frame_before(self):
        engine = (HERE / "engine.js").read_text()
        self.assertNotRegex(engine, r"Date\b|Math\.random|performance|requestAnimationFrame|setTimeout")
        film = build.load(DEMO)
        run = subprocess.run(["node", "-"], input=STUB % (json.dumps(film.data()), engine), capture_output=True, text=True)
        self.assertEqual("same", run.stdout.strip(), run.stderr[-2000:])


# A page with no browser: it keeps what the engine writes. Frames in a different order must be equal.
STUB = """
class Node { constructor() { this.style = {}; this.at = {}; }
  getAttribute(k) { return this.at[k] ?? null; } setAttribute(k, v) { this.at[k] = String(v); } }
globalThis.SVGElement = Node;
const nodes = new Map();
globalThis.document = { getElementById: id => nodes.get(id) ?? nodes.set(id, new Node()).get(id) };
globalThis.window = globalThis;
let clock;
globalThis.gsap = { timeline: () => ({ fromTo(target) { clock = target; } }) };
window.FILM = %s;
%s
const frame = t => { clock.time = t; return JSON.stringify([...nodes].filter(([, n]) => n.style.visibility !== "hidden")); };
const times = Array.from({ length: 60 }, (_, i) => i * window.FILM.length / 59);
const forward = times.map(frame);
const back = [...times].reverse().map(frame).reverse();
const bad = times.filter((_, i) => forward[i] !== back[i]);
console.log(bad.length ? "different at " + bad : "same");
"""

if __name__ == "__main__":
    unittest.main()
