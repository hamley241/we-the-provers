"""Make the voiced cloth video (cloth-voice.mp4) from the frames of record.mjs and the narration in voice.mp3.
Each key frame starts when the narrator begins its year (voice-words.json: start times of the words in the take);
the first frame zooms in slowly; the frames between two key frames share the gap after the narrator ends the earlier line, each at least 0.5 s
of the take (taken from the end of that line when the pause is shorter). The audio is played
SPEED times faster (pitch kept), and every time is scaled with it.
Usage: python3 -I launch/video/voiced.py DIR   (DIR holds frames/*.png from record.mjs; writes DIR/cloth-voice.mp4)"""
import json, pathlib, subprocess, sys

SPEED = 1.12
here = pathlib.Path(__file__).resolve().parent
d = pathlib.Path(sys.argv[1])
fr = sorted((d / "frames").glob("*.png"))
plan = json.loads((d / "frames" / "plan.json").read_text())
assert len(fr) == len(plan) == 22 and plan[-1].get("end"), "21 days and the ending card"
w = {x["text"]: x["start"] for x in json.loads((here / "voice-words.json").read_text())["words"]}
dur_voice = json.loads((here / "voice-words.json").read_text())["duration"]
# (frame index, time it starts); a key frame starts on its year, the frames between fill the pause before the next.
key = [(0, 0.0), (1, w["1791:"]), (3, w["1804:"]), (5, w["1865:"]), (6, w["1868:"]), (10, w["1919:"]),
       (14, w["1933:"]), (20, w["By"]), (21, w["But"])]
# where a line ends, the frames between may begin (else they share the whole gap)
free = {1: w["Rights."], 3: w["President."], 6: w["cut."], 10: w["Prohibition."], 14: w["repealed."]}
for k, (i, t) in enumerate(key[:-1]):
    assert plan[i]["date"].endswith({1: "1791", 3: "1804", 5: "1865", 6: "1868", 10: "1919", 14: "1933", 20: "1992"}.get(i, plan[i]["date"][-4:]))
start = [None] * len(fr)
for (i, t), (j, u) in zip(key, key[1:]):
    start[i] = t
    gap = j - i - 1
    if gap:
        a = max(min(free.get(i, t), u - 0.5 * gap), t + 0.8)
        for k in range(1, gap + 1):
            start[i + k] = a + (u - a) * (k - 1) / gap
start[key[-1][0]] = key[-1][1]
end = dur_voice + 1.5
times = [s / SPEED for s in start] + [end / SPEED]
dur = [b - a for a, b in zip(times, times[1:])]
assert all(x > 0.4 for x in dur), dur
def zoom(T):
    """A slow zoom (to 1.08) on the first frame, while the narrator asks the question; none after it."""
    n = int(T * 30)
    return (f"zoompan=z='if(lt(on\\,{n})\\,1+0.08*on/{n}\\,1)':d=1:x='iw/2-iw/zoom/2':y='ih/3-ih/zoom/3'"
            f":s=1080x1350:fps=30")
lines = []
for f, t in zip(fr, dur):
    lines += [f"file '{f}'", f"duration {t:.3f}"]
lines.append(f"file '{fr[-1]}'")
(d / "list-voice.txt").write_text("\n".join(lines) + "\n")
for p, t, s in zip(plan, dur, times):
    print(f"{s:6.2f} s  +{t:4.2f}  {p['date']}")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "list-voice.txt"),
                "-i", str(here / "voice.mp3"), "-filter_complex", f"[0:v]fps=30,{zoom(times[1])},format=yuv420p[v];[1:a]atempo={SPEED}[a]",
                "-map", "[v]", "-map", "[a]", "-t", f"{times[-1]:.2f}", "-c:v", "libx264", "-crf", "20",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(d / "cloth-voice.mp4")], check=True)
print(f"{times[-1]:.1f} s", d / "cloth-voice.mp4")
