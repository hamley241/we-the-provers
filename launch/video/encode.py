"""Encode the frames of record.mjs into the cloth video. Each date shows for 0.5 s (the first, with no note, 0.4 s), longer when its note
(frames/captions.json, the line under the date) has words to read: 0.5 s + 0.03 s a word, at most 1 s. The last
date shows for 0.8 s more than that (about 3 s on screen, because the list ends with the last frame again).
Usage: python3 -I launch/video/encode.py DIR   (DIR holds frames/*.png and frames/captions.json; writes DIR/cloth.mp4)"""
import json, pathlib, subprocess, sys

d = pathlib.Path(sys.argv[1])
fr = sorted((d / "frames").glob("*.png"))
assert fr, "no frames"
cap = json.loads((d / "frames" / "captions.json").read_text())
assert len(cap) == len(fr), "one note for each frame"
dur = [min(1.0, 0.5 + 0.03 * len(c.split())) if c else 0.4 for c in cap]
dur[-1] += 0.8
lines = []
for f, t in zip(fr, dur):
    lines += [f"file '{f}'", f"duration {t:.2f}"]
lines.append(f"file '{fr[-1]}'")
(d / "list.txt").write_text("\n".join(lines) + "\n")
for c, t in zip(cap, dur):
    print(f"{t:4.2f} s  {c}")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "list.txt"),
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart",
                str(d / "cloth.mp4")], check=True)
print(d / "cloth.mp4")
