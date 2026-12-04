# Simple edit: captions (my serif style) + zooms only. No sound effects, no graphics.
import json, re
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
W = []
segs_by_src = {}
for seg in TL: segs_by_src.setdefault(seg["src"], []).append(seg)
for src, ss in segs_by_src.items():                       # words whose start fell in a removed pause: snap to the next kept span
    ws = [w for s_ in json.load(open(src.replace(".mov", "m.json")))["segments"] for w in s_["words"]]
    for w in ws:
        if not any(g["a"] - 0.02 <= w["start"] < g["b"] - 0.02 for g in ss):
            nxt = [g for g in ss if g["a"] >= w["start"]]
            if nxt and nxt[0]["a"] - w["start"] < 0.4: w["start"] = nxt[0]["a"] + 0.01
    json.dump({"segments": [{"words": ws}]}, open(src.replace(".mov", "m_fixed.json"), "w"))
for seg in TL:
    ws = [w for s_ in json.load(open(seg["src"].replace(".mov", "m_fixed.json")))["segments"] for w in s_["words"]]
    for w in ws:
        if seg["a"] - 0.02 <= w["start"] < seg["b"] - 0.02:
            d = seg["out"] - seg["a"]
            W.append(dict(t=w["word"].strip(), start=round(w["start"] + d, 3), end=round(min(w["end"], seg["b"]) + d, 3)))
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
def find(seq, after=0):
    seq = [norm(x) for x in seq]
    for i in range(len(W) - len(seq) + 1):
        if W[i]["start"] >= after and [norm(W[i + k]["t"]) for k in range(len(seq))] == seq: return i
    raise SystemExit(f"not found {seq}")
def fix(old, new):
    i = find(old); n = len(old); s, e = W[i]["start"], W[i + n - 1]["end"]; d = (e - s) / len(new)
    W[i:i + n] = [dict(t=x, start=round(s + k * d, 3), end=round(s + (k + 1) * d, 3)) for k, x in enumerate(new)]
fix(["to", "stop", "there", "today"], ["this", "thought", "the", "other", "day"])
fix(["crunch?"], ["cringe?"])
at = lambda seq: W[find(seq)]

IVORY, GOLD = "#FBF5E8", "#E6CB86"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.65), 0 0 40px rgba(30,20,10,0.45)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH, size=150)
Y_MIN, Y_MAX = 0.14, 0.72

# a few jump zooms on the punchiest words, reset at the next cut
camera = []
def cut_after(t): return min([s["out"] for s in TL if s["out"] > t] + [total])
for seq, z in [(["absolutely", "hate"], 1.1), (["what", "the", "hell"], 1.12), (["eating"], 1.1), (["cringe?"], 1.12), (["mistake"], 1.1)]:
    w = at(seq) if seq[0] != "what" else W[find(seq) + 2]
    camera.append({"start": w["start"], "end": w["start"] + 0.001, "from": z, "to": z, "ease": "snap", "until": cut_after(w["start"]), "ox": 0.5, "oy": 0.42})

GOLDW = {"cringe?", "eating."}
caps = []
for k, w in enumerate(W):
    nx = W[k + 1]["start"] if k + 1 < len(W) else total
    end = min(nx, w["end"] + 0.5)
    col = GOLD if norm(w["t"]) in {norm(g) for g in GOLDW} else IVORY
    caps.append(dict(**{**CAP, "color": col}, text=w["t"].rstrip(",.:"), start=round(w["start"], 3), end=round(end, 3), y=0.68))
merged = []
for c in caps:
    if merged and merged[-1]["color"] == IVORY and c["color"] == IVORY and merged[-1]["end"] - merged[-1]["start"] < 0.1 \
            and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
for c in caps:
    if c["color"] == GOLD and c["end"] - c["start"] < 0.45: c["end"] = round(c["start"] + 0.45, 3)
assert all(Y_MIN <= c["y"] <= Y_MAX for c in caps)
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[],
             decor=[], camera=camera, sfx=[])
json.dump(props, open("edit_s.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(camera)} jump zooms, 0 sfx")
print(" ".join(c["text"] for c in caps))
