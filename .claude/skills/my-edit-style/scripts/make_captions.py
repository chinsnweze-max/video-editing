#!/usr/bin/env python3
"""Turn a transcribe.py JSON into word-by-word "pop" captions (.ass) in my style.

Usage:
  python3 make_captions.py clip.json clip.ass                  # Ref B look (default)
  python3 make_captions.py clip.json clip.ass --preset clean   # Ref A look
  options: --emph insane followers  (words drawn in the accent style)
           --emph-file words.txt     (one per line)
           --words-per-caption 1     (1-2; A groups short words, B is strictly 1)
           --y 0.62                  (vertical centre as fraction of height)
Then burn:  ffmpeg -i clip.mp4 -vf "ass=clip.ass:fontsdir=fonts" -c:a copy out.mp4

Fonts are referenced by name; if missing, libass falls back silently. Install
(or drop into ./fonts): Poppins ExtraBold, Playfair Display Italic, Anton,
DM Serif Display. These are GUESSES at the reference fonts -- see SKILL.md.
"""
import argparse, json, re

PRESETS = {
    # Ref A: white rounded geometric sans, lowercase, soft shadow; accent = cream-yellow serif italic
    "clean": dict(base=("Poppins ExtraBold", 0.085, "&H00FFFFFF", False, False),
                  accent=("Playfair Display", 0.095, "&H007DE1F4", True, False),  # #F4E17D
                  outline=0, shadow=3, upper=False, pop=108, y=0.60),
    # Ref B: white condensed ALL CAPS, shadow; accents = yellow serif lowercase / pink rounded
    "loud":  dict(base=("Anton", 0.11, "&H00FFFFFF", False, False),
                  accent=("DM Serif Display", 0.11, "&H007AC7E8", False, False),  # #E8C77A
                  accent2=("Poppins ExtraBold", 0.11, "&H00DCC1F6", False, False),  # #F6C1DC pink
                  outline=1, shadow=4, upper=True, pop=115, y=0.67),
}

def t(s):
    h, r = divmod(max(s, 0), 3600); m, r = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{r:05.2f}"

ap = argparse.ArgumentParser()
ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--preset", choices=PRESETS, default="loud")
ap.add_argument("--emph", nargs="*", default=[]); ap.add_argument("--emph-file")
ap.add_argument("--emph2", nargs="*", default=[], help="second accent (pink) words, loud preset")
ap.add_argument("--words-per-caption", type=int, default=1)
ap.add_argument("--y", type=float); ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--height", type=int, default=1920)
a = ap.parse_args()
P = PRESETS[a.preset]; W, H = a.width, a.height
y = int((a.y or P["y"]) * H)
norm = lambda w: re.sub(r"[^\w']", "", w.lower())
emph = {norm(w) for w in a.emph}
if a.emph_file: emph |= {norm(l) for l in open(a.emph_file) if l.strip()}
emph2 = {norm(w) for w in a.emph2}

def style(name, spec):
    font, size, col, italic, _ = spec
    return (f"Style: {name},{font},{int(size*H)},{col},&H000000FF,&H00000000,&H64000000,"
            f"-1,{-1 if italic else 0},0,0,100,100,0,0,1,{P['outline']},{P['shadow']},5,40,40,0,1")

lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
         "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
         "Alignment, MarginL, MarginR, MarginV, Encoding",
         style("Base", P["base"]), style("Accent", P["accent"])]
if "accent2" in P: lines.append(style("Accent2", P["accent2"]))
lines += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

words = [w for s in json.load(open(a.transcript))["segments"] for w in s["words"]]
groups, i = [], 0
while i < len(words):
    g = [words[i]]; i += 1
    # group a short word with the next one (A-style "if you're", "but nobody's")
    while (len(g) < a.words_per_caption and i < len(words) and norm(g[-1]["word"]) not in emph
           and norm(words[i]["word"]) not in emph and words[i]["start"] - g[-1]["end"] < 0.15):
        g.append(words[i]); i += 1
    groups.append(g)

pop = P["pop"]
for k, g in enumerate(groups):
    start = g[0]["start"]
    nxt = groups[k + 1][0]["start"] if k + 1 < len(groups) else g[-1]["end"] + 0.3
    end = min(nxt, g[-1]["end"] + 0.6)   # hold through tiny gaps, clear on real pauses
    text = " ".join(w["word"].strip() for w in g)
    key = norm(text)
    st = "Accent" if key in emph else "Accent2" if (key in emph2 and "accent2" in P) else "Base"
    if P["upper"] and st == "Base": text = text.upper()
    if st != "Base": text = text.lower()
    # pop-in: start slightly large, settle to 100% in 80 ms
    anim = f"{{\\pos({W//2},{y})\\fscx{pop}\\fscy{pop}\\t(0,80,\\fscx100\\fscy100)}}"
    lines.append(f"Dialogue: 0,{t(start)},{t(end)},{st},,0,0,0,,{anim}{text}")
open(a.out, "w").write("\n".join(lines) + "\n")
print(f"{len(groups)} captions -> {a.out} (preset={a.preset})")
