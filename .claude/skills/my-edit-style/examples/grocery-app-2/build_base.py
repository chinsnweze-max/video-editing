# Join n2 then n1 frame-exact at 30fps, bottom-anchored 4K crop (face sits higher), base at 1440x2560.
import json, subprocess
FPS = 30
SEG = [("n2.mov", 0, 603), ("n1.mov", 0, 588)]   # frames at 30fps: n2 cut before the "ingre-" restart, n1 starts on "ingredient swaps"
tl, t, fc, inputs, lab = [], 0.0, [], [], []
for k, (f, fa, fb) in enumerate(SEG):
    a, b = fa / FPS, fb / FPS; d = b - a
    inputs += ["-i", f]
    fc.append(f"[{k}:v]fps={FPS},trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS,crop=1800:3200:180:640,scale=1440:2560:flags=lanczos,setsar=1[v{k}]")
    fc.append(f"[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d-0.012:.4f}:d=0.012[a{k}]")
    lab.append(f"[v{k}][a{k}]"); tl.append(dict(src=f, a=a, b=b, out=round(t, 4), kind="talk")); t += d
fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=1[v][a]")
open("base.filter.txt", "w").write(";\n".join(fc))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", "base.filter.txt", "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
    "-r", str(FPS), "-c:a", "pcm_s16le", "base_raw.mov"], check=True)
json.dump(tl, open("timeline.json", "w"), indent=1); print(round(t, 4), tl)
