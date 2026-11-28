#!/usr/bin/env python3
"""Turn a transcribe.py JSON into word-by-word captions (.ass) + an SFX/edit cue sheet.

Default preset "mine": Ref A's base font (white heavy rounded sans) with Ref B's
habit of switching font AND colour on emphasis words (yellow bold serif, pink
rounded bold, pink italic serif for numbers, cream serif italic), plus a few
punchy interjections ("okay", "duh", "so") in condensed caps. Words hard-cut on
like Ref B (no scale animation); repeated words ("micro, micro, micro") build up
as a stack above the face, exactly like Ref B.

Usage:
  python3 make_captions.py cut.json cut.ass [--cues cut.cues.csv]
     --emph insane followers "three weeks"   # words/phrases to accent (phrases stay one style)
     --emph-file words.txt                   # one word/phrase per line
     --auto-emph                             # also accent numbers + strong end-of-sentence words
     --preset mine|clean|loud                # clean = pure Ref A, loud = pure Ref B
     --pop                                   # optional tiny scale-in instead of a hard cut-on
     --width 1080 --height 1920
Burn: ffmpeg -i cut.mp4 -vf "ass=cut.ass:fontsdir=fonts" -c:a copy capt.mp4
The cue CSV (time,kind,text,style) feeds add_sfx.py and doubles as a CapCut
checklist of where to change a caption's style and drop a sound effect.

Fonts are referenced by name; pass fontsdir=assets/fonts when burning (libass falls
back silently if a font is missing). Anton, Oswald, Inter, Fraunces, Instrument Serif (OFL).
"""
import argparse, csv, json, re

Y, P, PI, C = "&H007AC7E8", "&H00DCC1F6", "&H00F0D4F8", "&H007DE1F4"  # BGR: yellow #E8C77A, pink #F6C1DC, light pink #F8D4F0, cream #F4E17D
# Fonts: look-alikes downloaded to assets/fonts (not confirmed matches). Burn with
#   ffmpeg -vf "ass=cut.ass:fontsdir=assets/fonts"
STYLES = {  # name: (font, size as fraction of height, colour, bold, italic)
    "Base":      ("Inter",            0.080, "&H00FFFFFF", 1, 0),   # A-style heavy sans (stand-in; A looked Poppins-like)
    "Caps":      ("Anton",            0.100, "&H00FFFFFF", 0, 0),   # B main captions (alt: "Oswald" bold)
    "Serif":     ("Fraunces",         0.095, Y,  1, 0),             # B yellow serif ("followers", "three weeks")
    "Pink":      ("Inter",            0.090, P,  1, 0),             # B pink rounded ("SO", "micro")
    "PinkItal":  ("Fraunces",         0.095, PI, 1, 1),             # B pink italic ("1,000") - numbers
    "CreamItal": ("Instrument Serif", 0.105, C,  0, 1),             # A cream italic ("interesting.")
}
PRESETS = {
    "mine":  dict(base="Base", upper=False, accents=["Serif", "Pink", "CreamItal"], numbers="PinkItal",
                  punch="Caps", y=0.64, shadow=3),
    "clean": dict(base="Base", upper=False, accents=["CreamItal"], numbers="CreamItal", punch=None, y=0.60, shadow=3),
    "loud":  dict(base="Caps", upper=True, accents=["Serif", "Pink"], numbers="PinkItal", punch=None, y=0.67, shadow=4),
}
PUNCH = {"okay", "ok", "duh", "so", "wait", "literally", "actually", "obviously", "bye", "yes", "no", "insane"}
STOP = set("the a an and or but so to of in on at for with is are was were be been it this that you your i me my we "
           "they them he she his her its just like really very can do did does have has had not what when then than "
           "there their about into from up out if as by all any some more most also because".split())

ap = argparse.ArgumentParser()
ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--preset", choices=PRESETS, default="mine")
ap.add_argument("--emph", nargs="*", default=[]); ap.add_argument("--emph-file")
ap.add_argument("--auto-emph", action="store_true")
ap.add_argument("--no-punch", action="store_true", help="never switch interjections to condensed caps")
ap.add_argument("--pop", action="store_true")
ap.add_argument("--cues"); ap.add_argument("--y", type=float)
ap.add_argument("--width", type=int, default=1080); ap.add_argument("--height", type=int, default=1920)
a = ap.parse_args()
PR = PRESETS[a.preset]; W, H = a.width, a.height
ybase = int((a.y or PR["y"]) * H)
norm = lambda w: re.sub(r"[^\w']", "", w.lower())

phrases = [x for x in a.emph]
if a.emph_file: phrases += [l.strip() for l in open(a.emph_file) if l.strip()]
phrases = sorted({tuple(norm(w) for w in p.split()) for p in phrases}, key=len, reverse=True)

words = [dict(w) for s in json.load(open(a.transcript))["segments"] for w in s["words"]]
# merge split tokens: "1" + ",000" -> "1,000"; stray punctuation joins the previous word
merged = []
for w in words:
    tx = w["word"].strip()
    if merged and (re.fullmatch(r"[,.]\d+%?|[^\w]+", tx)):
        merged[-1]["word"] += tx; merged[-1]["end"] = w["end"]
    else: merged.append(w)
words = merged
for w in words: w["n"] = norm(w["word"]); w["txt"] = w["word"].strip()

# --- mark emphasis spans (phrase-aware) ---
emph = [None] * len(words)            # span id per word
sid = 0
i = 0
while i < len(words):
    hit = next((p for p in phrases if tuple(x["n"] for x in words[i:i + len(p)]) == p), None)
    if hit:
        for k in range(len(hit)): emph[i + k] = sid
        sid += 1; i += len(hit); continue
    i += 1
if a.auto_emph:
    last = -99
    for i, w in enumerate(words):
        isnum = bool(re.search(r"\d", w["n"]))
        end_of_sentence = w["txt"][-1:] in ".!?" and len(w["n"]) >= 6 and w["n"] not in STOP
        if emph[i] is None and (isnum or end_of_sentence) and i - last >= 8:   # cap ~1 in 8-10 words
            emph[i] = sid; sid += 1; last = i

# --- choose a style per word ---
styles, rot, prev_span, prev_style = [], 0, None, None
for i, w in enumerate(words):
    if emph[i] is not None:
        if emph[i] == prev_span: st = prev_style                       # phrase keeps one look
        elif re.search(r"\d", w["n"]): st = PR["numbers"]
        else:
            st = PR["accents"][rot % len(PR["accents"])]; rot += 1     # rotate so accents never repeat back-to-back
        prev_span, prev_style = emph[i], st
    elif PR["punch"] and not a.no_punch and w["n"] in PUNCH and (i == 0 or words[i-1]["txt"][-1:] in ".,!?"):
        st = PR["punch"]                                               # sentence-initial interjection
    else:
        st = PR["base"]
    styles.append(st)

def t(s):
    h, r = divmod(max(s, 0), 3600); m, r = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{r:05.2f}"

def sline(name, spec):
    font, size, col, bold, ital = spec
    return (f"Style: {name},{font},{int(size*H)},{col},&H000000FF,&H00000000,&H64000000,"
            f"{-bold},{-ital},0,0,100,100,0,0,1,0,{PR['shadow']},5,40,40,0,1")

out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
       "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
       "MarginL, MarginR, MarginV, Encoding"] + [sline(k, v) for k, v in STYLES.items()]
out += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
cues = []
anim = "\\fscx112\\fscy112\\t(0,70,\\fscx100\\fscy100)" if a.pop else ""

i = 0
while i < len(words):
    w, st = words[i], styles[i]
    # repeated word run ("micro, micro, micro") -> stack that builds line by line above the face
    j = i
    while j + 1 < len(words) and words[j + 1]["n"] == w["n"] and len(w["n"]) > 2: j += 1
    if j > i:
        run = words[i:j + 1]; st = st if st != PR["base"] else ("Pink" if "Pink" in PR["accents"] else PR["accents"][0])  # B stacks are pink
        end = (words[j + 1]["start"] if j + 1 < len(words) else run[-1]["end"]) + 0.5
        lh = int(STYLES[st][1] * H * 0.95); top = int(0.22 * H)
        for k, r in enumerate(run):
            txt = r["txt"].strip(",.!?").lower()
            out.append(f"Dialogue: 1,{t(r['start'])},{t(end)},{st},,0,0,0,,{{\\pos({W//2},{top + k*lh}){anim}}}{txt}")
            cues.append((r["start"], "stack", txt, st))
        i = j + 1; continue
    nxt = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.3
    end = min(nxt, w["end"] + 0.6)
    txt = w["txt"]
    if st in ("Caps",) or (st == PR["base"] and PR["upper"]): txt = txt.upper()
    elif st != PR["base"]: txt = txt.lower() if not re.search(r"\d", txt) else txt
    out.append(f"Dialogue: 0,{t(w['start'])},{t(end)},{st},,0,0,0,,{{\\pos({W//2},{ybase}){anim}}}{txt}")
    if st != PR["base"]:
        new_span = emph[i] is None or i == 0 or emph[i] != emph[i - 1]
        if new_span: cues.append((w["start"], "accent" if st != "Caps" else "punch", txt, st))
    i += 1

open(a.out, "w").write("\n".join(out) + "\n")
if a.cues:
    with open(a.cues, "w", newline="") as f:
        cw = csv.writer(f); cw.writerow(["time", "kind", "text", "style"])
        for c in cues: cw.writerow([f"{c[0]:.3f}", *c[1:]])
n_acc = sum(1 for c in cues if c[1] == "accent")
print(f"{len(words)} words, {n_acc} accents (1 per {len(words)/max(n_acc,1):.0f} words), "
      f"{len(cues)} cues -> {a.out}" + (f", {a.cues}" if a.cues else ""))
