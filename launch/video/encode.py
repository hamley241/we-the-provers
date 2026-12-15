"""Encode the frames of record.mjs into the cloth video. The time of each frame comes from its note in
frames/plan.json: 2.0 s for the first day (the question and the text of 1787), 0.65 s + 0.03 s a word of the note
(at most 1.25 s) for each later day, 0.4 s more for Prohibition and its repeal, 1.2 s for the last day, and 4.5 s
for the ending card.
Usage: python3 -I launch/video/encode.py DIR   (DIR holds frames/*.png and frames/plan.json; writes DIR/cloth.mp4)"""
import json, pathlib, subprocess, sys

d = pathlib.Path(sys.argv[1])
fr = sorted((d / "frames").glob("*.png"))
plan = json.loads((d / "frames" / "plan.json").read_text())
assert fr and len(plan) == len(fr), "one plan entry for each frame"
assert plan[-1].get("end"), "the last frame is the ending card"
dur = []
for i, p in enumerate(plan):
    if p.get("end"):
        t = 4.5
    elif i == 0:
        t = 2.0
    elif i == len(plan) - 2:
        t = 1.2
    else:
        t = min(1.25, 0.65 + 0.03 * len(p["note"].split())) + (0.4 if p.get("prohibition") else 0)
    dur.append(t)
lines = []
for f, t in zip(fr, dur):
    lines += [f"file '{f}'", f"duration {t:.2f}"]
lines.append(f"file '{fr[-1]}'")
(d / "list.txt").write_text("\n".join(lines) + "\n")
for p, t in zip(plan, dur):
    print(f"{t:4.2f} s  {p['date']}: {p['note']}")
print(f"{sum(dur):.1f} s in all")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "list.txt"),
                "-vf", "fps=30,format=yuv420p", "-t", f"{sum(dur):.2f}", "-c:v", "libx264", "-crf", "20",
                "-movflags", "+faststart", str(d / "cloth.mp4")], check=True)
print(d / "cloth.mp4")
