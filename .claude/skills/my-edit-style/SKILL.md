---
name: my-edit-style
description: My short-form vertical video editing style (TikTok/Reels/Shorts talking-head explainers), taken from two reference videos. Use when editing, planning, captioning, cutting or reviewing a vertical talking-head video for me, or when asked to "edit in my style", add captions, tighten pacing, add B-roll/graphics, or finish audio. Includes scripts for transcription, cut detection, word-by-word captions, jump-cut gap removal, audio finishing and frame contact sheets.
---

# My edit style

Derived from two reference videos (Nov 2026), both 576x1024 (9:16), 30 fps, AAC 44.1 kHz:

- **Ref A**: 2:27 "how to make boring content addictive". Polished, designed, graphic-heavy. Calm palette (warm beige plus one cream-yellow accent).
- **Ref B**: 2:48 "the final cut ep.1 – beginners guide". Casual, high energy, frequent jump cuts, loud ALL-CAPS captions, pink and yellow accents.

Both share one skeleton: a single locked-off talking head, word-by-word captions, a fast spoken delivery with almost no dead air, a hook in the first second, and a "follow along" CTA at the end.

**Default: lean to Ref B.** Use B's jump cuts with framing changes, ALL-CAPS captions with yellow-serif and pink accents, lo-fi app-screenshot overlays and voice-only audio. Borrow from A only when I ask for it, or for one-off touches that B lacks (e.g. a top-of-frame title card that stays up through the hook). Where the tables below list both, the B column is the default.

Items marked **(?)** are inferences I could not confirm from the files. Correct them in place.

---

## 1. Format and framing
- 9:16 vertical. Deliver 1080x1920 (the references are 576x1024 TikTok downloads, so the source resolution is unknown).
- One camera, one setup, filmed at home. Subject is centred, framed from the waist up (A) or the chest up (B), with a warm lamp or colourful wall art behind.
- A has a visible lav/handheld mic in shot. That's fine; it isn't hidden.
- **Zooms:** A has no zooms at all; the framing is identical for the whole video. B changes framing between jump cuts (subject size and position shift from cut to cut, e.g. 0:21.9→0:22.1, 0:34.3→0:34.5). **(?)** I can't tell whether these are digital punch-ins (about 110–120%) or separate takes filmed at different distances. Default (B): an alternating ~112% punch-in on every other jump cut (`tighten_gaps.py --punch 1.12`).
- No slow push-ins, Ken Burns moves or handheld shake were seen in either video.

## 2. Hook (first 0–3 s)
- **Speech starts at frame 0.** First word at 0.00 s in both videos: no intro, no logo, no breath.
- Line 1 is the whole pitch in one sentence:
  - A: pain plus promise. "If you're making helpful content but nobody's watching it, I want to show you how to make even the most boring topic interesting."
  - B: result plus surprise. "I've gained a thousand followers in the last three weeks, which is actually insane."
- **A title card is on screen from frame 0**, at the top (about 6–10% from the top) and separate from the captions:
  - A: small white bold line "How to make boring content" above a big cream-yellow bold keyword "**addictive**". It stays for about the first 10 s.
  - B: a script/italic pink series title "*the final cut*" with "ep.1 – beginners guide" under it and a small camera sticker. It stays until about 14.8 s, when the series intro is spoken.
- **Credibility or social proof by about 5–8 s:**
  - A: "22 years in marketing", plus a strip of press logos at about 8 s.
  - B: real comment screenshots pop in at about 5.5–7 s ("your editing is so good", "what do you edit with??").
- The structure is announced early. A says "four things… same example for all four" at about 14 s. B names the series at about 14 s.

## 3. Pacing and cuts
| | Ref A | Ref B |
|---|---|---|
| Speech rate | ~247 wpm | ~275 wpm |
| Longest pause between words | 0.38 s (pauses fully removed) | 1.1 s (a few beats left in for comedy, e.g. "Duh, right?") |
| Hard cuts on the talking head | almost none detected; motion is carried by graphics | ~21 cuts/min, median shot **2.6 s**, shortest 0.07 s |
| Visual change (any) | every ~4–6 s (graphic, card or B-roll) | every ~2–3 s (cut, punch, overlay) |

- Default (B): **cut every pause longer than about 0.15 s** (`tighten_gaps.py --max-gap 0.15`), aiming for a visible cut or punch every 2–3 s. Remove breaths, "um"s and retakes, but keep a short beat (up to ~1 s) after a joke or aside like "Duh, right?". Never leave dead air before the first word.
- **(?)** 250–275 wpm is fast for natural speech. It could be the creator's natural pace, removed pauses, or a 1.1–1.2× speed-up. I measured speech rate, not playback speed.
- A's jump cuts, if there are any, are invisible because the framing never changes. Cut detection found only graphic transitions. B's cuts are deliberately visible.

## 4. Captions
Common to both:
- **One word at a time** (A sometimes shows two short words, e.g. "if you're" or "but nobody's"), timed to the word and replaced on the next word.
- Placed in the **centre-lower third**, roughly level with the chest: about 60% (A) to 67% (B) of the frame height. They sit over the subject, not in a bottom bar, and stay clear of the TikTok UI area at the bottom.
- No background box. Soft drop shadow. White base text.
- **Emphasis words change font and colour** (keywords, numbers, emotional words). Emphasis words are always lowercase, even in the caps style.
- Pop-in animation: each word appears slightly scaled up and settles. **(?)** It could be a plain cut-on; at 30 fps it is too short to confirm.

| | Ref A ("clean") | Ref B ("loud") |
|---|---|---|
| Base font | heavy rounded geometric sans, lowercase. **(?)** Poppins ExtraBold / Montserrat ExtraBold–like | condensed ALL CAPS display. **(?)** Anton / Bebas Neue–like (CapCut default caps style) |
| Base size | ~8–9% of frame height | ~10–12% of frame height (bigger) |
| Accent 1 | cream-yellow **#F4E17D** (sampled) high-contrast serif *italic*, e.g. "*interesting.*", "*single*", "*reason*". **(?)** Playfair Display Italic–like | warm yellow **(?)** ~#E8C77A, bold old-style serif lowercase, e.g. "followers", "insane", "CapCut", "captions". **(?)** Cooper / DM Serif–like |
| Accent 2 | — | pastel pink **(?)** ~#F6C1DC rounded bold lowercase, e.g. "so", "micro", "put together", "bye baddies 💘" |
| Emphasis frequency | about 1 in 15–20 words | about 1 in 10 words |

Default preset is **`loud`** (B). Script: `make_captions.py [--preset loud|clean] --emph yellow-serif words --emph2 pink words`. Colours marked (?) were estimated by eye. Fonts are guesses: tell me the real names and I'll update the presets.

## 5. Graphics, B-roll and overlays
B-roll is **literal and timed to the exact word**. It appears the moment the thing is said and leaves after the phrase, usually after **1.5–3 s**.

**Ref A** (designed system, one accent colour, used about every 4–6 s):
- **Full-screen chapter cards**: flat cream-yellow (#F4E17D) background, "step N" top left, progress dots (●○○○) top right, big black bold sans mixed with serif italic ("start with a *moment,* not a topic."). On screen for about 2.5 s, cut in exactly on "Step N". Includes animated strikethrough on a word ("~~topic~~").
- **Blur-to-text cards**: the speaker is blurred heavily and large bold text sits over the blur, with the key word in yellow serif italic ("it's not the *topic*", "make your audience care", "save."). Blur dissolve in and out of about 0.2–0.4 s. Used for thesis lines and punchlines.
- **Top-of-frame mini graphics** that update through the video: a battery/progress meter "4% → 25% → 50% → 75% → 96% interesting" that fills as each step is added, a numbered checklist (1 2 3 4), fake UI (a search bar with "No Results", a speech bubble "so what?", a timer "20:00 still looking…", a bookmark icon, chips "1 a moment / 2 a consequence…").
- **Screen-recording B-roll** filling the frame (phone photo library with a big "18,000" stat) for about 2 s, exactly on the spoken line.
- Recap at the end: a handwritten notepad graphic with the 4 questions written on with a pencil animation.
- Final follow CTA graphic: "0 → 20,000 by Thanksgiving. come watch." with a profile card and a cursor clicking Follow.

**Ref B** (lo-fi, native-app look):
- Screenshots and screen recordings of the editing app as **floating overlays** (about 60–75% width, rounded, centre or top), with hand-drawn white arrows pointing at buttons. 2–5 s each.
- Comment screenshots stacking in as social proof (hook).
- Text callouts in the pink accent for asides ("how are people changing their text to different *fonts*???", "*"apply to all main captions"*").
- No full-screen designed cards.

Transitions: **hard cuts everywhere**. The only soft transitions are A's blur dissolves into and out of text cards and the wipe/pop animations on graphics. No whip pans, spins or glitches.

## 6. Audio
| | Ref A | Ref B |
|---|---|---|
| Integrated loudness | **-13.9 LUFS**, true peak -0.1 dB | -27.3 LUFS **(?)** probably not normalised, or the download lowered it |
| Loudness range | **2.0 LU** (heavily compressed, even) | 5.5 LU |
| Music bed | **Yes (high confidence):** constant bed about 6 dB under the voice, bass-heavy, never stops; between-word floor -24 dB | **No bed** (between-word floor -48 dB = room tone only) |
| SFX | none clearly detected **(?)** | **(?)** probable pops/whooshes on text animations (the creator says she syncs SFX to animations), but not confirmed |

Default finish (B): **voice only, no music bed**; voice high-pass + compression, normalise to **-14 LUFS / -1 dBTP** (`finish_audio.sh` with no music argument). B's own file is at -27 LUFS, which is too quiet for the platforms, so I normalise anyway. The music-bed option is for A-style videos only. **(?)** Genre/mood of A's music bed: I can only say it is low and steady, not what kind of track it is.

## 7. Structure and ending
1. Hook line plus title card (0–3 s)
2. Credibility/social proof (3–8 s)
3. Promise of structure ("4 steps", "ep.1") (8–15 s)
4. Numbered steps, each opened with a chapter card (A) or "Okay, this one…" plus a jump cut (B). One running example is reused across every step (A).
5. Recap (A: checklist of 4 questions)
6. CTA: **"save this" + "send it to a friend who…" + "follow along"** with the creator's journey ("building mine from zero", "just the tip of the iceberg"). B ends on a signature sign-off ("Bye, baddies" + emoji sticker).
- The last ~3 s of both files is TikTok's own watermark end card. **It is not part of the edit; don't recreate it.**

## 8. Workflow (scripts in `scripts/`)
Install the one dependency with `pip install faster-whisper numpy pillow`. The first run downloads the Whisper model from huggingface.co. If downloads fail, set `HF_HUB_DISABLE_XET=1`.

```bash
S=.claude/skills/my-edit-style/scripts
python3 $S/transcribe.py raw.mp4 raw                                 # raw.json/.srt + wpm + pause stats
python3 $S/tighten_gaps.py raw.mp4 raw.json cut.mp4 --max-gap 0.15 [--punch 1.12]   # jump-cut
python3 $S/transcribe.py cut.mp4 cut                                 # re-time words after cutting
python3 $S/make_captions.py cut.json cut.ass --emph insane followers --emph2 so micro --width 1080 --height 1920
ffmpeg -i cut.mp4 -vf "ass=cut.ass:fontsdir=fonts" -c:a copy capt.mp4
bash $S/finish_audio.sh capt.mp4 final.mp4            # B default: voice only
# Analyse/QA any video (including new references):
python3 $S/detect_cuts.py final.mp4 --threshold 0.3                  # cuts/min, shot lengths
python3 $S/contact_sheet.py final.mp4 sheets --every 2               # frame grid to eyeball
python3 $S/audio_profile.py final.mp4 --transcript cut.json          # LUFS, LRA, music-bed check
```
The title cards, chapter cards, blur-text cards, meters and screen-recording overlays (section 5) are not automated. They are designed per video in an editor. Plan them from the transcript: mark the hook keyword, every "step N", every stat/number and every punchline.

QA checklist before export (B default): first word at 0.0 s · title card visible from frame 0 · no pause > 1.2 s · a cut, punch or overlay at least every ~3 s · ALL-CAPS captions at ~67% height, clear of the bottom UI, about 1 in 10 words accented · ~-14 LUFS, no music · CTA includes "follow along" plus a sign-off.

## Open questions (please correct)
1. Exact caption fonts (A base, A accent, B base, B serif accent, B pink) and B's exact hex colours.
2. Ref B framing changes: digital punch-ins or separate takes?
3. Is the ~250–275 wpm pace natural or sped up?
4. Ref A music: what kind of track, and roughly how loud relative to the voice? Do you use SFX on text pops?
5. Do you want caption pop-in animation, or a plain cut-on?
6. Editing app (CapCut? Ref B uses CapCut Pro) and export resolution/frame rate.
