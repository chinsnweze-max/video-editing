# "Everything I almost did today": opening montage (built into the base) with a camera-shutter sound on every cut, ivory word-by-word captions.
import json, re, difflib
FR = 348; total = FR / 30
WH = [dict(t=w["word"].strip(), start=w["start"], end=w["end"]) for s in json.load(open("src.json"))["segments"] for w in s["words"]]
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
W = [dict(t=tok, line=L["n"], start=None, end=None) for L in json.load(open("lines.json")) for tok in L["text"].split()]
a = [norm(w["t"]) for w in W]; b = [norm(w["t"]) for w in WH]
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size): W[blk.a + k]["start"], W[blk.a + k]["end"] = WH[blk.b + k]["start"], WH[blk.b + k]["end"]
for i, w in enumerate(W):            # words whisper heard differently ("most" for "almost", "There's") take the slot of their neighbour
    if w["start"] is None:
        j = i + 1
        while W[j]["start"] is None: j += 1
        t0 = W[i - 1]["end"] if i else 0.0; w["start"], w["end"] = t0, W[j]["start"]
IVORY, GOLD, RED = "#FBF5E8", "#E6CB86", "#EBA39A"
SH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.65), 0 0 40px rgba(30,20,10,0.45)"
CAP = dict(style="caps", fontFamily="Instrument Serif", fontWeight=400, fontStyle="normal", upper=True, k=0.5, tracking=3, tshadow=SH)
caps = []
for i, w in enumerate(W):
    nxt = W[i + 1]["start"] if i + 1 < len(W) else total
    key = norm(w["t"]); col = GOLD if key == "almost" else RED if key == "didn't" else IVORY
    caps.append(dict(**CAP, color=col, text=w["t"].rstrip(",.:-"), size=62, start=round(w["start"], 3), end=round(min(nxt, w["end"] + 0.5), 3), y=0.6))
cuts = json.load(open("cuts.json"))
sfx = [dict(name="shutter" if k % 2 == 0 else "shutter_b", t=c, dur=0.3, volume=0.42) for k, c in enumerate(cuts)]
json.dump(dict(durationInFrames=FR, base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=[], camera=[], sfx=sfx), open("edit.json", "w"), indent=1)
print(len(caps), "caps,", len(sfx), "shutters"); print([(c["text"], c["start"], c["end"]) for c in caps[:16]])
