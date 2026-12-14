# Dress code (yacht, French): four overlapping takes in order u1,u4,u2,u3. Each join cut at the quietest frame inside the overlap (+-1/60 s): u1|u4 in "sun|glasses", u4|u2 after "French woman", u2|u3 after "we don't know".
import json, subprocess
FPS = 30
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
SEG = [("u1.mov", 0, 606), ("u4.mov", 1, 601), ("u2.mov", 5, 601), ("u3.mov", 6, int(dur("u3.mov") * FPS))]
tl, t, fc, inputs, lab = [], 0.0, [], [], []
for k, (f, fa, fb) in enumerate(SEG):
    a, b = fa / FPS, fb / FPS; d = b - a
    inputs += ["-i", f]
    fc.append(f"[{k}:v]fps={FPS},trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS,scale=1440:2560:flags=lanczos,setsar=1[v{k}]")
    fc.append(f"[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d-0.012:.4f}:d=0.012[a{k}]")
    lab.append(f"[v{k}][a{k}]"); tl.append(dict(src=f, a=a, b=b, out=round(t, 4), kind="talk")); t += d
fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=1[v][a]")
open("base.filter.txt", "w").write(";\n".join(fc))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", "base.filter.txt", "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
    "-r", str(FPS), "-c:a", "pcm_s16le", "base_raw.mov"], check=True)
json.dump(tl, open("timeline.json", "w"), indent=1); print(round(t, 4), tl)
