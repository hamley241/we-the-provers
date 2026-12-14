"""Encode the frames of record.mjs into the cloth video: 2 s on the first date, 0.7 s on each date, 4 s on the last.
Usage: python3 -I launch/video/encode.py DIR   (DIR holds frames/*.png; writes DIR/cloth.mp4)"""
import pathlib, subprocess, sys

d = pathlib.Path(sys.argv[1])
fr = sorted((d / "frames").glob("*.png"))
assert fr, "no frames"
lines = []
for i, f in enumerate(fr):
    lines += [f"file '{f}'", f"duration {2.0 if i == 0 else 4.0 if i == len(fr) - 1 else 0.7}"]
lines.append(f"file '{fr[-1]}'")
(d / "list.txt").write_text("\n".join(lines) + "\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "list.txt"),
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart",
                str(d / "cloth.mp4")], check=True)
print(d / "cloth.mp4")
