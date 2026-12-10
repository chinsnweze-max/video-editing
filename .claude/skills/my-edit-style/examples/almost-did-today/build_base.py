# Replace the 0-2.3s dress placeholder with a fast montage of shots from later in the video; everything after stays untouched.
import json, subprocess
FPS, MONT = 30, 70                      # placeholder ends at frame 70, where "Here's the outfit" footage starts
SHOTS = [(2.5,6),(3.9,5),(4.6,4),(5.0,5),(5.4,4),(6.1,5),(6.6,6),(7.5,5),(8.1,6),(8.7,5),(9.4,4),(10.0,5),(10.5,4),(11.25,6)]
assert sum(n for _, n in SHOTS) == MONT
fc, lab, cuts, t = [], [], [], 0
for k, (s, n) in enumerate(SHOTS):
    a = round(s * FPS)
    fc.append(f"[0:v]trim=start_frame={a}:end_frame={a+n},setpts=PTS-STARTPTS[m{k}]"); lab.append(f"[m{k}]"); cuts.append(round(t / FPS, 4)); t += n
fc.append(f"[0:v]trim=start_frame={MONT},setpts=PTS-STARTPTS[rest]")
fc.append("".join(lab) + f"[rest]concat=n={len(SHOTS)+1}:v=1:a=0,format=yuv420p[v]")
fc.append("[0:a]volume=1.6dB,alimiter=limit=0.86:attack=3:release=40:level=disabled[a]")
open("base.filter.txt", "w").write(";\n".join(fc))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "src.mov", "-filter_complex_script", "base.filter.txt", "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
    "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "pub/media/base.mp4"], check=True)
json.dump(cuts, open("cuts.json", "w")); print(cuts)
