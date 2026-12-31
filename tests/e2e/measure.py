"""Measure where each voice starts and ends in the rendered file, against its cue."""
import json, sys
sys.path.insert(0, "tools")
import voice, lib
film, video = sys.argv[1], sys.argv[2]
cues = json.load(open(film + "/cues.json"))["cues"]
parts = voice.sounds(video, -50, 0.25)
rows = []
for c in cues:
    mine = [(a, b) for a, b in parts if c["start"] - 1.0 <= a < c["start"] + c["available"]]
    a, b = mine[0][0], mine[-1][1]
    rows.append(dict(cue=c["id"], cue_start=f"{c['start']:.2f}", voice_start=f"{a:.3f}", start_error=f"{a - c['start']:+.3f}",
                     voice_end=f"{b:.3f}", slot_end=f"{c['start'] + c['available']:.2f}", after_slot=f"{max(0, b - c['start'] - c['available']):.3f}"))
lib.table(rows, list(rows[0]))
print("largest start error:", max(abs(float(r["start_error"])) for r in rows), "s; frame at 30 fps = 0.033 s")
