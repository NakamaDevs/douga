import tempfile
import unittest

from helpers import copy_demo
import lib


class Scenes(unittest.TestCase):
    def test_reads_the_scenes_of_the_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            film = lib.Film(copy_demo(tmp))
            self.assertEqual(film.duration, 44.2)
            self.assertEqual([s["id"] for s in film.scenes], [f"s{i}" for i in range(1, 10)])
            self.assertEqual(film.scenes[0]["start"], 0.0)
            self.assertEqual(film.scenes[1]["start"], 4.8)
            self.assertEqual(film.scenes[0]["headline"], "Five reading lists. Which book is next?")
            self.assertIn("A short history of the bicycle", film.scenes[3]["text"])  # one element for each letter


class AudioElements(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = copy_demo(self.tmp.name)
        self.rebuilt = (self.dir / "index.html").read_text()
        self.want = {"voice-c1": dict(src="voice/c1.wav", start=0.3, duration=2.0, media_start=1.5, volume=1.0, track=20, kind="voice", scene="s1")}

    def tearDown(self):
        self.tmp.cleanup()

    def test_writes_a_normal_audio_element_and_is_idempotent(self):
        lib.Film(self.dir).sync(self.want)
        first = (self.dir / "index.html").read_text()
        self.assertIn('<audio id="voice-c1"', first)
        self.assertIn('data-start="0.3"', first)
        self.assertIn('data-media-start="1.5"', first)
        self.assertEqual(lib.Film(self.dir).sync(self.want)["voice-c1"], "same")
        self.assertEqual((self.dir / "index.html").read_text(), first)
        self.assertEqual(lib.Film(self.dir).audio()["voice-c1"]["start"], 0.3)

    def test_a_second_run_keeps_a_manual_edit(self):
        lib.Film(self.dir).sync(self.want)
        page = self.dir / "index.html"
        page.write_text(page.read_text().replace('data-start="0.3"', 'data-start="0.9"'))  # a person moves the clip in Studio
        result = lib.Film(self.dir).sync(self.want)
        self.assertEqual(result["voice-c1"], "manual edit kept")
        self.assertEqual(lib.Film(self.dir).audio()["voice-c1"]["start"], 0.9)
        self.assertEqual(lib.Film(self.dir).sync(self.want, force=True)["voice-c1"], "updated")
        self.assertEqual(lib.Film(self.dir).audio()["voice-c1"]["start"], 0.3)

    def test_a_rebuild_of_the_page_gets_the_manual_edit_back(self):
        lib.Film(self.dir).sync(self.want)
        page = self.dir / "index.html"
        page.write_text(page.read_text().replace('data-start="0.3"', 'data-start="0.9"'))
        lib.Film(self.dir).sync(self.want)          # the tool sees the manual edit and records it
        page.write_text(self.rebuilt)               # a build script writes the page again, with no audio
        result = lib.Film(self.dir).sync(self.want)
        self.assertEqual(result["voice-c1"], "manual edit restored")
        self.assertEqual(lib.Film(self.dir).audio()["voice-c1"]["start"], 0.9)

    def test_a_new_computed_value_replaces_an_element_that_nobody_edited(self):
        lib.Film(self.dir).sync(self.want)
        self.want["voice-c1"]["duration"] = 2.4
        self.assertEqual(lib.Film(self.dir).sync(self.want)["voice-c1"], "updated")
        self.assertEqual(lib.Film(self.dir).audio()["voice-c1"]["duration"], 2.4)


if __name__ == "__main__":
    unittest.main()
