import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from helpers import FakeElevenLabs, copy_demo, tone
import voice

KEY = "test-key-not-real"


class Speak(unittest.TestCase):
    """`voice.py speak` makes a voice for each cue with ElevenLabs. The server here is a local fake."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.film = copy_demo(self.tmp.name)
        sound = tone(Path(self.tmp.name) / "reply.wav", 0.1, 0.8).read_bytes()
        self.fake = FakeElevenLabs(body=sound, headers={"request-id": "req_1"})
        self.env = mock.patch.dict(os.environ, {"ELEVENLABS_BASE_URL": self.fake.url, "ELEVENLABS_API_KEY": KEY})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.fake.close()
        self.tmp.cleanup()

    def run_tool(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = voice.main(["speak", str(self.film), *args])
        return code, out.getvalue()

    def takes(self):
        return json.loads((self.film / "takes" / "takes.json").read_text())

    def test_dry_run_is_the_default(self):
        code, text = self.run_tool()
        self.assertEqual(self.fake.requests, [])
        self.assertIn("Dry run", text)
        self.assertIn("--pay", text)
        chars = sum(len(c["text"]) for c in voice.make_cues(self.film))
        self.assertIn(f"{chars} characters", text)
        self.assertFalse((self.film / "takes" / "takes.json").exists())

    def test_pay_sends_one_request_for_each_cue_and_adds_the_takes(self):
        code, text = self.run_tool("--pay")
        self.assertEqual(code, 0)
        self.assertEqual(len(self.fake.requests), 9)
        first = self.fake.requests[0]
        self.assertEqual(first["path"], "/v1/text-to-speech/JBFqnCBsd6RMkjVDRZzb?output_format=mp3_44100_128")
        self.assertEqual(json.loads(first["body"]), dict(text="Five reading lists. Which book is next?", model_id="eleven_v4", seed=7))
        self.assertEqual(first["key"], KEY)
        self.assertIn("spends ElevenLabs credits", text)
        log = self.takes()
        self.assertEqual((log["c1"]["chosen"], log["c1"]["takes"][0]["source"]), (1, "elevenlabs"))
        ledger = json.loads((self.film / "speech.json").read_text())
        self.assertEqual((len(ledger), ledger[0]["cue"], ledger[0]["voice"], ledger[0]["characters"], len(ledger[0]["sha256"])), (9, "c1", "JBFqnCBsd6RMkjVDRZzb", 39, 64))
        self.assertNotIn(KEY, text + (self.film / "speech.json").read_text() + json.dumps(log))

    def test_the_same_input_sends_no_second_request(self):
        self.run_tool("--pay")
        code, text = self.run_tool("--pay")
        self.assertEqual(len(self.fake.requests), 9)
        self.assertIn("Reused", text)
        self.assertEqual(len(self.takes()["c1"]["takes"]), 1)

    def test_options_for_one_cue_voice_model_and_seed(self):
        self.run_tool("--pay", "--cue", "c3", "--voice", "voiceX", "--model", "modelY", "--seed", "3")
        self.assertEqual(len(self.fake.requests), 1)
        self.assertTrue(self.fake.requests[0]["path"].startswith("/v1/text-to-speech/voiceX?"))
        self.assertEqual(json.loads(self.fake.requests[0]["body"]), dict(text="See each book.", model_id="modelY", seed=3))

    def test_a_recorded_take_stays_chosen_and_costs_no_request(self):
        mine = tone(Path(self.tmp.name) / "mine.wav", 0.2, 0.9)
        voice.main(["add", str(self.film), "c2", str(mine)])
        code, text = self.run_tool("--pay")
        self.assertEqual(len(self.fake.requests), 8)
        self.assertEqual([t.get("source") for t in self.takes()["c2"]["takes"]], [None])
        self.assertIn("c2", text)
        self.assertIn("--replace-recorded", text)
        self.run_tool("--pay", "--replace-recorded")
        log = self.takes()["c2"]
        self.assertEqual((len(self.fake.requests), log["chosen"], len(log["takes"])), (9, 2, 2))
        self.assertTrue((self.film / "takes" / "c2" / "take-1.wav").exists())       # the recording is still there

    def test_an_error_stops_the_run_and_a_new_run_goes_on(self):
        self.run_tool("--pay", "--cue", "c1")
        self.fake.status, self.fake.json_body = 429, {"detail": "slow down"}
        code, text = self.run_tool("--pay")
        self.assertEqual((code, len(self.fake.requests)), (1, 2))                    # c1 reused, c2 failed, no more requests
        self.fake.status, self.fake.json_body = 200, None
        code, text = self.run_tool("--pay")
        self.assertEqual((code, len(self.fake.requests)), (0, 10))

    def test_missing_key_sends_nothing(self):
        os.environ.pop("ELEVENLABS_API_KEY")
        code, text = self.run_tool("--pay")
        self.assertEqual((code, self.fake.requests), (1, []))


if __name__ == "__main__":
    unittest.main()
