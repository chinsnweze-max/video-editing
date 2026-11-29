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
        src = part[4] if len(part) > 4 else 0
        sp = 1.0 if hold else d / od
        v = f"[{src}:v]trim={a:.4f}:{a + d:.4f},setpts=(PTS-STARTPTS)/{sp:.5f}"
        if hold and od > d: v += f",tpad=stop_mode=clone:stop_duration={od - d + 0.1:.4f}"
        if interp and sp < 0.97: v += f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
        v += f",fps={FPS},tpad=stop_mode=clone:stop_duration=0.2,trim=duration={od + (0.034 if i == len(parts) - 1 else 0):.4f},setpts=PTS-STARTPTS,format=yuv420p[v{i}]"
        fc.append(v); labs.append(f"[v{i}]")
    fc.append("".join(labs) + f"concat=n={len(parts)}:v=1:a=0[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "f2.mov", "-i", "r3.mov", "-i", "r4.mov", "-filter_complex", ";".join(fc), "-map", "[v]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-r", str(FPS), f"pub/media/{name}.mp4"], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"pub/media/{name}.mp4"]))
    return round(dur, 3)

ins = {}
# 1. "This is hands down the best affordable perfume I've ever found on Amazon": box, then spray + mist
s1, e1 = out("t1.mov", 10.74), out("t1.mov", 13.90)
D = e1 - s1; ins["box_mist"] = dict(start=s1, end=e1, parts=[(3.367, 0.8, 0.8), (4.6, D - 0.8, D - 0.8)])
# 2. counted bottles from the original footage, real speed, no freezes:
#    f2 quick placements for one/two/three, then the raw take (r3): three bottles resting, bottle 4 lands on
#    "the one I'm currently using", cut on the hand to the box entering (lands on "emergency supply"), then r4 at rest.
c1, c2, c3 = [out("t2.mov", t) for t in (5.12, 5.50, 5.82)]
four = out("t2.mov", 7.52) + 0.05                           # bottle 4 enters on "currently", lands on "using" (r3 7.30)
end2 = out("t3.mov", 1.20)                                   # through "...I always keep on deck this one"
t_r3a = c3 + 0.467                                           # bottle 3 placed (end of f2 sub-shot)
a_r3 = 7.30 - (four - t_r3a)                                 # r3 start so bottle 4 lands on cue
cut_box = four + 0.45                                        # leave bottle 4 while the hand is still on it
box_land = out("t2.mov", 8.70)                               # box lands as "supply" ends (enters r3 13.9, lands 14.5)
b_src = 14.50 - (box_land - cut_box)
t_r4 = cut_box + (14.97 - b_src)
parts = [(0.0, c2 - c1, c2 - c1), (0.367, c3 - c2, c3 - c2), (0.667, 0.467, 0.467),
         (a_r3, cut_box - t_r3a, cut_box - t_r3a, None, 1),
         (b_src, t_r4 - cut_box, t_r4 - cut_box, None, 1),
         (9.60, end2 - t_r4, end2 - t_r4, None, 2)]
cues = [c1, c2, c3, four, box_land]
ins["placements"] = dict(start=c1, end=end2, parts=parts)
# 3. decapitated bottle: already on screen from "I literally loved it..." through "...I do not play about this perfume"
s3, e3 = end2, out("t3.mov", 4.37)
ins["decap"] = dict(start=s3, end=e3, parts=[(1.933, 1.434, e3 - s3)], interp=True)
# 4. mirror spray: "that girl without the that girl price tag" to the end (not the neck close-up after 8.87)
s4 = out("t3.mov", 7.62); e4 = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
ins["mirror"] = dict(start=s4, end=e4, parts=[(7.433, 1.434, e4 - s4)], interp=True)

for k, v in ins.items():
    v["dur"] = clip(k, v["parts"], v.get("interp", False))
    print(f"{k:11s} out {v['start']:6.2f}-{v['end']:6.2f} clip {v['dur']}s parts {[(round(p[0],2),round(p[2],2)) for p in v['parts']]}")
json.dump({"inserts": ins, "cues": cues}, open("broll.json", "w"), indent=1)

# real sounds from the B-roll reel: the spray burst and a bottle tap (normalised, used quietly)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "5.28", "-t", "0.6", "-i", "f2.mov", "-ac", "1", "-ar", "48000",
                "-af", "highpass=f=150,afade=t=out:st=0.45:d=0.15,loudnorm=I=-20:TP=-3", "spray_real.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.04", "-t", "0.22", "-i", "f2.mov", "-ac", "1", "-ar", "48000",
                "-af", "highpass=f=120,afade=t=out:st=0.14:d=0.08,dynaudnorm=p=0.7", "tap_real.wav"], check=True)
print("spray in mist clip at out", round(s1 + 0.8 + (5.30 - 4.6), 3))
