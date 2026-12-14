# Grocery app (leftovers): small white TikTok Sans subtitles in 1-3 word chunks at chest height, cream-yellow Josefin Sans titles,
# simple outline drawings for the mechanism (meals -> groceries -> leftovers become more meals). No camera moves, no SFX.
import json, re
total = 29.633
W = [dict(t=w["word"].strip(), start=w["start"], end=w["end"]) for w in json.load(open("base_aligned.json"))["segments"][0]["words"]]
def at(word, after=0.0):
    for w in W:
        if w["start"] >= after and re.sub(r"[^a-z']", "", w["t"].lower()) == word: return w["start"]
    raise SystemExit(word)
CREAM = "#F2E3A6"
SUBSH = "0 2px 5px rgba(0,0,0,0.5), 0 0 2px rgba(0,0,0,0.35)"
CAP = dict(style="caps", fontFamily="TikTok Sans", fontWeight=600, upper=False, tracking=0, color="#FFFFFF", tshadow=SUBSH, size=50, fixed=True, noFit=True, anim="none")
# chunks: up to 3 words / 18 chars, always break after punctuation
chunks, cur = [], []
for w in W:
    if cur and (len(cur) == 3 or len(" ".join(x["t"] for x in cur + [w])) > 18): chunks.append(cur); cur = []
    cur.append(w)
    if re.search(r"[,.?!]$", w["t"]): chunks.append(cur); cur = []
if cur: chunks.append(cur)
caps = []
for i, c in enumerate(chunks):
    s = c[0]["start"]; nxt = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else total
    e = min(nxt, c[-1]["end"] + 0.3)
    caps.append(dict(**CAP, text=" ".join(x["t"] for x in c), start=round(s, 3), end=round(e, 3), y=0.745))
TT = dict(type="text", style="caps", fontFamily="Josefin Sans", fontWeight=600, upper=False, tracking=1, color=CREAM, noFit=True,
          tshadow="0 2px 6px rgba(20,12,6,0.8), 0 0 16px rgba(20,12,6,0.45)", x=0.5)
so = at("so", 6.5)
decor = [dict(**TT, text="How much of your grocery budget", size=50, y=0.125, appear=0.0, anim="fade", end=round(so - 0.05, 3)),
         dict(**TT, text="ends up in the trash?", size=50, y=0.157, appear=0.0, anim="fade", end=round(so - 0.05, 3))]
three = at("three", 8.5); gro = at("groceries", 10); plan = at("plan", 12); meals2 = at("meals", 13); end_mech = at("so", 15)
decor.append(dict(type="leftovers", appear=round(three, 3), end=round(end_mech - 0.02, 3), y=0.15, size=128, color=CREAM,
                  platesAt=[round(three, 3), round(three + 0.14, 3), round(three + 0.28, 3)], p2=round(gro, 3), p3=round(plan, 3),
                  arrowAt=round(plan + 0.35, 3), newAt=[round(meals2, 3), round(meals2 + 0.16, 3)]))
comp = at("completely", 22); intr = at("if", 27)
decor += [dict(**TT, text="Completely free access", size=50, y=0.13, appear=round(comp, 3), anim="fade", end=total),
          dict(**{**TT, "fontWeight": 600}, text="comment or message me", size=42, y=0.165, appear=round(intr, 3), anim="fade", end=total)]
json.dump(dict(durationInFrames=round(total * 30), base="media/base.mp4", captions=caps, blocks=[], tiles=[], inserts=[], callouts=[], decor=decor, camera=[], sfx=[]),
          open("edit.json", "w"), indent=1)
print(len(caps), "caps;", " | ".join(c["text"] for c in caps[:14]))
print("mech", three, gro, plan, meals2, end_mech, "free", comp, intr)
