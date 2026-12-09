# Grocery app story: simple ivory captions under the chin, before/after photo pairs, animated meal-flow card and ingredient-swap card, zooms.
import json, re, difflib, math
total = 1406 / 30
WH = [dict(t=w["word"].strip(), start=round(w["start"], 3), end=round(w["end"], 3)) for s in json.load(open("base.json"))["segments"] for w in s["words"]]
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
ALIAS = {"buuuuut,": "buuuut"}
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
GOLDW = {(1, "40"), (1, "pounds"), (3, "less"), (3, "money"), (10, "healthier"), (11, "worked"), (18, "free")}
REDW = {(4, "same"), (4, "thing"), (4, "every"), (4, "day")}
FACE = json.load(open("face.json"))["faces"]
_b = [(f[1] + f[3]) if f else None for f in FACE]; _last = 0.62
for _i in range(len(_b)):
    if _b[_i] is None: _b[_i] = _last
    else: _last = _b[_i]
def face_c(t):
    f = FACE[min(len(FACE) - 1, int(t * 30))] or [0.35, 0.33, 0.3, 0.29]; return round(f[0] + f[2] / 2, 3)

camera = []
def snap(t, z, until): camera.append({"start": round(t, 3), "end": round(t + 0.001, 3), "from": z, "to": z, "ease": "snap", "until": round(until, 3), "ox": face_c(t), "oy": 0.42})
def smooth(t0, t1, z1, until): camera.append({"start": round(t0, 3), "end": round(t1, 3), "from": 1.0, "to": z1, "ease": "smooth", "until": round(until, 3), "ox": face_c(t0), "oy": 0.42})
w_ = at(["wasn't", "even"], 2); snap(w_["start"], 1.1, at(["so", "originally"], 3)["start"])                  # small punch: wasn't even why I built it
bu = at(["buuuuut,"], 8); snap(bu["start"], 1.2, at(["i", "also"], 8)["start"])                                 # comedic punch on Buuuuut
aw = at(["and", "it", "worked."], 11); snap(aw["start"], 1.15, at(["it's", "funny"], 12)["start"])             # punch: And it worked.
s1 = at(["so", "now", "i'm"], 14); smooth(s1["start"], at(["it?"], 14)["end"], 1.08, at(["is", "it", "saving"], 15)["start"])
fa = at(["completely", "free", "access"], 18); snap(fa["start"], 1.18, at(["for", "the", "next"], 18)["start"])
cl = at(["so", "if", "you're"], 21); smooth(cl["start"], total, 1.10, total + 0.1)
def zoom_val(t):
    for m in camera:
        if m["start"] <= t < m["until"]:
            if m["ease"] == "snap": return m["to"], m["oy"], True
            p_ = max(0.0, min(1.0, (t - m["start"]) / max(0.001, m["end"] - m["start"]))); e_ = 0.5 - 0.5 * math.cos(math.pi * p_)
            return m["from"] + (m["to"] - m["from"]) * e_, m["oy"], True
    return 1.0, 0.42, False

decor = []
# before/after photo pairs (same 4:5 frame in each set), sitting under the captions, never above the chin
PH_H, PH_Y = 0.19, 0.745
def pair(before, after, t0, t1):
    for x, src in ((0.36, before), (0.64, after)):
        decor.append(dict(type="photo", src=src, x=x, y=PH_Y, h=PH_H, w=round(PH_H * 1920 * 0.8 / 1080, 4), appear=round(t0 + (0.0 if x < 0.5 else 0.12), 3), end=round(t1, 3), radius=20))
pair("media/blue_before.jpg", "media/blue_after.jpg", at(["40", "pounds"], 1)["start"], at(["so", "originally"], 3)["start"] - 0.05)
pair("media/gray_before.jpg", "media/gray_after.jpg", aw["start"], at(["aspects", "of", "the", "app,"], 12)["end"] + 0.15)
# meal-flow card
mf0 = at(["tell", "it"], 5)["start"] - 0.1
meals_w = at(["meals", "you", "want,"], 5)
decor.append(dict(type="mealflow", x=0.5, y=0.745, w=0.92, h=0.18, appear=round(mf0, 3), end=round(bu["start"] - 0.05, 3),
    s1=round(meals_w["start"] - 0.05, 3), s2=round(at(["groceries", "work"], 6)["start"], 3), s3=round(at(["turning", "the"], 7)["start"], 3),
    s4=round(at(["even", "more", "meals."], 7)["start"], 3),
    meals=["Cheeseburger", "Spaghetti bolognese", "Beef tacos"], groceries=["Ground beef", "Buns", "Spaghetti", "Tortillas", "Tomatoes", "Cheese", "Onions", "Potatoes"],
    extra=["Loaded baked potato", "Meatball sloppy joe", "Cheesy beef quesadilla"]))
# swap card
sw0 = at(["this", "feature"], 9)["start"]
decor.append(dict(type="swap", x=0.5, y=0.75, w=0.84, tile=0.2, appear=round(sw0, 3), end=round(aw["start"] - 0.05, 3),
    t2=round(at(["ingredient", "swaps"], 9)["start"], 3), t3=round(at(["healthier,"], 10)["start"], 3),
    dish="media/alfredo.jpg", dishLabel="Chicken Alfredo", **{"from": "media/cream.jpg"}, fromLabel="Heavy cream", to="media/yogurt.jpg", toLabel="Greek yogurt"))

caps = []
for k, w in enumerate(W):
    s = w["start"]; end = min(nxt(w), w["end"] + 0.5); key = norm(w["t"])
    col = GOLD if (w["line"], key) in GOLDW else RED if (w["line"], key) in REDW else IVORY
    caps.append(dict(**{**CAP, "color": col}, text=w["t"].rstrip(",.:-"), size=SIZE, start=round(s, 3), end=round(end, 3)))
TOP = 0.69
for c in caps:
    mid = (c["start"] + c["end"]) / 2
    z, oy, zooming = zoom_val(mid)
    if zooming:
        a_, b_ = max(0, int(c["start"] * 30) - 3), min(len(_b) - 1, int(c["end"] * 30) + 3)
        top = min(oy + (max(_b[a_:b_ + 1]) - oy) * z + 0.04, 0.70)
    else: top = TOP
    c["y"] = round(top + 0.36 * c["size"] / 1920, 4)
merged = []
for c in caps:
    if merged and merged[-1]["color"] == c["color"] and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12 and abs(merged[-1]["y"] - c["y"]) < 0.004:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
props = dict(durationInFrames=1406, base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=camera, sfx=[])
json.dump(props, open("edit.json", "w"), indent=1)
print(f"{total:.2f}s {len(caps)} caps; caption y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}")
for d in decor: print(d["type"], d.get("src", ""), d["appear"], d["end"], {k: d[k] for k in ("s1", "s2", "s3", "s4", "t2", "t3") if k in d})
print("zooms", [(m["start"], m["to"], m["until"]) for m in camera])
