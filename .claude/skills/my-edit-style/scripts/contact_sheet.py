#!/usr/bin/env python3
"""Build labelled contact sheets of frames sampled from a video.

Usage:
  python3 contact_sheet.py VIDEO OUTDIR --every 2          # one frame every 2s
  python3 contact_sheet.py VIDEO OUTDIR --times 0.5 1 1.5  # specific times
  python3 contact_sheet.py VIDEO OUTDIR --start 0 --end 5 --every 0.25  # hook close-up
Writes OUTDIR/sheet_NN.png grids (default 4x3) with timestamps burned in.
"""
import argparse, os, subprocess
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("outdir")
ap.add_argument("--every", type=float, default=2.0)
ap.add_argument("--start", type=float, default=0.0)
ap.add_argument("--end", type=float)
ap.add_argument("--times", type=float, nargs="*")
ap.add_argument("--cols", type=int, default=4); ap.add_argument("--rows", type=int, default=3)
ap.add_argument("--width", type=int, default=360, help="thumbnail width")
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
      "format=duration", "-of", "csv=p=0", a.video]).decode())
end = min(a.end or dur, dur - 0.2)
times = a.times or [round(a.start + i * a.every, 3) for i in range(int((end - a.start) / a.every) + 1)]

thumbs = []
for t in times:
    f = os.path.join(a.outdir, f"f_{t:08.3f}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", a.video,
                    "-frames:v", "1", "-vf", f"scale={a.width}:-2", f], check=True)
    if not os.path.exists(f): continue  # past the last decodable frame
    im = Image.open(f).convert("RGB"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 80, 20], fill="black"); d.text((4, 4), f"{t:.2f}s", fill="yellow")
    thumbs.append(im); os.remove(f)
per = a.cols * a.rows
for n in range(0, len(thumbs), per):
    batch = thumbs[n:n + per]; w, h = batch[0].size
    sheet = Image.new("RGB", (w * a.cols, h * ((len(batch) - 1) // a.cols + 1)), "white")
    for i, im in enumerate(batch):
        sheet.paste(im, ((i % a.cols) * w, (i // a.cols) * h))
    sheet.save(os.path.join(a.outdir, f"sheet_{n // per:02d}.png"))
print(f"{len(thumbs)} frames -> {a.outdir}")
