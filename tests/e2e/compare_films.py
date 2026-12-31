"""Compare two projects with voice and music: length, scenes, texts, and where each voice starts.

Use: python3 tests/e2e/compare_films.py REFERENCE_DIR NEW_DIR
The rendered video of a project is DIR.mp4 beside the folder, when it exists.
The voice starts are measured in a mix with the music turned off
(`hyperframes audio --export-mix` on a copy). The two folders are not changed.
"""
import json, re, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import lib, voice


def facts(folder):
    folder = Path(folder)
    film = lib.Film(folder)
    cues = json.loads((folder / "cues.json").read_text())["cues"]
    clips = film.audio()
    video = folder.parent / (folder.name + ".mp4")
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "film"
        shutil.copytree(folder, copy, ignore=shutil.ignore_patterns("takes", ".hyperframes", "*.mp4"))
        page = copy / "index.html"
        page.write_text(re.sub(r'(<audio id="music"[^>]*data-volume=")[^"]*"', r'\g<1>0"', page.read_text()))
        mix = copy / "voice.m4a"
        lib.hyperframes("audio", "--export-mix", mix, "--dir", copy)
        parts = voice.sounds(mix, -45, 0.25) if mix.exists() else []
    starts = {}
    for c in cues:
        mine = [a for a, b in parts if c["start"] - 0.5 <= a < c["start"] + c["available"]]
        starts[c["id"]] = round(mine[0], 2) if mine else None
    return dict(duration=film.duration, video=round(lib.duration(video), 2) if video.exists() else None,
                scenes=[(s["id"], s["start"], s["duration"]) for s in film.scenes], scene_text=[s["text"] for s in film.scenes],
                cues={c["id"]: c for c in cues}, clips=clips, starts=starts, music=clips.get("music", {}))


def main():
    ref, new = facts(sys.argv[1]), facts(sys.argv[2])
    same = lambda a, b: "same" if a == b else "DIFFERENT"
    print(f"film length (s):   {ref['duration']} | {new['duration']} | {same(ref['duration'], new['duration'])}")
    print(f"video length (s):  {ref['video']} | {new['video']} | {same(ref['video'], new['video'])}")
    print(f"scenes:            {len(ref['scenes'])} | {len(new['scenes'])} | starts and lengths {same(ref['scenes'], new['scenes'])}")
    print(f"text on screen:    {same(ref['scene_text'], new['scene_text'])}")
    print(f"music:             volume {ref['music'].get('volume')} | {new['music'].get('volume')}, start {ref['music'].get('start')} | {new['music'].get('start')}, "
          f"length {ref['music'].get('duration')} | {new['music'].get('duration')}")
    rows, worst = [], 0.0
    for cid, c in ref["cues"].items():
        n = new["cues"].get(cid, {})
        a, b = ref["clips"].get(f"voice-{cid}", {}), new["clips"].get(f"voice-{cid}", {})
        ra, rb = ref["starts"].get(cid), new["starts"].get(cid)
        if ra is not None and rb is not None:
            worst = max(worst, abs(ra - c["start"]), abs(rb - c["start"]))
        rows.append(dict(cue=cid, text=same(c["text"], n.get("text")), cue_start=c["start"], ref_voice=ra, new_voice=rb,
                         ref_length=a.get("duration"), new_length=b.get("duration"),
                         length_change=f"{b.get('duration', 0) - a.get('duration', 0):+.2f}" if a and b else ""))
    lib.table(rows, ["cue", "text", "cue_start", "ref_voice", "new_voice", "ref_length", "new_length", "length_change"])
    print(f"Largest distance of a voice start from its cue, in the two projects: {worst:.2f} s")


if __name__ == "__main__":
    main()
