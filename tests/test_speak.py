import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from helpers import FakeElevenLabs, copy_demo, tone
import lib
import voice

KEY = "test-key-not-real"


class SpeakElevenLabs(unittest.TestCase):
    """`voice.py speak --engine elevenlabs` makes a voice for each cue with ElevenLabs. The server here is a local fake."""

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
            code = voice.main(["speak", str(self.film), "--engine", "elevenlabs", *args])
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


class SpeakKokoro(unittest.TestCase):
    """`voice.py speak` makes a voice on this computer with Kokoro. The HyperFrames command here is a stand-in."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.film = copy_demo(self.tmp.name)
        self.sound = tone(Path(self.tmp.name) / "reply.wav", 0.1, 0.8)
        self.calls, self.error = [], None
        self.fake = FakeElevenLabs()
        env = {"ELEVENLABS_BASE_URL": self.fake.url, "ELEVENLABS_API_KEY": KEY}
        self.patches = [mock.patch.dict(os.environ, env), mock.patch.object(lib, "hyperframes", self.hyperframes)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.fake.close()
        self.tmp.cleanup()

    def hyperframes(self, *args, cwd=None):
        a = [str(x) for x in args]
        option = lambda name: a[a.index(name) + 1] if name in a else None
        self.calls.append(dict(command=a[0], text=Path(option("--text-file")).read_text(), voice=option("--voice"), speed=option("--speed"), lang=option("--lang")))
        if self.error:
            return subprocess.CompletedProcess(a, 1, "", self.error)
        shutil.copy(self.sound, option("--output"))
        return subprocess.CompletedProcess(a, 0, "{}", "")

    def run_tool(self, *args):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            code = voice.main(["speak", str(self.film), *args])
        return code, out.getvalue()

    def takes(self):
        return json.loads((self.film / "takes" / "takes.json").read_text())

    def test_kokoro_is_the_default_and_sends_nothing(self):
        code, text = self.run_tool()
        self.assertEqual((code, len(self.calls), self.fake.requests), (0, 9, []))
        self.assertEqual(self.calls[0], dict(command="tts", text="Five reading lists. Which book is next?", voice="af_heart", speed="1.0", lang=None))
        self.assertIn("on this computer", text)
        log = self.takes()
        self.assertEqual((log["c1"]["chosen"], log["c1"]["takes"][0]["source"], log["c1"]["takes"][0]["file"]), (1, "kokoro", "take-1.wav"))
        ledger = json.loads((self.film / "speech.json").read_text())
        self.assertEqual((len(ledger), ledger[0]["engine"], ledger[0]["voice"], ledger[0]["speed"]), (9, "kokoro", "af_heart", 1.0))

    def test_only_a_changed_line_is_made_again(self):
        self.run_tool()
        cues = json.loads((self.film / "cues.json").read_text())
        cues["cues"][2]["text"] = "Look at each book."
        (self.film / "cues.json").write_text(json.dumps(cues))
        code, text = self.run_tool()
        self.assertEqual((code, len(self.calls), self.calls[-1]["text"]), (0, 10, "Look at each book."))
        self.assertIn("Reused", text)

    def test_options_for_voice_speed_and_language(self):
        self.run_tool("--cue", "c3", "--voice", "ef_dora", "--speed", "0.9", "--lang", "es")
        self.assertEqual(self.calls, [dict(command="tts", text="See each book.", voice="ef_dora", speed="0.9", lang="es")])

    def test_a_recorded_take_stays_chosen(self):
        mine = tone(Path(self.tmp.name) / "mine.wav", 0.2, 0.9)
        voice.main(["add", str(self.film), "c2", str(mine)])
        self.run_tool()
        self.assertEqual((len(self.calls), len(self.takes()["c2"]["takes"])), (8, 1))

    def test_a_change_of_engine_makes_and_chooses_a_new_take(self):
        self.fake.body = self.sound.read_bytes()
        self.run_tool("--engine", "elevenlabs", "--pay", "--cue", "c1")
        self.run_tool("--cue", "c1")
        log = self.takes()["c1"]
        self.assertEqual((log["chosen"], [t["source"] for t in log["takes"]]), (2, ["elevenlabs", "kokoro"]))
        self.run_tool("--engine", "elevenlabs", "--pay", "--cue", "c1")
        self.assertEqual((self.takes()["c1"]["chosen"], len(self.fake.requests)), (1, 1))      # the first take is used again, with no new request

    def test_pay_needs_the_paid_engine(self):
        code, text = self.run_tool("--pay")
        self.assertEqual((code, self.calls, self.fake.requests), (2, [], []))
        self.assertIn("--engine elevenlabs", text)

    def test_options_of_the_other_engine_are_an_error(self):
        for args in (["--seed", "3"], ["--model", "x"], ["--engine", "elevenlabs", "--speed", "0.9"], ["--engine", "elevenlabs", "--lang", "es"]):
            code, text = self.run_tool(*args)
            self.assertEqual((code, self.calls, self.fake.requests), (2, [], []), args)

    def test_a_missing_package_stops_the_run_and_says_how_to_set_up(self):
        self.error = "The kokoro-onnx package is not installed."
        code, text = self.run_tool()
        self.assertEqual((code, len(self.calls)), (1, 1))
        self.assertIn("kokoro-onnx package is not installed", text)
        self.assertIn("scripts/setup_voice.py", text)
        self.assertFalse((self.film / "takes" / "takes.json").exists())


class VoicePython(unittest.TestCase):
    """HyperFrames gets the Python of `.venv-voice`, when there is one and the person did not choose another."""

    def test_the_folder_of_the_repository_is_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            python = Path(tmp) / ".venv-voice" / "bin" / "python"
            self.assertNotIn("HYPERFRAMES_PYTHON", lib.voice_env({}, tmp))
            python.parent.mkdir(parents=True)
            python.touch()
            self.assertEqual(lib.voice_env({}, tmp)["HYPERFRAMES_PYTHON"], str(python))
            self.assertEqual(lib.voice_env({"HYPERFRAMES_PYTHON": "/mine"}, tmp)["HYPERFRAMES_PYTHON"], "/mine")


if __name__ == "__main__":
    unittest.main()
