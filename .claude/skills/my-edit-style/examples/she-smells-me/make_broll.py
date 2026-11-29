# Cut the B-roll reel (f2.mov) into insert clips timed to the narration (output timeline from timeline.json).
import json, subprocess, os
TL = json.load(open("timeline.json"))
def out(src, t):                      # source time in a talking take -> output time
    for s in TL:
        if s["src"] == src and s["a"] - 1e-3 <= t <= s["b"] + 1e-3: return round(s["out"] + t - s["a"], 3)
    raise SystemExit(f"{src} {t} not in timeline")
os.makedirs("pub/media", exist_ok=True)
FPS = 30
def clip(name, parts, interp=False):
    """parts: [(src_start, src_dur, out_dur)] from f2.mov; speed = src_dur/out_dur. Video only, concatenated."""
    fc, labs = [], []
    for i, part in enumerate(parts):
        a, d, od = part[:3]; hold = len(part) > 3 and part[3] == "hold"
        sp = 1.0 if hold else d / od
        v = f"[0:v]trim={a:.4f}:{a + d:.4f},setpts=(PTS-STARTPTS)/{sp:.5f}"
        if hold and od > d: v += f",tpad=stop_mode=clone:stop_duration={od - d + 0.1:.4f}"
        if interp and sp < 0.97: v += f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
        v += f",fps={FPS},tpad=stop_mode=clone:stop_duration=0.2,trim=duration={od + (0.034 if i == len(parts) - 1 else 0):.4f},setpts=PTS-STARTPTS,format=yuv420p[v{i}]"
        fc.append(v); labs.append(f"[v{i}]")
    fc.append("".join(labs) + f"concat=n={len(parts)}:v=1:a=0[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "f2.mov", "-filter_complex", ";".join(fc), "-map", "[v]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-r", str(FPS), f"pub/media/{name}.mp4"], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"pub/media/{name}.mp4"]))
    return round(dur, 3)

ins = {}
# 1. "This is hands down the best affordable perfume I've ever found on Amazon": box, then spray + mist
s1, e1 = out("t1.mov", 10.74), out("t1.mov", 13.90)
D = e1 - s1; ins["box_mist"] = dict(start=s1, end=e1, parts=[(3.367, 0.8, 0.8), (4.6, D - 0.8, D - 0.8)])
# 2. counted bottles, held until the next spoken cue: one / two / three / "the one I'm currently using" / box on "the emergency supply"
cues = [out("t2.mov", t) for t in (5.12, 5.50, 5.82, 6.94, 7.91)]
sub = [(0.0, 0.367), (0.367, 0.300), (0.667, 0.467), (1.133, 0.367), (1.5, 0.433)]
end2 = out("t3.mov", 1.20)                                   # through "...I always keep on deck this one"
parts = []
for i, (a, L) in enumerate(sub):
    need = (cues[i + 1] if i + 1 < len(cues) else end2) - cues[i]
    parts.append((a, min(L, need), need, "hold"))
ins["placements"] = dict(start=cues[0], end=end2, parts=parts)
# 3. decapitated bottle: already on screen from "I literally loved it..." through "...I do not play about this perfume"
s3, e3 = end2, out("t3.mov", 4.37)
ins["decap"] = dict(start=s3, end=e3, parts=[(1.933, 1.434, e3 - s3)], interp=True)
# 4. mirror spray: "that girl without the that girl price tag" to the end (not the neck close-up after 8.87)
s4 = out("t3.mov", 7.62); e4 = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
ins["mirror"] = dict(start=s4, end=e4, parts=[(7.433, 1.434, e4 - s4)], interp=True)

for k, v in ins.items():
    v["dur"] = clip(k, v["parts"], v.get("interp", False))
    print(f"{k:11s} out {v['start']:6.2f}-{v['end']:6.2f} ({v['end']-v['start']:.2f}s) clip {v['dur']}s  speeds {[round(p[1]/p[2],3) for p in v['parts']]}")
json.dump({"inserts": ins, "cues": cues}, open("broll.json", "w"), indent=1)

# real sounds from the B-roll reel: the spray burst and a bottle tap (normalised, used quietly)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "5.28", "-t", "0.6", "-i", "f2.mov", "-ac", "1", "-ar", "48000",
                "-af", "highpass=f=150,afade=t=out:st=0.45:d=0.15,loudnorm=I=-20:TP=-3", "spray_real.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.04", "-t", "0.22", "-i", "f2.mov", "-ac", "1", "-ar", "48000",
                "-af", "highpass=f=120,afade=t=out:st=0.14:d=0.08,dynaudnorm=p=0.7", "tap_real.wav"], check=True)
print("spray in mist clip at out", round(s1 + 0.8 + (5.30 - 4.6), 3))
