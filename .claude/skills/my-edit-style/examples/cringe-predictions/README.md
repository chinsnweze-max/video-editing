# Example: "Can we predict our own cringe?" (Nov 2026)

The first full edit made with this skill. Media files are not committed. These scripts
are a template for the next video; copy them and change the phrase anchors.

1. `spans.py`: pause detection from audio energy. Use it when Whisper's word timestamps run
   straight through pauses (they did here).
2. `build_base.py`: cuts the talking parts. It adds the punch-in zoom cycle at sentence
   breaks, inserts a clip that keeps its own audio (the joke clip) and pauses the narration,
   and normalises loudness. **All cuts are frame-exact** (`fps` then `trim=start_frame/end_frame`).
   Time-based trims on phone footage drifted video against audio by up to 0.2s. Writes
   `timeline.json`.
3. `build_props.py`: maps per-part word timings through `timeline.json`. Don't re-transcribe
   the cut video: that changes the wording and timing. It then applies Whisper corrections,
   picks the accent words, places captions, grid tiles, inserts, call-outs and SFX, and writes
   the props JSON for the Remotion `TalkingEdit` composition.
4. Render:
   `npx remotion render src/index.jsx TalkingEdit out.mp4 --props=edit.json --public-dir=<dir with media/, fonts/, graphics/, sfx/>`
   (add `--browser-executable=…chrome-headless-shell` in the cloud container).

Layout decisions that worked: a 2x2 grid with a clear horizontal band for captions (scale
0.62), so no tile's face or outfit is covered. Captions move to y=0.24 over full-screen
outfit clips, so the shorts and boots stay visible. Talking captions are clipped at the
start of an inserted clip.
