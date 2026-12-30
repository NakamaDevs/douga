"""Synthetic takes for the recorder test: a local macOS voice, with planned timing errors."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, "tools")
import voice, lib
S = Path(sys.argv[1]); film = S / "film"; out = S / "fake"; out.mkdir(exist_ok=True)
doc = json.loads((film / "cues.json").read_text())
edit = {"c2": "Shelf. One shelf for every book.", "c9": "Shelf. Try it today."}
for c in doc["cues"]:
    c["text"] = edit.get(c["id"], c["text"])
(film / "cues.json").write_text(json.dumps(doc, indent=1) + "\n")
#        late (s)  speech length (s) or None   words said, when not the script
plan = {"c1": (0.0, None, None), "c2": (0.0, 3.05, None), "c3": (-0.3, None, None), "c4": (0.6, None, None),
        "c5": (0.0, None, "Follow your process."), "c6": (0.0, None, None), "c7": (0.0, None, None),
        "c8": (0.0, 3.0, None), "c9": (0.0, None, None)}
truth = {}
for c in doc["cues"]:
    late, length, said = plan[c["id"]]
    raw, clean = out / f"{c['id']}.aiff", out / f"{c['id']}.speech.wav"
    subprocess.run(["say", "-o", raw, said or c["text"]], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "48000", "-ac", "1", "-af", "apad=pad_dur=1", out / "tmp.wav"], check=True)
    parts = voice.sounds(out / "tmp.wav", -50)
    a, b = parts[0][0], parts[-1][1]
    cut = lambda tempo: subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", out / "tmp.wav", "-af", f"atempo={tempo:.4f}", clean], check=True)
    cut(1.0)
    if length:                                   # stretch to the planned length of the sound, measured, not assumed
        cut((b - a) / length)
    graph = f"anullsrc=r=48000:cl=mono:d={2.0 + late}[a];anullsrc=r=48000:cl=mono:d=5[c];[a][0:a][c]concat=n=3:v=0:a=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clean, "-filter_complex", graph, "-ac", "2", "-c:a", "pcm_s16le", out / f"{c['id']}.capture.wav"], check=True)
    real = voice.sounds(out / f"{c['id']}.capture.wav", -50)
    truth[c["id"]] = dict(late=round(real[0][0] - 2.0, 3), speech=round(real[-1][1] - real[0][0], 3), said=said or c["text"])
(out / "truth.json").write_text(json.dumps(truth, indent=1))
lib.table([dict(cue=k, **v) for k, v in truth.items()], ["cue", "late", "speech", "said"])
