# Dress code (charity auction): three overlapping takes; join without repeats, frame-exact at 30fps, 1080x1920 from 4K, 12 ms fades at joins.
import json, subprocess
FPS = 30
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
# The takes overlap: k2 starts 0.107 s before k1 ends (k2 t=0 == k1 t=25.02), k3 starts 0.061 s before k2 ends (k3 t=0 == k2 t=25.035).
# Join 1: k1 to 25.00, k2 from 0 -> cut sits in the gap between "can't" and "emphasize". Join 2: k2 to 25.067, k3 from frame 1 (=k2 25.068) -> continuous.
SEG = [("k1.mov", 0, 750), ("k2.mov", 0, 752), ("k3.mov", 1, int(dur("k3.mov") * FPS))]
tl, t, fc, inputs, lab = [], 0.0, [], [], []
for k, (f, fa, fb) in enumerate(SEG):
    a, b = fa / FPS, fb / FPS; d = b - a
    inputs += ["-i", f]
    fc.append(f"[{k}:v]fps={FPS},trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,setsar=1[v{k}]")
    fc.append(f"[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d-0.012:.4f}:d=0.012[a{k}]")
    lab.append(f"[v{k}][a{k}]"); tl.append(dict(src=f, a=a, b=b, out=round(t, 4), kind="talk")); t += d
fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=1[v][a]")
open("base.filter.txt", "w").write(";\n".join(fc))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", "base.filter.txt", "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
    "-r", str(FPS), "-c:a", "pcm_s16le", "base_raw.mov"], check=True)
json.dump(tl, open("timeline.json", "w"), indent=1); print(round(t, 4), tl)
