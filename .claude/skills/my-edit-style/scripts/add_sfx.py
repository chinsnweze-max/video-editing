#!/usr/bin/env python3
"""Drop sound effects onto an edit, sparingly, the way Ref B does.

Usage: python3 add_sfx.py IN.mp4 OUT.mp4 --kit sfx/
          [--cues captions.cues.csv] [--cuts cut.mp4.cuts.json] [--manual extra.csv]
          [--sfx-db -14] [--min-gap 2.0] [--cut-whoosh-every 10] [--dry-run]

Automatic rules (to fit naturally, not on everything):
  accent caption  -> soft pop (alternating pop / pop_hi), at most one every --min-gap seconds
  stack word      -> pop_hi per word as it builds (like Ref B's cascading pop-ups)
  punch caption   -> nothing (the font switch is enough)
  cut w/ zoom jump-> light swipe, at most one every --cut-whoosh-every seconds (0 = off)
Manual cues CSV (time,kind[,text]) for things only you know about, kind = sfx file name:
  5.4,click   (each comment pop-up)    52.0,swoosh  (screen-recording overlay slides in)
  31.0,ding   ("number one" reveal)    163.5,pop    (sign-off sticker)
Manual cues always play and take priority. Run AFTER finish_audio.sh (voice already at
-14 LUFS); a limiter keeps peaks under -1 dBTP. --dry-run prints the cue plan only.
"""
import argparse, csv, json, os, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--kit", default="sfx"); ap.add_argument("--cues"); ap.add_argument("--cuts")
ap.add_argument("--manual"); ap.add_argument("--sfx-db", type=float, default=-14)
ap.add_argument("--min-gap", type=float, default=2.0)
ap.add_argument("--cut-whoosh-every", type=float, default=10)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

plan = []  # (time, sfx, gain_db, reason)
if a.manual:
    for r in csv.reader(open(a.manual)):
        if r and not r[0].startswith(("#", "time")):
            plan.append((float(r[0]), r[1].strip(), 0, "manual"))
taken = [t for t, *_ in plan]
def free(t, gap): return all(abs(t - x) >= gap for x in taken)

if a.cues:
    last_pop, alt = -99, 0
    for r in csv.DictReader(open(a.cues)):
        t = float(r["time"])
        if r["kind"] == "stack" and free(t, 0.15):
            plan.append((t, "pop_hi", -3, f"stack '{r['text']}'")); taken.append(t)
        elif r["kind"] == "accent" and t - last_pop >= a.min_gap and free(t, 0.4):
            s = ["pop", "pop_hi"][alt % 2]; alt += 1
            plan.append((t, s, -2, f"accent '{r['text']}'")); taken.append(t); last_pop = t
if a.cuts and a.cut_whoosh_every > 0:
    last, prevz = -99, 1.0
    for c in json.load(open(a.cuts)):
        t, z = c["time"], c["zoom"]
        if abs(z - prevz) >= 0.06 and t - last >= a.cut_whoosh_every and free(t - 0.08, 0.5):
            plan.append((max(t - 0.08, 0), "swipe", -6, f"cut zoom {prevz}->{z}")); taken.append(t); last = t
        prevz = z
plan.sort()
for t, s, g, why in plan: print(f"{t:8.2f}  {s:7s} {g:+.0f}dB  {why}")
print(f"{len(plan)} SFX planned")
if a.dry_run or not plan: raise SystemExit

inputs, chains = ["-i", a.inp], []
for k, (t, s, g, _) in enumerate(plan):
    inputs += ["-i", os.path.join(a.kit, s + ".wav")]
    ms = int(t * 1000)
    chains.append(f"[{k+1}:a]volume={a.sfx_db + g}dB,adelay={ms}|{ms},aformat=channel_layouts=stereo[s{k}]")
mix = "".join(f"[s{k}]" for k in range(len(plan)))
fc = ";".join(chains) + f";[0:a]{mix}amix=inputs={len(plan)+1}:duration=first:normalize=0,alimiter=limit=0.84[a]"
open(a.out + ".sfx.txt", "w").write(fc)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", a.out + ".sfx.txt",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out], check=True)
print(f"-> {a.out}")
