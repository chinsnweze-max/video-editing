# Grocery app video three (feedback call): ivory captions under the chin, meal-flow card with lift zoom, punch-ins (tough cookie -> closer on I promise), slow closing push.
import json, re, difflib, math
total = 983 / 30
WH = [dict(t=w["word"].strip(), start=round(w["start"], 3), end=round(w["end"], 3)) for s in json.load(open("base.json"))["segments"] for w in s["words"]]
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
ALIAS = {}
W = [dict(t=tok, line=L["n"], start=None, end=None) for L in json.load(open("lines.json")) for tok in L["text"].split()]
a = [ALIAS.get(w["t"].lower(), norm(w["t"])) for w in W]; b = [norm(w["t"]) for w in WH]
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
# measured from the waveform: "I" 29.66-29.72, "promise" 29.72-29.96 (whisper put "I" at 0 length, late)
for _w in W:
    if _w["line"] == 18 and _w["t"] == "I" and _w["start"] > 29.5: _w["start"], _w["end"] = 29.66, 29.72
    if _w["line"] == 18 and _w["t"] == "promise.": _w["start"], _w["end"] = 29.72, 29.96
def find(seq, line=None):
    seq = [norm(x) for x in seq]
    for i in range(len(W) - len(seq) + 1):
        if (line is None or W[i]["line"] == line) and [norm(W[i + k]["t"]) for k in range(len(seq))] == seq: return i
    raise SystemExit(f"not found {seq} line {line}")
at = lambda seq, line=None: W[find(seq, line)]
nxt = lambda w: W[W.index(w) + 1]["start"] if W.index(w) + 1 < len(W) else total

IVORY, GOLD, RED = "#FBF5E8", "#E6CB86", "#EBA39A"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.65), 0 0 40px rgba(30,20,10,0.45)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH)
SIZE = 58
GOLDW = {(3, "less"), (14, "free"), (14, "access"), (15, "brutal"), (15, "honesty")}
REDW = {(12, "hate"), (12, "me")}
FACE = json.load(open("face2.json"))["faces"]
_b = [(f[1] + f[3]) if f else None for f in FACE]; _last = 0.55
for _i in range(len(_b)):
    if _b[_i] is None: _b[_i] = _last
    else: _last = _b[_i]
def face_c(t):
    f = FACE[min(len(FACE) - 1, int(t * 30))] or [0.35, 0.33, 0.3, 0.29]; return round(f[0] + f[2] / 2, 3)

camera = []
def snap(t, z, until, oy=0.42): camera.append({"start": round(t, 3), "end": round(t + 0.001, 3), "from": z, "to": z, "ease": "snap", "until": round(until, 3), "ox": face_c(t), "oy": oy})
def smooth(t0, t1, z1, until): camera.append({"start": round(t0, 3), "end": round(t1, 3), "from": 1.0, "to": z1, "ease": "smooth", "until": round(until, 3), "ox": face_c(t0), "oy": 0.42})
def lift(t0, t1, z):   # bottom-anchored punch-in while a visual is up: lifts the face, frees room below the captions
    camera.append({"start": round(t0, 3), "end": round(t0 + 0.001, 3), "from": z, "to": z, "ease": "snap", "until": round(t1, 3), "ox": 0.5, "oy": 1.0})
MF = (at(["tell", "it"], 5)["start"] - 0.1, at(["but", "the", "thing"], 9)["start"] + 1.0)
lift(MF[0], MF[1], 1.15)
f1 = at(["my", "feelings."], 1); snap(f1["start"], 1.2, at(["so", "earlier"], 2)["start"])
ff = at(["my", "friends"], 10); snap(ff["start"], 1.15, at(["and", "i", "need"], 11)["start"])
eb = at(["even", "better."], 12); snap(eb["start"], 1.2, at(["so", "if", "this"], 13)["start"])
fa = at(["completely", "free", "access"], 14); snap(fa["start"], 1.18, at(["for", "the", "next"], 14)["start"])
bh = at(["brutal", "honesty"], 15); snap(bh["start"], 1.2, at(["tell", "me"], 16)["start"])
tc = at(["i'm", "a", "tough"], 18); ip = at(["i", "promise."], 18)
snap(tc["start"], 1.18, ip["start"]); snap(ip["start"], 1.34, 30.0, oy=0.36)   # closer, centred on the face, exactly over "I promise", back to normal as "So" starts
cl = at(["so", "if", "you're"], 19); smooth(cl["start"], total, 1.10, total + 0.1)
def zoom_val(t):
    for m in camera:
        if m["start"] <= t < m["until"]:
            if m["ease"] == "snap": return m["to"], m["oy"], True
            p_ = max(0.0, min(1.0, (t - m["start"]) / max(0.001, m["end"] - m["start"]))); e_ = 0.5 - 0.5 * math.cos(math.pi * p_)
            return m["from"] + (m["to"] - m["from"]) * e_, m["oy"], True
    return 1.0, 0.42, False

decor = []
mf0 = MF[0]
meals_w = at(["meals", "you", "want,"], 5)
decor.append(dict(type="mealflow", x=0.5, y=0.6, w=0.68, appear=round(mf0, 3), end=round(MF[1], 3),
    s1=round(meals_w["start"] - 0.05, 3), s2=round(at(["groceries", "work"], 6)["start"], 3), s3=round(at(["turning", "the"], 7)["start"], 3),
    s4=round(at(["into", "even"], 8)["start"], 3),
    meals=["Cheeseburger", "Spaghetti bolognese", "Beef tacos"], groceries=["Ground beef", "Buns", "Spaghetti", "Tortillas", "Tomatoes", "Cheese", "Onions", "Potatoes"],
    extra=["Loaded baked potato", "Meatball sloppy joe", "Cheesy beef quesadilla"]))

caps = []
for k, w in enumerate(W):
    s = w["start"]; end = min(nxt(w), w["end"] + 0.5); key = norm(w["t"])
    col = GOLD if (w["line"], key) in GOLDW or (w["line"], w["t"].lower().strip(",.")) in GOLDW else RED if (w["line"], key) in REDW else IVORY
    caps.append(dict(**{**CAP, "color": col}, text=w["t"].rstrip(",.:-"), size=SIZE, start=round(s, 3), end=round(end, 3)))
TOP = 0.62
for c in caps:
    mid = (c["start"] + c["end"]) / 2
    z, oy, zooming = zoom_val(mid)
    if zooming:
        a_, b_ = max(0, int(c["start"] * 30) - 3), min(len(_b) - 1, int(c["end"] * 30) + 3)
        top = min(oy + (max(_b[a_:b_ + 1]) - oy) * z + 0.03, 0.63)
        if oy == 1.0: top = min(max(top, 0.545), 0.555)        # visual up: caption sits right above it
    else: top = TOP
    c["y"] = round(top + 0.36 * c["size"] / 1920, 4)
merged = []
for c in caps:
    if merged and merged[-1]["color"] == c["color"] and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12 and abs(merged[-1]["y"] - c["y"]) < 0.004:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
props = dict(durationInFrames=983, base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=camera, sfx=[])
json.dump(props, open("edit.json", "w"), indent=1)
print(f"{total:.2f}s {len(caps)} caps; caption y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}")
for d in decor: print(d["type"], d.get("src", ""), d["appear"], d["end"], {k: d[k] for k in ("s1", "s2", "s3", "s4", "t2", "t3") if k in d})
print("zooms", [(m["start"], m["to"], m["until"]) for m in camera])
