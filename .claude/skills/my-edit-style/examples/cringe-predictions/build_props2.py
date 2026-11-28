# Revision 2 props: same arrangement as v1, plus layered title, creative caption blocks,
# face-aware caption placement, purposeful camera moves and varied, cue-synced SFX.
import json
exec(open("build_props.py").read().split("# ---- grouping")[0])      # -> W (corrected words), TL, total, J0, J1, find, replace

# ---------- extra caption corrections ----------
replace(["And", "if", "that", "makes", "sense"], ["if", "that", "made", "sense"])
FACE = json.load(open("face.json"))["faces"]
def face(t):
    i = min(len(FACE) - 1, max(0, int(round(t * 30)))); return FACE[i]
def face_bottom(t0, t1):
    fs = [face(t0 + k * (t1 - t0) / 6) for k in range(7)]; fs = [f for f in fs if f]
    return max((f[1] + f[3]) for f in fs) if fs else 0.5
def face_center(t):
    f = face(t) or [0.3, 0.3, 0.4, 0.2]; return round(f[0] + f[2] / 2, 3), round(f[1] + f[3] / 2, 3)
def at(seq, after=0): return W[find(seq, after)]
def nxt_start(w):
    i = W.index(w); return W[i + 1]["start"] if i + 1 < len(W) else total

i0 = find(["old", "pictures"]); g_on = W[i0]["start"]
g_off = W[find(["putting", "that", "on"]) + 2]["end"] + 0.12
sh0 = at(["my", "oversized"])["start"] - 0.06; sh1 = sh0 + 3.4
LOWER = (at(["It's", "crazy"])["start"], at(["she", "became", "me"])["end"] + 0.4)     # brief §5: sit lower here

def cap_y(s, e, h=0.095):
    if g_on <= s < g_off: return 0.50
    if sh0 <= s < sh1 or J0 <= s < J1: return 0.24
    base = 0.68 if LOWER[0] <= s < LOWER[1] else 0.62
    need = face_bottom(s, max(e, s + 0.1)) + 0.03 + h / 2          # caption top clears the chin by ~3% of height
    return round(min(0.80, max(base, need)), 3)

# ---------- blocks (creative captions); each replaces the plain captions while active ----------
blocks, decor, sfx, camera = [], [], [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def block(start, end, items, y=None, h=0.17, **kw):
    blocks.append(dict(start=round(start, 3), end=round(end, 3), y=y or cap_y(start, end, h), items=items, **kw))

# hook: ABSOLUTELY / hate (slam) + punch-in + soft impact
w_abs, w_hate, w_in = at(["absolutely"]), at(["hate"]), at(["in", "the", "next", "five"])
block(w_abs["start"], w_in["start"] + 0.12, [
    dict(text="ABSOLUTELY", style="caps", size=92, appear=w_abs["start"]),
    dict(text="hate", style="pinkBlack", size=230, rotate=-5, appear=w_hate["start"], anim="slam", gap=-6)])
ox, oy = face_center(w_hate["start"])
camera.append(dict(start=w_hate["start"], end=w_hate["start"] + 0.12, from_=1.0, to=1.12, ease="snap", until=3.2, ox=ox, oy=oy))
S(w_hate["start"], "impact_soft", 0.32)

# outfit grid: identical intervals, shutter on each entrance, boots annotation, swish out
GRID_STEP = 0.42
pops = [round(g_on + k * GRID_STEP, 3) for k in range(4)]
for k, p in enumerate(pops): S(p, "shutter" if k % 2 == 0 else "shutter_b", 0.34)
w_hell = at(["hell"])
decor.append(dict(type="circle", cx=0.235, cy=0.425, w=0.25, h=0.075, appear=w_hell["start"], draw=0.3, end=g_off, color="#F6C1DC", width=7))
decor.append(dict(type="text", text="why??", style="hand", size=96, color="#F6C1DC", x=0.33, y=0.355, rotate=-10, appear=w_hell["start"] + 0.25, anim="pop", end=g_off))
S(w_hell["start"], "scribble", 0.14)
S(g_off - 0.04, "swish_fwd", 0.14)

# "yesteryear": soft pop on the accent
S(at(["yesteryear"])["start"], "pop_hi", 0.14)

# "eating, like, eating down": sparkles + gentle push; stacked EATING / down.
w_eat = at(["eating"]); w_eat2 = at(["eating", "down"], after=w_eat["start"] + 0.1); w_down = W[W.index(w_eat2) + 1]
decor.append(dict(type="img", src="graphics/sparkle_cluster.png", x=0.74, y=cap_y(w_eat["start"], w_eat["end"]) - 0.06, w=0.13, appear=w_eat["start"], end=w_eat2["start"], anim="spin"))
S(w_eat["start"], "sparkle", 0.2)
ox, oy = face_center(w_eat["start"])
camera.append(dict(start=w_eat["start"], end=w_down["end"], from_=1.0, to=1.06, ease="smooth", until=w_down["end"] + 0.05, ox=ox, oy=oy))
block(w_eat2["start"], nxt_start(w_down), [
    dict(text="EATING", style="caps", size=150, appear=w_eat2["start"]),
    dict(text="down.", style="hand", size=130, rotate=-7, appear=w_down["start"], anim="pop", gap=-14, dx=40)])

# "the same person" (lowered section): SAME / person.
w_same = at(["same", "person"]); w_person = W[W.index(w_same) + 1]
block(w_same["start"], nxt_start(w_person), [
    dict(text="SAME", style="caps", size=190, appear=w_same["start"]),
    dict(text="person.", style="yellowItal", size=140, rotate=-3, appear=w_person["start"], anim="pop", gap=-8)])
S(w_same["start"], "pop", 0.14)

# "I was her, she became me": caption-based flipping arrow + matched swishes
w_I = at(["I", "was", "her"], after=15); w_her = W[W.index(w_I) + 2]; w_she = W[W.index(w_I) + 3]; w_me = W[W.index(w_I) + 5]
row_end = nxt_start(w_me) + 0.25
yb = cap_y(w_I["start"], row_end)
block(w_I["start"], row_end, [
    dict(text="I WAS", style="caps", size=120, appear=w_I["start"], until=w_she["start"]),
    dict(text="SHE BECAME", style="caps", size=120, appear=w_she["start"])], y=yb - 0.035)
decor.append(dict(type="text", text="her", style="pinkBlack", size=150, x=0.2, y=yb + 0.05, appear=w_her["start"], anim="slideL", end=row_end))
decor.append(dict(type="text", text="me", style="yellow", size=160, x=0.8, y=yb + 0.05, appear=w_me["start"], anim="slideR", end=row_end))
decor.append(dict(type="flipArrow", cx=0.5, cy=yb + 0.05, w=0.30, at1=w_her["start"], at2=w_me["start"], end=row_end))
S(w_her["start"], "swish_back", 0.22); S(w_me["start"], "swish_fwd", 0.22)

# "the exact same thing": three cumulative instant jump-zooms toward the face, a thud on each, reset at the next clip
w_ex = at(["exact", "same", "thing"]); k3 = W.index(w_ex); trio = W[k3:k3 + 3]
reset = [t["out"] for t in TL if t["out"] > trio[-1]["start"]][0]          # next clip boundary
ox, oy = face_center(w_ex["start"])
ZOOMS = [1.14, 1.28, 1.44]
for j, (w, z) in enumerate(zip(trio, ZOOMS)):
    until = trio[j + 1]["start"] if j + 1 < 3 else reset
    camera.append(dict(start=w["start"], end=w["start"] + 0.001, from_=z, to=z, ease="snap", until=until, ox=ox, oy=oy))
    S(w["start"], "thud", [0.3, 0.34, 0.38][j], dur=0.25)
ZOOM_CAPS = {round(w["start"], 3): (z, ox, oy) for w, z in zip(trio, ZOOMS)}

# "what I'm wearing right now" (part 3): stacked mixed type + underline + step punch-in + shutter
w_what = at(["what", "i'm", "wearing", "right", "now"], after=20); k = W.index(w_what)
w_wear, w_right, w_now = W[k + 2], W[k + 3], W[k + 4]
yb = cap_y(w_what["start"], w_now["end"], 0.24)
block(w_what["start"], nxt_start(w_now) + 0.1, [
    dict(text="WHAT I'M", style="caps", size=100, appear=w_what["start"]),
    dict(text="wearing", style="yellowItal", size=190, rotate=-4, appear=w_wear["start"], anim="pop", gap=-10),
    dict(text="RIGHT NOW", style="caps", size=150, appear=w_right["start"], gap=-4)], y=yb)
decor.append(dict(type="underline", x0=0.27, x1=0.73, y=yb + 0.085, appear=w_now["start"], draw=0.22, end=nxt_start(w_now) + 0.1, color="#F6C1DC", width=8))
S(w_wear["start"], "shutter", 0.26); S(w_now["start"], "scribble", 0.1)
ox, oy = face_center(w_right["start"])
camera.append(dict(start=w_right["start"], end=w_right["start"] + 0.1, from_=1.0, to=1.08, ease="snap", until=nxt_start(w_now) + 0.6, ox=ox, oy=oy))

# shorts full-screen: swipe in, otherwise minimal (let the outfit speak)
S(sh0 - 0.05, "swipe", 0.2)
S(at(["silhouette"])["start"], "sparkle", 0.16)

# "questioning proportions?" : stacked + tilt + comedic boing
w_q = at(["questioning", "proportions"]); w_prop = W[W.index(w_q) + 1]
block(w_q["start"], nxt_start(w_prop), [
    dict(text="QUESTIONING", style="caps", size=120, appear=w_q["start"]),
    dict(text="proportions?", style="yellow", size=150, rotate=5, appear=w_prop["start"], anim="pop", gap=-4)])
S(w_prop["start"] + 0.05, "boing", 0.16)

# "...tell me to go change." : noticeable punch-in on "change", impact cut short before the joke clip
w_ch = at(["change"], after=38)
ox, oy = face_center(w_ch["start"])
camera.append(dict(start=w_ch["start"] - 0.02, end=w_ch["start"] + 0.08, from_=1.0, to=1.3, ease="snap", until=J0, ox=ox, oy=oy))
S(w_ch["start"] - 0.02, "impact_soft", 0.34, dur=round(J0 - w_ch["start"] + 0.02, 3))

# after the joke: accentuate the lean-in with a slow push; "conclusion" held while the rest stacks under it
lean0 = J1 + 0.05; lean1 = at(["But", "anyways"])["start"] - 0.12
ox, oy = face_center(lean0 + 1.5)
camera.append(dict(start=lean0, end=lean1, from_=1.0, to=1.12, ease="smooth", until=lean1 + 0.08, ox=ox, oy=oy))
S(lean0 + 0.1, "whoosh_soft", 0.1)
w_con = at(["conclusion"]); w_2031 = at(["2031"])
tail = W[W.index(w_con) + 1: W.index(w_2031)]
items = [dict(text="conclusion", style="yellow", size=170, appear=w_con["start"], anim="pop")]
for j, w in enumerate(tail):
    items.append(dict(text=w["t"].upper(), style="caps", size=120, appear=w["start"], until=tail[j + 1]["start"] if j + 1 < len(tail) else w_2031["start"], gap=0))
items.append(dict(text="2031", style="yellowItal", size=190, appear=w_2031["start"], anim="slam", gap=-6))
block(w_con["start"], w_2031["end"] + 0.45, items, h=0.2)
S(w_con["start"], "chime", 0.16); S(w_2031["start"], "sparkle", 0.18)

# CTA call-out (kept) + soft ending: I GENUINELY / want to know.
lv = at(["Leave", "a", "comment"])["start"]
callouts = [dict(text="drop your predictions", start=round(lv, 3), end=round(total, 3), x=0.28, y=0.40, w=0.68, size=84,
                 arrow="arrow_curve_down", arrowW=320, arrowX=380)]
S(lv, "pop", 0.26)
w_gen = at(["genuinely", "want", "to", "know"], after=50); w_want = W[W.index(w_gen) + 1]
block(W[W.index(w_gen) - 1]["start"], total, [
    dict(text="I GENUINELY", style="caps", size=120, appear=W[W.index(w_gen) - 1]["start"]),
    dict(text="want to know.", style="hand", size=140, rotate=-4, appear=w_want["start"], anim="pop", gap=-6)])
camera.append(dict(start=w_gen["start"], end=total, from_=1.0, to=1.05, ease="smooth", ox=face_center(51)[0], oy=face_center(51)[1]))

# ---------- plain captions (everything not covered by a block) ----------
ACC = {"yesteryear": "yellow", "eating": "pinkBlack", "predict": "pink", "oversized": "yellow", "silhouette": "pink", "comment": "pink"}
caps, used, k = [], set(), 0
in_block = lambda s: any(b["start"] <= s < b["end"] for b in blocks)
while k < len(W):
    w = W[k]; s = w["start"]; key = w["t"].strip(",.?!").lower()
    if in_block(s): k += 1; continue
    if J0 <= s < J1 and w["t"] == "TAKE":                         # joke clip: exactly as v1
        n = 3; txt = " ".join(W[k + j]["t"] for j in range(n)); style = "pink" if any(c["text"] == txt for c in caps) else "caps"
        if style == "pink": txt = txt.lower()
    elif J0 <= s < J1 and key == "how": n = 2; txt = "HOW MANY"; style = "caps"
    elif key in ACC and key not in used and not J0 <= s < J1: n = 1; txt = key; style = ACC[key]; used.add(key)
    elif key == "change" and s > 38: n = 1; txt = "change"; style = "pinkBlack"
    else: n = 1; txt = w["t"]; style = "caps"
    last = W[k + n - 1]; nxt = W[k + n]["start"] if k + n < len(W) else total
    end = min(nxt, last["end"] + 0.5)
    nb = min([b["start"] for b in blocks if b["start"] > s] + [total]); end = min(end, nb)
    if J0 <= s < J1: end = min(end, J1)
    elif s < J0: end = min(end, J0)
    if style == "caps": txt = txt.rstrip(",.")
    else: txt = txt.strip(",.?! ")
    c = dict(text=txt, start=round(s, 3), end=round(end, 3), style=style, y=cap_y(s, end), scale=0.62 if g_on <= s < g_off else 1)
    if round(s, 3) in ZOOM_CAPS:
        z, zx, zy = ZOOM_CAPS[round(s, 3)]; fb = face_bottom(s, end)
        c["y"] = round(min(0.85, max(c["y"], zy + (fb - zy) * z + 0.03 + 0.095 / 2)), 3)
    if style != "caps" and not J0 <= s < J1: c["anim"] = "slam" if txt == "change" else "pop"; c["size"] = 200 if txt == "change" else None
    if c.get("size") is None: c.pop("size", None)
    caps.append(c); k += n
# readability: accent words get at least 0.4 s (push the following caption back rather than overlap)
for j, c in enumerate(caps[:-1]):
    if c["style"] != "caps" and not J0 <= c["start"] < J1 and c["end"] - c["start"] < 0.4:
        c["end"] = round(min(c["start"] + 0.4, J0 if c["start"] < J0 else total), 3)
        nx = caps[j + 1]
        if nx["start"] < c["end"]: nx["start"] = c["end"]
caps = [c for c in caps if c["end"] - c["start"] > 0.03]

# ---------- grid tiles (same layout as v1), title, inserts ----------
g = 16 / 1080; tw = (1 - 3 * g) / 2; gh = 16 / 1920; band = 0.085; th = (1 - 2 * gh - band) / 2
pos = {"TL": (g, gh), "TR": (2 * g + tw, gh), "BL": (g, gh + th + band), "BR": (2 * g + tw, gh + th + band)}
spec = [("TL", "video", "media/green_vest.mov", dict(loopFrom=1.55, loopTo=2.80), "top left"),
        ("TR", "image", "media/yellow_cardigan.jpg", dict(position="center 55%"), "top right"),
        ("BL", "image", "media/mustard_coat.jpg", dict(position="center 70%"), "bottom left"),
        ("BR", "video", "media/argyle_vest.mov", dict(loopFrom=0.60, loopTo=2.85), "bottom right")]
tiles = []
for (p, typ, src, extra, origin), t0 in zip(spec, pops):
    x, y = pos[p]; tiles.append(dict(type=typ, src=src, start=t0, end=round(g_off, 3), x=x, y=y, w=tw, h=th, origin=origin, muted=True, **extra))
inserts = [dict(type="video", src="media/shorts_boots.mov", start=round(sh0, 3), end=round(sh1, 3), muted=True)]

CREAM, PINK, YEL = "#F6EBD0", "#F6C1DC", "#F2DC8C"
title2 = dict(end=pops[0], lines=[
    dict(text="can we", font="Inter", weight=900, size=118, color=PINK, y=0.040, align="left", pad=70, layer="front", appear=0.0, anim="drop", tracking=-3, star=0.5, starColor=PINK),
    dict(text="predict", font="Fraunces", weight=900, size=268, color=CREAM, y=0.085, layer="behind", appear=0.12, anim="rise", tracking=-9),
    dict(text="our own", font="Inter", weight=900, size=118, color=PINK, y=0.795, align="left", pad=80, layer="front", appear=0.3, anim="slideL", tracking=-3),
    dict(text="cringe?", font="Fraunces", weight=900, size=270, color=YEL, y=0.835, layer="front", appear=0.42, anim="slam", tracking=-9),
])
S(0.08, "swoosh", 0.16); S(0.42, "impact_soft", 0.14); S(0.5, "sparkle", 0.16)
for m in camera: m["from"] = m.pop("from_")

props = dict(durationInFrames=round(total * 30), base="media/base.mp4", fgVideo="media/fg_title.webm", captions=caps, blocks=blocks,
             title2=title2, tiles=tiles, inserts=inserts, callouts=callouts, decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit2.json", "w"), indent=1)
print(f"{len(caps)} captions, {len(blocks)} blocks, {len(decor)} decor, {len(camera)} camera moves, {len(sfx)} sfx")
print("grid pops", pops, "off", round(g_off, 2))
for s_ in props["sfx"]: print(f"  {s_['t']:6.2f} {s_['name']:12s} {s_['volume']}")
