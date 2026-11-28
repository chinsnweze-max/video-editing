#!/usr/bin/env python3
"""Jump-cut a talking-head take by removing pauses between words.

Usage: python3 tighten_gaps.py VIDEO TRANSCRIPT.json OUT.mp4 [--max-gap 0.15] [--pad 0.05]
         [--punch 1.12] [--punch-every 2]
Keeps speech spans, collapses any silence longer than --max-gap down to ~2*pad.
--punch alternates a digital zoom (crop+scale) on every Nth kept span, the
"punch-in on a jump cut" trick (Ref B uses framing changes on cuts -- see SKILL.md).
Re-run transcribe.py on OUT.mp4 afterwards for caption timing.
"""
import argparse, json, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--max-gap", type=float, default=0.15)
ap.add_argument("--pad", type=float, default=0.05)
ap.add_argument("--punch", type=float, default=1.0)
ap.add_argument("--punch-every", type=int, default=2)
a = ap.parse_args()

W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
    "-show_entries", "stream=width,height", "-of", "csv=p=0", a.video]).decode().split(","))
words = [w for s in json.load(open(a.transcript))["segments"] for w in s["words"]]
spans = []
for w in words:
    s, e = max(w["start"] - a.pad, 0), w["end"] + a.pad
    if spans and s - spans[-1][1] <= a.max_gap: spans[-1][1] = max(spans[-1][1], e)
    else: spans.append([s, e])
parts, labels = [], []
for i, (s, e) in enumerate(spans):
    v = f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS"
    if a.punch > 1 and i % a.punch_every == 1:
        z = a.punch
        v += f",crop=iw/{z}:ih/{z}"
    parts.append(v + f",scale={W}:{H},setsar=1[v{i}]")
    parts.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,"
                 f"afade=t=out:st={max(e-s-0.01,0):.3f}:d=0.01[a{i}]")
    labels.append(f"[v{i}][a{i}]")
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(spans)}:v=1:a=1[v][a]"
open(a.out + ".filter.txt", "w").write(fc)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-filter_complex_script", a.out + ".filter.txt",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k", a.out], check=True)
kept = sum(e - s for s, e in spans)
print(f"{len(spans)} spans kept, {kept:.1f}s of {words[-1]['end']:.1f}s -> {a.out}")
