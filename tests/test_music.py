import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from helpers import FakeElevenLabs, copy_demo, tone
import elevenlabs
import lib
import music

KEY = "test-key-not-real"


class Plan(unittest.TestCase):
    def test_chunks_follow_the_scenes_and_obey_the_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = music.make_plan(lib.Film(copy_demo(tmp)), style=["warm", "light piano"])
            chunks = plan["composition_plan"]["chunks"]
            self.assertEqual(sum(c["duration_ms"] for c in chunks), 44200)
            self.assertTrue(all(3000 <= c["duration_ms"] <= 120000 for c in chunks))
            self.assertEqual(plan["model_id"], "music_v2_5")
            self.assertEqual(chunks[0]["positive_styles"][:2], ["warm", "light piano"])
            self.assertEqual(plan["marks"][:3], [0.0, 4.8, 8.2])

    def test_a_scene_shorter_than_3_s_joins_the_scene_before_it(self):
        scenes = [dict(id="s1", start=0, duration=4), dict(id="s2", start=4, duration=2), dict(id="s3", start=6, duration=5)]
        self.assertEqual([c["duration_ms"] for c in music.chunks_for(scenes, ["calm"])], [6000, 5000])


class Beats(unittest.TestCase):
    def test_reports_the_distance_of_each_mark_to_a_beat(self):
        rows = music.beat_report([0.0, 4.8, 8.2], [0.0, 0.5, 1.0, 4.5, 5.0, 8.0, 8.5], shift=0.0)
        self.assertEqual([r["distance"] for r in rows], [0.0, -0.2, 0.2])

    def test_snap_finds_a_small_shift_and_respects_the_limit(self):
        beats = [0.1 + 0.5 * n for n in range(40)]                     # each beat is 0.1 s late
        self.assertAlmostEqual(music.best_shift([0.0, 5.0, 10.0], beats, limit=0.15), 0.1, delta=0.011)
        self.assertEqual(music.best_shift([0.0, 5.0, 10.0], [0.24 + 0.5 * n for n in range(40)], limit=0.15), 0.0)


class Carve(unittest.TestCase):
    """The carve itself is the HyperFrames script. These tests cover when music.py runs it."""

    def test_runs_only_when_the_page_has_voice_clips_and_music(self):
        with tempfile.TemporaryDirectory() as tmp:
            film = copy_demo(tmp)
            self.assertIsNone(music.carve_command(film))                      # no music, no voice
            lib.Film(film).sync({"music": dict(src="music/a.mp3", start=0, duration=44.2, media_start=0, volume=0.25, track=21, kind="music")})
            self.assertIsNone(music.carve_command(film))                      # music, no voice
            lib.Film(film).sync({"voice-c1": dict(src="voice/c1.wav", start=0.3, duration=2, media_start=0, volume=1, track=20, kind="voice")})
            cmd = music.carve_command(film, strength=0.4)
            self.assertEqual(cmd[1:], [str(lib.ROOT / "node_modules/hyperframes/dist/skills/media-use/audio/scripts/carve.mjs"), "--comp", str(film / "index.html"),
                                       "--bed", "music", "--voice", "voice-c1", "--strength", "0.4"])


class Client(unittest.TestCase):
    def test_missing_key_makes_no_request(self):
        fake = FakeElevenLabs()
        try:
            with mock.patch.dict(os.environ, {"ELEVENLABS_BASE_URL": fake.url}, clear=False):
                os.environ.pop("ELEVENLABS_API_KEY", None)
                with self.assertRaises(elevenlabs.MissingKey):
                    elevenlabs.compose({"chunks": []}, "music_v2_5", seed=1)
            self.assertEqual(fake.requests, [])
        finally:
            fake.close()

    def test_refuses_to_send_the_key_to_a_plain_http_host(self):
        with mock.patch.dict(os.environ, {"ELEVENLABS_BASE_URL": "http://example.com", "ELEVENLABS_API_KEY": KEY}):
            with self.assertRaises(elevenlabs.ApiError):
                elevenlabs.compose({"chunks": []}, "music_v2_5", seed=1)

    def test_error_reply_and_rate_limit_do_not_show_the_key(self):
        for status, headers, kind in ((422, {}, elevenlabs.ApiError), (429, {"Retry-After": "7"}, elevenlabs.RateLimited)):
            fake = FakeElevenLabs(status=status, headers=headers, json_body={"detail": [{"msg": "bad chunk"}]})
            try:
                with mock.patch.dict(os.environ, {"ELEVENLABS_BASE_URL": fake.url, "ELEVENLABS_API_KEY": KEY}):
                    with self.assertRaises(kind) as error:
                        elevenlabs.compose({"chunks": []}, "music_v2_5", seed=1)
                self.assertNotIn(KEY, str(error.exception))
                self.assertEqual(len(fake.requests), 1)             # a paid call is not sent a second time
                if status == 429:
                    self.assertEqual(error.exception.retry_after, 7)
            finally:
                fake.close()

    def test_forced_alignment_sends_the_file_and_the_text(self):
        fake = FakeElevenLabs(json_body={"words": [{"text": "one", "start": 0.1, "end": 0.4, "loss": 0.1}], "characters": [], "loss": 0.1})
        try:
            with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"ELEVENLABS_BASE_URL": fake.url, "ELEVENLABS_API_KEY": KEY}):
                wav = tone(os.path.join(tmp, "a.wav"), 0.1, 0.3)
                reply = elevenlabs.forced_alignment(wav, "one")
            self.assertEqual(reply["words"][0]["text"], "one")
            self.assertEqual(fake.requests[0]["path"], "/v1/forced-alignment")
            self.assertIn("multipart/form-data", fake.requests[0]["type"])
        finally:
            fake.close()


class Generate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.film = copy_demo(self.tmp.name)
        self.fake = FakeElevenLabs(headers={"song-id": "song_123"})
        self.env = mock.patch.dict(os.environ, {"ELEVENLABS_BASE_URL": self.fake.url, "ELEVENLABS_API_KEY": KEY})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.fake.close()
        self.tmp.cleanup()

    def run_tool(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            music.main([*args])
        return out.getvalue()

    def test_dry_run_is_the_default_and_makes_no_request(self):
        text = self.run_tool("generate", str(self.film), "--style", "warm")
        self.assertEqual(self.fake.requests, [])
        self.assertIn("Dry run", text)
        self.assertIn("--pay", text)
        self.assertNotIn(KEY, text)

    def test_pay_makes_one_request_and_the_same_input_reuses_the_file(self):
        first = self.run_tool("generate", str(self.film), "--style", "warm", "--pay", "--no-place")
        second = self.run_tool("generate", str(self.film), "--style", "warm", "--pay", "--no-place")
        self.assertEqual(len(self.fake.requests), 1)
        self.assertIn("spends ElevenLabs credits", first)
        self.assertIn("Reused", second)
        request = self.fake.requests[0]
        self.assertEqual(request["key"], KEY)
        self.assertEqual(json.loads(request["body"])["model_id"], "music_v2_5")
        entry = json.loads((self.film / "music" / "ledger.json").read_text())[0]
        self.assertEqual(entry["song_id"], "song_123")
        self.assertEqual(len(entry["sha256"]), 64)
        self.assertNotIn(KEY, (self.film / "music" / "ledger.json").read_text())
        self.assertNotIn(KEY, first + second)

    def test_a_different_style_makes_a_new_request(self):
        self.run_tool("generate", str(self.film), "--style", "warm", "--pay", "--no-place")
        self.run_tool("generate", str(self.film), "--style", "cold", "--pay", "--no-place")
        self.assertEqual(len(self.fake.requests), 2)


if __name__ == "__main__":
    unittest.main()
