import importlib.util, json, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "styles/explain-film"
sys.path.insert(0, str(HERE))
_spec = importlib.util.spec_from_file_location("explain_build", HERE / "build.py")
film = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(film)


def spec(name):
    return json.loads((HERE / f"specs/{name}.json").read_text())


class ExplainFilmTest(unittest.TestCase):
    def test_each_example_makes_a_film(self):
        for name in ("release", "ticket", "how"):
            with self.subTest(name):
                f = film.make(spec(name))
                self.assertTrue(15 < f.t < 60, f.t)
                self.assertEqual(f.n, len(f.starts))

    def test_scenes_have_no_hole(self):
        f = film.make(spec("ticket"))
        import re
        clips = [(float(a), float(b)) for a, b in re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"', "".join(f.html))]
        for (a, d), (b, _) in zip(clips, clips[1:]):
            self.assertAlmostEqual(a + d, b, places=1)

    def test_text_is_escaped(self):
        s = spec("how")
        s["message"] = "<script>x</script>"
        self.assertNotIn("<script>", "".join(film.make(s).html))

    def test_many_changes_use_more_scenes(self):
        s = spec("release")
        n = film.make(s).n
        s["changes"] *= 3
        self.assertEqual(n + 2, film.make(s).n)

    def test_bad_specs_stop_the_build(self):
        def bad(change, text, name="how"):
            s = spec(name)
            change(s)
            with self.subTest(text), self.assertRaisesRegex(film.SpecError, text):
                film.make(s)
        bad(lambda s: s.update(format="x"), "format must be")
        bad(lambda s: s.update(message="a" * 71), "more than 70")
        bad(lambda s: s["flows"][0]["beats"][0].update(to="none"), "two different nodes")
        bad(lambda s: s["flows"][0]["nodes"].extend({"id": str(i), "label": "x"} for i in range(4)), "2 to 6")
        bad(lambda s: s["changes"][0].update(tag="x"), "unknown tag", "release")


if __name__ == "__main__":
    unittest.main()
