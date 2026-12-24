# Dress code (Santa on Christmas Eve): title + roll that clears right after "type" (face shows before "Now"), ivory word captions, gold/soft-red accents,
# precise camera: every zoom releases right where the line's last word stops in the audio, never into the next word. Car-fan denoise upstream. No SFX.
import json, re, difflib
total = 59.2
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
dc = at(["dress", "code"], 1); lets = at(["now", "ladies,"], 2)["start"]
TITLE_END = 5.72   # "type" stops at ~5.65 s in the audio; fade 5.64-5.72, then the face shows alone until "Now" (5.95)
decor = [dict(type="text", noFit=False, **{**CAP, "size": 170, "color": "#F3E7CF"}, text="dress code:", x=0.5, y=0.15, appear=dc["start"], anim="fade", end=TITLE_END)]
LINES = ["for discovering", "Santa Claus", "in your living room", "on Christmas Eve", "and discovering", "he's actually", "your type."]
words = W[find(["dress", "code"], 1) + 2:]; pos = 0; ROLL_AT = []
for ln in LINES:
    assert [norm(x) for x in ln.split()] == [norm(words[pos + q]["t"]) for q in range(len(ln.split()))], ln
    ROLL_AT.append(words[pos]["start"]); pos += len(ln.split())
decor.append(dict(type="roll", lines=[dict(text=t_, at=a_) for t_, a_ in zip(LINES, ROLL_AT)], bottomY=0.68, pitch=0.072, topY=0.235, size=116, fadeAt=TITLE_END - 0.08, end=TITLE_END))

# --- camera ---
L_ = lambda n: [w for w in W if w["line"] == n]
first = lambda n: L_(n)[0]["start"]; last_end = lambda n: L_(n)[-1]["end"]
import wave as _wv, numpy as _np
_w = _wv.open("dn24.wav"); _x = _np.frombuffer(_w.readframes(_w.getnframes()), "<i2").astype(float) / 32768
_env = 20 * _np.log10(_np.array([_np.sqrt(_np.mean(_x[i:i + 480] ** 2)) for i in range(0, len(_x) - 480, 480)]) + 1e-9)   # 10 ms frames
def voice_end(w):   # where the word really stops: last 10 ms frame above -42 dB inside its aligned span
    a_, b_ = int(w["start"] * 100), int(w["end"] * 100) + 1
    loud = [i for i in range(a_, min(b_, len(_env))) if _env[i] > -42]
    return (loud[-1] + 1) / 100 if loud else w["end"]
def rel(w):         # release point: just after the word stops, and always before the next word starts
    i = W.index(w); nx = W[i + 1]["start"] if i + 1 < len(W) else total
    return round(min(voice_end(w) + 0.08, nx - 0.05), 3)
lastw = lambda n: L_(n)[-1]
wd = lambda seq, n: W[find(seq, n)]
smooth(wd(["generous,"], 2)["start"], lastw(2)["end"], 1.08, rel(lastw(2)))                   # slow push: the list of qualities
snap(wd(["one", "day"], 3)["start"], 1.15, first(4))   # hands straight to line 4 zoom, no 1-frame flash                                      # only has to work one day out of the whole year
snap(first(4), 1.2, rel(lastw(4)))                                                             # Need I say more?
snap(wd(["satin", "is", "for", "santa."], 6)["start"], 1.15, rel(lastw(6)))                    # but the satin is for Santa
snap(wd(["relocating"], 7)["start"], 1.15, rel(lastw(7)))                                      # relocating to a colder climate
so_, vo_, cu_ = wd(["soft"], 8), wd(["voluminous"], 8), wd(["curls."], 8)                      # punch on each word: soft / voluminous / curls
snap(so_["start"], 1.08, vo_["start"]); snap(vo_["start"], 1.15, cu_["start"]); snap(cu_["start"], 1.22, rel(cu_))
smooth(wd(["doesn't", "need"], 9)["start"], lastw(9)["end"], 1.10, rel(lastw(9)))             # slow push: what you look like when you sleep
snap(wd(["he", "wanted"], 10)["start"], 1.15, rel(lastw(10)))                                 # he wanted to be caught
snap(wd(["you're", "his"], 11)["start"], 1.18, rel(lastw(11)))                                # You're his type too
snap(wd(["the", "heel"], 13)["start"], 1.12, rel(lastw(13)))                                  # but the heel says...
snap(wd(["hooked"], 15)["start"], 1.15, rel(lastw(15)))                                       # hooked on ours
snap(first(17), 1.15, rel(lastw(17)))                                                          # Who am I to disappoint him on Christmas?
snap(wd(["santa", "needs"], 18)["start"], 1.2, rel(lastw(18)))                                # Santa needs a gift too
snap(wd(["dress", "accordingly."], 19)["start"], 1.16, total + 0.1)                           # closing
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
ACC = {(5, "outfit"): GOLD, (8, "hair"): GOLD, (12, "shoes"): GOLD, (14, "perfume"): GOLD,
       (6, "satin"): SOFTRED, (6, "santa"): SOFTRED, (10, "wanted"): SOFTRED, (10, "caught"): SOFTRED, (18, "santa"): SOFTRED, (18, "gift"): SOFTRED}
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
