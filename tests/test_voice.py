import json
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from helpers import copy_demo, tone
import lib
import voice


class Cues(unittest.TestCase):
    def test_makes_one_cue_for_each_scene_and_keeps_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            film = copy_demo(tmp)
            cues = voice.make_cues(film)
            self.assertEqual(len(cues), 9)
            self.assertEqual(cues[0], dict(id="c1", scene="s1", text="Five reading lists. Which book is next?", lead=0.3, start=0.3, available=4.2))
            cues[0]["text"] = "My own words."
            (film / "cues.json").write_text(json.dumps(dict(cues=cues)))
            self.assertEqual(voice.make_cues(film)[0]["text"], "My own words.")


class Fit(unittest.TestCase):
    """Takes are tones. offset is the place of the cue start in the take."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cue = dict(id="c1", scene="s1", text="one two three", lead=0.3, start=0.3, available=2.0)
        self.out = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def measure(self, silence, sound, mode="report"):
        take = tone(self.out / "take.wav", silence, sound)
        return voice.fit_take(self.cue, take, offset=1.5, out=self.out, mode=mode, max_rate=1.15)

    def test_a_take_on_time(self):
        r = self.measure(1.5, 1.6)
        self.assertAlmostEqual(r["offset"], 0.0, delta=0.05)
        self.assertEqual(r["overrun"], 0.0)
        self.assertAlmostEqual(r["element"]["start"], 0.3, delta=0.001)
        self.assertAlmostEqual(r["element"]["media_start"], 1.5, delta=0.06)
        self.assertAlmostEqual(r["element"]["duration"], 1.6, delta=0.12)

    def test_an_early_and_a_late_take_start_at_the_cue(self):
        early, late = self.measure(1.2, 1.6), self.measure(2.1, 1.6)
        self.assertAlmostEqual(early["offset"], -0.3, delta=0.05)
        self.assertAlmostEqual(late["offset"], 0.6, delta=0.05)
        for r, where in ((early, 1.2), (late, 2.1)):
            self.assertAlmostEqual(r["element"]["start"], 0.3, delta=0.001)
            self.assertAlmostEqual(r["element"]["media_start"], where, delta=0.06)

    def test_a_long_take_is_reported_and_never_cut(self):
        r = self.measure(1.5, 2.2)
        self.assertAlmostEqual(r["overrun"], 0.2, delta=0.06)
        self.assertAlmostEqual(r["element"]["duration"], 2.2, delta=0.12)   # the whole speech stays
        self.assertEqual(r["action"], "over the slot")

    def test_speed_fit_inside_the_limit(self):
        r = self.measure(1.5, 2.2, mode="speed")
        self.assertEqual(r["action"], "speed 1.1x")
        self.assertLessEqual(r["element"]["duration"], 2.0 + 0.06)
        self.assertTrue((self.out / r["element"]["src"]).exists())
        self.assertAlmostEqual(lib.duration(self.out / r["element"]["src"]), 2.2 / 1.1, delta=0.1)

    def test_speed_fit_refuses_a_change_over_the_limit(self):
        r = self.measure(1.5, 2.8, mode="speed")
        self.assertEqual(r["action"], "over the slot: needs 1.4x, the limit is 1.15x")
        self.assertAlmostEqual(r["element"]["duration"], 2.8, delta=0.12)

    def test_retime_gives_the_seconds_that_the_scene_needs(self):
        r = self.measure(1.5, 2.8, mode="retime")
        self.assertAlmostEqual(r["retime"], 0.8, delta=0.06)
        self.assertEqual(r["action"], "scene s1 needs 0.8 s more")


class AddFile(unittest.TestCase):
    def test_an_audio_file_becomes_a_take_and_fit_places_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            film = copy_demo(tmp)
            wav = tone(Path(tmp) / "made.wav", 0.4, 1.0)
            voice.main(["add", str(film), "c2", str(wav)])
            voice.main(["add", str(film), "c2", str(wav)])
            log = json.loads((film / "takes" / "takes.json").read_text())["c2"]
            self.assertEqual((log["chosen"], len(log["takes"]), log["takes"][1]["file"]), (2, 2, "take-2.wav"))
            rows = voice.fit(film, align="none")
            self.assertEqual([r["action"] for r in rows if r["cue"] == "c2"], ["fits"])
            clip = lib.Film(film).audio()["voice-c2"]
            self.assertEqual(clip["start"], 5.1)
            self.assertAlmostEqual(clip["media_start"], 0.4, delta=0.06)


class Words(unittest.TestCase):
    def test_lists_the_words_that_differ_from_the_script(self):
        self.assertEqual(voice.word_diff("Save them all.", ["save", "them", "all"]), [])
        self.assertEqual(voice.word_diff("Which book is next?", ["which", "look", "is", "next", "please"]), ["book -> look", "+please"])
        self.assertEqual(voice.word_diff("One shelf for every book.", ["one", "shelf", "every", "book"]), ["-for"])


class Recorder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.film = copy_demo(self.tmp.name)
        (self.film / "cues.json").write_text(json.dumps(dict(cues=voice.make_cues(self.film))))
        (self.film / "takes").mkdir()
        (self.film / "takes" / "preview.mp4").write_bytes(bytes(range(256)) * 8)
        self.server = voice.serve(self.film, port=0)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def get(self, path, headers=None):
        return urllib.request.urlopen(urllib.request.Request(self.url + path, headers=headers or {}))

    def test_listens_on_this_computer_only(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.get("/api/state", {"Host": "example.com"})
        self.assertEqual(error.exception.code, 403)
        error.exception.close()

    def test_page_state_and_video_range(self):
        self.assertIn(b"<title>douga voice recorder</title>", self.get("/").read())
        self.assertEqual(len(json.load(self.get("/api/state"))["cues"]), 9)
        part = self.get("/video", {"Range": "bytes=10-19"})
        self.assertEqual(part.status, 206)
        self.assertEqual(part.read(), bytes(range(10, 20)))

    def test_saves_takes_and_the_choice(self):
        for body in (b"first", b"second"):
            request = urllib.request.Request(self.url + "/api/take?cue=c2&offset=1.5&seconds=2.25", data=body, method="POST")
            urllib.request.urlopen(request)
        self.assertEqual((self.film / "takes" / "c2" / "take-2.webm").read_bytes(), b"second")
        urllib.request.urlopen(urllib.request.Request(self.url + "/api/choose?cue=c2&take=1", data=b"", method="POST"))
        state = json.load(self.get("/api/state"))
        self.assertEqual(state["takes"]["c2"]["chosen"], 1)
        self.assertEqual(state["takes"]["c2"]["takes"][1], dict(n=2, offset=1.5, seconds=2.25))

    def test_refuses_a_request_from_a_different_site(self):
        request = urllib.request.Request(self.url + "/api/take?cue=c2&offset=1.5&seconds=1", data=b"x", method="POST", headers={"Origin": "https://example.com"})
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request)
        self.assertEqual(error.exception.code, 403)
        error.exception.close()


if __name__ == "__main__":
    unittest.main()
