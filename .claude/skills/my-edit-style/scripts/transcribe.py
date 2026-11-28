#!/usr/bin/env python3
"""Transcribe a video with word-level timestamps (faster-whisper).

Usage: python3 transcribe.py VIDEO OUT_PREFIX [--model small]
Writes OUT_PREFIX.json (segments + words), OUT_PREFIX.srt, and prints
speech-rate stats (words/min, gaps between segments).
Requires: pip install faster-whisper (model download needs huggingface.co + its CDN;
set HF_HUB_DISABLE_XET=1 if the xet CAS host is blocked)
"""
import argparse, json, statistics, subprocess
import numpy as np
from faster_whisper import WhisperModel

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--model", default="small")
ap.add_argument("--no-vad", action="store_true", help="keep quiet/short speech (e.g. background voices)")
a = ap.parse_args()

model = WhisperModel(a.model, device="cpu", compute_type="int8")
# decode with ffmpeg ourselves (avoids PyAV version issues)
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000",
                      "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, info = model.transcribe(audio, word_timestamps=True, vad_filter=not a.no_vad)
out = {"language": info.language, "duration": info.duration, "segments": []}
words = []
for s in segs:
    w = [{"start": x.start, "end": x.end, "word": x.word} for x in (s.words or [])]
    words += w
    out["segments"].append({"start": s.start, "end": s.end, "text": s.text.strip(), "words": w})
json.dump(out, open(a.out + ".json", "w"), indent=1)
with open(a.out + ".srt", "w") as f:
    for i, s in enumerate(out["segments"], 1):
        f.write(f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text']}\n\n")

if words:
    span = words[-1]["end"] - words[0]["start"]
    gaps = [b["start"] - a_["end"] for a_, b in zip(words, words[1:])]
    print(f"language={info.language} words={len(words)} first_word_at={words[0]['start']:.2f}s")
    print(f"speech_rate={len(words)/span*60:.0f} wpm")
    print(f"median_gap={statistics.median(gaps):.3f}s  gaps>0.5s={sum(g>0.5 for g in gaps)}  max_gap={max(gaps):.2f}s")
