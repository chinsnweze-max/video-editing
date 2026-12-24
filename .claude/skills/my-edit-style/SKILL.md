---
name: my-edit-style
description: My short-form vertical video editing style (TikTok/Reels/Shorts talking-head explainers), built from two reference videos and my own choices. I edit in CapCut. Use when editing, planning, captioning, cutting or reviewing a vertical talking-head video for me, or when asked to "edit in my style", add captions, tighten pacing, add sound effects, add B-roll/graphics, or finish audio. Includes look-alike fonts, overlay graphics and an SFX kit in assets/, a Remotion project, and scripts for transcription, jump cuts with punch-ins, styled word-by-word captions, an original SFX kit with automatic placement, audio finishing and QA (cut detection, contact sheets, loudness).
---

# My edit style

Built from two reference videos (Nov 2026; both 576x1024, 9:16, 30 fps) plus my answers to the open questions:

- **Ref A**: 2:27 "how to make boring content addictive". Polished, designed, graphic-heavy, one cream-yellow accent.
- **Ref B**: 2:48 "the final cut ep.1 – beginners guide". Casual, high energy, jump cuts, fonts and colours that keep switching, sound effects.

## Default text style (from Dec 2026; overrides older caption rules)
The perfume video's text is my style going forward:
- **One elegant serif for everything:** Instrument Serif in caps for the title, captions and blocks. Captions are ivory **#FBF5E8**, with a soft warm shadow, and sit in the lower third (or above the head when there's room).
- **Accents, used rarely:** soft gold **#E6CB86** for a number or punch word, and soft red **#EBA39A** for a phrase that's a joke or a callback. Same font, colour change only. No font switching.
- **Hook title:** full-screen stacked caps in cream **#F3E7CF**, with a fade only.
- Product names and prices go in small spaced caps in the same font.
- The older Anton / pink / yellow-serif caption rules below apply only if I ask for that look.
- **Visual-interest toolkit (ep. 1, liked):** full-screen series slate (no stars) with the glitter sound only on the payoff word; icons beside list items; the shrink cut for overwhelm; a crowd of figures collapsing to one, with a callback later; full-screen cocoa cards for profiles, stories and the closing quote; two-level text (captions underneath, big key phrases mid-frame); strike-throughs in soft red. Always review the transcript with me first (the per-line audio review page).
- **Don't cut away from my face for cards:** profile/story cards are rounded panels (`card` with `panel`) over the centre of the talking head. The closing line's text animates straight over my face and the video ends on me. A "correct answer" ding (`correct.wav`) plays on an answer/payoff line.
- **Clip joins:** check for a word started at the end of one take and repeated at the start of the next (e.g. "f… favorite"). Cut before the onset.
- **TikTok safe zone (always):** keep every text and graphic centre between y 0.14 and 0.72 and x <= 0.80, clear of the search bar, the caption/username block and the right-hand buttons. `build_props_b.py` asserts this.
- **Lifestyle / opinion videos (not educational):** no labels, cards or lists; use editorial moodboard graphics instead (self-drawing line art via `draw`, colour and price `chip`s, fabric/button cut-outs) and small line icons. Graphics FRAME my face (corners above the head, beside the cheeks), never cover it, and each drawing sits directly under its own word label. See `examples/being-broke/`.
- **Volume:** if I say don't touch the volume, use no gain, loudnorm or limiter at all (`[ac]anull`).
- **Name intro:** just my name with a gold arrow at me, plus a matching graphic for the credential (e.g. a podium for "top 3"). No name-tag card.
- **Always build from one consistent set of footage;** never mix old and re-graded clips.
- **Simple mode (when I say keep it simple):** captions + only the zooms I list. No SFX, no animations, no extra cuts, no pause removal, volume untouched. Suggest extra ideas in the plan, never add them unasked.
- **Captions in simple mode:** small-medium, one fixed place (top edge just under the lowest chin position in the whole video), only changing during zooms. Get the zooms' count/words confirmed (e.g. "3 zooms total").
- **Caption editor page:** always use my edited words verbatim (never "correct" them).
- **Editing direction** is under review: see `references/editing-refs-dec-2026.md`.

## My decisions (these override everything below)
1. **Lean to Ref B overall:** pacing, jump cuts, overlays, sound effects, energy, voice-only audio.
2. **Captions: Ref A's font as the base, Ref B's switch-ups on top.** The base is white, heavy, rounded geometric sans in normal case. Emphasis words switch both font and colour the way B does (yellow bold serif, pink rounded bold, pink italic serif for numbers, plus A's cream serif italic), rotating so two accents in a row never look the same. A few punchy interjections ("okay", "duh", "so") switch to condensed caps.
3. **Punch-ins: emulate B's framing changes, but naturally and without overdoing it.** Subtle digital zooms of 100/108/114% that change only on a cut, never on very short clips, and keep the face in frame.
4. **Pace: tight cuts first, and a slight speed-up only if it needs it** (1.05–1.10×, never more). Probably a bit of both in the reference.
5. **Sound effects: yes, B-style**, wherever they fit naturally (pops on accent words and pop-ups, quick swooshes on overlays and the odd cut). They should never be on every word.
6. **Caption animation: B-style.** Words hard-cut on, synced to speech. The flair comes from the font/colour switches, stacks that build and cascading pop-ups, not from bouncy text.
7. **I edit in CapCut.** The scripts are for prep, previews and QA; the final assembly happens in CapCut (section 10).

Items still marked **(?)** are unconfirmed. Correct them in place.

---

## 1. Format and framing
- 9:16 vertical, deliver 1080x1920, 30 fps (CapCut export: 1080p, 30 fps).
- One camera, one setup, filmed at home. Subject centred, framed from the chest up (B) to the waist up (A). Busy, colourful or warm-lit background.
- **Punch-ins (my default):** the zoom changes only on a jump cut and cycles 100% → 108% → 100% → 114%. Clips shorter than ~1 s keep the previous zoom, so there's no flicker. The crop is biased upward so the face stays in the upper third. This is `tighten_gaps.py --zooms 1,1.08,1,1.14 --min-zoom-span 1.0`. Use `--zooms 1,1.06` for a calmer video, or `--zooms 1` to turn it off.
- In B the framing visibly shifts between cuts (e.g. 0:21.9→0:22.1, 0:34.3→0:34.5). **(?)** Those may be separate takes rather than digital zooms; either way the look is "a slightly different frame after each cut".
- No slow push-ins, Ken Burns moves, shake, whip pans or spins.

## 2. Hook (first 0–3 s)
- **Speech starts at frame 0.** No intro, logo or breath.
- Line 1 is the whole pitch: a result plus surprise (B: "I've gained a thousand followers in the last three weeks, which is actually insane.") or a pain plus promise (A).
- **Title/series card at the top from frame 0**, separate from the captions. B: pink script "*the final cut*" plus "ep.1 – beginners guide" plus a little sticker, held until the series intro (~14 s). It re-animates (sparkle) when the series is named.
- **Social proof by ~5 s:** in B, real comment screenshots cascade in one after another (about every 0.1–0.2 s, at alternating left/right positions, from 5.3 to 6.0 s), each with a click/pop sound.
- Name the format or series by ~14 s.

## 3. Pacing and cuts
| | Ref A | Ref B (default) |
|---|---|---|
| Speech rate | ~247 wpm | ~275 wpm |
| Pauses | max 0.38 s | mostly removed; a few ~1 s beats after jokes |
| Cuts on the talking head | almost none | ~21/min, median shot **2.6 s** |
| Any visual change | every 4–6 s | every 2–3 s |

- Cut every pause > ~0.15 s (`--max-gap 0.15`). Remove breaths, "um"s and retakes.
- Keep a short beat (up to ~0.6 s, `--keep-beat`) after a line ending in "?" or "!", so asides like "Duh, right?" land.
- Then check the speech rate with `transcribe.py`. If it is under ~250 wpm after cutting, add `--speed 1.05` (or 1.08–1.10 at most).

## 4. Captions (my hybrid)
- **One word at a time**, hard cut-on at the word's start, held until the next word (or ≤0.6 s into a pause).
- **Position:** centre, about **64%** of frame height (between A's 60% and B's 67%). Chest level, clear of the TikTok/Reels UI at the bottom and right.
- **No box**, soft drop shadow, no outline.
- **Base:** white, heavy geometric sans, normal case, ~8% of frame height. A's base looked **(?)** Poppins ExtraBold–like; the script currently uses **Inter Bold** as a stand-in (downloaded). Swap in Anton/Oswald if you want B's condensed caps as the base instead.
- **Emphasis (~1 word in 10–12):** keywords, numbers, emotional words, punchlines. Always lowercase. Each new emphasis rotates to a different look:

| Look | Colour | Look-alike font (in `assets/fonts`) | Seen in |
|---|---|---|---|
| Yellow serif | **(?)** ~#E8C77A | **Fraunces Bold** | B: "followers", "three weeks", "insane", "CapCut" |
| Pink rounded | **(?)** ~#F6C1DC | **Inter Bold** | B: "so", "micro", "put together" (also used for stacks) |
| Cream italic | #F4E17D (sampled) | **Instrument Serif Italic** | A: "*interesting.*", "*reason*" |
| Pink italic (numbers) | **(?)** ~#F8D4F0 | **Fraunces Bold Italic** | B: "*1,000*" |
| Caps (interjections) | white | **Anton** (alt: **Oswald Bold**) | B: "OKAY", "DUH", "SO" at the start of a sentence |
| Title/series card | pink | **Instrument Serif Italic** | B: "*the final cut*" |

All fonts are look-alikes to test, not confirmed matches.

- **Multi-word emphasis keeps one look** ("three weeks" both yellow).
- **Repeated words stack:** "micro, micro, micro creator" builds one line per word above the face (~22% height) and clears together. This is automatic in `make_captions.py`.
- **Two-line combos** for key phrases (B: pink "it's" over yellow "no. 1"). Do these by hand in CapCut.
- Script: `make_captions.py cut.json cut.ass --cues cut.cues.csv --emph "three weeks" insane --auto-emph`. `--auto-emph` adds numbers and strong end-of-sentence words, capped at ~1 per 8–10 words. Hand-pick the rest with `--emph`. `--preset clean`/`loud` give pure A or B.

## 5. Overlays, B-roll and graphics (B-style by default)
- B-roll is **literal and timed to the exact word**: it appears when the thing is said and is gone after the phrase (1.5–3 s; screen recordings 2–5 s).
- **Floating overlays:** screenshots or screen recordings at ~60–75% width, rounded corners, centre or top, with **hand-drawn white arrows** pointing at the thing. They pop in (with a swoosh or pop) and hard-cut out.
- **Comment/social-proof cascades:** several screenshots, each popping in 0.1–0.2 s after the last, at offset positions, each with a click.
- **Pink text callouts** for asides ("how are people changing their text to different *fonts*???").
- **Sign-off sticker/emoji** at the end ("BYE BADDIES 💘", pink) with a pop.
- Borrow from A sparingly: a top-of-frame title card, or a full-screen yellow "step N" card if a video is a numbered framework.
- **Transitions: hard cuts.** No glitch or spin transitions.

## 6. Sound effects (B-style, where they fit)
Detected in B's audio (spectrogram), **medium confidence**:
- **Clicks/pops** on each comment pop-up in the hook cascade (~5.9–6.4 s)
- **Quick airy swooshes** on overlays and cut clusters (~46.8 s, ~93.0 s, ~101.1 s)
- **A pop** on the sign-off (~163 s)
- No music bed. The tonal sound at the very end is TikTok's outro (not part of the edit).

**My placement rules** (`add_sfx.py` follows them automatically):
| Event | Sound | Rule |
|---|---|---|
| Emphasis caption | soft pop, alternating low/high | at most **one every ~2 s**; skip if another SFX is near |
| Stacked words | high pop per word as it builds | always |
| Pop-up / comment cascade | click per item | manual cue |
| Overlay / screen recording enters | swoosh | manual cue |
| Cut with a zoom change | light swipe | at most one every ~10 s |
| Reveal ("number one", a result) | ding | manual cue, rare |
| Sign-off sticker | pop | manual cue |
| Interjection caps word, base words | nothing | — |

- **Levels:** SFX sit **~12–16 dB under the voice** (`--sfx-db -14`). They should be felt, not noticed. They stay short (<0.35 s), and each sound matches its animation length. The creator says in B: "you don't want your sound being longer than the animation or the animation being longer than the sound."
- The kit is in **`assets/sfx/`**: pop, pop_hi, click, typing, typing_short, swoosh, swipe, ding. `make_sfx.py` synthesises them from scratch, so they're original and free to use anywhere. Typing works under on-screen text that types out, or a screen-recording of typing. CapCut's library equivalents work just as well: search "pop", "bubble", "click", "typing", "swoosh", "ding".

## 7. Audio finish
- **Voice only, no music bed** (B). High-pass at 80 Hz, gentle compression, normalised to **-14 LUFS / -1 dBTP**, then add SFX on top (limited).
- For reference, A was -13.9 LUFS with a music bed ~6 dB under the voice. B's file was -27 LUFS (too quiet, so always normalise).
- `finish_audio.sh` (voice only by default; the music-bed option exists for A-style videos).

## 8. Structure and ending
1. Hook line plus title card (0–3 s)
2. Social proof or credibility (3–8 s)
3. Name the series/format (by ~14 s)
4. Points/steps, each opened with "Okay, this one…" plus a jump cut (B) or a step card (A)
5. CTA: **"follow along"** plus where you are on your journey ("just the tip of the iceberg"). Add "save this / send it to a friend who…" when the video is useful.
6. **Signature sign-off** with a sticker and pop (B: "Bye, baddies 💘")
- Don't recreate the TikTok watermark end card (last ~3 s of both references).

## 9. Assets and tools in this repo
| Path | What | Licence |
|---|---|---|
| `assets/fonts/` | Anton, Oswald (variable + Bold), Inter (variable + Bold, Black), Fraunces (variable + Bold, Bold Italic, Black), Instrument Serif (Regular, Italic), Caveat (variable + Bold, handwritten) | SIL OFL 1.1 (licence files alongside); free for video, commercial use included |
| `assets/graphics/` | hand-drawn white arrows ×6, sparkles (white, pink, outline), pink camera sticker; SVG + transparent PNG | arrows/sparkles: original (made by `remotion/scripts/make_graphics.mjs`); camera + outline sparkles: Lucide icons, ISC (licence included) |
| `assets/sfx/` | pop, pop_hi, click, typing, typing_short, swoosh, swipe, ding, shutter, shutter_b, sparkle, chime, impact_soft, impact_deep, boing, swish_back, swish_fwd, whoosh_soft, scribble, thud (48 kHz WAV) | original, synthesised by `make_sfx.py` |
| `remotion/` | Remotion 4.0.542 project (React) for animated overlays/captions; `StyleTest` composition shows the fonts, graphics and SFX | Remotion is free for individuals and companies of ≤3 people; larger companies need a paid licence |

- Install the fonts on your computer to use them in CapCut: double-click each `.ttf` (use the static Bold files, not the `-VF` variable ones), or use CapCut's own font import if available.
- Remotion: `cd remotion && npm ci`, then `npx remotion studio src/index.jsx` to preview, or render with `npx remotion render src/index.jsx StyleTest out/test.mp4`. In this cloud container add `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`. Assets are served from `../assets` (`staticFile("graphics/arrow_loop.png")`).
- Regenerate graphics with `node remotion/scripts/make_graphics.mjs` (run from `remotion/`), and sounds with `python3 .claude/skills/my-edit-style/scripts/make_sfx.py assets/sfx`.

## 10. Workflow
Dependencies: FFmpeg, `pip install faster-whisper numpy pillow`, Node.js 18+ for Remotion. The Whisper "small" model downloads from huggingface.co on first use (set `HF_HUB_DISABLE_XET=1` if downloads fail).

```bash
S=.claude/skills/my-edit-style/scripts
python3 $S/transcribe.py raw.mp4 raw                          # word timings, wpm, pauses (+ raw.srt)
python3 $S/tighten_gaps.py raw.mp4 raw.json cut.mp4           # jump cuts + natural punch-ins [--speed 1.05]
python3 $S/transcribe.py cut.mp4 cut                          # re-time words on the cut (cut.srt for CapCut)
python3 $S/make_captions.py cut.json cut.ass --cues cut.cues.csv --auto-emph --emph "three weeks" insane
ffmpeg -i cut.mp4 -vf "ass=cut.ass:fontsdir=assets/fonts" -c:a copy capt.mp4
bash   $S/finish_audio.sh capt.mp4 fin.mp4                    # voice-only, -14 LUFS
python3 $S/add_sfx.py fin.mp4 final.mp4 --kit assets/sfx --cues cut.cues.csv --cuts cut.mp4.cuts.json [--manual extra.csv]
# QA
python3 $S/detect_cuts.py final.mp4                           # cuts/min, shot lengths
python3 $S/contact_sheet.py final.mp4 sheets --every 1        # eyeball captions/framing
python3 $S/audio_profile.py final.mp4 --transcript cut.json   # LUFS, pauses
```
`add_sfx.py --dry-run` prints the SFX plan without rendering. A manual cue CSV is `time,kind` lines, e.g. `5.4,click` or `52.0,swoosh`.

**In CapCut** (my actual editor):
1. Either import `cut.mp4` (already jump-cut and zoomed) or cut in CapCut: split at pauses, and on every other clip set Scale to 108–114% (biased up towards the face).
2. Captions: Text → Auto captions, then correct the words. Set the base style (white heavy rounded sans, no box, soft shadow, about 64% height). `cut.srt` can also be imported as local captions.
3. Emphasis: open `cut.cues.csv` (time, word, style) as a checklist. For each accent, select that word, change font and colour, and **turn OFF "Apply to all main captions"** first, or every caption changes. (This tip is from Ref B itself.)
4. Animations: leave caption "In" animations off (hard cut-on). Build stacks by duplicating the text layer one word at a time. Pop-ups and overlays use a quick "Pop"/"Zoom in" entrance.
5. SFX: drag `assets/sfx/*.wav` (or library pops/swooshes) to the cue times. Match each sound's length to its animation's length (CapCut shows both), and keep them ~12–16 dB under the voice.
6. Export at 1080p, 30 fps. Check loudness: aim for ~-14 LUFS (or use `finish_audio.sh` on the export).

### Full edits with Remotion (`TalkingEdit`)
`remotion/src/TalkingEdit.jsx` renders a whole edit from one props JSON over a pre-cut base
video. It has these layers:
- word captions in Anton caps, with pink Inter and pale-yellow Fraunces accents
- the title card (Instrument Serif Italic, with sparkles and the camera sticker)
- pop-up tiles (images or muted looping videos with a spring pop)
- full-screen inserts
- call-outs with hand-drawn arrows
- SFX cues

See `examples/cringe-predictions/` for the scripts that build the base video and the props,
and for the lessons learned: frame-exact trims, mapping word timings through the cut
timeline, and moving captions off important parts of inserted assets.

### Revision 2 learnings (what I asked for and liked)
- **Title:** chunky editorial type, not cursive. Small pink Inter Black ("can we ★"), a huge cream Fraunces Black word *behind* me ("predict", using a subject cutout from `segment_subject.py`: MODNet, Apache-2.0), and the rest in front ("our own" / big yellow "cringe?"). Each line has its own entrance (drop / rise / slide / slam), with a soft swoosh, impact and sparkle.
- **Captions:** condensed white Anton stays the default. Selected phrases become **blocks**: stacked lines, mixed sizes and fonts, slight rotation, handwritten Caveat words, rough.js underlines, circles and arrows, per-word entrances. Use them where they add meaning or a joke, not everywhere.
- **Face-aware placement:** `track_face.py`. Each caption's top clears the chin by ~3% of the frame height (default y 0.62, never below 0.80). Sections where the face is close get a lower base (0.68).
- **Camera:** purposeful animated zooms about the face: a snap punch-in on an emphasised word ("hate", "change" up to 1.3×), a step-in on "right now", a slow push to accentuate a lean-in, a gentle push on the ending. Flatten any fixed zoom under an animated move.
- **Sound:** vary it. Shutters for photo entrances, sparkles and chimes for "slay" and reveal words, soft or deep impacts for punch-ins, a matched swish pair for direction changes, a boing for comedic beats, a scribble for drawn annotations. Volumes 0.1–0.35, SFX never louder than the voice. Trim tails (`dur`) so nothing bleeds into a protected section.
- **Progressive jump zooms** (liked): three instant, cumulative punch-ins on consecutive words (1.14 → 1.28 → 1.44, about the face), a short `thud` on each, reset at the next clip. Lower the caption under them if the zoomed face would reach it.
- **Captions above the head** (when asked, or when the framing leaves empty space above): measure the hair top from the subject matte every 0.5s and keep each caption's bottom 2% above it, accounting for any active zoom. Centre around y 0.24, never above 0.13 (top UI).
- **Weaving titles:** per-letter layers (front/behind) in tall Anton capitals, stretched with scaleY. Put the word where the subject only cuts off the bottom ~25% of the "behind" letters, or the word becomes unreadable (a close-up head hides whole letters). Measure the hairline per letter column first.
- **Loudness:** gain depends on the source. Always measure the final render and bring it to -14 LUFS (a final volume and limiter pass is fine).
- **Product / "luxury" videos (restrained mode):** B-roll first while the narration runs continuously; clean hard cuts; no camera moves; the title in one font with only a fade; ivory + gold palette; emphasis words about 1 in 25; only real sounds from the footage (taps, sprays). Sync product actions to measured word onsets, not the transcript's timestamps. Put a soft dark gradient under captions on bright B-roll. See `examples/she-smells-me/`.
- **Restrained-mode feedback (perfume v2, what I actually want):**
  - **One elegant font for everything** (title and captions: Instrument Serif caps, ivory). Switching fonts on emphasis words looks cheap in this mode. Emphasise only a genuine punchline number (e.g. "18") with soft gold in the same font.
  - **Title fills the screen:** each line sized to the full width, stacked from the top down to about 76% height (above TikTok's caption area). No speaking captions under it; it disappears when the hook ends.
  - **B-roll follows the words, not just the first mention:** a product montage holds on each action (freeze the last frame) until the next spoken cue, and lasts the whole passage about it. Each action lands on its own phrase ("the one I'm currently using" = bottle 4; "the emergency supply" = the box).
  - **Never freeze-frame B-roll to fill time.** Ask for (or use) the raw, uncut takes and let real footage play: resting shots between actions, cutting away while a hand is still on the product.
  - **Land the joke's B-roll early:** be on it before the setup line ("I literally loved it to the point of…"), not on the punch word.
  - **Product name and price** appear in simple text in the same font when the product is first shown, with a soft top gradient for legibility.
- **Per-take gain:** measure each raw take and set its own gain to about -14 LUFS before mixing.
- **Sparkle sound: at most 2 per video,** and only where a sparkle graphic is on screen. Repeated glitter reads as overused.
- **Outfit clips stay minimal:** no annotations over a full-screen outfit; let the outfit speak.
- **Photo sequences:** identical intervals between entrances (0.42s worked), each with a shutter.
- **Keep untouched sections untouched** (e.g. the "TAKE IT OFF" clip). Verify by diffing frames and audio against the previous render.
- **Readability:** accent words stay on screen at least 0.4s; a word that straddles a cut can vanish (e.g. "conclusion"), so hold it in a block.

**QA checklist:** first word at 0.0 s · title card from frame 0 · a cut, punch or overlay at least every ~3 s · no pause > ~1 s except deliberate beats · base captions in the A-style font at ~64%, accents ~1 in 10, no two accents in a row with the same look · SFX on accents at most every ~2 s, nothing louder than the voice · voice-only at ~-14 LUFS · ends with follow CTA plus sign-off.

## Open questions (please correct)
1. Do the look-alike fonts read right once you test them? Should the base stay an A-style heavy sans (Inter Bold for now; A looked Poppins-like), or become Anton/Oswald? Exact hex colours are still guesses.
2. Your own sign-off line and sticker (B's is "Bye, baddies 💘"; you'll want your own).
3. Do you have a recurring series title/card, like B's "the final cut"?

## Camera pans and punch sfx (dress code part 2)
- Camera moves accept `ox2` (and `ox`): with constant zoom, the scale origin slides from `ox` to `ox2`, giving a sideways pan (used for frantic "where's my bag?" left/right/left/right).
- `scripts/make_punch.py OUT.wav` makes a loud exaggerated punch (assets/sfx/punch.wav); place it frame-exact on hand-hits-lens.
- Hard cut to a side-eye close-up = one `snap` move at 1.9x with no easing back until the next line.

## Photo cards (dress code part 3)
- decor `{type:"photo", src, x, y, h, appear, end}`: rounded ivory-bordered reference photo, fixed height, optional `w`+`pos` (object-fit cover crop so every photo in a section has the same size), fades in/out. Used in the empty space under the captions (y≈0.75, h≈0.165). Outfit/jewelry photos swap one at a time on each spoken colour/item; hair and sunglasses go up as side-by-side pairs and stay through the segment's first point.

## Scrap cards: comment piles, highlighted comment, photo with slow zoom (cringe part two)
- decor `{type:"scrap", src, x, y, w, rot, appear, end, out, glow, kb, kbOrigin, aspect}`: centred, tilted card that springs in and exits quickly. A chaotic comment pile = ~14 scraps with random cells/tilt/size (repeat the few real comments), one pop sfx each, all ending together right after the line. A highlighted comment = one bigger card with `glow` (gold ring). `kb` = slow in-frame zoom (Ken Burns) for a photo covering the face.
- Crop only other people's comments from screenshots; leave out the creator's own replies and replies addressed to her.

## Color: keep the original look (HLG iPhone footage)
iPhone .mov clips are often HLG / Dolby Vision (bt2020nc, arib-std-b67). Remotion's default output is untagged full-range, which looks brighter/warmer. Fix: tonemap the HLG base to bt709 first (zscale tin=arib-std-b67 ... tonemap=mobius:desat=0 ... p=bt709, see examples/cringe-part-two/base_sdr.sh), build base at low CRF, then render with `--color-space=bt709 --crf=16`. Verify with signalstats (YAVG/UAVG/VAVG) against the base. Clips already bt709 need no tonemap. Never alter the user's footage coloring.

## Joins and loudness
Build audio per segment with 12 ms fade-in/out at every join (clicks), and trim partial-word fragments off a clip's tail (cut video and audio together, then shift later timings). Loudness chain: highpass 70, acompressor, +gain to about -11 LUFS, then alimiter limit=0.84 so peaks stay clear of 0 dBFS after AAC. Measure peaks on the stereo file; an `-ac 1` downmix reads about 3 dB high.
A word can be split across two clips (e.g. "tren|ends"): check each join's tail and head with a short-window envelope (low band + >4 kHz for "s") and trim the duplicated sound off the second clip.

## Explainer cards (mealflow, swap)
`type:"mealflow"` (x,y,w,h, appear,end, s1,s2,s3,s4, meals[], groceries[], extra[]): compact ivory card under the captions, 3 numbered stages; chips pop in sync with the words; stage 3 shows the requested meals in gray, a green "+", then the extra meals in green.
`type:"swap"` (x,y,w,tile, appear,end, t2,t3, dish/dishLabel, from/fromLabel, to/toLabel): dish tile, then the ingredient that gets crossed out (red slash + strikethrough label), arrow, and the replacement with a green ring. See examples/grocery-app/build_props.py.
Before/after photo pairs: crop each set to the same 4:5 frame (waist to below the hem), sit side by side under the captions (y≈0.745, h≈0.19), never above the chin.
TikTok safe area for overlays: keep visuals above y≈0.82 (bottom caption/comment area) and left of x≈0.84 (profile/like/comment rail). If the face sits low, reframe from the 4K source with a bottom-anchored crop (e.g. crop=1800:3200:180:640 → 1080x1920) so the chin lands ≈0.55–0.61, then captions ≈0.62 and visuals 0.67–0.82. The user found boxed cards dated: use floating visuals (ivory serif labels, frosted-glass pills, floating photo tiles), no container box.
Visuals must be big enough to read without squinting and centred on the caption axis (x=0.5): photos h≈0.205, chips 37–42px, tiles ≈0.19 of width. To make room inside the safe area, punch in anchored at the bottom (camera oy=1.0, z≈1.15–1.2) while a visual is up, with the caption pinned just above it (top≈0.55). Build the base at 1440x2560 so the punch-ins stay sharp. Reveal multi-step visuals quickly (whole swap within ~1s).

### Stacked punch-ins (from grocery app 3)
- When asked, stack two snaps: e.g. "I'm a tough cookie" at 1.18, then an even closer 1.34 on "I promise", then snap back to 1.0 on the next sentence.
- Clip joins: test several cut frames by transcribing a short window across the join; one or two frames can add a phantom word ("friends and *their* family"). Trimming 4 frames off the second clip's head fixed it.
- Give each meal-flow stage at least ~1 s on screen; extend the card into the next sentence if the last stage starts late.
- Time a short-phrase punch ("I promise") from the waveform, not whisper: whisper put "I" at zero length and late. Snap exactly on the first syllable, centre it on the face (oy ≈ face centre), and drop back to 1.0 as the next line starts, so it never lingers on a look-away.

### Opening preview montage (from "everything I almost did today")
- For b-roll/voiceover videos: replace the opening line's footage with a rapid preview of shots from later in the video, in story order, 4-6 frames each (~0.13-0.2s), ending exactly on the next section's first frame. Skip placeholder-only shots unless there aren't enough clips.
- Camera-shutter SFX on every montage cut (alternate shutter / shutter_b, volume ~0.42), then re-limit the final mix (alimiter 0.86) since the shutters stack on the voice.
- Find the true scene cut frame by frame (mean luma), not from scene-detect timestamps; they can be one frame off.
- Captions on b-roll: centred at y 0.6, size 62.
- iPhone takes split from one long recording can OVERLAP (the next take starts ~0.06-0.1 s before the previous one ends). Cross-correlate the next take's first 50 ms against the previous take's tail to find the offset, then cut in a gap between words so nothing repeats (a doubled "em-" in "emphasize" was audible).

### Dress code 4 (charity auction): quiet source, keep desk sounds
- Raw takes at -27 LUFS: gentle spectral gate first (examples/dress-code-4/denoise.py hp.wav out.wav -14 2.0: learns room tone from the quietest 2% of frames, max -14 dB, only on bins near the noise level) so pen/notebook sounds and the voice stay within 0.1 dB. Then the usual compressor + gain + alimiter.
- Re-limit the final render's audio (alimiter 0.8 at 192 kHz) if the encoded true peak goes over 0 dBFS; that reads as crackle/static.
- Download page cap: 256 MB per version of base64 text. For long videos, encode the original at crf 22 so both copies fit.

### Dress code 5 (birthday roster): camera menu for dress codes
- When asked "what camera work would you do", offer a numbered table tied to punchlines: punch on "Let's go", slow pushes on deadpan lines, stacked punches on lists (names/times), left/right pan (`ox`→`ox2` at constant 1.15) on "from the left… from the right", escalating punches on repeated words ("keep going" x3: 1.12/1.21/1.30), closing punch on "dress accordingly". Accepted as a whole set.
- 1440x2560 source: build the base at native 1440 and keep zooms ≤1.3.
- Face chin tracking: use a rolling median (±12 frames) to drop bad detections before placing captions.
- `find()` strips punctuation, so repeated phrases match the first occurrence; index from the earlier match (e.g. +2) for the second.

### Dress code 6 (yacht, French phrases)
- Foreign phrases are one caption block (gold), not word by word. It runs exactly while the phrase is spoken. Never hold it longer: the user saw lingering captions as out of sync.
- A translation is italic ivory, size 78 with `noFit`, 0.05 below the phrase, shown only while the phrase is on screen.
- Some phrases get no translation on purpose: one the speaker translates out loud (spoiling the punchline), or nonsense that is the joke ("Je ne sais pas… baguette"). Other French phrases show in French only. The speaker's own spoken translation is captioned in quotes ("“I am a woman”").
- Whisper mangles French ("stay slavie" for C'est la vie, "fais chic" for Très chic, "big it" for baguette), and its word times can be 0.3–0.6 s off around mangled words. Spreading the approved words across the gap also puts them over pauses. Captions then lag the voice.

### Caption timing: forced alignment (always for mixed-language videos, ideally for all)
- `python3 scripts/align_words.py c2.wav <mms dir>`: CTC forced alignment of the approved `lines.json` text against the voice, using the multilingual MMS aligner (onnx-community/mms-300m-1130-forced-aligner-ONNX, model_int8.onnx 317 MB, plus vocab.json; onnxruntime, no torch). It writes `base_aligned.json` in the Whisper format with every approved word at its real time. Feed that to build_props as the word source.
- Check that no caption ends after the next spoken word starts, apart from merged two-word pairs. Captions linger at most 0.3 s into a pause.

### Simple style (grocery app leftovers): when asked for "simple" or small subtitles
- Subtitles: white TikTok Sans 600 at a **fixed 50 px** on 1080×1920, sentence case, punctuation kept. Chunks of 1–3 words (≤18 characters, break after punctuation), with a faint shadow only. They sit at chest height, y 0.745, matching the user's TikTok reference (lowercase letters about 26 px tall). Pass `fixed: True, noFit: True`. Without `fixed`, the caption renderer swaps in the style's 175 px and auto-fits, which made short words look big ("even when you try to make it small, you make it kind of big").
- On-screen text: cream yellow #F2E3A6 in Josefin Sans 600 with a soft dark glow. The hook title is BIG and fills the width while it is up: three lines at about 108/124/96 px, y 0.115–0.25 over the hair, kept clear of the frame edges. Small labels are 42–50 px. No "comment or message me" line at the end.
- Explaining how the app works: no specific meals or real groceries, because they flash by too fast to read. Use the `leftovers` decor: cream outline drawings of three plates ("Meals"), then milk, bread, an apple and a bag ("Groceries"), then the groceries drain to half and an arrow draws to two new plates ("Leftovers become more meals"). Each step is timed to its word.
- Fonts: assets/fonts/TikTokSans-VF.woff2 and JosefinSans-VF.woff2 (Google Fonts, OFL), registered in fonts.js.
- Loudness on this mic plateaued at about −10 LUFS with a second `acompressor` (−20 dB, ratio 2.5) before the limiter. Don't push past that point.

### Dress code 7 (collecting your belongings)
- When a split recording seems to be missing words, check the source clip first. The user's first upload was missing "if he asks" (an export issue). The re-sent pair was the same recording with it intact. Re-join, and re-time the caption page with the aligner on the approved text, keeping the user's ticks and edits.
- Overlap search: always use **normalized** cross-correlation (divide by the window energy). Plain argmax once picked a wrong offset 1.7 s early. Then verify the overlap is sample-identical (max diff 0).
- Accents: gold on section words (jewelry, outfit, two bags, hair, phone, perfume, departure); soft red on two punchlines. Use `ACC[(line, word)]`, and don't merge captions of different colours.
- Loudness needed a second `acompressor` (−20 dB, ratio 2.5) and +16.5 dB to reach −9.7 LUFS.

### Dress code 8 (Santa on Christmas Eve) — notes from the user
- **Precise zooms (important):** a zoom may only cover the words of its own line. Release it with a hard cut right where the line's last word stops in the audio (energy-based end, +0.08 s, never later than 0.05 s before the next word). Never let a zoom run into the start of the next line. If the next line has its own zoom, hand over directly at its first word: no 1-2 frame flash at 1.0. See `rel()` / `voice_end()` in `examples/dress-code-8/build_props.py`.
- **Title release on a reaction:** when the hook ends on an expression (here "he's actually your type" with the pen in her teeth), clear the title as soon as the last word stops (fade ~0.08 s) so the face shows alone for a beat before the next line.
- **Word-by-word punches** on descriptive lists when asked ("soft / voluminous / curls"): step the zoom up on each word (1.08 → 1.15 → 1.22), released at the line end.
- **Background noise: leave it alone.** The user rejected noise reduction on this video ("sounds like a freaking ocean"): the -24 dB spectral gate made the fan hiss swirl. Do NOT run denoise.py for car-fan/hum noise; use highpass=f=70 then the compressors only (+15.5 dB final gain → −9.3 LUFS). Only denoise if the user explicitly asks, and then at most the gentle -14 setting, and say so.
- Bright sunlit footage encodes heavy: for a 60 s video use original crf 22 and iPad x265 crf 24 to stay under the page size limit.
