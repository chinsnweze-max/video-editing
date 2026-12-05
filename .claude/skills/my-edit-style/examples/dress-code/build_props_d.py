# "Dress code" video: simple. Medium captions under the chin, credit roll for the title, a handful of requested zooms. No SFX, no other graphics.
import json, re, difflib
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
WH = []
for seg in TL:
    for s_ in json.load(open(seg["src"].replace(".mov", ".json")))["segments"]:
        for w in s_["words"]:
            if seg["a"] - 0.02 <= w["start"] < seg["b"] - 0.02:
                d = seg["out"] - seg["a"]; WH.append(dict(t=w["word"].strip(), start=round(w["start"] + d, 3), end=round(min(w["end"], seg["b"]) + d, 3)))
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
W = [dict(t=tok, line=L["n"], start=None, end=None) for L in json.load(open("lines.json")) for tok in L["text"].split()]
a, b = [norm(w["t"]) for w in W], [norm(w["t"]) for w in WH]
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
    raise SystemExit(f"not found {seq}")
at = lambda seq, line=None: W[find(seq, line)]
nxt = lambda w: W[W.index(w) + 1]["start"] if W.index(w) + 1 < len(W) else total

IVORY = "#FBF5E8"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.65), 0 0 40px rgba(30,20,10,0.45)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH)
SIZE = 68                                                         # small-medium
FACE = json.load(open("face.json"))["faces"]
_b = [(f[1] + f[3]) if f else None for f in FACE]
_last = 0.5
for _i in range(len(_b)):
    if _b[_i] is None: _b[_i] = _last
    else: _last = _b[_i]
_bd = [max(_b[max(0, i - 10):i + 11]) for i in range(len(_b))]                  # +/-0.33 s rolling max
def chin(t0, t1):
    a_, b_ = int(t0 * 30), min(len(_bd) - 1, int(t1 * 30))
    return max(_bd[a_:b_ + 1] or [0.55])
def face_c(t):
    f = FACE[min(len(FACE) - 1, int(t * 30))] or [0.3, 0.3, 0.4, 0.25]; return round(f[0] + f[2] / 2, 3)

camera = []
def snap(t, z, until): camera.append({"start": round(t, 3), "end": round(t + 0.001, 3), "from": z, "to": z, "ease": "snap", "until": round(until, 3), "ox": face_c(t), "oy": 0.42})
def zoom_at(t):
    z, oy = 1.0, 0.42
    for m in camera:
        if m["start"] <= t < m["until"]: z = max(m["from"], m["to"]); oy = m["oy"]
    return z, oy

# --- the requested zooms ---
lg = at(["let's", "go."], 2); fu = at(["first", "up,"], 2); snap(lg["start"], 1.15, fu["start"])
bg1 = at(["big,"], 4); bg2 = W[find(["big,"], 4) + 1]; bgr = at(["bigger"], 4); alth = at(["although"], 5)
snap(bg1["start"], 1.12, bg2["start"]); snap(bg2["start"], 1.25, bgr["start"]); snap(bgr["start"], 1.42, alth["start"])
ev = at(["something"], 8); rl = at(["relationship."], 8); nw = at(["now,"], 9)     # the push starts on "something" (the joke line), not before
camera.append({"start": ev["start"], "end": rl["end"], "from": 1.0, "to": 1.16, "ease": "smooth", "until": nw["start"], "ox": face_c(ev["start"]), "oy": 0.42})
hg = at(["he's", "going"], 16); yo = W[find(["notice", "you."], 16) + 1]; snap(hg["start"], 1.14, yo["end"] + 0.3)
du = at(["dust."], 17); snap(du["start"], 1.16, at(["and", "there"], 18)["start"])
da = at(["dress", "accordingly."], 18); snap(da["start"], 1.16, total + 0.1)

# --- title: DRESS CODE: at the top, then a credit roll through the frame ---
dc = at(["dress", "code"], 1); lets = lg["start"]
decor = [dict(type="text", noFit=False, **{**CAP, "size": 170, "color": "#F3E7CF"}, text="dress code:", x=0.5, y=0.15, appear=dc["start"], anim="fade", end=lets + 0.25)]
LINES = ["for running", "into your", "former", "situationship", "at a vintage", "market,", "and pretending", "that your", "prescription", "isn't strong", "enough to", "recognize them."]
ROLL_AT = []
words = [w for w in W if w["line"] == 1 and w["start"] >= dc["end"] - 0.05]
flat = [w for w in words]; pos = 0
for ln in LINES:
    n = len(ln.split()); ROLL_AT.append(flat[pos]["start"]); pos += n
decor.append(dict(type="roll", lines=[dict(text=t_, at=a_) for t_, a_ in zip(LINES, ROLL_AT)], bottomY=0.68, pitch=0.072, topY=0.235, size=116, fadeAt=lets - 0.05, end=lets + 0.3))

# --- captions: one word at a time, medium, right under the chin (follows it, accounting for zooms) ---
caps = []
hide = [(dc["start"] - 0.02, lets - 0.02)]
in_hide = lambda s: any(x <= s < y for x, y in hide)
for k, w in enumerate(W):
    s = w["start"]
    if in_hide(s): continue
    end = min(nxt(w), w["end"] + 0.5)
    for x, _ in hide:
        if s < x < end: end = x
    caps.append(dict(**CAP, text=w["t"].rstrip(",.:"), size=SIZE, start=round(s, 3), end=round(end, 3), _k=k))
# (sizes first, so the placement can use each caption's own height)
GROW = {"bigger": 118, "than": 130, "his": 142, "future": 160}
for c in caps:
    if bg1["start"] - 0.01 <= c["start"] <= alth["start"]:
        t_ = c["text"].lower()
        if abs(c["start"] - bg1["start"]) < 0.02: c["size"] = 84
        elif abs(c["start"] - bg2["start"]) < 0.02: c["size"] = 100
        elif t_ in GROW: c["size"] = GROW[t_]
# Outside zooms: ONE fixed spot (top edge just below the lowest the chin ever gets, 0.655 at ~15 s). During a zoom the face is bigger and the
# caption is allowed to change: it follows the chin (projected through the zoom) and bigger words grow downward from that top edge.
import math
TOP = 0.685
def zoom_val(t):
    for m in camera:
        if m["start"] <= t < m["until"]:
            if m["ease"] == "snap": return m["to"], m["oy"], True
            p_ = max(0.0, min(1.0, (t - m["start"]) / max(0.001, m["end"] - m["start"]))); e_ = 0.5 - 0.5 * math.cos(math.pi * p_)
            return m["from"] + (m["to"] - m["from"]) * e_, m["oy"], True
    return 1.0, 0.42, False
def chin_raw(t0, t1):
    a_, b_ = max(0, int(t0 * 30) - 3), min(len(_b) - 1, int(t1 * 30) + 3)
    return max(_b[a_:b_ + 1])
for c in caps:
    mid = (c["start"] + c["end"]) / 2; z, oy, zooming = zoom_val(mid)
    if zooming:
        top = oy + (chin_raw(c["start"], c["end"]) - oy) * z + 0.04
        top = min(top, 0.70)
    else: top = TOP
    c["y"] = round(top + 0.36 * c["size"] / 1920, 4); del c["_k"]
merged = []
for c in caps:
    if merged and merged[-1]["size"] == SIZE == c["size"] and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=camera, sfx=[])
json.dump(props, open("edit_d.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(camera)} camera moves, 0 sfx; caption y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}")
print("roll at:", [round(x, 2) for x in ROLL_AT]); print("zooms:", [(m['start'], m['from'], m['to']) for m in camera])
