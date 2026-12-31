#!/usr/bin/env python3
"""Write a HyperFrames project for a documentary film from a film script.

Usage: build.py <film.py> --out <project folder> [--draft]

The film script has a function `make()` that gives a `Documentary`. The build stops when
the film has a problem that a viewer can see. `--draft` writes the project anyway.
"""
import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from world import FilmError  # noqa: E402

ASSETS = (
    ROOT / "node_modules/gsap/dist/gsap.min.js",
    ROOT / "fonts/literata/Literata-latin.woff2",
    ROOT / "fonts/hanken-grotesk/HankenGrotesk-latin.woff2",
)


def load(script):
    """Run a film script and give its film."""
    script = Path(script)
    if not script.is_file():
        raise FilmError(f"no film script {script}")
    spec = importlib.util.spec_from_file_location("film_script", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "make"):
        raise FilmError(f"{script.name} has no function make()")
    return module.make()


def write(film, folder):
    page = film.html()
    assets = folder / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for f in ASSETS:
        if not f.exists():
            raise FilmError(f"{f.name} is missing. Run `npm ci`")
        shutil.copy(f, assets / f.name)
    paths = {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}
    schema = "https://hyperframes.heygen.com/schema/hyperframes.json"
    for name, text in (("index.html", page),
                       ("hyperframes.json", json.dumps({"$schema": schema, "paths": paths}, indent=2) + "\n"),
                       ("meta.json", json.dumps({"id": folder.name, "name": film.title}, indent=2) + "\n"),
                       ("cues.json", json.dumps(film.cues(), indent=1) + "\n"),
                       ("stills.json", json.dumps(sorted(film.stills)) + "\n")):
        (folder / name).write_text(text)


def main(argv=None):
    p = argparse.ArgumentParser(description="Write a HyperFrames project for a documentary film.")
    p.add_argument("script", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--draft", action="store_true", help="write the project also when the film has a problem")
    a = p.parse_args(argv)
    try:
        film = load(a.script)
        problems = film.problems()
        for text in problems:
            print(f"documentary: problem: {text}", file=sys.stderr)
        if problems and not a.draft:
            sys.exit("documentary: correct the problems, or use --draft")
        write(film, a.out)
    except FilmError as e:
        sys.exit(f"documentary: {e}")
    words = sum(len(l.text.split()) for l in film.lines)
    print(f"documentary: {film.length} s, {len(film.lines)} lines, {words} words, {len(film.chapters)} chapters")
    print("documentary: stills:", ",".join(str(t) for t in sorted(film.stills)))


if __name__ == "__main__":
    main()
