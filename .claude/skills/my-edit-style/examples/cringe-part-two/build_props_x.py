# "Predicting our own cringe, part two": simple captions (fixed spot under the chin, gold/red/yellow accent words), chaotic comment pile on
# "you guys gave me a lot of thoughts", one highlighted comment, sweater photo with a slow in-frame zoom, shorts clip, friends clip, a handful of zooms.
import json, re, difflib, random, math
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
WH = []
for seg in TL:
    for s_ in json.load(open(seg["src"].replace(".mov", ".json")))["segments"]:
        for w in s_["words"]:
            if seg["a"] - 0.02 <= w["start"] < seg["b"] - 0.02:
                d = seg["out"] - seg["a"]; WH.append(dict(t=w["word"].strip(), start=round(w["start"] + d, 3), end=round(min(w["end"], seg["b"]) + d, 3)))
J0 = [s["out"] for s in TL if s["kind"] == "joke"][0]; J1 = J0 + 3.4
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
ALIAS = {(13, "like"): "likewise", (15, "off!"): "all", (15, "gotta—"): "got"}
W = [dict(t=tok, line=L["n"], start=None, end=None) for L in json.load(open("lines.json")) for tok in L["text"].split()]
a, b = [ALIAS.get((w["line"], norm(w["t"]) if False else w["t"].lower()), norm(w["t"])) for w in W], [norm(w["t"]) for w in WH]
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size): W[blk.a + k]["start"], W[blk.a + k]["end"] = WH[blk.b + k]["start"], WH[blk.b + k]["end"]
i = 0
while i < len(W):
    if W[i]["start"] is None:
        j = i
        while j < len(W) and W[j]["start"] is None: j += 1
        t0 = W[i - 1]["end"] if i else 0.0; t1 = W[j]["start"] if j < len(W) else total; n = j - i
        for k in range(n): W[i + k]["start"] = round(t0 + (t1 - t0) * k / n, 3); W[i + k]["end"] = round(t0 + (t1 - t0) * (k + 1) / n, 3)
        i = j
    else: i += 1
def find(seq, line=None):
    seq = [norm(x) for x in seq]
    for i in range(len(W) - len(seq) + 1):
        if (line is None or W[i]["line"] == line) and [norm(W[i + k]["t"]) for k in range(len(seq))] == seq: return i
    raise SystemExit(f"not found {seq} line {line}")
at = lambda seq, line=None: W[find(seq, line)]
nxt = lambda w: W[W.index(w) + 1]["start"] if W.index(w) + 1 < len(W) else total

IVORY, GOLD, RED, YEL = "#FBF5E8", "#E6CB86", "#EBA39A", "#F6D86B"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.65), 0 0 40px rgba(30,20,10,0.45)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH)
SIZE = 58
COL = {**{k: GOLD for k in ("thoughts", "comments", "predictions", "predict", "silhouette", "lens")},
       **{k: RED for k in ("hate", "hating", "cringe", "badly", "proportions", "change")}, "part": YEL, "two": YEL}
FACE = json.load(open("face.json"))["faces"]
_b = [(f[1] + f[3]) if f else None for f in FACE]
_last = 0.5
for _i in range(len(_b)):
    if _b[_i] is None: _b[_i] = _last
    else: _last = _b[_i]
def face_c(t):
    f = FACE[min(len(FACE) - 1, int(t * 30))] or [0.3, 0.3, 0.4, 0.25]; return round(f[0] + f[2] / 2, 3)

camera = []
def snap(t, z, until): camera.append({"start": round(t, 3), "end": round(t + 0.001, 3), "from": z, "to": z, "ease": "snap", "until": round(until, 3), "ox": face_c(t), "oy": 0.42})
def smooth(t0, t1, z1, until): camera.append({"start": round(t0, 3), "end": round(t1, 3), "from": 1.0, "to": z1, "ease": "smooth", "until": round(until, 3), "ox": face_c(t0), "oy": 0.42})
decor, sfx = [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)

# ---------------- zooms ----------------
hz = at(["hate"], 1); yr = at(["years?"], 1); snap(hz["start"], 1.17, yr["end"] + 0.1)                              # "hate" punch-in
gc = at(["go", "change."], 14); snap(gc["start"], 1.2, J0)                                                  # friends/family "go change" (sharp, up to the friends clip)
yl = at(["yourself"], 8); td = at(["today"], 8); smooth(yl["start"], td["end"], 1.07, at(["that", "you're"], 8)["start"])   # slow small push
lk = at(["like"], 13); sh_ = at(["showing."], 13); snap(lk["start"], 1.24, sh_["end"] + 0.3)                   # bigger punch on the whole phrase
w1 = at(["what", "is", "something"], 16); y2 = at(["yourself"], 16); smooth(w1["start"], y2["end"], 1.09, at(["that", "you", "think"], 16)["start"])   # slow push
g = at(["i", "genuinely"], 17); smooth(g["start"], total, 1.10, total + 0.1)                                    # closing slow push
def zoom_val(t):
    for m in camera:
        if m["start"] <= t < m["until"]:
            if m["ease"] == "snap": return m["to"], m["oy"], True
            p_ = max(0.0, min(1.0, (t - m["start"]) / max(0.001, m["end"] - m["start"]))); e_ = 0.5 - 0.5 * math.cos(math.pi * p_)
            return m["from"] + (m["to"] - m["from"]) * e_, m["oy"], True
    return 1.0, 0.42, False

# ---------------- comment pile (chaotic, more cards than comments), on "And you guys gave me a lot of thoughts." ----------------
p0 = at(["and", "you", "guys"], 4)["start"]; p1 = at(["thoughts."], 4)["end"]; gone = at(["however,"], 5)["start"] - 0.03
names = ["hailey", "bloomers", "aversayce", "pajamas", "gauchos"]
AR = {"hailey": 1161 / 424 * 0 + 1161 / 424, "bloomers": 1161 / 736, "aversayce": 1161 / 601, "pajamas": 1161 / 349, "gauchos": 1161 / 223}   # width/height of each crop (after right-edge trim same ratio)
rnd = random.Random(7)
cells = [(cx, cy) for cx in (0.2, 0.5, 0.8) for cy in (0.12, 0.27, 0.42, 0.57, 0.72, 0.87)]; rnd.shuffle(cells)
order = names * 2 + rnd.sample(names, 4); rnd.shuffle(order)
N = len(order); step = (p1 - p0 - 0.25) / (N - 1)
for k, (nm, (cx, cy)) in enumerate(zip(order, cells[:N])):
    ap = p0 + k * step
    decor.append(dict(type="scrap", src=f"media/cm/{nm}.png", x=round(cx + rnd.uniform(-0.09, 0.09), 3), y=round(cy + rnd.uniform(-0.035, 0.035), 3),
                      w=round(rnd.uniform(0.38, 0.62), 3), rot=round(rnd.uniform(-17, 17), 1), appear=round(ap, 3), end=round(gone, 3), out=0.09, radius=18))
    S(ap, "pop" if k % 2 == 0 else "pop_hi", 0.13, dur=0.25)

# ---------------- the bloomer-shorts comment, brought back up and highlighted ----------------
hl0 = at(["however,"], 5)["start"]; hl1 = at(["and", "i", "thought"], 6)["start"] - 0.04
decor.append(dict(type="scrap", src="media/cm/bloomers.png", x=0.5, y=0.222, w=0.68, rot=0, appear=round(hl0, 3), end=round(hl1, 3), glow=GOLD, glowW=7, out=0.14, radius=22))
S(hl0, "pop_hi", 0.14, dur=0.25)

# ---------------- sweater photo while I point up ("could she have known ... that outfit"), slow zoom inside the frame ----------------
ph0 = at(["like", "could"], 9)["start"] + 0.08; ph1 = at(["so", "for"], 10)["start"] - 0.02
decor.append(dict(type="scrap", src="media/outfit.jpg", x=0.5, y=0.38, w=0.58, aspect=round(618 / 1111, 4), rot=0, appear=round(ph0, 3), end=round(ph1, 3), kb=1.16, kbOrigin="50% 24%", out=0.12, radius=22))

# ---------------- shorts clip (muted, narration continues) ----------------
sh0 = at(["oversized"], 11)["start"] - 0.06; sh1 = sh0 + 3.4
inserts = [dict(type="video", src="media/shorts_boots.mov", start=round(sh0, 3), end=round(sh1, 3), muted=True)]
HIGH = [(sh0, sh1), (J0, J1)]
in_high = lambda t: any(x <= t < y for x, y in HIGH)

# ---------------- captions ----------------
caps = []
first15 = min(i for i, x in enumerate(W) if x["line"] == 15)
for k, w in enumerate(W):
    s = w["start"]; end = min(nxt(w), w["end"] + 0.5)
    key = norm(w["t"]); size = SIZE; col = COL.get(key, IVORY) if not (key in ("part", "two") and w["line"] != 2) else IVORY
    if w["line"] == 15 and key in ("take", "it", "off", "all"):
        size = 84; col = RED if 3 <= k - first15 < 6 else IVORY          # first TAKE IT OFF cream, second red, then cream
    caps.append(dict(**{**CAP, "color": col}, text=w["t"].rstrip(",.:-"), size=size, start=round(s, 3), end=round(end, 3)))
TOP = 0.69
for c in caps:
    mid = (c["start"] + c["end"]) / 2
    if in_high(mid): c["y"] = round(0.24 + 0.36 * c["size"] / 1920, 4); continue
    z, oy, zooming = zoom_val(mid)
    if zooming:
        a_, b_ = max(0, int(c["start"] * 30) - 3), min(len(_b) - 1, int(c["end"] * 30) + 3)
        top = min(oy + (max(_b[a_:b_ + 1]) - oy) * z + 0.04, 0.70)
    else: top = TOP
    c["y"] = round(top + 0.36 * c["size"] / 1920, 4)
merged = []
for c in caps:
    if merged and merged[-1]["size"] == SIZE == c["size"] and merged[-1]["color"] == c["color"] and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12 and abs(merged[-1]["y"] - c["y"]) < 0.004:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=inserts, callouts=[], decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_x.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(decor)} decor, {len(camera)} camera, {len(sfx)} sfx; caption y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}")
print("pile", round(p0, 2), "-", round(p1, 2), "off", round(gone, 2), "| highlight", round(hl0, 2), round(hl1, 2), "| photo", round(ph0, 2), round(ph1, 2), "| shorts", round(sh0, 2), round(sh1, 2), "| joke", J0, J1)
print("zooms:", [(m['start'], m['from'], m['to']) for m in camera])
