# Join the clips in speech order, frame-exact, no pause removal, no volume processing, CapCut end card dropped.
import json, subprocess
FPS = 30
ORDER = [("c4.mov", 0.0, None), ("c3.mov", 0.0, None), ("c1.mov", 0.0, None), ("c2.mov", 0.0, 12.30)]
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
segs, tl, t = [], [], 0.0
for k, (f, a, b) in enumerate(ORDER):
    b = b if b is not None else dur(f)
    fa, fb = round(a * FPS), int(b * FPS)                      # whole frames only
    a2, b2 = fa / FPS, fb / FPS
    segs.append((k, f, a2, b2)); tl.append(dict(src=f, a=a2, b=b2, out=round(t, 4), kind="talk", zoom=1.0)); t += b2 - a2
inputs = []; fc = []; lab = []
for k, f, a, b in segs:
    inputs += ["-i", f]
    fc.append(f"[{k}:v]fps={FPS},trim=start_frame={round(a*FPS)}:end_frame={round(b*FPS)},setpts=PTS-STARTPTS,scale=1080:1920,setsar=1[v{k}]")
    fc.append(f"[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[a{k}]")
    lab.append(f"[v{k}][a{k}]")
fc.append("".join(lab) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
open("base.filter.txt", "w").write(";\n".join(fc))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", "base.filter.txt", "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "base.mp4"], check=True)
json.dump(tl, open("timeline.json", "w"), indent=1)
print(f"total {t:.3f}s"); [print(x) for x in tl]
