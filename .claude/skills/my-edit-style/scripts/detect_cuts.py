#!/usr/bin/env python3
"""Detect hard cuts via ffmpeg scene score; print cut list + shot-length stats.

Usage: python3 detect_cuts.py VIDEO [--threshold 0.3] [--json out.json]
Lower threshold (~0.2) also catches zoom punches / whip transitions;
higher (~0.4) only clean hard cuts. Eyeball results with contact_sheet.py.
"""
import argparse, json, re, statistics, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--threshold", type=float, default=0.3)
ap.add_argument("--json")
a = ap.parse_args()

dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
      "format=duration", "-of", "csv=p=0", a.video]).decode())
p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-an", "-vf",
    f"select='gt(scene,{a.threshold})',metadata=print:file=-", "-f", "null", "-"],
    capture_output=True, text=True)
cuts, scores = [], []
for line in p.stdout.splitlines():
    m = re.search(r"pts_time:([\d.]+)", line)
    if m: cuts.append(float(m.group(1)))
    m = re.search(r"scene_score=([\d.]+)", line)
    if m: scores.append(float(m.group(1)))
# merge detections closer than 0.2s (flash frames / transitions)
merged = []
for c in cuts:
    if not merged or c - merged[-1] > 0.2: merged.append(c)
bounds = [0.0] + merged + [dur]
shots = [b - a_ for a_, b in zip(bounds, bounds[1:])]
for i, c in enumerate(merged):
    print(f"{c:8.3f}")
print(f"\nduration={dur:.1f}s cuts={len(merged)} cuts/min={len(merged)/dur*60:.1f}")
print(f"shot length: mean={statistics.mean(shots):.2f}s median={statistics.median(shots):.2f}s "
      f"min={min(shots):.2f}s max={max(shots):.2f}s")
first10 = [c for c in merged if c < 10]
print(f"cuts in first 10s: {len(first10)}  first 3s: {sum(c < 3 for c in merged)}")
if a.json:
    json.dump({"duration": dur, "cuts": merged, "shots": shots}, open(a.json, "w"), indent=1)
