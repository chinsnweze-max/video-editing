# Perfume video: restrained, editorial my-edit-style variant (cream / ivory / soft gold), B-roll-first.
import json
TL = json.load(open("timeline.json")); BR = json.load(open("broll.json"))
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
    i = find(old, after); n = len(old)
    if len(new) == n:
        for k, x in enumerate(new): W[i + k]["t"] = x
    else:
        s, e = W[i]["start"], W[i + n - 1]["end"]; d = (e - s) / len(new)
        W[i:i + n] = [dict(t=x, start=round(s + k * d, 3), end=round(s + (k + 1) * d, 3)) for k, x in enumerate(new)]
fix(["now", "will"], ["that", "will"], after=9)        # "Amazon Finds that will get you chased down"
fix(["base", "was", "a", "checking"], ["Bezos", "was", "checking"]); fix(["thought", "bezos"], ["doubt", "Bezos"]); fix(["undag"], ["on", "deck"]); fix(["the", "competition"], ["decapitation."])

# ---- palette & type ----
IVORY, CREAM, GOLD, SOFTGOLD, SOFTRED = "#FBF5E8", "#F3E7CF", "#E6CB86", "#D9B970", "#EBA39A"
SOFT_SHADOW = "0 2px 10px rgba(30,20,10,0.55), 0 0 2px rgba(30,20,10,0.4)"
SERIF_CAPS_SHADOW = "0 2px 10px rgba(30,20,10,0.7), 0 0 3px rgba(30,20,10,0.55), 0 0 22px rgba(30,20,10,0.35)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.62, tracking=3,
           color=IVORY, tshadow=SERIF_CAPS_SHADOW, size=160)
SERIF_SHADOW = "0 2px 12px rgba(30,20,10,0.75), 0 0 3px rgba(30,20,10,0.6), 0 0 24px rgba(30,20,10,0.35)"
SERIF = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="italic", upper=False, k=0.40, color=GOLD, tshadow=SERIF_SHADOW)

# ---- placement ----
FACE = json.load(open("face.json"))["faces"]
ins_windows = [(v["start"], v["end"]) for v in BR["inserts"].values()]
on_broll = lambda t: any(a <= t < b for a, b in ins_windows)
TITLE_END = TL[1]["out"]                                    # hook ends at the first cut (4.27 s)
def face_bottom(t0, t1):
    fs = [FACE[min(len(FACE) - 1, int((t0 + k * (t1 - t0) / 4) * 30))] for k in range(5)]; fs = [f for f in fs if f]
    return max(f[1] + f[3] for f in fs) if fs else 0.5
def cap_y(s, e, h=0.08):
    if on_broll(s): return 0.80                              # lower third over B-roll (with soft shade)
    if s < TITLE_END: return 0.76                            # title sits over the face: captions low on the chest
    return round(min(0.80, max(0.64, face_bottom(s, e) + 0.03 + h / 2)), 3)

blocks, sfx = [], []
def S(t, name, vol, dur=None):
    d = dict(t=round(t, 3), name=name, volume=vol)
    if dur: d["dur"] = dur
    sfx.append(d)
def block(start, end, items, h=0.16):
    blocks.append(dict(start=round(start, 3), end=round(end, 3), y=cap_y(start, end, h), items=items))

# series name, same font: AMAZON FINDS / THAT WILL GET YOU / CHASED DOWN.
am = at(["amazon", "finds"], after=9); kk = W.index(am)
th = W[kk + 2]; ch = at(["chased", "down"]); dn = W[W.index(ch) + 1]
block(am["start"], nxt(dn), [
    dict(**{**CAP, "size": 150}, text="Amazon Finds", appear=am["start"]),
    dict(**{**CAP, "size": 82, "tracking": 6}, text="that will get you", appear=th["start"], gap=6),
    dict(**{**CAP, "size": 130, "color": SOFTRED}, text="chased down.", appear=ch["start"], gap=4)], h=0.2)

# ending over the mirror shot, same font
tg = at(["that", "girl", "without"]); kk = W.index(tg); wo = W[kk + 2]; tg2 = W[kk + 4]
block(tg["start"], total, [
    dict(**{**CAP, "size": 140}, text="that girl", appear=tg["start"]),
    dict(**{**CAP, "size": 82, "tracking": 6}, text="without the", appear=wo["start"], gap=6),
    dict(**{**CAP, "size": 120}, text="“that girl” price tag", spans=[dict(text="“that girl”", color=SOFTRED), dict(text=" price tag")], appear=tg2["start"], gap=4)], h=0.2)

# ---- plain captions (one word at a time), a few serif-gold emphasis words ----

caps, k = [], 0
in_block = lambda s: any(b["start"] <= s < b["end"] for b in blocks)
while k < len(W):
    w = W[k]; s = w["start"]; key = norm(w["t"])
    if in_block(s): k += 1; continue
    nx = W[k + 1]["start"] if k + 1 < len(W) else total
    end = min(nx, w["end"] + 0.5, min([b["start"] for b in blocks if b["start"] > s] + [total]))
    if s < TITLE_END: k += 1; continue                       # full-screen title: no speaking captions under it
    if key == "18":
        c = dict(**{**CAP, "size": 190, "color": GOLD}, text="18")
    elif key == "decapitation":
        c = dict(**{**CAP, "color": GOLD}, text="decapitation")
    else:
        c = dict(**CAP, text=w["t"].rstrip(",."))
    c.update(start=round(s, 3), end=round(end, 3), y=cap_y(s, end))
    caps.append(c); k += 1
# counted words start exactly on their measured onsets (with the bottle landings)
for c in caps:
    for word, cue in zip(("one", "two", "three"), BR["cues"]):
        if norm(c["text"]) == word and abs(c["start"] - cue) < 0.25:
            prev = [p for p in caps if p["end"] > cue and p["start"] < cue and p is not c]
            for p in prev: p["end"] = cue
            c["start"] = cue
caps = sorted(caps, key=lambda c: c["start"])
# very short plain words join the next plain word ("MY NAME", "I LITERALLY") instead of flashing for a frame
merged = []
for c in caps:
    if merged and merged[-1]["text"] not in ("18", "decapitation") and c["text"] not in ("18", "decapitation") and merged[-1]["end"] - merged[-1]["start"] < 0.1 \
            and len(merged[-1]["text"]) + len(c["text"]) <= 12 and norm(c["text"]) not in ("one", "two", "three"):
        m = merged[-1]; m["text"] = m["text"] + " " + c["text"]; m["end"] = c["end"]
    else: merged.append(c)
caps = merged
for j, c in enumerate(caps[:-1]):                            # emphasis words readable ~0.45 s, never swallowing the next word
    if c["text"] in ("18", "decapitation") and c["end"] - c["start"] < 0.45:
        nx = caps[j + 1]; c["end"] = round(min(c["start"] + 0.45, nx["end"] - 0.12), 3)
        if nx["start"] < c["end"]: nx["start"] = c["end"]
caps = [c for c in caps if c["end"] - c["start"] > 0.03]

# ---- B-roll inserts: clean hard cuts, narration continuous, soft shade for caption legibility ----
inserts = [dict(type="video", src=f"media/{k}.mp4", start=v["start"], end=v["end"], muted=True, shade=0.55, **({"shadeTop": 0.5} if k == "box_mist" else {})) for k, v in BR["inserts"].items()]

# ---- sound: only where it earns it ----
for c in BR["cues"]: S(c, "tap_real", 0.5, dur=0.25)        # each bottle (and the box) touching down on its cue
S(am["start"], "chime", 0.13); S(am["start"] + 0.02, "sparkle", 0.11)          # glittery chime on the series title
# "listen closely": two jump zooms with a soft pop each, reset at the next cut
li = at(["listen", "closely"]); cl = W[W.index(li) + 1]
seg_end = min(t["out"] for t in TL if t["out"] > cl["start"])
camera = [dict(start=li["start"], end=li["start"] + 0.001, ease="snap", until=cl["start"], ox=0.5, oy=0.33, **{"from": 1.08, "to": 1.08}),
          dict(start=cl["start"], end=cl["start"] + 0.001, ease="snap", until=seg_end, ox=0.5, oy=0.33, **{"from": 1.17, "to": 1.17})]
S(li["start"], "pop", 0.16, dur=0.2); S(cl["start"], "pop_hi", 0.16, dur=0.2)
S(BR["inserts"]["box_mist"]["start"] + 0.8 + (5.30 - 4.6) - 0.02, "spray_real", 0.45, dur=0.6)   # the real spray, under the mist

# ---- title: SHE SMELLS ME. — one font, cream, large caps over the face, minimal fade ----
TS = "0 6px 30px rgba(30,20,10,0.45), 0 0 3px rgba(30,20,10,0.35)"
def tline(text, size, y): return dict(text=text, font="Instrument Serif", weight=400, size=size, color=CREAM, y=y, pad=40,
                                      layer="front", appear=0.0, anim="fade", lineHeight=0.72, tracking=0, shadow=TS)
title2 = dict(end=TITLE_END, lines=[tline("SHE", 711, 0.035), tline("SMELLS", 363, 0.322), tline("ME.", 751, 0.479)])

# product name + price, simple text in the same font, where the perfume is first shown (box shot) through the mist
bm = BR["inserts"]["box_mist"]
decor = [dict(type="text", text="Al Rehab Soft Eau de Parfum", **{**CAP, "size": 60, "tracking": 5}, x=0.5, y=0.115,
              appear=bm["start"] + 0.15, anim="fade", end=bm["end"], noFit=False, maxW=0.9),
         dict(type="text", text="$9.47", **{**CAP, "size": 96, "tracking": 4}, x=0.5, y=0.165,
              appear=bm["start"] + 0.35, anim="fade", end=bm["end"])]
props = dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=blocks, title2=title2,
             tiles=[], inserts=inserts, callouts=[], decor=decor, camera=camera, sfx=sorted(sfx, key=lambda x: x["t"]))
json.dump(props, open("edit_p.json", "w"), indent=1)
print(f"{total}s: {len(caps)} captions ({sum(1 for c in caps if c.get('fontFamily'))} serif), {len(blocks)} blocks, {len(inserts)} inserts, {len(sfx)} sfx")
