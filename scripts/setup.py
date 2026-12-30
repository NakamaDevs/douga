#!/usr/bin/env python3
"""Check the pinned tools and fill the `assets` folder of each example.

Run `npm ci` first. Then run `python3 scripts/setup.py`.

GSAP is not in this repository. This script copies it from `node_modules`
and checks its SHA-256. It copies the fonts from `fonts/` and the captures
from the `capture` folder of the example.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = json.loads((ROOT / "toolchain.lock.json").read_text())


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fail(text):
    sys.exit(f"setup: {text}")


def first_line(command):
    try:
        return subprocess.run(command, capture_output=True, text=True).stdout.splitlines()[0]
    except (OSError, IndexError):
        return ""


def check_tools():
    gsap = ROOT / LOCK["gsap"]["file"]
    if not gsap.exists():
        fail("node_modules is missing. Run `npm ci`.")
    if sha256(gsap) != LOCK["gsap"]["sha256"]:
        fail(f"{LOCK['gsap']['file']} does not have the SHA-256 of toolchain.lock.json")
    version = json.loads((ROOT / "node_modules/hyperframes/package.json").read_text())["version"]
    if version != LOCK["hyperframes"]["version"]:
        fail(f"hyperframes is {version}, not {LOCK['hyperframes']['version']}")
    for name, digest in LOCK["fonts"].items():
        if sha256(ROOT / name) != digest:
            fail(f"{name} does not have the SHA-256 of toolchain.lock.json")
    want = LOCK["reference_platform"]
    found = re.search(r"ffmpeg version (\S+)", first_line(["ffmpeg", "-version"]))
    ffmpeg = found.group(1) if found else "not found"
    if ffmpeg != want["ffmpeg"]:
        print(f"setup: warning: ffmpeg is {ffmpeg}; the verification record used {want['ffmpeg']}")
    return gsap


def fill(example, gsap):
    ref = json.loads((example / "reference.json").read_text())
    for project in ref["projects"]:
        assets = example / project["dir"] / "assets"
        if assets.exists():
            shutil.rmtree(assets)
        assets.mkdir(parents=True)
        shutil.copy(gsap, assets / "gsap.min.js")
        for name in project["fonts"]:
            shutil.copy(ROOT / "fonts" / "inter" / name, assets / name)
        for name in project["capture"]:
            shutil.copy(example / "capture" / name, assets / name)
        print(f"setup: {assets.relative_to(ROOT)}: {len(list(assets.iterdir()))} files")


def main():
    gsap = check_tools()
    for ref in sorted((ROOT / "examples").glob("*/reference.json")):
        fill(ref.parent, gsap)
    for extra in sorted((ROOT / "styles").glob("*/demo")):
        assets = extra / "assets"
        if assets.exists():
            shutil.rmtree(assets)
        assets.mkdir(parents=True)
        shutil.copy(gsap, assets / "gsap.min.js")
        for name in ("Inter-Regular.ttf", "Inter-Bold.ttf"):
            shutil.copy(ROOT / "fonts" / "inter" / name, assets / name)
        print(f"setup: {assets.relative_to(ROOT)}: 3 files")
    print("setup: ok")


if __name__ == "__main__":
    main()
