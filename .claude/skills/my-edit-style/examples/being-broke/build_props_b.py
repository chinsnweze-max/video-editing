# "Being broke = having taste": lifestyle / opinion edit. Editorial moodboard graphics, my serif text style.
# SAFE ZONE: every text/graphic centre stays between y 0.14 and 0.72 and x <= 0.80 (TikTok search bar, caption, buttons).
import json, re
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
W = []
for seg in TL:
    ws = [w for s_ in json.load(open(seg["src"].replace(".mov", "m.json")))["segments"] for w in s_["words"]]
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
at = lambda seq, after=0: W[find(seq, after)]
# join across files: "the way you do- | like where your home" -> "the way you decorate your home"
i = find(["do", "like", "where", "your"]); W[i]["t"] = "decorate"; W[i]["end"] = W[i + 2]["end"]; del W[i + 1:i + 3]

IVORY, CREAM, GOLD, RED = "#FBF5E8", "#F3E7CF", "#E6CB86", "#EBA39A"
SH = "0 2px 10px rgba(30,20,10,0.75), 0 0 3px rgba(30,20,10,0.6), 0 0 22px rgba(30,20,10,0.4)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH, size=150)
ITAL = dict(fontStyle="italic", upper=False, k=0.42, tracking=0)
def T(text, size, **kw): return dict(**{**CAP, "size": size, **kw}, text=text)
Y_MIN, Y_MAX = 0.14, 0.72
def safe(y): return round(max(Y_MIN, min(Y_MAX, y)), 3)

FACE = json.load(open("face.json"))["faces"]
def face_bottom(t0, t1):
    fs = [FACE[min(len(FACE) - 1, int((t0 + k * (t1 - t0) / 4) * 30))] for k in range(5)]; fs = [f for f in fs if f]
    return max(f[1] + f[3] for f in fs) if fs else 0.63

decor, sfx, camera, hide = [], [], [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def cut_after(t): return min([s["out"] for s in TL if s["out"] > t] + [total])
def snap(t, z, until): camera.append({"start": t, "end": t + 0.001, "from": z, "to": z, "ease": "snap", "until": until, "ox": 0.5, "oy": 0.45})
def push(t0, t1, z): camera.append({"start": t0, "end": t1, "from": 1.0, "to": z, "ease": "smooth", "until": t1 + 0.04, "ox": 0.5, "oy": 0.45})
def X(**kw): d = dict(type="text", noFit=True, **kw); d["y"] = safe(d["y"]); return d

# 1. title: BEING / BROKE / = / HAVING / TASTE, over the face, inside the safe zone
tst = at(["taste"]); t_end = at(["i", "think"])["start"]
for txt, y, sz, col, ap in [("being", 0.20, 250, CREAM, 0.0), ("broke", 0.31, 300, CREAM, 0.0), ("=", 0.42, 320, GOLD, 0.35),
                            ("having", 0.53, 250, CREAM, 0.6), ("taste", 0.64, 300, GOLD, tst["start"])]:
    decor.append(X(**T(txt, sz, color=col), x=0.5, y=y, appear=ap, anim="fade", end=t_end))
push(0, t_end, 1.04); S(0.02, "swoosh", 0.14); S(tst["start"], "sparkle", 0.14); hide.append((0, t_end))

# 2. designer labels: price tags drift in, soft-red strike
dl = at(["designer", "labels"]); by = at(["buy", "everything"]); tags_end = at(["you're", "actually"])["start"]
for k, (lab, x, y, r) in enumerate([("$1,200", 0.22, 0.24, -8), ("$890", 0.76, 0.20, 6), ("$2,450", 0.72, 0.36, -4)]):
    decor.append(dict(type="chip", label=lab, labelSize=58, italic=False, x=x, y=safe(y), w=0.22, rotate=r, appear=dl["start"] + k * 0.15,
                      anim="drop", end=tags_end, fadeOut=0.25, strike=dict(at=by["start"] + k * 0.12, draw=0.25)))
S(by["start"], "scribble", 0.09, dur=0.45)

# 3. the look-away section: moodboard over the eyes, piece by piece
mb0 = at(["pay", "attention"])["start"]; mb1 = at(["and", "this", "applies"])["start"]
si, co, tx, de, be = at(["silhouette"]), at(["colors"]), at(["texture"]), at(["details"]), at(["beautiful"])
DRESS = ["M410 120 Q500 170 590 120", "M410 120 L380 260 Q500 300 620 260 L590 120",
         "M380 260 Q330 520 220 860 Q500 930 780 860 Q670 520 620 260", "M440 300 Q470 600 400 880", "M560 300 Q530 600 600 880"]
decor += [dict(type="draw", paths=DRESS, x=0.30, y=safe(0.45), w=0.46, appear=si["start"], draw=0.9, end=mb1, fadeOut=0.3, sw=13),
          X(**T("silhouette", 76, color=GOLD, **ITAL), x=0.28, y=0.22, appear=si["start"] + 0.1, anim="fade", end=mb1)]
for k, (col, x, r) in enumerate([("#A8232E", 0.55, -7), ("#C19A6B", 0.665, 3), ("#EFE3CC", 0.78, 9)]):
    decor.append(dict(type="chip", color=col, h=0.095, x=x, y=safe(0.43), w=0.13, rotate=r, appear=co["start"] + k * 0.12, anim="slideR", end=mb1, fadeOut=0.3, pad=10))
decor.append(X(**T("colour", 76, color=GOLD, **ITAL), x=0.66, y=0.31, appear=co["start"] + 0.1, anim="fade", end=mb1))
decor += [dict(type="chip", img="media/fabric.png", x=0.42, y=safe(0.52), w=0.31, rotate=-5, appear=tx["start"], anim="rise", end=mb1, fadeOut=0.3, pad=0, paper="transparent", radius=0),
          X(**T("texture", 72, color=GOLD, **ITAL), x=0.42, y=0.66, appear=tx["start"] + 0.1, anim="fade", end=mb1)]
MAG = ["M500 150 A270 270 0 1 1 499 150", "M690 690 L880 880"]
decor += [dict(type="img", src="media/button.png", x=0.67, y=safe(0.53), w=0.17, appear=de["start"], anim="pop", end=mb1),
          dict(type="draw", paths=MAG, x=0.68, y=safe(0.54), w=0.32, appear=de["start"], draw=0.45, end=mb1, fadeOut=0.3, sw=22),
          X(**T("details", 72, color=GOLD, **ITAL), x=0.70, y=0.66, appear=de["start"] + 0.1, anim="fade", end=mb1)]
push(mb0, mb1, 1.05)
for t in (si["start"], co["start"], tx["start"], de["start"]): S(t, "swish_fwd", 0.08, dur=0.3)
S(be["start"], "sparkle", 0.13)

# 4. "so much more than fashion": punch-in; home + jewelry icons
sm = at(["so", "much", "more"]); snap(sm["start"], 1.1, cut_after(sm["start"])); S(sm["start"], "pop", 0.12, dur=0.2)
ho, je = at(["home"]), at(["jewelry"]); ic_end = at(["and", "when", "you"])["start"]
decor += [dict(type="img", src="icons/lamp.svg", x=0.36, y=safe(0.22), w=0.14, appear=ho["start"], anim="pop", end=ic_end),
          dict(type="img", src="icons/gem.svg", x=0.64, y=safe(0.22), w=0.14, appear=je["start"], anim="pop", end=ic_end)]
S(ho["start"], "pop_hi", 0.1, dur=0.2); S(je["start"], "pop_hi", 0.1, dur=0.2)

# 5. "style the same pieces differently": one shirt, three ways
sp = at(["same", "pieces"]); df = at(["differently"]); st_end = at(["what", "combinations"])["start"] + 0.5
for k, (lab, x) in enumerate([("tucked", 0.26), ("knotted", 0.5), ("layered", 0.74)]):
    t0 = [sp["start"], sp["end"], df["start"]][k]
    decor += [dict(type="img", src="icons/shirt.svg", x=x, y=safe(0.20), w=0.15, appear=t0, anim="pop", end=st_end),
              X(**T(lab, 56, color=GOLD, **ITAL), x=x, y=0.28, appear=t0 + 0.05, anim="fade", end=st_end)]
    S(t0, "click", 0.3)

# 6. "add something to your wardrobe"
ad = at(["add", "something"]); wd_end = at(["and", "i", "think"], after=ad["start"])["start"]
decor += [dict(type="img", src="icons/shirt.svg", x=0.44, y=safe(0.21), w=0.15, appear=ad["start"], anim="pop", end=wd_end),
          dict(type="img", src="icons/plus.svg", x=0.58, y=safe(0.21), w=0.09, appear=ad["start"] + 0.12, anim="pop", end=wd_end)]

# 7. personal style + ending over the face
ps = at(["personal", "style"]); push(at(["great", "opportunity"])["start"], ps["end"] + 0.2, 1.05)
by2 = at(["by", "being", "broke"]); mo = at(["money"], after=by2["start"])
decor += [X(**T("a skill", 120), x=0.5, y=0.17, appear=at(["skill"])["start"], anim="fade", end=total + 0.1),
          X(**T("money won't teach you", 104, spans=[dict(text="money", color=RED), dict(text=" won't teach you")]), x=0.5, y=0.25,
            appear=mo["start"], anim="fade", end=total + 0.1)]
push(by2["start"], total, 1.06); S(total - 0.5, "chime", 0.08)

# ---- captions (one word at a time, below the face, inside the safe zone) ----
GOLDW = {"discerning", "good taste", "personal style"}
caps, k = [], 0
in_hide = lambda s: any(a <= s < b for a, b in hide)
while k < len(W):
    w = W[k]; s = w["start"]
    if in_hide(s): k += 1; continue
    two = (norm(w["t"]) + " " + norm(W[k + 1]["t"])) if k + 1 < len(W) else ""
    n, txt, col = 1, w["t"], IVORY
    if two in GOLDW: n, txt, col = 2, w["t"] + " " + W[k + 1]["t"], GOLD
    elif norm(w["t"]) in GOLDW: col = GOLD
    last = W[k + n - 1]; nx = W[k + n]["start"] if k + n < len(W) else total
    end = min(nx, last["end"] + 0.5)
    y = round(min(Y_MAX, max(0.62, face_bottom(s, end) + 0.07)), 3)
    caps.append(dict(**{**CAP, "color": col}, text=txt.rstrip(",.:"), start=round(s, 3), end=round(end, 3), y=y))
    k += n
merged = []
for c in caps:
    if merged and merged[-1]["color"] == IVORY and c["color"] == IVORY and merged[-1]["end"] - merged[-1]["start"] < 0.1 \
            and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
for c in caps:
    if c["color"] == GOLD and c["end"] - c["start"] < 0.45: c["end"] = round(c["start"] + 0.45, 3)

bad = [d for d in decor if "y" in d and not (Y_MIN <= d["y"] <= Y_MAX)] + [c for c in caps if not (Y_MIN <= c["y"] <= Y_MAX)]
assert not bad, bad
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[],
             decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_b.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(decor)} decor, {len(camera)} camera, {len(sfx)} sfx (sparkles {sum(s['name']=='sparkle' for s in sfx)})")
print("caption y range", min(c["y"] for c in caps), max(c["y"] for c in caps))
