#!/usr/bin/env python3
"""Profile a video's audio: loudness (EBU R128), silences, and a rough
music-bed check (energy that remains while nobody is speaking).

Usage: python3 audio_profile.py VIDEO [--transcript OUT_PREFIX.json]
With a transcript (from transcribe.py), RMS is measured inside vs outside
speech; a gap-level well above the noise floor suggests a music bed.
"""
import argparse, json, re, subprocess
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--transcript")
a = ap.parse_args()

r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-vn",
    "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = r[r.rfind("Summary:"):]
for k in ["I:", "LRA:", "Peak:"]:
    m = re.search(rf"{k}\s+(-?[\d.]+)", summ)
    if m: print(f"{k[:-1]:5s} {m.group(1)}")

r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-vn",
    "-af", "silencedetect=n=-40dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
sil = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r)]
print(f"silences(<-40dB, >=0.25s): {len(sil)}  total={sum(sil):.1f}s  longest={max(sil, default=0):.2f}s")

# mono 16 kHz PCM for RMS + spectral work
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000",
    "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
sr, hop = 16000, 1600  # 100 ms frames
frames = x[: len(x) // hop * hop].reshape(-1, hop)
rms_db = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-9)
print(f"rms dB: p10={np.percentile(rms_db,10):.1f} median={np.median(rms_db):.1f} p90={np.percentile(rms_db,90):.1f}")

if a.transcript:
    words = [w for s in json.load(open(a.transcript))["segments"] for w in s["words"]]
    speech = np.zeros(len(rms_db), bool)
    for w in words:
        speech[int(w["start"] * 10): int(w["end"] * 10) + 1] = True
    gaps = rms_db[~speech]
    print(f"rms in speech={np.median(rms_db[speech]):.1f}dB  between words={np.median(gaps):.1f}dB "
          f"(between-word floor above ~-50dB hints at music/room tone)")
    # spectral flatness/low-end in gaps: music tends to have sustained bass/tonal peaks
    gap_idx = np.where(~speech)[0]
    if len(gap_idx) > 20:
        seg = np.concatenate([frames[i] for i in gap_idx])
        spec = np.abs(np.fft.rfft(seg[: sr * 10] if len(seg) > sr * 10 else seg))
        f = np.fft.rfftfreq(len(seg[: sr * 10] if len(seg) > sr * 10 else seg), 1 / sr)
        band = lambda lo, hi: spec[(f >= lo) & (f < hi)].mean()
        print(f"gap energy  bass(40-200Hz)={20*np.log10(band(40,200)+1e-9):.1f}  "
              f"mid(200-2k)={20*np.log10(band(200,2000)+1e-9):.1f}  hi(2k-8k)={20*np.log10(band(2000,8000)+1e-9):.1f}")
