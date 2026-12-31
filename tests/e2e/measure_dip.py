"""Measure how far the music goes down under the voice.

Use: python3 tests/e2e/measure_dip.py DIR [--strength 0.25] [--work FOLDER]
It makes two copies of the project, one with the carve and one with none,
turns the voice clips to silence in the two, exports the mix of each
(`hyperframes audio --export-mix`), and compares the music level in the
speech and in the gaps. DIR is not changed.
"""
import argparse, re, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import lib, music


def level(file, start, seconds):
    log = lib.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", start, "-t", seconds, "-i", file, "-af", "volumedetect", "-f", "null", "-"]).stderr
    return float(re.search(r"mean_volume: (-?[\d.]+) dB", log)[1])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dir", type=Path); p.add_argument("--strength", type=float, default=0.25); p.add_argument("--work", type=Path)
    a = p.parse_args()
    work = a.work or Path(tempfile.mkdtemp())
    film = lib.Film(a.dir)
    voices = sorted((c["start"], c["start"] + c["duration"]) for c in film.audio().values() if c.get("kind") == "voice")
    gaps = [(b, c) for (_, b), (c, _) in zip(voices, voices[1:]) if c - b > 1.0]
    mixes = {}
    for name in ("plain", "carved"):
        copy = work / name
        if copy.exists():
            shutil.rmtree(copy)
        shutil.copytree(a.dir, copy, ignore=shutil.ignore_patterns("takes", ".hyperframes", "*.mp4"))
        page = copy / "index.html"
        page.write_text(re.sub(r'\sdata-(fx-chain|fx-carve|automation)="[^"]*"', "", page.read_text()))
        if name == "carved":
            music.carve(copy, a.strength)
        page.write_text(re.sub(r'(<audio id="voice-[^>]*data-volume=")[^"]*"', r'\g<1>0"', page.read_text()))
        mixes[name] = copy / "mix.m4a"
        done = lib.hyperframes("audio", "--export-mix", mixes[name], "--dir", copy)
        if not mixes[name].exists():
            raise SystemExit("export failed: " + (done.stderr or done.stdout)[-400:])
    rows = []
    for kind, spans in (("speech", voices), ("gap", gaps)):
        for s, e in spans:
            s2, e2 = (s + 0.3, e - 0.2) if kind == "speech" else (s + 0.6, e - 0.3)     # away from the ramps
            if e2 - s2 < 0.3:
                continue
            plain, carved = level(mixes["plain"], s2, e2 - s2), level(mixes["carved"], s2, e2 - s2)
            rows.append(dict(kind=kind, start=f"{s:.1f}", end=f"{e:.1f}", plain=f"{plain:.1f}", carved=f"{carved:.1f}", change=round(carved - plain, 1)))
    lib.table([dict(r, change=f"{r['change']:+.1f}") for r in rows], ["kind", "start", "end", "plain", "carved", "change"])
    mean = lambda k: sum(r["change"] for r in rows if r["kind"] == k) / max(1, sum(r["kind"] == k for r in rows))
    print(f"Music level, mean change with the carve (dB): in speech {mean('speech'):+.1f}, in gaps {mean('gap'):+.1f}. Strength {a.strength:g}.")


if __name__ == "__main__":
    main()
