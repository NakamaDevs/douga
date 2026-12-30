#!/usr/bin/env python3
"""Prompt check: score a composition that an agent made from a PROMPT.md.

The output of a model changes from run to run, so this check does not look
for the same video. It scores the candidate against the reference.json of
the example.

  python3 eval/prompt_check.py --example koba-0.22.0 --candidate DIR
  python3 eval/prompt_check.py --example koba-0.22.0 --candidate DIR --reference-dir references

The gates are pass or fail. The scores are 0 to 1. The key-frame score needs
the reference MP4 file.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "node_modules" / ".bin" / "hyperframes"
ENV = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1")
WEIGHTS = dict(text=0.4, structure=0.2, style=0.15, key_frames=0.25)
SKIP = {"script", "style", "svg"}
VOID = {"meta", "link", "img", "br", "hr", "input", "source"}


def norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()


class Page(HTMLParser):
    """Collects the root attributes, the clips, and the text of each clip."""

    def __init__(self):
        super().__init__()
        self.stack, self.root, self.clips, self.media, self.skip = [], None, [], [], 0
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("audio", "video"):
            self.media.append(tag)
        if tag in VOID:
            return
        clip = None
        if "data-composition-id" in a and self.root is None:
            self.root = a
        elif "data-start" in a and "data-duration" in a:
            clip = dict(start=float(a["data-start"]), duration=float(a["data-duration"]), parts=[])
            self.clips.append(clip)
        self.stack.append((tag, clip))
        self.skip += tag in SKIP

    def handle_endtag(self, tag):
        while self.stack:
            name, _ = self.stack.pop()
            self.skip -= name in SKIP
            if name == tag:
                break

    def handle_data(self, data):
        if self.skip:
            return
        self.text.append(data)
        for _, clip in self.stack:
            if clip:
                clip["parts"].append(data)


def has(parts, wanted):
    """True if the text is there. Letters can be in one element each."""
    return norm(wanted) in norm(" ".join(parts)) or norm(wanted).replace(" ", "") in norm("".join(parts)).replace(" ", "")


def ssim(a, b, width, height):
    graph = f"[0:v]scale={width}:{height}[x];[1:v]scale={width}:{height}[y];[x][y]ssim"
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", str(a), "-i", str(b), "-lavfi", graph, "-f", "null", "-"], capture_output=True, text=True).stderr
    found = re.search(r"All:([\d.]+)", out)
    return float(found.group(1)) if found else None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--example", required=True)
    parser.add_argument("--candidate", required=True, type=Path, help="project folder with index.html")
    parser.add_argument("--project", help="project name in reference.json; default: the first")
    parser.add_argument("--reference-dir", type=Path, default=ROOT / "references")
    parser.add_argument("--json", type=Path, help="write the result to this file")
    args = parser.parse_args()
    ref = json.loads((ROOT / "examples" / args.example / "reference.json").read_text())
    project = next(p for p in ref["projects"] if not args.project or p["name"] == args.project)
    source = (args.candidate / "index.html").read_text()
    page = Page()
    page.feed(source)
    root = page.root or {}
    total = float(root.get("data-duration", 0))
    scenes = [c for c in page.clips if c["duration"] < total - 0.01 and norm(" ".join(c["parts"]))]

    check = subprocess.run(["nice", str(HF), "check", str(args.candidate)], capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL)
    gates = {
        "hyperframes check passes": check.returncode == 0,
        "size is the same": (root.get("data-width"), root.get("data-height")) == (str(project["width"]), str(project["height"])),
        "duration within 15 %": total > 0 and abs(total - ref["duration"]) <= 0.15 * ref["duration"],
        "no sound": ref["audio"] or not page.media,
        "each scene stays 1.5 s or more": bool(scenes) and min(c["duration"] for c in scenes) >= 1.5,
    }

    wanted = [t for scene in ref["scenes"] for t in scene["texts"]]
    found = [t for t in wanted if has(page.text, t)]
    text_score = len(found) / len(wanted)

    # Structure: the number of scenes, and the order of the first text of each scene.
    count_score = max(0.0, 1 - abs(len(scenes) - len(ref["scenes"])) / len(ref["scenes"]))
    starts, last = [], -1.0
    for scene in ref["scenes"]:
        hits = sorted(c["start"] for c in scenes if has(c["parts"], scene["texts"][0]))
        later = [h for h in hits if h > last]  # a text such as the product name can be in two scenes
        start = (later or hits or [None])[0]
        starts.append(start)
        last = start if start is not None else last
    known = [s for s in starts if s is not None]
    in_order = sum(a <= b for a, b in zip(known, known[1:])) / max(1, len(known) - 1) if len(known) > 1 else 0.0
    structure_score = 0.5 * count_score + 0.5 * in_order * len(known) / len(starts)

    def short(colour):  # "#ffffff" can be "#fff" in the page
        h = colour.lower().lstrip("#")
        return "#" + h[0] + h[2] + h[4] if h[0] == h[1] and h[2] == h[3] and h[4] == h[5] else colour.lower()

    low = source.lower()
    colours = [c for c in ref["palette"] if c.lower() in low or re.search(re.escape(short(c)) + r"(?![0-9a-f])", low)]
    style_score = 0.8 * len(colours) / len(ref["palette"]) + 0.2 * (ref["font"].lower() in source.lower())

    key_score, key_values = None, []
    original = args.reference_dir / project["reference"]["file"]
    if original.exists() and total > 0:
        times = [round(t * total / ref["duration"], 2) for t in ref["key_frames"]]
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["nice", str(HF), "snapshot", str(args.candidate), "--no-end", "--at", ",".join(map(str, times)), "--out", tmp],
                           capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL)
            shots = sorted(Path(tmp).glob("frame-*.png"))
            for shot, t in zip(shots, ref["key_frames"]):
                frame = Path(tmp) / f"ref-{t}.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(original), "-frames:v", "1", str(frame)])
                value = ssim(shot, frame, project["width"], project["height"])
                if value is not None:
                    key_values.append(round(value, 4))
        if key_values:
            key_score = sum(key_values) / len(key_values)

    scores = dict(text=round(text_score, 3), structure=round(structure_score, 3), style=round(style_score, 3),
                  key_frames=None if key_score is None else round(key_score, 3))
    used = {k: v for k, v in scores.items() if v is not None}
    overall = sum(WEIGHTS[k] * v for k, v in used.items()) / sum(WEIGHTS[k] for k in used)
    result = dict(
        example=ref["id"], project=project["name"], candidate=str(args.candidate), gates=gates, gates_pass=all(gates.values()),
        scores=scores, overall=round(overall, 3),
        detail=dict(duration=total, reference_duration=ref["duration"], scenes=len(scenes), reference_scenes=len(ref["scenes"]),
                    texts_found=len(found), texts_wanted=len(wanted), texts_missing=[t for t in wanted if t not in found],
                    colours_found=colours, key_frame_ssim=key_values, check_tail=check.stdout[-600:] if check.returncode else ""),
    )
    print(json.dumps(result, indent=2))
    if args.json:
        args.json.write_text(json.dumps(result, indent=2) + "\n")
    sys.exit(0 if result["gates_pass"] else 1)


if __name__ == "__main__":
    main()
