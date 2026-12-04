# "Advice I wouldn't give my worst enemy": casual edit. Captions, zooms, a few sounds, lots of photos.
# SAFE ZONE: text/graphic centres between y 0.14 and 0.72.
import json, re, difflib
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
# whisper words -> output timeline (words that fell into a removed pause snap to the next kept span)
WH = []
by_src = {}
for seg in TL: by_src.setdefault(seg["src"], []).append(seg)
for src, ss in by_src.items():
    for w in [w for s_ in json.load(open(src.replace(".mov", "m.json")))["segments"] for w in s_["words"]]:
        g = next((g for g in ss if g["a"] - 0.02 <= w["start"] < g["b"] - 0.02), None)
        if g is None:
            nx = [g for g in ss if g["a"] >= w["start"]]
            if not nx or nx[0]["a"] - w["start"] > 0.4: continue
            g = nx[0]; w = dict(w, start=g["a"] + 0.01)
        d = g["out"] - g["a"]
        WH.append(dict(t=w["word"].strip(), start=round(w["start"] + d, 3), end=round(min(w["end"], g["b"]) + d, 3)))
WH.sort(key=lambda w: w["start"])
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
LINES = json.load(open("lines.json"))
W = [dict(t=tok, line=L["n"], start=None, end=None) for L in LINES for tok in L["text"].split()]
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
def find(seq, line=None, after=0):
    seq = [norm(x) for x in seq]
    for i in range(len(W) - len(seq) + 1):
        if W[i]["start"] >= after and (line is None or W[i]["line"] == line) and [norm(W[i + k]["t"]) for k in range(len(seq))] == seq: return i
    raise SystemExit(f"not found {seq}")
at = lambda seq, line=None, after=0: W[find(seq, line, after)]
lstart = lambda n: min(w["start"] for w in W if w["line"] == n)
lend = lambda n: max(w["end"] for w in W if w["line"] == n)
def out_of(src, t):
    for s in TL:
        if s["src"] == src and s["a"] - 1e-3 <= t <= s["b"] + 1e-3: return round(s["out"] + t - s["a"], 3)

IVORY, GOLD, RED = "#FBF5E8", "#E6CB86", "#EBA39A"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.6), 0 0 36px rgba(30,20,10,0.4)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH, size=150)
def T(text, size, **kw): return dict(**{**CAP, "size": size, **kw}, text=text)
def X(**kw): return dict(type="text", noFit=True, **kw)

decor, blocks, tiles, sfx, camera, hide = [], [], [], [], [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def cut_after(t): return min([s["out"] for s in TL if s["out"] > t] + [total])
def snap(t, z, until=None): camera.append({"start": t, "end": t + 0.001, "from": z, "to": z, "ease": "snap", "until": until or cut_after(t), "ox": 0.5, "oy": 0.55})

# advice titles: gold captions + a jump zoom as each one starts
ADVICE = [(["dress", "for", "your", "body", "type."], 2), (["say", "yes", "to", "everything", "in", "your", "20s."], 7),
          (["only", "buy", "timeless", "pieces."], 10), (["don't", "cry", "over", "a", "man", "that", "didn't", "deserve", "you."], 15),
          (["find", "a", "signature", "aesthetic."], 21), (["don't", "embarrass", "yourself."], 24)]
gold_ids = set()
for seq, ln in ADVICE:
    i0 = find(seq, ln); gold_ids |= set(range(i0, i0 + len(seq))); snap(W[i0]["start"], 1.1)

# "broad shoulders ≠ halter top" / "weight on your stomach ≠ fitted dress": above the head
def neq(lines_txt, t_txt, t_neq, t_img, img, end):
    ys = [0.165, 0.235] if len(lines_txt) == 2 else [0.20]
    for txt, y in zip(lines_txt, ys): decor.append(X(**T(txt, 92), x=0.29, y=y, appear=t_txt, anim="fade", end=end))
    decor.append(X(**T("≠", 170, color=GOLD), x=0.585, y=0.20, appear=t_neq, anim="pop", end=end))
    decor.append(dict(type="chip", img=img, x=0.77, y=0.21, w=0.17, rotate=4, appear=t_img, anim="pop", end=end, pad=8))
    S(t_img, "pop", 0.14, dur=0.2)
bs, av, ht = at(["broad"], 3), at(["avoid"], 3), at(["halter"], 3)
neq(["broad", "shoulders"], bs["start"], av["start"], ht["start"], "media/halter.jpg", lend(3) + 0.35)
wt, av2, fd = at(["weight"], 4), at(["avoid"], 4), at(["fitted"], 4)
neq(["weight on", "your stomach"], wt["start"], av2["start"], fd["start"], "media/fitted_dress.jpg", lend(4) + 0.35)

# "no, Sarah, I'm not going to join you for [nose gesture] in the bathroom": captions stack top-down, the Coke can drops in as the missing word
s9 = at(["no,"], 9)["start"]; e9 = lend(9) + 0.35
coke_t = out_of("t2.mov", 2.40)                                   # finger reaches the nose
def w9(seq): return at(seq, 9)["start"]
stack = [("no,", w9(["no,"])), ("sarah,", w9(["sarah,"])), ("I'm not", w9(["i'm"])), ("going to", w9(["going"])), ("join you for", w9(["join"]))]
items = [T(txt, 104, show=s9, appear=t, anim="drop", gap=-6) for txt, t in stack]
items.append(dict(**T("", 100), img="media/coke.png", imgH=250, show=s9, appear=coke_t, anim="drop", rotate=-6, gap=18))
items.append(T("in the bathroom.", 104, show=s9, appear=w9(["in", "the", "bathroom."]), anim="drop", gap=18))
blocks.append(dict(start=s9, end=e9, y=0.40, items=items))
S(coke_t, "pop_hi", 0.16, dur=0.2)

# "...I look unmistakably like a teenager from 2016": three camera flashes, three 2016 photos; they pop away on "I love it"
un = at(["unmistakably"], 13)["start"]; love = at(["i", "love", "it."], 14)["start"]
PH = [("media/p2016_converse.jpg", 0.03, 0.17, 0.34, 0.27, -6), ("media/p2016_full.jpg", 0.40, 0.14, 0.20, 0.45, 3), ("media/p2016_pink.jpg", 0.63, 0.19, 0.31, 0.33, 6)]
for k, (src, x, y, w, h, r) in enumerate(PH):
    t = round(un + k * 0.33, 3)
    decor.append(dict(type="card", appear=t, end=t + 0.2, bg="#FFFFFF", fade=0.01, fadeOut=0.17, rows=[]))   # flash
    tiles.append(dict(type="image", src=src, start=t + 0.03, end=love, x=x, y=y, w=w, h=h, rotate=r, origin="center", position="center 30%"))
    S(t, "shutter" if k % 2 == 0 else "shutter_b", 0.3)
S(love, "pop", 0.18, dur=0.2)

# "you're allowed to cry": slow push
ac = lstart(20); camera.append({"start": ac, "end": lend(20) + 0.3, "from": 1.0, "to": 1.07, "ease": "smooth", "until": lend(20) + 0.34, "ox": 0.5, "oy": 0.55})

# "dress like a completely different woman every other day": outfit montage, stays to "adapt"
cues = [at(["different"], 22)["start"], at(["woman"], 22)["start"], at(["day."], 22)["start"]]
MT = [("media/now_olive.jpg", 0.06, 0.15, 0.34, 0.40, -5), ("media/now_burgundy.jpg", 0.33, 0.13, 0.34, 0.42, 3), ("media/now_boots.jpg", 0.58, 0.16, 0.34, 0.40, -3)]
for (src, x, y, w, h, r), t in zip(MT, cues):
    tiles.append(dict(type="image", src=src, start=t, end=lend(22) + 0.1, x=x, y=y, w=w, h=h, rotate=r, origin="center", position="center 35%"))
    S(t, "click", 0.32)

# ending: "I would have to delete this account" punch-in + soft impact
dl = at(["delete", "this", "account."], 25)["start"]; snap(dl, 1.16, total); S(dl, "impact_soft", 0.24)

# ---- captions ----
caps = []
in_win = lambda s: any(a_ <= s < b_ for a_, b_ in hide + [(b_["start"], b_["end"]) for b_ in blocks])
for k, w in enumerate(W):
    s = w["start"]
    if in_win(s): continue
    nx = W[k + 1]["start"] if k + 1 < len(W) else total
    end = min(nx, w["end"] + 0.5)
    for b_ in blocks:
        if s < b_["start"] < end: end = b_["start"]
    caps.append(dict(**{**CAP, "color": GOLD if k in gold_ids else IVORY}, text=w["t"].rstrip(",.:"), start=round(s, 3), end=round(end, 3), y=0.70))
merged = []
for c in caps:
    if merged and merged[-1]["color"] == c["color"] and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 \
            and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
bad = [d for d in decor if "y" in d and d.get("type") != "card" and not (0.14 <= d["y"] <= 0.72)]
assert not bad, bad
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=blocks, tiles=tiles, inserts=[], callouts=[],
             decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_t.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(tiles)} photos, {len(camera)} camera, {len(sfx)} sfx; coke at {coke_t}, unmistakably {un}, love {love}")
