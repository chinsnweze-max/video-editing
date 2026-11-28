#!/usr/bin/env python3
"""Jump-cut a talking-head take: remove pauses, add natural punch-ins, optional slight speed-up.

Usage: python3 tighten_gaps.py VIDEO TRANSCRIPT.json OUT.mp4
         [--max-gap 0.15] [--pad 0.05] [--keep-beat 0.6]
         [--zooms 1,1.08,1,1.14] [--min-zoom-span 1.0] [--speed 1.0]

- Silences longer than --max-gap collapse to ~2*pad. A pause right after a
  sentence that ends in "?" or "!" keeps up to --keep-beat seconds, so a reaction
  beat lands (Ref B: "Duh, right?").
- Punch-ins (Ref B-style framing changes, kept subtle): the zoom only changes on
  a cut, cycling through --zooms. Spans shorter than --min-zoom-span keep the
  previous zoom, so there's no flicker. The crop is biased slightly upward
  (towards the face). Use --zooms 1 to turn it off.
- --speed 1.05-1.10 for a slightly snappier delivery (pitch preserved). Don't go
  above 1.1: it starts to sound sped up.
Writes OUT.mp4 and OUT.mp4.cuts.json (cut times in the OUTPUT timeline, used by add_sfx.py).
Re-run transcribe.py on OUT.mp4 afterwards for caption timing.
"""
import argparse, json, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--max-gap", type=float, default=0.15)
ap.add_argument("--pad", type=float, default=0.05)
ap.add_argument("--keep-beat", type=float, default=0.6)
ap.add_argument("--zooms", default="1,1.08,1,1.14")
ap.add_argument("--min-zoom-span", type=float, default=1.0)
ap.add_argument("--speed", type=float, default=1.0)
a = ap.parse_args()

W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
    "-show_entries", "stream=width,height", "-of", "csv=p=0", a.video]).decode().strip().split(","))
words = [w for s in json.load(open(a.transcript))["segments"] for w in s["words"]]
spans = []
for k, w in enumerate(words):
    s, e = max(w["start"] - a.pad, 0), w["end"] + a.pad
    beat = 0
    if k and words[k - 1]["word"].strip()[-1:] in "?!":
        beat = min(a.keep_beat, w["start"] - words[k - 1]["end"])
    if spans and s - spans[-1][1] <= max(a.max_gap, beat): spans[-1][1] = max(spans[-1][1], e)
    else: spans.append([s, e])

zooms = [float(z) for z in a.zooms.split(",")]
zi, cur, parts, labels, cuts, tl = 0, zooms[0], [], [], [], 0.0
for i, (s, e) in enumerate(spans):
    if i and (e - s) >= a.min_zoom_span:
        zi = (zi + 1) % len(zooms); cur = zooms[zi]
    v = f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS"
    if cur > 1:
        cw, ch = f"iw/{cur}", f"ih/{cur}"
        v += f",crop={cw}:{ch}:(iw-{cw})/2:(ih-{ch})*0.35"   # biased up, towards the face
    if a.speed != 1: v += f",setpts=PTS/{a.speed}"
    parts.append(v + f",scale={W}:{H},setsar=1[v{i}]")
    au = f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS"
    if a.speed != 1: au += f",atempo={a.speed}"
    d = (e - s) / a.speed
    parts.append(au + f",afade=t=in:d=0.01,afade=t=out:st={max(d-0.01,0):.3f}:d=0.01[a{i}]")
    labels.append(f"[v{i}][a{i}]")
    if i: cuts.append({"time": round(tl, 3), "zoom": cur})
    tl += d
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(spans)}:v=1:a=1[v][a]"
open(a.out + ".filter.txt", "w").write(fc)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-filter_complex_script", a.out + ".filter.txt",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k", a.out], check=True)
json.dump(cuts, open(a.out + ".cuts.json", "w"), indent=1)
print(f"{len(spans)} spans, {len(cuts)} cuts, {tl:.1f}s out of {words[-1]['end']:.1f}s -> {a.out}")
