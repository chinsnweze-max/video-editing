# "An Expensive Education for Free" ep. 2 (compliment vs customer validation). Business style; volume untouched.
# Captions at y 0.69 (below the chin, above TikTok's caption); graphics above the head (y 0.14-0.30) or as panels.
import json, re, difflib
exec(open("../twen/build_props_t.py").read().split("IVORY, GOLD, RED")[0])     # -> W (approved words timed), find/at/lstart/lend, TL, total

IVORY, GOLD, RED, COCOA = "#FBF5E8", "#E6CB86", "#EBA39A", "#2A211C"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.6), 0 0 36px rgba(30,20,10,0.4)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, color=IVORY, tshadow=SH, size=150)
def T(text, size, **kw): return dict(**{**CAP, "size": size, **kw}, text=text)
def X(**kw): return dict(type="text", noFit=True, **kw)
decor, sfx, camera, hide = [], [], [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def cut_after(t): return min([s["out"] for s in TL if s["out"] > t] + [total])
def snap(t, z): camera.append({"start": t, "end": t + 0.001, "from": z, "to": z, "ease": "snap", "until": cut_after(t), "ox": 0.5, "oy": 0.48})
CAP_Y = 0.69

# 1. hook: COMPLIMENT ≠ CUSTOMER VALIDATION
cp, cv = at(["compliment"], 1), at(["customer", "validation."], 1); e1 = lend(1) + 0.3
decor += [X(**T("compliment", 96), x=0.5, y=0.16, appear=cp["start"], anim="fade", end=e1),
          X(**T("≠", 120, color=GOLD), x=0.5, y=0.215, appear=cv["start"] - 0.25, anim="pop", end=e1),
          X(**T("customer validation", 96, color=GOLD), x=0.5, y=0.27, appear=cv["start"], anim="fade", end=e1)]
vl = W[W.index(cv) + 1]; snap(vl["start"], 1.1); S(vl["start"], "impact_soft", 0.22)

# 2. "My name is Chi" -> name + dot/arrow at me; "top 3 business school" -> podium
chi = at(["chi."], 2); e2 = lstart(3) + 1.6; tp = at(["top", "3"], 3)
decor += [X(**T("Chi", 140), x=0.30, y=0.19, appear=chi["start"], anim="fade", end=tp["start"] - 0.05),
          dict(type="arrow", pts=[[0.39, 0.20], [0.46, 0.24], [0.50, 0.30]], appear=chi["start"] + 0.1, draw=0.3, end=tp["start"] - 0.05, width=8, color=GOLD),
          dict(type="img", src="media/podium.svg", x=0.5, y=0.20, w=0.46, appear=tp["start"], anim="rise", end=lstart(3) + 1.9),
          X(**T("top 3", 72, color=GOLD, tracking=8), x=0.5, y=0.305, appear=tp["start"] + 0.1, anim="fade", end=lstart(3) + 1.9)]
S(chi["start"], "click", 0.32); S(tp["start"], "pop", 0.14, dur=0.2)

# 3. series slate (episode 02), glitter only on "free"
s3 = at(["and", "here", "is"], 3)["start"]; fr = at(["free."], 3); e3 = fr["end"] + 0.35
decor.append(dict(type="card", appear=s3, end=e3, bg="rgba(26,18,13,0.74)", push=0.04, fade=0.15, rowGap=0, rows=[
    T("episode 02", 60, tracking=12, color=GOLD, appear=s3, noFit=True), T("an expensive", 172, appear=s3, gap=24, noFit=True),
    T("education", 214, appear=s3, noFit=True), T("for free.", 214, appear=s3, noFit=True, spans=[dict(text="for "), dict(text="free.", color=GOLD)])]))
camera.append({"start": s3, "end": e3, "from": 1.0, "to": 1.05, "ease": "smooth", "until": e3 + 0.04, "ox": 0.5, "oy": 0.48})
S(fr["start"], "sparkle", 0.15); hide.append((s3, e3))

# 4. liking your idea ≠ wanting to buy
li, wb = at(["liking", "your", "idea"], 4), at(["wanting", "to", "buy"], 4); e4 = lend(4) + 0.3
decor += [X(**T("liking your idea", 92), x=0.5, y=0.17, appear=li["start"], anim="fade", end=e4),
          X(**T("≠ wanting to buy", 92, color=GOLD), x=0.5, y=0.245, appear=wb["start"], anim="fade", end=e4)]

# 5-6. ten friends love it -> show them the $80 pre-order -> two stay gold
tn = at(["10", "of", "your", "friends"], 5); lv = at(["love", "the", "idea."], 5); p80 = at(["$80,"], 6); e7 = lend(7) + 0.3
decor.append(dict(type="friends", n=10, x0=0.05, w=0.90, y=0.27, appear=tn["start"], heartsAt=lv["start"], priceAt=p80["start"], keep=[2, 7], end=e7))
decor.append(dict(type="chip", label="$80 · pre-order", labelSize=50, italic=False, x=0.5, y=0.15, w=0.42, appear=p80["start"], anim="drop", end=e7))
S(lv["start"], "pop_hi", 0.12, dur=0.2); S(p80["start"], "whoosh_soft", 0.1, dur=0.6)

# 10. costs you nothing / $0
cn = at(["costs", "you", "nothing."], 10); e10 = lend(10) + 0.25
decor += [X(**T("$0", 150, color=GOLD), x=0.5, y=0.17, appear=cn["start"], anim="pop", end=e10),
          X(**T("costs you nothing", 70), x=0.5, y=0.245, appear=cn["start"] + 0.1, anim="fade", end=e10)]

# 11. money / time / habit list in a small panel above the head
mo, ti, hb = at(["money,"], 11), at(["time,"], 11), at(["changing", "an", "existing", "habit"], 11); e11 = lend(11) + 0.3
decor.append(dict(type="card", appear=mo["start"] - 0.1, end=e11, panel=dict(x=0.20, y=0.13, w=0.60, h=0.165), bg="rgba(42,33,28,0.86)", fade=0.12,
                  justify="flex-start", align="stretch", padTop=26, padX=60, rowGap=4, rows=[
    T("your money", 64, icon="icons/circle-dollar-sign.svg", appear=mo["start"], justify="flex-start", anim="fade", noFit=True),
    T("your time", 64, icon="icons/clock.svg", appear=ti["start"], justify="flex-start", anim="fade", noFit=True),
    T("a habit", 64, icon="icons/repeat-2.svg", appear=hb["start"], justify="flex-start", anim="fade", noFit=True)]))
for t in (mo["start"], ti["start"], hb["start"]): S(t, "pop", 0.09, dur=0.2)

# 12. demonstrate vs express
dm, ex = at(["demonstrate"], 12), at(["expressing"], 12); e12 = lend(12) + 0.35
decor += [X(**T("demonstrate", 110, color=GOLD), x=0.5, y=0.17, appear=dm["start"], anim="fade", end=e12),
          X(**T("express", 84), x=0.5, y=0.245, appear=ex["start"], anim="fade", end=e12, strike=dict(at=ex["end"], color=RED, draw=0.3))]
S(dm["start"], "correct", 0.2, dur=0.9)

# 13. landing page mock with early-access sign-ups
lp = at(["landing", "page"], 13); pr = at(["price,"], 13); su = at(["sign", "up"], 13); ea = at(["early", "access."], 13); e13 = lend(13) + 0.4
decor.append(dict(type="landing", x=0.5, y=0.265, w=0.58, h=0.27, appear=lp["start"], end=e13, fadeOut=0.25, productIcon="icons/shirt.svg",
                  cursor="icons/cursor.svg", price="$80", priceAt=pr["start"], buttonAt=su["start"] - 0.3, clickAt=su["start"], countAt=ea["start"], countTo=37, countDur=1.4))
S(lp["start"], "pop", 0.12, dur=0.2); S(su["start"], "click", 0.34)

# 14. ending: comment call-out (top right, arrow down past my face toward the comment button), end on my face
lc = at(["leave", "a", "comment"], 14)["start"]
decor += [X(**T("comment", 66, color=GOLD, fontStyle="italic", upper=False, k=0.42), x=0.80, y=0.16, appear=lc, anim="pop", end=total + 0.1),
          dict(type="arrow", pts=[[0.82, 0.19], [0.88, 0.30], [0.90, 0.42]], appear=lc + 0.1, draw=0.35, end=total + 0.1, width=8, color=GOLD)]
S(lc, "pop_hi", 0.12, dur=0.2)
camera.append({"start": lstart(14), "end": total, "from": 1.0, "to": 1.05, "ease": "smooth", "until": total + 0.1, "ox": 0.5, "oy": 0.48})

# ---- captions ----
GOLDW = {"compliment", "validation", "free"}
caps = []
in_hide = lambda s: any(a_ <= s < b_ for a_, b_ in hide)
for k, w in enumerate(W):
    s = w["start"]
    if in_hide(s): continue
    nx = W[k + 1]["start"] if k + 1 < len(W) else total
    end = min(nx, w["end"] + 0.5)
    for a_, b_ in hide:
        if s < a_ < end: end = a_
    caps.append(dict(**CAP, text=w["t"].rstrip(",.:"), start=round(s, 3), end=round(end, 3), y=CAP_Y))
merged = []
for c in caps:
    if merged and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
bad = [d for d in decor if "y" in d and d.get("type") not in ("card", "friends") and not (0.14 <= d["y"] <= 0.72)]
assert not bad, bad
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[],
             decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_z.json", "w"), indent=1)
print(f"{total}s, {len(caps)} captions, {len(decor)} decor, {len(camera)} camera, {len(sfx)} sfx (sparkle {sum(s['name']=='sparkle' for s in sfx)})")
