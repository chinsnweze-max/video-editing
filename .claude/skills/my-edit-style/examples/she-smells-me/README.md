# Example: "She Smells Me" perfume recommendation (Nov 2026)
The restrained, editorial variant: B-roll first, narration continuous.
- Palette: ivory captions (Anton, 140px, soft warm shadow), gold serif emphasis used 5 times
  (Instrument Serif italic over the talking head; heavier Fraunces italic over bright B-roll).
- Title "SHE SMELLS ME." in one font (Instrument Serif caps, cream, 330px) over the face,
  with only a fade-in.
- `make_broll.py` cuts a single B-roll reel into insert clips timed to words. Bottle placements
  start on measured word onsets ("one / two / three / bottles"). Slow-mo uses minterpolate only
  where footage is short (0.75x, 0.93x). The last sub-shot is padded one frame so no talking-head
  frame flashes.
- Inserts get a soft bottom gradient (`shade`) so captions read on light marble and mist.
- Sound: only the real bottle tap and the real spray, both lifted from the B-roll's own audio.
- Per-take gain (each take measured to -14 LUFS) because the takes differ by about 4 dB.
