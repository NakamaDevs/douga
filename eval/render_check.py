#!/usr/bin/env python3
"""Render check: committed source + pinned tools must give the reference video.

It renders each project of each example and compares frames, not file hashes.

  python3 eval/render_check.py                      # render once, compare with the references
  python3 eval/render_check.py --twice              # also render a second time and compare the two
  python3 eval/render_check.py --example koba-0.22.0
  python3 eval/render_check.py --reference-dir DIR  # folder with the reference MP4 files

Run `npm ci` and `python3 scripts/setup.py` first. Renders run one at a time.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "node_modules" / ".bin" / "hyperframes"
ENV = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1")
# Limits for a comparison with the reference video.
SSIM_MEAN, SSIM_MIN = 0.995, 0.97
# Limit for two renders of the same source on one machine.
SSIM_TWICE = 0.999


def run(command, **more):
    return subprocess.run(command, capture_output=True, text=True, env=ENV, **more)


def render(project, args, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    done = run(["nice", str(HF), "render", str(project), *args, "--quiet", "--output", str(output)], stdin=subprocess.DEVNULL)
    if done.returncode != 0 or not output.exists():
        sys.exit(f"render failed for {project}:\n{(done.stdout + done.stderr)[-2000:]}")


def probe(video):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
               "stream=width,height,r_frame_rate,nb_read_frames,codec_name,pix_fmt,chroma_location:stream_tags=encoder:format=duration", "-of", "json", str(video)]).stdout
    data = json.loads(out)
    stream = data["streams"][0]
    audio = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(video)]).stdout.strip()
    return dict(width=stream["width"], height=stream["height"], fps=stream["r_frame_rate"], frames=int(stream["nb_read_frames"]),
                duration=round(float(data["format"]["duration"]), 3), codec=stream["codec_name"], pix_fmt=stream["pix_fmt"], audio=bool(audio),
                chroma_location=stream.get("chroma_location", "unspecified"), encoder=stream.get("tags", {}).get("encoder", "unknown"))


def frame_hashes(video):
    out = run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0", "-f", "framemd5", "-"]).stdout
    return [line.split(",")[-1].strip() for line in out.splitlines() if line and not line.startswith("#")]


def compare(a, b):
    """Frame-by-frame numbers for two videos of the same size."""
    pa, pb = probe(a), probe(b)
    result = dict(a=pa, b=pb, same_form=all(pa[k] == pb[k] for k in ("width", "height", "fps", "frames")))
    # A tag, not a pixel difference. It is reported apart and does not change the numbers below.
    result["chroma_location_differs"] = pa["chroma_location"] != pb["chroma_location"]
    result["encoder_differs"] = pa["encoder"] != pb["encoder"]
    if not result["same_form"]:
        return result
    ha, hb = frame_hashes(a), frame_hashes(b)
    result["identical_frames"] = sum(x == y for x, y in zip(ha, hb))
    with tempfile.TemporaryDirectory() as tmp:
        ssim_file, psnr_file = Path(tmp) / "ssim.txt", Path(tmp) / "psnr.txt"
        # FFmpeg converts one input when the chroma location tags are different, and
        # then the same pixels give an SSIM below 1. Give both inputs the same tag.
        same_tag = "setparams=chroma_location=left"
        graph = (f"[0:v]{same_tag},split[a1][a2];[1:v]{same_tag},split[b1][b2];"
                 f"[a1][b1]ssim=stats_file={ssim_file};[a2][b2]psnr=stats_file={psnr_file}")
        run(["nice", "ffmpeg", "-v", "error", "-i", str(a), "-i", str(b), "-lavfi", graph, "-f", "null", "-"])
        ssim = [float(x) for x in re.findall(r"All:([\d.]+)", ssim_file.read_text())]
        psnr = [float("inf") if x == "inf" else float(x) for x in re.findall(r"psnr_avg:(inf|[\d.]+)", psnr_file.read_text())]
    worst = min(range(len(ssim)), key=ssim.__getitem__)
    finite = [x for x in psnr if x != float("inf")]
    result.update(
        ssim_mean=round(sum(ssim) / len(ssim), 6), ssim_min=round(ssim[worst], 6), worst_frame=worst,
        worst_second=round(worst / eval(pa["fps"]), 2), frames_below_0_99=sum(x < 0.99 for x in ssim),
        psnr_min_db=round(min(finite), 2) if finite else None, psnr_mean_db=round(sum(finite) / len(finite), 2) if finite else None,
    )
    return result


def note(name, other, result):
    """One line for each tag or encoder difference, apart from the pixel numbers."""
    if result.get("chroma_location_differs"):
        print(f"note: {name}: chroma_location is {result['a']['chroma_location']} in the render and "
              f"{result['b']['chroma_location']} in the {other}. This is a tag, not a pixel difference.", flush=True)
    if result.get("encoder_differs"):
        print(f"note: {name}: encoder is {result['a']['encoder']} in the render and {result['b']['encoder']} in the {other}.", flush=True)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--example", action="append", help="example id; default: all")
    parser.add_argument("--twice", action="store_true", help="render two times and compare the two renders")
    parser.add_argument("--reference-dir", type=Path, default=ROOT / "references", help="folder with the reference MP4 files")
    parser.add_argument("--out", type=Path, default=ROOT / "out", help="folder for the renders and report.json")
    args = parser.parse_args()
    report, ok = [], True
    for ref_file in sorted((ROOT / "examples").glob("*/reference.json")):
        ref = json.loads(ref_file.read_text())
        if args.example and ref["id"] not in args.example:
            continue
        for project in ref["projects"]:
            name = f"{ref['id']}-{project['name']}"
            folder = ref_file.parent / project["dir"]
            first = args.out / f"{name}.mp4"
            render(folder, project["render_args"], first)
            form = probe(first)
            row = dict(name=name, sha256=sha256(first), bytes=first.stat().st_size, form=form, checks={})
            want = dict(width=project["width"], height=project["height"], frames=project["frames"], fps=f"{ref['fps']}/1", audio=ref["audio"])
            row["checks"]["form"] = all(form[k] == v for k, v in want.items())
            if args.twice:
                second = args.out / f"{name}.second.mp4"
                render(folder, project["render_args"], second)
                row["second_sha256"] = sha256(second)
                row["twice"] = compare(first, second)
                note(name, "second render", row["twice"])
                row["checks"]["twice"] = row["twice"].get("ssim_min", 0) >= SSIM_TWICE
            original = args.reference_dir / project["reference"]["file"]
            if original.exists():
                row["reference_hash_ok"] = sha256(original) == project["reference"]["sha256"]
                row["reference"] = compare(first, original)
                r = row["reference"]
                note(name, "reference", r)
                row["checks"]["reference"] = bool(row["reference_hash_ok"] and r["same_form"] and r["ssim_mean"] >= SSIM_MEAN and r["ssim_min"] >= SSIM_MIN)
            else:
                row["reference"] = f"not found: {original}"
            ok = ok and all(row["checks"].values())
            report.append(row)
            print(json.dumps(row, indent=2), flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print("render check:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
