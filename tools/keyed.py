#!/usr/bin/env python3
"""Run one command with the ElevenLabs key from 1Password.

  python3 tools/keyed.py -- python3 tools/voice.py speak DIR --engine elevenlabs --pay

This runs `op run --env-file .env.op -- COMMAND`. 1Password gives the key to
that one command only. This script never reads the file or the key.

When the Mac is locked, `op` waits with no message. So this script stops
after 60 seconds if the command did not start, and says what to do.
"""
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv):
    if len(argv) > 2 and argv[0] == "--started":          # the inner call: 1Password answered, so run the command
        Path(argv[1]).touch()
        os.execvp(argv[2], argv[2:])
    cmd = argv[1:] if argv[:1] == ["--"] else argv
    if not cmd:
        print(__doc__, file=sys.stderr)
        return 2
    env_file = Path(os.environ.get("DOUGA_OP_ENV", ROOT / ".env.op"))
    if not env_file.exists():
        print(f"{env_file} is missing. Copy .env.op.example to .env.op and put in the reference of your item. See docs/elevenlabs-key.md.", file=sys.stderr)
        return 2
    wait = float(os.environ.get("DOUGA_OP_WAIT", "60"))
    with tempfile.TemporaryDirectory() as tmp:
        flag = Path(tmp) / "started"
        try:
            run = subprocess.Popen(["op", "run", "--env-file", str(env_file), "--", sys.executable, __file__, "--started", str(flag), *cmd], start_new_session=True)
        except FileNotFoundError:
            print("The 1Password CLI (`op`) is not installed. See docs/elevenlabs-key.md.", file=sys.stderr)
            return 2
        end = time.monotonic() + wait
        while run.poll() is None and not flag.exists():
            if time.monotonic() > end:
                os.killpg(run.pid, signal.SIGTERM)          # `op` and all that it started
                run.wait()
                print(f"1Password did not answer in {wait:g} s. Unlock the Mac and approve 1Password, then run the command again. Nothing was sent.", file=sys.stderr)
                return 3
            time.sleep(0.2)
        return run.wait()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
