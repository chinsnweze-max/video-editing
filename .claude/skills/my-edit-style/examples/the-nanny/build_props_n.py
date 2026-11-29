# "The Nanny" edit: my-edit-style props. Captions live in the empty space above the head.
import json
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
W = []
for seg in TL:
    ws = [w for s_ in json.load(open(seg["src"].replace(".mov", "m.json")))["segments"] for w in s_["words"]]
    for w in ws:
        if seg["a"] - 0.02 <= w["start"] < seg["b"] - 0.02:
            d = seg["out"] - seg["a"]
            W.append(dict(t=w["word"].strip(), start=round(w["start"] + d, 3), end=round(min(w["end"], seg["b"]) + d, 3)))
norm = lambda x: x.strip(",.?!-").lower()
def find(seq, after=0):
    for i in range(len(W) - len(seq) + 1):
        if W[i]["start"] >= after and [norm(W[i + k]["t"]) for k in range(len(seq))] == [x.lower() for x in seq]: return i
    raise SystemExit(f"not found {seq}")
at = lambda seq, after=0: W[find(seq, after)]
def nxt(w):
    i = W.index(w); return W[i + 1]["start"] if i + 1 < len(W) else total

# ---- transcript corrections ----
def fix(old, new, after=0):
    i = find(old, after)
    for k, x in enumerate(new): W[i + k]["t"] = x
fix(["secheffo"], ["Sheffield"]); fix(["row"], ["role"])
for _ in range(2):                                         # "y" + "'all" -> "y'all"
    i = find(["y", "'all"]); W[i]["t"] = "y'all"; W[i]["end"] = W[i + 1]["end"]; del W[i + 1]
fix(["be"], ["best"], after=41)                            # part 3/4 join: "the be- | character"
W = [w for w in W if w["t"] not in ("-", "—")]
i = find(["leave", "that"], after=22.5)                    # "all" fell in a cut pause: put the word back
W.insert(i + 1, dict(t="all", start=round(W[i]["end"] + 0.05, 3), end=round(W[i + 1]["start"] - 0.02, 3)))
for w in W:
    if w["t"] == "CC": w["t"] = "C.C."

# ---- placement: above the head ----
TOPS = json.load(open("headtop.json"))["tops"]; FACE = json.load(open("face.json"))["faces"]
def head_top(t0, t1):
    vals = [TOPS[min(len(TOPS) - 1, int(t * 2))] for t in (t0, (t0 + t1) / 2, t1)]
    return min(v for v in vals if v is not None)
def face_c(t):
    f = FACE[min(len(FACE) - 1, int(round(t * 30)))] or [0.3, 0.45, 0.4, 0.25]; return round(f[0] + f[2] / 2, 3), round(f[1] + f[3] / 2, 3)
camera = []
def zoom_at(t):
    z, oy = 1.0, 0.5
    for m in camera:
        if m["start"] <= t < m.get("until", m["end"]): z, oy = max(m["from"], m["to"]), m["oy"]
    return z, oy
TITLE_END = TL[1]["out"]                                   # first cut (2.23 s)
def cap_y(s, e, h=0.095):
    if s < TITLE_END: return 0.88                          # title fills the middle: captions low, over the robe
    z, oy = zoom_at(s); top = head_top(s, e); ztop = oy + (top - oy) * z
    return round(max(0.13, min(0.24, ztop - 0.02 - h / 2)), 3)

blocks, decor, sfx = [], [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def block(start, end, items, h=0.2):
    blocks.append(dict(start=round(start, 3), end=round(end, 3), y=0.2, h=h, items=items))
def snap(w, z, until, prev=1.0):
    ox, oy = face_c(w["start"])
    camera.append({"start": w["start"], "end": w["start"] + 0.001, "from": z, "to": z, "ease": "snap", "until": until, "ox": ox, "oy": oy})

# ---- moments ----
# "oh my god no": cumulative jump zooms + thuds
w_oh = at(["oh", "my", "god", "no"]); k = W.index(w_oh)
seg_end = min(t["out"] for t in TL if t["out"] > W[k + 3]["start"])
for (w, z, v), until in zip([(W[k], 1.12, .3), (W[k + 1], 1.24, .34), (W[k + 3], 1.38, .38)], [W[k + 1]["start"], W[k + 3]["start"], seg_end]):
    snap(w, z, until); S(w["start"], "thud", v, dur=0.25)
block(W[k]["start"], seg_end - 0.01, [
    dict(text="OH", style="caps", size=110, appear=W[k]["start"], until=W[k + 1]["start"]),
    dict(text="MY GOD", style="caps", size=150, appear=W[k + 1]["start"], until=W[k + 3]["start"]),
    dict(text="no.", style="pinkBlack", size=220, rotate=-5, appear=W[k + 3]["start"], anim="slam")], h=0.12)

# "everyone knows y'all meant to be together / everyone knows y'all in love"
e1 = at(["everyone", "knows"]); e2 = at(["everyone", "knows"], after=e1["start"] + 0.5)
mt = at(["meant"]); tog = at(["together"]); lv = at(["love"], after=e2["start"])
block(e1["start"], e2["start"], [
    dict(text="EVERYONE KNOWS", style="caps", size=100, appear=e1["start"]),
    dict(text="meant to be", style="yellowItal", size=150, rotate=-3, appear=mt["start"], anim="pop", gap=-6),
    dict(text="TOGETHER", style="caps", size=140, appear=tog["start"], gap=-4)], h=0.24)
block(e2["start"], nxt(lv) + 0.15, [
    dict(text="EVERYONE KNOWS", style="caps", size=100, appear=e2["start"]),
    dict(text="in love", style="pinkBlack", size=190, rotate=-4, appear=lv["start"], anim="slam", gap=-6)], h=0.2)
S(lv["start"], "pop_hi", 0.16)

# "actively sabotage": slam + punch-in + soft impact
ac = at(["actively", "sabotage"]); sb = W[W.index(ac) + 1]
cut_after = min(t["out"] for t in TL if t["out"] > sb["start"])
block(ac["start"], nxt(sb) + 0.1, [
    dict(text="ACTIVELY", style="caps", size=100, appear=ac["start"]),
    dict(text="sabotage", style="pinkBlack", size=190, rotate=-4, appear=sb["start"], anim="slam", gap=-6)], h=0.18)
snap(sb, 1.12, cut_after - 0.01); S(sb["start"], "impact_soft", 0.3)

# "Rosie O'Donnell show"
ro = at(["rosie", "o'donnell"]); S(ro["start"], "pop", 0.16)

# the impression: "come back and be my nanny"
cb = at(["come", "back", "and", "be", "my", "nanny"]); kk = W.index(cb)
block(cb["start"], nxt(W[kk + 5]) + 0.15, [
    dict(text="COME BACK", style="caps", size=140, appear=cb["start"]),
    dict(text="& be my", style="hand", size=110, rotate=-5, appear=W[kk + 2]["start"], anim="pop", gap=-10),
    dict(text="nanny", style="yellowItal", size=190, appear=W[kk + 5]["start"], anim="slam", gap=-8)], h=0.26)
S(W[kk + 5]["start"], "boing", 0.14)

# "two to three seasons"
tw = at(["two", "to", "three", "seasons"]); kk = W.index(tw)
block(tw["start"], nxt(W[kk + 3]) + 0.1, [
    dict(text="two to three", style="yellowItal", size=150, appear=tw["start"], anim="pop"),
    dict(text="SEASONS", style="caps", size=140, appear=W[kk + 3]["start"], gap=-4)], h=0.17)

# "is that not a horror story?": snap in + deep impact
hr = at(["horror", "story"]); st = W[W.index(hr) + 1]
cut_after = min(t["out"] for t in TL if t["out"] > hr["start"])
block(hr["start"], nxt(st) + 0.15, [
    dict(text="horror", style="yellow", size=190, rotate=3, appear=hr["start"], anim="slam"),
    dict(text="STORY?", style="caps", size=150, appear=st["start"], gap=-6)], h=0.2)
snap(hr, 1.1, cut_after - 0.01); S(hr["start"], "impact_deep", 0.26, dur=0.5)

# "finally together": sparkle #1
fi = at(["finally", "together"]); S(fi["start"], "sparkle", 0.16)

# "buck up, man, buck up": two cumulative punch-ins + thuds
b1 = at(["buck", "up"]); b2 = at(["buck", "up"], after=b1["start"] + 0.3)
seg_end = min(t["out"] for t in TL if t["out"] > b2["start"])
snap(b1, 1.12, b2["start"]); snap(b2, 1.26, seg_end - 0.01)
S(b1["start"], "thud", 0.3, dur=0.25); S(b2["start"], "thud", 0.36, dur=0.25)

# "Also, side note": handwritten aside
sn = at(["side", "note"])
block(sn["start"], nxt(W[W.index(sn) + 1]) + 0.05, [dict(text="(side note)", style="hand", size=120, rotate=-6, appear=sn["start"], anim="pop")], h=0.1)
S(sn["start"], "scribble", 0.1)

# "the best character on that show"
be = at(["best", "character"])
block(be["start"], nxt(W[W.index(be) + 1]) + 0.1, [
    dict(text="the best", style="yellowItal", size=150, appear=W[W.index(be) - 1]["start"], anim="pop"),
    dict(text="CHARACTER", style="caps", size=150, appear=W[W.index(be) + 1]["start"], gap=-4)], h=0.18)

# "takes the cake": chime
tk = at(["takes", "the", "cake"]); ck = W[W.index(tk) + 2]
block(tk["start"], nxt(ck) + 0.15, [
    dict(text="TAKES THE", style="caps", size=110, appear=tk["start"]),
    dict(text="cake", style="pinkBlack", size=200, rotate=-5, appear=ck["start"], anim="slam", gap=-8)], h=0.18)
S(ck["start"], "chime", 0.15)

# "Fran Drescher is amazing": sparkle #2
S(at(["amazing"])["start"], "sparkle", 0.16)

# "punish my enemies"
pu = at(["punish", "my", "enemies"]); kk = W.index(pu)
block(pu["start"], nxt(W[kk + 2]) + 0.1, [
    dict(text="PUNISH", style="caps", size=160, appear=pu["start"]),
    dict(text="my enemies", style="hand", size=120, rotate=-5, appear=W[kk + 1]["start"], anim="pop", gap=-10)], h=0.18)
S(pu["start"], "impact_soft", 0.26)

# "damn": slam + snap + deep impact
dm = at(["damn"]); cut_after = min(t["out"] for t in TL if t["out"] > dm["start"])
snap(dm, 1.15, cut_after - 0.01); S(dm["start"], "impact_deep", 0.24, dur=0.45)

# "three days"
S(at(["three", "days"])["start"], "pop_hi", 0.14)

# recommendations call-out (right of the head, pointing toward the comment button)
rc = at(["recommendations"])
callouts = [dict(text="drop your recs", start=round(rc["start"] - 0.4, 3), end=round(total, 3), x=0.70, y=0.44, w=0.28, size=62,
                 align="right", arrow="arrow_curve_down", arrowW=220, arrowX=40)]
S(rc["start"] - 0.4, "pop", 0.24)

for b in blocks: b["y"] = cap_y(b["start"], b["end"], b.pop("h"))   # after all camera moves exist

# ---- plain captions ----
ACC = {"sheffield": "yellow", "sucks": "pinkBlack", "commit": "pink", "rosie": None, "love": "pink", "amazing": "yellow",
       "niles": "yellow", "damn": "pinkBlack", "recommendations": "pink", "nanny?": None, "finally": "yellowItal"}
caps = []; k = 0; used = set()
in_block = lambda s: any(b["start"] <= s < b["end"] for b in blocks)
while k < len(W):
    w = W[k]; s = w["start"]; key = norm(w["t"])
    if in_block(s): k += 1; continue
    n = 1; txt = w["t"]; style = "caps"
    if key == "rosie": n = 2; txt = "Rosie O'Donnell"; style = "yellow"
    elif key == "buck": n = 2; txt = "BUCK UP" if s < 39.5 else "buck up."; style = "caps" if s < 39.5 else "pinkBlack"
    elif key in ("three",) and norm(W[k + 1]["t"]) == "days": n = 2; txt = "three days"; style = "yellowItal"
    elif key == "nanny" and k == len(W) - 1: txt = "Nanny?"; style = "yellowItal"
    elif key in ACC and ACC[key] and key not in used: style = ACC[key]; used.add(key)
    last = W[k + n - 1]; nx = W[k + n]["start"] if k + n < len(W) else total
    end = min(nx, last["end"] + 0.5, min([b["start"] for b in blocks if b["start"] > s] + [total]))
    if s < TITLE_END: end = min(end, TITLE_END) if end > TITLE_END and nx >= TITLE_END else end
    txt = (txt if txt == "C.C." else txt.rstrip(",.")) if style == "caps" else txt.strip(",. ") if txt not in ("buck up.", "Nanny?") else txt
    if style != "caps": txt = txt if txt[0].isupper() and style.startswith("yellow") and key in ("sheffield", "rosie", "niles", "nanny") else txt.lower() if style != "caps" else txt
    c = dict(text=txt, start=round(s, 3), end=round(end, 3), style=style, y=cap_y(s, end))
    if style != "caps": c["anim"] = "slam" if style == "pinkBlack" else "pop"
    caps.append(c); k += n
for j, c in enumerate(caps[:-1]):                          # accents readable for >= 0.4 s
    if c["style"] != "caps" and c["end"] - c["start"] < 0.4:
        c["end"] = round(c["start"] + 0.4, 3); nx = caps[j + 1]
        if nx["start"] < c["end"]: nx["start"] = c["end"]
caps = [c for c in caps if c["end"] - c["start"] > 0.03]

# ---- title: THE NANNY, pale yellow, tall Anton, letters weaving in front of / behind the subject ----
PALE = "#F4E9A6"; SZ = 412; SY = 1.55; ADV = {"T": .3955, "H": .4990, "E": .4116, "N": .4980, "A": .4854, "Y": .4463}
def word(letters, y, layers, t0, sy):
    width = sum(ADV[c] for c in letters) * SZ; x = (1080 - width) / 2; out = []
    for i, (c, layer) in enumerate(zip(letters, layers)):
        out.append(dict(text=c, font="Anton", weight=400, size=SZ, color=PALE, x=round(x / 1080, 4), y=y, scaleY=sy,
                        layer=layer, appear=round(t0 + i * 0.05, 3), anim="drop", lineHeight=0.9,
                        shadow="0 8px 22px rgba(0,0,0,0.35)"))
        x += ADV[c] * SZ
    return out
title2 = dict(end=TITLE_END, lines=word("THE", 0.03, ["front", "front", "front"], 0.0, 0.87) + word("NANNY", 0.205, ["front", "behind", "front", "behind", "front"], 0.18, 1.32))
S(0.02, "swoosh", 0.16); S(0.42, "impact_soft", 0.16)

props = dict(durationInFrames=round(total * 30), base="media/base.mp4", fgVideo="media/fg_title.webm", captions=caps, blocks=blocks,
             title2=title2, tiles=[], inserts=[], callouts=callouts, decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_n.json", "w"), indent=1)
print(f"{total}s: {len(caps)} captions, {len(blocks)} blocks, {len(camera)} camera moves, {len(sfx)} sfx; sparkles={sum(s['name']=='sparkle' for s in sfx)}")
print("caption y range", min(c["y"] for c in caps if c["start"] >= TITLE_END), max(c["y"] for c in caps if c["start"] >= TITLE_END))
