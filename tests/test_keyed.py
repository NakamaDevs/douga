import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "keyed.py"


class Keyed(unittest.TestCase):
    """`keyed.py` runs a command through `op run`. Here `op` is a fake program."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.env_file = self.dir / ".env.op"
        self.env_file.write_text("ELEVENLABS_API_KEY=op://VAULT/ITEM/FIELD\n")

    def tearDown(self):
        self.tmp.cleanup()

    def fake_op(self, body):
        op = self.dir / "op"
        op.write_text("#!/bin/sh\n" + body + "\n")
        op.chmod(op.stat().st_mode | stat.S_IEXEC)

    def run_tool(self, *cmd, wait="60"):
        env = dict(os.environ, PATH=f"{self.dir}:{os.environ['PATH']}", DOUGA_OP_ENV=str(self.env_file), DOUGA_OP_WAIT=wait)
        return subprocess.run([sys.executable, str(TOOL), "--", *cmd], capture_output=True, text=True, env=env, timeout=30)

    def test_runs_the_command_with_the_value_from_op(self):
        # the fake does what `op run --env-file F -- CMD` does: it sets the variable, then runs CMD
        self.fake_op('[ "$1" = run ] && [ "$2" = --env-file ] && [ "$4" = -- ] || exit 9\nshift 4\nELEVENLABS_API_KEY=from-op exec "$@"')
        done = self.run_tool(sys.executable, "-c", "import os; print(len(os.environ['ELEVENLABS_API_KEY'])); raise SystemExit(4)")
        self.assertEqual((done.returncode, done.stdout.strip()), (4, "7"))

    def test_stops_when_op_does_not_answer(self):
        self.fake_op("sleep 20")
        done = self.run_tool("echo", "never", wait="1")
        self.assertEqual(done.returncode, 3)
        self.assertIn("approve 1Password", done.stderr)
        self.assertNotIn("never", done.stdout)

    def test_says_what_to_do_when_the_file_is_missing(self):
        self.env_file.unlink()
        done = self.run_tool("echo", "never")
        self.assertEqual(done.returncode, 2)
        self.assertIn(".env.op.example", done.stderr)

    def test_never_reads_the_env_file(self):
        self.assertNotIn("read_text", TOOL.read_text())
        self.assertIsNone(re.search(r"(?<![A-Za-z])open\(", TOOL.read_text()))


if __name__ == "__main__":
    unittest.main()
