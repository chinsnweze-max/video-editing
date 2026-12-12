# Dress code (birthday roster): "dress code:" title + credit roll, ivory word-by-word captions under the chin, 12 camera moves (punches, stacked punches, left/right pan, slow pushes). No SFX.
import json, re, difflib
total = json.load(open("timeline.json"))[-1]; total = round(total["out"] + total["b"] - total["a"], 3)
WH = [dict(t=w["word"].strip(), start=w["start"], end=w["end"]) for s in json.load(open("base.json"))["segments"] for w in s["words"]]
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
SIZE = 58
FACE = json.load(open("face.json"))["faces"]
_r = [(f[1] + f[3]) if f else None for f in FACE]; _last = 0.64
for _i in range(len(_r)):
    if _r[_i] is None: _r[_i] = _last
    else: _last = _r[_i]
_b = [sorted(_r[max(0, i - 12):i + 13])[len(_r[max(0, i - 12):i + 13]) // 2] for i in range(len(_r))]   # rolling median: drops bad detections
def face_c(t):
    f = FACE[min(len(FACE) - 1, int(t * 30))]
    return round(f[0] + f[2] / 2, 3) if f else 0.5
import math
camera = []
def snap(t, z, until, oy=0.42): camera.append({"start": round(t, 3), "end": round(t + 0.001, 3), "from": z, "to": z, "ease": "snap", "until": round(until, 3), "ox": face_c(t), "oy": oy})
def smooth(t0, t1, z1, until): camera.append({"start": round(t0, 3), "end": round(t1, 3), "from": 1.0, "to": z1, "ease": "smooth", "until": round(until, 3), "ox": face_c(t0), "oy": 0.42})
def pan(t0, dur, z, x0, x1, until): camera.append({"start": round(t0, 3), "end": round(t0 + dur, 3), "from": z, "to": z, "ease": "smooth", "until": round(until, 3), "ox": x0, "ox2": x1, "oy": 0.42})

# --- title: "dress code:" at the top, then the rest of the hook rolls up through the frame ---
dc = at(["dress", "code"], 1); lets = at(["let's", "go."], 2)["start"]
decor = [dict(type="text", noFit=False, **{**CAP, "size": 170, "color": "#F3E7CF"}, text="dress code:", x=0.5, y=0.15, appear=dc["start"], anim="fade", end=lets + 0.25)]
LINES = ["for attending", "the birthday", "party of your", "best friend who", "has accidentally", "invited every", "man on her", "roster and has", "entrusted you", "with the", "responsibility", "of keeping them", "from interacting."]
words = W[find(["dress", "code"], 1) + 2:]; pos = 0; ROLL_AT = []
for ln in LINES:
    assert [norm(x) for x in ln.split()] == [norm(words[pos + q]["t"]) for q in range(len(ln.split()))], ln
    ROLL_AT.append(words[pos]["start"]); pos += len(ln.split())
decor.append(dict(type="roll", lines=[dict(text=t_, at=a_) for t_, a_ in zip(LINES, ROLL_AT)], bottomY=0.68, pitch=0.072, topY=0.235, size=116, fadeAt=lets - 0.32, end=lets + 0.02))

# --- camera (all 12 accepted) ---
L_ = lambda n: [w for w in W if w["line"] == n]
first = lambda n: L_(n)[0]["start"]; last_end = lambda n: L_(n)[-1]["end"]
snap(at(["let's", "go."], 2)["start"], 1.15, first(3))                                                        # 1
tm = at(["two", "men"], 5); smooth(tm["start"], last_end(5), 1.10, first(6))                                    # 2 slow
snap(at(["now,", "darius"], 8)["start"], 1.14, first(9)); snap(first(9), 1.26, first(10))                      # 3 stacked
gb = at(["i", "need", "you", "to", "get"], 14); snap(gb["start"], 1.14, first(15)); snap(first(15), 1.26, last_end(15) + 0.03)   # 4 stacked
lf = at(["left"], 18); rt = at(["right,"], 18); li = at(["lock", "in."], 18)
pan(lf["start"] - 0.25, 0.3, 1.15, 0.5, 0.28, rt["start"] - 0.25)                                               # 5 pan left on "Spencer...left"
pan(rt["start"] - 0.25, 0.35, 1.15, 0.28, 0.72, li["start"])                                                    #   then right on "Marcus...right"
snap(li["start"], 1.26, at(["care"], 19)["end"])                                                               #   "lock in", held through "I do not care"
snap(first(20), 1.15, first(21))                                                                                # 6
vm = at(["this", "is", "the", "most", "vulnerable"], 27); smooth(vm["start"], last_end(27), 1.10, first(28))    # 7 slow
bs = at(["both", "sides."], 28); snap(bs["start"], 1.18, first(29))                                             # 8
k1 = W[find(["keep", "going."], 31)]; k2 = W[find(["keep", "going,"], 32)]; k3 = W[find(["keep", "going,"], 32) + 2]
snap(k1["start"], 1.12, k2["start"]); snap(k2["start"], 1.21, k3["start"]); snap(k3["start"], 1.30, first(33))  # 9 escalating
ch = at(["change."], 35); snap(ch["start"], 1.18, first(36))                                                    # 10
pn = at(["prevent", "nathaniel"], 36); smooth(pn["start"], last_end(36), 1.10, first(37))                       # 11 slow
da = at(["dress", "accordingly."], 37); snap(da["start"], 1.16, total + 0.1)                                    # 12 closing
def zoom_val(t):
    for m in camera:
        if m["start"] <= t < m["until"]:
            if m["ease"] == "snap": return m["to"], m["oy"]
            p_ = max(0.0, min(1.0, (t - m["start"]) / max(0.001, m["end"] - m["start"]))); e_ = 0.5 - 0.5 * math.cos(math.pi * p_)
            return m["from"] + (m["to"] - m["from"]) * e_, m["oy"]
    return 1.0, 0.42

# --- captions: one word at a time, under the chin; each sentence sits just below the lowest the chin gets during it ---
hide = (dc["start"] - 0.02, lets - 0.02)
line_top = {}
for n in sorted({w["line"] for w in W}):
    ws = [w for w in W if w["line"] == n]; a_, b_ = int(ws[0]["start"] * 30), min(len(_b) - 1, int(ws[-1]["end"] * 30) + 3)
    line_top[n] = min(max(max(_b[a_:b_ + 1]) + 0.025, 0.66), 0.765)
caps = []
for w in W:
    s = w["start"]
    if hide[0] <= s < hide[1]: continue
    end = min(nxt(w), w["end"] + 0.5)
    if s < hide[0] < end: end = hide[0]
    z, oy = zoom_val((s + end) / 2); top = line_top[w["line"]]
    if z > 1.001:
        a_, b_ = max(0, int(s * 30) - 3), min(len(_b) - 1, int(end * 30) + 3)
        top = min(oy + (max(_b[a_:b_ + 1]) - oy) * z + 0.025, 0.78)
    caps.append(dict(**CAP, text=w["t"].rstrip(",.:"), size=SIZE, start=round(s, 3), end=round(end, 3), y=round(top + 0.36 * SIZE / 1920, 4)))
merged = []
for c in caps:
    if merged and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12 and merged[-1]["y"] == c["y"]:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
json.dump(dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=camera, sfx=[]), open("edit.json", "w"), indent=1)
print(f"{total}s {len(caps)} caps; y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}; roll at", [round(x, 2) for x in ROLL_AT], "lets", lets)
