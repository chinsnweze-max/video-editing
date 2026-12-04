# "An Expensive Education for Free" ep.1: perfume text style + reference-inspired graphics.
import json, re, difflib
TL = json.load(open("timeline.json"))
total = round(TL[-1]["out"] + TL[-1]["b"] - TL[-1]["a"], 3)
# whisper words mapped to the output timeline
WH = []
for seg in TL:
    ws = [w for s_ in json.load(open(seg["src"].replace(".mov", "m.json")))["segments"] for w in s_["words"]]
    for w in ws:
        if seg["a"] - 0.02 <= w["start"] < seg["b"] - 0.02:
            d = seg["out"] - seg["a"]
            WH.append(dict(t=w["word"].strip(), start=round(w["start"] + d, 3), end=round(min(w["end"], seg["b"]) + d, 3)))
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
# corrected transcript tokens (from the review page), aligned onto whisper timings
LINES = json.load(open("lines.json"))
W = []
for L in LINES:
    for tok in L["text"].split(): W.append(dict(t=tok, line=L["n"], start=None, end=None))
a, b = [norm(w["t"]) for w in W], [norm(w["t"]) for w in WH]
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size):
        W[blk.a + k]["start"], W[blk.a + k]["end"] = WH[blk.b + k]["start"], WH[blk.b + k]["end"]
i = 0
while i < len(W):                                            # interpolate unmatched tokens
    if W[i]["start"] is None:
        j = i
        while j < len(W) and W[j]["start"] is None: j += 1
        t0 = W[i - 1]["end"] if i else 0.0; t1 = W[j]["start"] if j < len(W) else total
        n = j - i
        for k in range(n):
            W[i + k]["start"] = round(t0 + (t1 - t0) * k / n, 3); W[i + k]["end"] = round(t0 + (t1 - t0) * (k + 1) / n, 3)
        i = j
    else: i += 1
unmatched = sum(1 for x in a if x not in b)
def find(seq, after=0, line=None):
    seq = [norm(x) for x in seq]
    for i in range(len(W) - len(seq) + 1):
        if W[i]["start"] >= after and (line is None or W[i]["line"] == line) and [norm(W[i + k]["t"]) for k in range(len(seq))] == seq: return i
    raise SystemExit(f"not found {seq}")
at = lambda seq, after=0, line=None: W[find(seq, after, line)]
lstart = lambda n: min(w["start"] for w in W if w["line"] == n)
lend = lambda n: max(w["end"] for w in W if w["line"] == n)
def nxt(w):
    i = W.index(w); return W[i + 1]["start"] if i + 1 < len(W) else total

# ---- palette & type (my default text style) ----
IVORY, CREAM, GOLD, RED, COCOA = "#FBF5E8", "#F3E7CF", "#E6CB86", "#EBA39A", "#2A211C"
SH = "0 2px 10px rgba(30,20,10,0.75), 0 0 3px rgba(30,20,10,0.6), 0 0 22px rgba(30,20,10,0.4)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH, size=150)
def T(text, size, **kw): return dict(**{**CAP, "size": size, **kw}, text=text)

FACE = json.load(open("face.json"))["faces"]
def face_bottom(t0, t1):
    fs = [FACE[min(len(FACE) - 1, int((t0 + k * (t1 - t0) / 4) * 30))] for k in range(5)]; fs = [f for f in fs if f]
    return max(f[1] + f[3] for f in fs) if fs else 0.55

blocks, decor, sfx, camera = [], [], [], []
hide = []                                                   # windows with no plain captions
low = []                                                    # windows where captions sit at the bottom (cards)
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def snap(t, z, until, ox=0.5, oy=0.4): camera.append({"start": t, "end": t + 0.001, "from": z, "to": z, "ease": "snap", "until": until, "ox": ox, "oy": oy})
def push(t0, t1, z, ox=0.5, oy=0.4): camera.append({"start": t0, "end": t1, "from": 1.0, "to": z, "ease": "smooth", "until": t1 + 0.04, "ox": ox, "oy": oy})
def cut_after(t): return min([s["out"] for s in TL if s["out"] > t] + [total])

# 1. hook: MILLIONS + counter, punch-in on "failing"
mi = at(["millions"], line=1); fa = at(["failing."], line=1); e1 = lend(1)
decor += [T("millions", 220, type="text", color=GOLD, x=0.5, y=0.13, appear=mi["start"], anim="fade", end=e1 + 0.15),
          dict(type="counter", from_=1, to=1000000, appear=mi["start"], dur=1.1, y=0.205, size=96, color=IVORY, end=e1 + 0.15)]
snap(fa["start"], 1.12, cut_after(fa["start"])); S(fa["start"], "impact_soft", 0.26)

# 2. name tag
chi = at(["chi."], line=2); e2 = lend(2)
decor += [T("Chi", 130, type="text", x=0.5, y=0.09, appear=chi["start"], anim="slideL", end=e2 + 0.1),
          T("top-3 business school graduate", 48, type="text", tracking=6, color=GOLD, x=0.5, y=0.145, appear=chi["start"] + 0.15, anim="slideL", end=e2 + 0.1)]
S(chi["start"], "click", 0.4)

# 3. series slate: full-screen title, glitter only on "Free"
s3, e3 = lstart(3), lend(3) + 0.25; fr = at(["free."], line=3)
decor.append(dict(type="card", appear=s3, end=e3, bg="rgba(26,18,13,0.74)", push=0.04, fade=0.15, rowGap=0, rows=[
    T("episode 01", 60, tracking=12, color=GOLD, appear=s3, noFit=True), T("an expensive", 172, appear=s3, gap=24, noFit=True),
    T("education", 214, appear=s3, noFit=True), T("for free.", 214, appear=s3, noFit=True, spans=[dict(text="for "), dict(text="free.", color=GOLD)])]))
push(s3, e3, 1.05); S(fr["start"], "sparkle", 0.16); hide.append((s3, e3))

# 6-9. questions stack with icons; shrink cut on "how am I going to reach all these people?"
q = [lstart(6), lstart(7), lstart(8), lstart(9)]; e9 = lend(9)
blocks.append(dict(start=q[0], end=lstart(10), y=0.43, items=[
    T("do I need", 110, show=q[0], appear=q[0], anim="slam", rotate=-3, dx=-30, noFit=True),
    T("investors?", 172, show=q[0], icon="icons/circle-dollar-sign.svg", appear=q[0], anim="slam", rotate=-3, dx=-20, noFit=True),
    T("a mortgage?", 164, show=q[0], icon="icons/house.svg", appear=q[1], anim="slam", rotate=3, dx=30, gap=6, noFit=True),
    T("a loan?", 210, show=q[0], icon="icons/landmark.svg", appear=q[2], anim="slam", rotate=-2, dx=-10, gap=6, noFit=True),
    T("how am I going to reach", 92, show=q[0], appear=q[3], anim="slam", rotate=2, gap=14, noFit=True),
    T("all these people?", 124, show=q[0], appear=q[3], anim="slam", rotate=2, noFit=True)]))
for t, v in zip(q[:3], (0.11, 0.14, 0.17)): S(t, "pop", v, dur=0.2)
snap(q[3], 0.62, lstart(10), oy=0.5)                       # shrink: the frame drops to 62% on black

# 10. lesson label + crowd -> one person
l10 = lstart(10); mil = at(["millions"], line=10); ab = at(["absolutely", "one", "person"], line=10); e10 = lend(10)
decor.append(T("lesson 01:", 64, type="text", tracking=8, color=GOLD, x=0.5, y=0.07, appear=l10, anim="fade", end=e10 + 0.1))
decor.append(dict(type="crowd", appear=mil["start"], collapse=ab["start"], end=e10 + 0.15, cols=13, rows=13, x0=0.04, y0=0.11, w=0.92, h=0.55, fill=0.7, bigH=280, bigY=0.30))
S(ab["start"], "whoosh_soft", 0.12, dur=0.6)
snap(W[W.index(ab) + 1]["start"], 1.1, cut_after(ab["start"]))

# 12. "just one person" callback
op = at(["one", "person"], line=12); e12 = lend(12)
S(op["start"], "correct", 0.22, dur=0.9)
decor += [dict(type="figure", appear=op["start"], x=0.5, y=0.2, h=150, end=e12 + 0.1),
          T("one person", 110, type="text", color=GOLD, x=0.5, y=0.245, appear=op["start"], anim="fade", end=e12 + 0.1)]

# 13-14. customer profile card (captions continue underneath)
s13, e14 = lstart(13), lend(14) + 0.15
def qa(seq, line): return at(seq, line=line)["start"]
rows = [T("customer profile", 54, tracking=10, color=GOLD, appear=s13)]
for lab, t in [("who", qa(["who"], 13)), ("what they do", qa(["what", "do", "they", "do"], 13)), ("their day", qa(["what", "does"], 13)),
               ("their problems", qa(["what", "problems"], 13)), ("your solution", qa(["how", "can", "you", "solve"], 14))]:
    rows.append(T(lab, 84, appear=t, justify="flex-start", anim="fade", line=True, noFit=True)); S(t, "typing_short", 0.06, dur=0.45)
decor.append(dict(type="card", appear=s13, end=e14, panel=dict(x=0.06, y=0.13, w=0.88, h=0.385), bg="rgba(42,33,28,0.88)", fade=0.12, justify="flex-start", align="stretch", padTop=60, padX=70, rowGap=22, rows=rows))
low.append((s13, e14))

# 15. Airbnb + logo
ab1 = at(["airbnb"], line=15); e15 = lend(15)
decor += [dict(type="img", src="media/airbnb_logo.png", x=0.5, y=0.12, w=0.17, appear=ab1["start"], anim="pop", end=e15 + 0.05),
          T("Airbnb", 120, type="text", x=0.5, y=0.235, appear=ab1["start"] + 0.08, anim="fade", end=e15 + 0.05)]
S(ab1["start"], "click", 0.4)

# 16. origin story card
s16, e16 = lstart(16), lend(16) + 0.15
sf, tg, dc, cf = qa(["san", "francisco"], 16), qa(["two", "guys"], 16), qa(["design", "conference"], 16), qa(["couldn't", "find"], 16)
decor.append(dict(type="card", appear=tg - 0.12, end=e16, panel=dict(x=0.06, y=0.15, w=0.88, h=0.37), bg="rgba(42,33,28,0.88)", fade=0.12, push=0.03, rowGap=30, rows=[
    T("two guys", 100, appear=tg, icon="icons/bed-double.svg", anim="pop", sub="renting out air mattresses"),
    T("san francisco", 88, appear=sf, icon="icons/map-pin.svg", anim="pop"),
    T("design conference", 88, appear=dc, anim="fade", color=GOLD),
    T("no hotel rooms", 88, appear=cf, anim="pop", color=RED)]))
S(tg, "pop", 0.1, dur=0.2); S(sf, "pop_hi", 0.1, dur=0.2); low.append((tg - 0.12, e16))

# 17. strike-through
rv = at(["revolutionize"], line=17); ov = at(["overnight."], line=17); e17 = lend(17)
decor.append(T("revolutionize the industry", 96, type="text", x=0.5, y=0.15, appear=rv["start"], anim="fade", end=e17 + 0.15,
               strike=dict(at=ov["start"], color=RED, draw=0.3)))
S(ov["start"], "scribble", 0.1, dur=0.45)

# 18. key phrases on screen + two jump zooms on "specific"
sp1 = at(["very", "specific", "problem"], line=18); sp2 = at(["very", "specific", "customer."], line=18); e18 = lend(18)
k1, k2 = W[W.index(sp1) + 1], W[W.index(sp2) + 1]
decor += [T("1. a specific problem", 96, type="text", x=0.5, y=0.12, appear=sp1["start"], anim="fade", end=e18 + 0.25,
            spans=[dict(text="1. a "), dict(text="specific", color=GOLD), dict(text=" problem")]),
          T("2. a very specific customer", 96, type="text", x=0.5, y=0.2, appear=sp2["start"], anim="fade", end=e18 + 0.25,
            spans=[dict(text="2. a very "), dict(text="specific", color=GOLD), dict(text=" customer")])]
snap(k1["start"], 1.08, k2["start"]); snap(k2["start"], 1.16, cut_after(k2["start"]))
S(k1["start"], "thud", 0.26, dur=0.25); S(k2["start"], "thud", 0.32, dur=0.25)

# 19-20. closing card
s19 = lstart(19); its = lstart(20); wh = at(["where"], line=20)
st = dict(at=its, color=RED, draw=0.35)
def over(text, size, y, **kw): return T(text, size, type="text", x=0.5, y=y, end=total + 0.1, noFit=True, **kw)
decor += [over("think smaller about", 84, 0.075, appear=s19, color=IVORY, anim="fade"),
          over("what your business", 94, 0.13, appear=s19 + 0.45, color=RED, anim="fade", strike=st),
          over("could become", 94, 0.18, appear=s19 + 0.45, color=RED, anim="fade", strike=dict(at=its + 0.15, color=RED, draw=0.3)),
          over("where it needs", 118, 0.245, appear=wh["start"], color=GOLD, anim="fade"),
          over("to start.", 118, 0.305, appear=wh["start"], color=GOLD, anim="fade")]
push(s19, total, 1.06)
hide.append((s19, total + 0.1))

# ---- plain captions ----
in_win = lambda s, wins: any(x <= s < y for x, y in wins)
in_block = lambda s: any(b_["start"] <= s < b_["end"] for b_ in blocks)
caps = []
for k, w in enumerate(W):
    s = w["start"]
    if in_win(s, hide) or in_block(s): continue
    nx = W[k + 1]["start"] if k + 1 < len(W) else total
    end = min(nx, w["end"] + 0.5)
    for x, y in hide + [(b_["start"], b_["end"]) for b_ in blocks]:
        if s < x < end: end = x
    y = 0.84 if in_win(s, low) else round(min(0.82, max(0.66, face_bottom(s, end) + 0.03 + 0.04)), 3)
    caps.append(dict(**CAP, text=w["t"].rstrip(",.:"), start=round(s, 3), end=round(end, 3), y=y))
merged = []                                                  # flash-short words join the next one
for c in caps:
    if merged and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
for d in decor:
    if "from_" in d: d["from"] = d.pop("from_")

props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=blocks, tiles=[], inserts=[], callouts=[],
             decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_e.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(decor)} decor, {len(camera)} camera, {len(sfx)} sfx, unmatched tokens {unmatched}")
for n in range(1, 21): print(n, round(lstart(n), 2), round(lend(n), 2))
