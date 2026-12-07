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
SIZE = 58                                                         # small-medium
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

# --- zooms (accepted list; the "real estate" one dropped) ---
def smooth(t0, t1, z1, until):
    camera.append({"start": round(t0, 3), "end": round(t1, 3), "from": 1.0, "to": z1, "ease": "smooth", "until": round(until, 3), "ox": face_c(t0), "oy": 0.42})
lg = at(["let's", "go."], 2); fu = at(["first", "up,"], 2); snap(lg["start"], 1.15, fu["start"])
rc = at(["reconsidering"], 1); es = at(["estate."], 1); smooth(rc["start"], es["end"], 1.06, lg["start"])                    # 2 slow, small
bc = at(["becoming", "rich."], 6); snap(bc["start"], 1.15, W[find(["becoming", "rich."], 6) + 2]["end"] + 0.35 if False else bc["start"] + 1.0)   # 3 sharp
jw = at(["any", "jewelry"], 8); vl = at(["value."], 8); fh = at(["for", "hair,"], 9); smooth(jw["start"], vl["end"], 1.10, fh["start"])  # 4 slow
nv = at(["never", "deserved"], 11); snap(nv["start"], 1.15, nv["start"] + 1.0)                                                # 5 sharp
mm = at(["a", "man"], 15); tw = at(["twice."], 15); wh = at(["whatever", "he"], 16); smooth(mm["start"], tw["end"], 1.10, wh["start"])   # 7 slow
ap = at(["you're", "appalled."], 16); snap(ap["start"], 1.15, W[find(["you're", "appalled."], 16) + 1]["end"] + 0.35)           # 8 sharp
vr = at(["very", "rich", "woman."], 17); bu = at(["but", "as"], 18); smooth(vr["start"], W[find(["very", "rich", "woman."], 17) + 2]["end"], 1.07, bu["start"])  # 9 small
da = at(["dress", "accordingly."], 18); snap(da["start"], 1.16, total + 0.1)                                                  # 10 closing
GROW = {}
bg1 = bg2 = alth = {"start": -1}
sfx = []
SIDE = (-1, -1)

# --- title: DRESS CODE: at the top, then a credit roll through the frame ---
dc = at(["dress", "code"], 1); lets = lg["start"]
decor = [dict(type="text", noFit=False, **{**CAP, "size": 170, "color": "#F3E7CF"}, text="dress code:", x=0.5, y=0.15, appear=dc["start"], anim="fade", end=lets + 0.25)]
LINES = ["for going", "to lunch", "with your", "wealthy aunt", "that is on", "her third", "divorce and", "reconsidering", "the heir", "to her estate."]
ROLL_AT = []
words = [w for w in W if w["line"] == 1 and w["start"] >= dc["end"] - 0.05]
flat = [w for w in words]; pos = 0
for ln in LINES:
    n = len(ln.split()); ROLL_AT.append(flat[pos]["start"]); pos += n
decor.append(dict(type="roll", lines=[dict(text=t_, at=a_) for t_, a_ in zip(LINES, ROLL_AT)], bottomY=0.68, pitch=0.072, topY=0.235, size=116, fadeAt=lets - 0.32, end=lets + 0.02))

# --- reference photos under the captions (below the chin, above the bottom UI) ---
AR = json.load(open("photo_ar.json")); PY, PH = 0.75, 0.165
# every section uses ONE crop size (aspect = w/h of the card) so its photos match
PX = 0.165 * 1920
ASPECT = {"outfit": 0.78, "jewel": 1.0, "hair": 0.8, "sun": 0.8}
POS = {"blue": "50% 30%", "brown": "50% 35%", "green": "50% 35%", "burgundy": "50% 30%", "cream": "50% 30%", "gold": "50% 50%", "pearl": "50% 50%", "watch": "50% 50%",
       "hair1": "50% 25%", "hair2": "50% 15%", "sun1": "50% 40%", "sun2": "50% 38%"}
def photo(k, a, b, sec, x=0.5): decor.append(dict(type="photo", src=f"media/photos/{k}.jpg", x=round(x, 4), y=PY, h=PH, w=round(ASPECT[sec] * PX / 1080, 4), pos=POS[k], appear=round(a, 3), end=round(b, 3)))
def pair(k1, k2, a, b, sec):
    w, gap = ASPECT[sec] * PX, 26; tot = 2 * w + gap
    photo(k1, a, b, sec, (540 - tot / 2 + w / 2) / 1080); photo(k2, a, b, sec, (540 + tot / 2 - w / 2) / 1080)
# outfits: one at a time on each colour word
cols = [("blue", at(["blues,"], 5)), ("burgundy", at(["burgundy,"], 5)), ("green", at(["emerald"], 5)), ("cream", at(["creams,"], 5)), ("brown", at(["brown."], 5))]
end_colors = at(["i'd", "recommend"], 6)["start"] - 0.05
for i, (k, w) in enumerate(cols): photo(k, w["start"], cols[i + 1][1]["start"] if i + 1 < len(cols) else end_colors, "outfit")
# jewelry: gold earrings -> pearl earrings -> watch (stays through the "room on your wrist" point)
gd, pl, cl = at(["gold"], 7), at(["pearl"], 7), at(["classic"], 7); fhr = at(["for", "hair,"], 9)["start"]
photo("gold", gd["start"], pl["start"], "jewel"); photo("pearl", pl["start"], cl["start"], "jewel"); photo("watch", cl["start"], fhr - 0.1, "jewel")
# hair pair: through "keeps hair out of your face"
fc = at(["face."], 10); okay = at(["okay,", "she", "needs"], 11); pair("hair1", "hair2", fhr, min(fc["end"] + 0.3, okay["start"]), "hair")
# sunglasses pair: from "oversized sunglasses" through "conceal our initial reaction", gone before "we cannot have our pupils"
ov = at(["oversized"], 12); rx = at(["reaction."], 13); wc = at(["we", "cannot"], 14); pair("sun1", "sun2", ov["start"], min(rx["end"] + 0.3, wc["start"] - 0.05), "sun")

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
    pass
# Outside zooms: ONE fixed spot (top edge just below the lowest the chin ever gets, 0.655 at ~15 s). During a zoom the face is bigger and the
# caption is allowed to change: it follows the chin (projected through the zoom) and bigger words grow downward from that top edge.
import math
TOP = 0.69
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
for c in caps:
    if SIDE[0] - 0.01 <= c['start'] < SIDE[1]: c['y'] = round(0.70 + 0.36 * c['size'] / 1920, 4)   # side-eye close-up: face turned, detector blind -> fixed spot under the chin
merged = []
for c in caps:
    if merged and merged[-1]["size"] == SIZE == c["size"] and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=camera, sfx=sfx)
json.dump(props, open("edit_w.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(camera)} camera moves, 0 sfx; caption y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}")
print("roll at:", [round(x, 2) for x in ROLL_AT]); print("zooms:", [(m['start'], m['from'], m['to']) for m in camera])
