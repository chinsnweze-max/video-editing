# Dress code (collecting your belongings): title + roll, ivory word captions under the chin, gold section words, soft-red punchlines, camera moves. No SFX.
import json, re, difflib
total = 83.5827
WH = []
for w in [w for s in json.load(open("base_aligned.json"))["segments"] for w in s["words"]]:   # forced alignment of the approved lines (align.py): each word at its real time, French included
    if WH and not w["word"].startswith(" "): WH[-1]["t"] += w["word"]; WH[-1]["end"] = w["end"]
    else: WH.append(dict(t=w["word"].strip(), start=w["start"], end=w["end"]))
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
W = [dict(t=tok, line=L["n"], start=None, end=None) for L in json.load(open("lines.json")) for tok in L["text"].split()]
a, b = [norm(w["t"]) for w in W], [norm(w["t"]) for w in WH]
# every caption word takes the time of the audio word it stands for; misheard stretches get the misheard words' own span (never the pauses around them)
for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op == "equal":
        for k in range(a2 - a1): W[a1 + k]["start"], W[a1 + k]["end"] = WH[b1 + k]["start"], WH[b1 + k]["end"]
    elif op in ("replace", "delete") and a2 > a1:
        if op == "replace": t0, t1 = WH[b1]["start"], WH[b2 - 1]["end"]
        else: t0 = WH[b1 - 1]["end"] if b1 else 0.0; t1 = t0 + 0.12 * (a2 - a1)
        n = a2 - a1
        for k in range(n): W[a1 + k]["start"] = round(t0 + (t1 - t0) * k / n, 3); W[a1 + k]["end"] = round(t0 + (t1 - t0) * (k + 1) / n, 3)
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
LINES = ["for collecting", "your belongings", "from a man's", "apartment while", "maintaining the", "illusion that", "you have", "somewhere more", "exciting to be", "afterwards."]
words = W[find(["dress", "code"], 1) + 2:]; pos = 0; ROLL_AT = []
for ln in LINES:
    assert [norm(x) for x in ln.split()] == [norm(words[pos + q]["t"]) for q in range(len(ln.split()))], ln
    ROLL_AT.append(words[pos]["start"]); pos += len(ln.split())
decor.append(dict(type="roll", lines=[dict(text=t_, at=a_) for t_, a_ in zip(LINES, ROLL_AT)], bottomY=0.68, pitch=0.072, topY=0.235, size=116, fadeAt=lets - 0.32, end=lets + 0.02))

# --- camera ---
L_ = lambda n: [w for w in W if w["line"] == n]
first = lambda n: L_(n)[0]["start"]; last_end = lambda n: L_(n)[-1]["end"]
snap(at(["let's", "go."], 2)["start"], 1.15, first(3))                                                   # Let's go
hs = at(["hasn't", "seen"], 4); smooth(hs["start"], last_end(4), 1.08, first(5))                         # slow push: pieces he hasn't seen
lb = at(["last", "briefing."], 5); snap(lb["start"], 1.15, first(6))                                     # since his last briefing
snap(first(7), 1.18, first(8))                                                                            # Possibly the home of another gentleman
ex = at(["that's", "exactly"], 10); snap(ex["start"], 1.15, first(11))                                    # even though that's exactly what we're doing
wh = at(["want", "him"], 12); smooth(wh["start"], last_end(12), 1.10, first(13))                          # slow push: the occasion we want him to believe follows
snap(first(13), 1.12, first(14))                                                                          # For bags, two bags
snap(first(16), 1.15, first(17))                                                                          # We're not making a second appearance
pc = at(["phone", "charger."], 17); snap(pc["start"], 1.18, first(18))                                    # retrieving a phone charger
ya = at(["yeah,", "actually."], 20); snap(ya["start"], 1.2, first(24))                                    # yeah, actually. I do. That's it. Nothing else.
snap(first(24), 1.12, first(25))                                                                          # We will not be elaborating
wt = at(["who's", "this?"], 29); snap(at(["oh,"], 29)["start"], 1.18, first(31))                          # oh, who's this? She's different.
snap(first(32), 1.2, first(33))                                                                           # No.
pb = at(["pasta", "in", "bed,"], 35); smooth(pb["start"], pb["start"] + 0.9, 1.08, at(["classified"], 35)["start"])   # slow push: pasta in bed
snap(at(["classified"], 35)["start"], 1.18, first(36))                                                    # that is classified information
da = at(["dress", "accordingly."], 36); snap(da["start"], 1.16, total + 0.1)                              # closing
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
GOLD = "#E6CB86"
# (line, number of words in the phrase, from word index within line, display, translation or None, colour)
PHR = []
SOFTRED = "#EBA39A"
# accent words: (line, word) -> colour. Gold = section words, soft red = punchlines
ACC = {(3, "jewelry"): GOLD, (6, "outfit"): GOLD, (13, "two"): GOLD, (13, "bags"): GOLD, (17, "hair"): GOLD, (18, "phone"): GOLD, (25, "perfume"): GOLD, (31, "departure"): GOLD,
       (7, "another"): SOFTRED, (7, "gentleman"): SOFTRED, (35, "classified"): SOFTRED, (35, "information"): SOFTRED}
S0_FIX = {}
in_phr = {}
for n, k, off, disp, tr, col in PHR:
    ws = L_(n)[off:off + k]; assert len(ws) == k, (n, [w["t"] for w in L_(n)])
    for w in ws: in_phr[id(w)] = (n, off)
caps = []
blocks_ = {}
for n, k, off, disp, tr, col in PHR:
    ws = L_(n)[off:off + k]; s0 = S0_FIX.get(n, ws[0]["start"]); e0 = min(nxt(ws[-1]), ws[-1]["end"] + 0.35)
    blocks_[(n, off)] = (s0, e0, disp, tr, col)
done = set()
for w in W:
    s = w["start"]
    if hide[0] <= s < hide[1]: continue
    if id(w) in in_phr:
        key = in_phr[id(w)]
        if key in done: continue
        done.add(key); s0, e0, disp, tr, col = blocks_[key]
        z, oy = zoom_val((s0 + e0) / 2); top = line_top[key[0]]
        if z > 1.001:
            a_, b_ = max(0, int(s0 * 30) - 3), min(len(_b) - 1, int(e0 * 30) + 3)
            top = min(oy + (max(_b[a_:b_ + 1]) - oy) * z + 0.025, 0.74)
        y_ = round(top + 0.36 * SIZE / 1920, 4)
        caps.append(dict(**{**CAP, "color": col}, text=disp, size=SIZE, start=round(s0, 3), end=round(e0, 3), y=y_, phrase=True))
        if tr:   # translation lingers under the next words so it can be read
            nxt_phr = min([b[0] for b in blocks_.values() if b[0] > s0] + [total])
            decor.append(dict(type="text", **{**CAP, "upper": False, "fontStyle": "italic", "tracking": 0}, text=tr, size=78, noFit=True, x=0.5, y=round(y_ + 0.05, 4),
                              appear=round(s0 + 0.08, 3), anim="fade", end=round(e0, 3)))
        continue
    end = min(nxt(w), w["end"] + 0.3)
    if s < hide[0] < end: end = hide[0]
    z, oy = zoom_val((s + end) / 2); top = line_top[w["line"]]
    if z > 1.001:
        a_, b_ = max(0, int(s * 30) - 3), min(len(_b) - 1, int(end * 30) + 3)
        top = min(oy + (max(_b[a_:b_ + 1]) - oy) * z + 0.025, 0.78)
    caps.append(dict(**{**CAP, "color": ACC.get((w["line"], norm(w["t"])), IVORY)}, text=w["t"].rstrip(",.:"), size=SIZE, start=round(s, 3), end=round(end, 3), y=round(top + 0.36 * SIZE / 1920, 4)))
# a phrase held past its spoken length pushes the next plain words back; a word squeezed out joins the next one
for b in blocks_.values():
    s0, e0 = b[0], b[1]; carry = []
    for c in sorted([c for c in caps if not c.get("phrase") and s0 <= c["start"] < e0 + 0.3], key=lambda c: c["start"]):
        if c["start"] < e0: c["start"] = round(e0, 3)
        if c["end"] - c["start"] < 0.14 and c["start"] == round(e0, 3) and len(carry) < 3:
            carry.append(c["text"]); c["end"] = c["start"]; continue
        if carry: c["text"] = " ".join(carry + [c["text"]]); c["start"] = round(e0, 3); carry = []
        break
caps = [c for c in caps if c["end"] - c["start"] > 0.005]
merged = []
for c in caps:
    if merged and not merged[-1].get("phrase") and not c.get("phrase") and merged[-1]["end"] - merged[-1]["start"] < 0.1 and abs(merged[-1]["end"] - c["start"]) < 0.02 and len(merged[-1]["text"]) + len(c["text"]) <= 12 and merged[-1]["y"] == c["y"] and merged[-1]["color"] == c["color"]:
        merged[-1]["text"] += " " + c["text"]; merged[-1]["end"] = c["end"]
    else: merged.append(c)
caps = [c for c in merged if c["end"] - c["start"] > 0.03]
for c in caps: c.pop("phrase", None)
json.dump(dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=camera, sfx=[]), open("edit.json", "w"), indent=1)
print(f"{total}s {len(caps)} caps; y {min(c['y'] for c in caps)}-{max(c['y'] for c in caps)}; roll at", [round(x, 2) for x in ROLL_AT], "lets", lets)
