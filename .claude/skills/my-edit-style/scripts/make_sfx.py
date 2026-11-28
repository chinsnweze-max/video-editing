#!/usr/bin/env python3
"""Synthesise a small, original SFX kit modelled on what Ref B uses (short pops/clicks
on caption + pop-up entrances, quick airy swooshes on overlays and cuts, a ding for reveals).
Nothing is sampled, so the files are free to use anywhere.

Usage: python3 make_sfx.py OUTDIR
Writes pop.wav, pop_hi.wav, click.wav, typing.wav (~1.6 s of keystrokes, trim to taste),
typing_short.wav (0.5 s), swoosh.wav, swipe.wav, ding.wav (48 kHz mono).
In CapCut you can use these (Audio > Extracted/Import) or its library equivalents:
search "pop", "bubble pop", "click", "typing"/"keyboard", "swoosh"/"whoosh", "ding".
"""
import os, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)
def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / max(attack, 1e-4), 1) * np.exp(-t / decay)
def sweep(f0, f1, dur):
    t = np.arange(int(SR * dur)) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def lowpass_sweep(x, fc):  # one-pole lowpass with a per-sample cutoff
    y, out = 0.0, np.empty_like(x)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    for i, v in enumerate(x):
        y += a[i] * (v - y); out[i] = y
    return out
def save(path, x, peak_db=-3):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    fade = min(len(x), 240); x[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def pop(f0=900, f1=260, dur=0.07):
    s = sweep(f0, f1, dur) * env(int(SR * dur), 0.001, 0.018)
    n = rng.standard_normal(len(s)) * env(len(s), 0.0005, 0.003) * 0.3
    return s + n
def swoosh(dur=0.35, lo=400, hi=7000):
    n = int(SR * dur); t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 1.5                      # swell in and out
    fc = lo + (hi - lo) * np.sin(np.pi * np.clip(t * 1.15, 0, 1))
    x = lowpass_sweep(rng.standard_normal(n), fc) - lowpass_sweep(rng.standard_normal(n), fc * 0.25) * 0.5
    return x * shape
out = sys.argv[1] if len(sys.argv) > 1 else "sfx"
os.makedirs(out, exist_ok=True)
save(f"{out}/pop.wav", pop())
save(f"{out}/pop_hi.wav", pop(1400, 500, 0.05))
c = rng.standard_normal(int(SR * 0.012)) * env(int(SR * 0.012), 0.0003, 0.002)
save(f"{out}/click.wav", c + 0.5 * sweep(2600, 1800, 0.012) * env(len(c), 0.0003, 0.003))
save(f"{out}/swoosh.wav", swoosh(0.35))
save(f"{out}/swipe.wav", swoosh(0.16, 1500, 9000))
def keystroke(bright):
    n = int(SR * 0.035)
    x = rng.standard_normal(n) * env(n, 0.0003, 0.004)                     # key contact
    x += 0.6 * sweep(bright, bright * 0.7, 0.035) * env(n, 0.0003, 0.006)   # plastic tick
    thock = int(SR * 0.012)                                                 # key bottoming out
    x[thock:] += 0.5 * sweep(260, 180, (n - thock) / SR) * env(n - thock, 0.0005, 0.008)
    return x
def typing(dur):
    y = np.zeros(int(SR * dur)); t = 0.02
    while t < dur - 0.05:
        k = keystroke(rng.uniform(1800, 3200)) * rng.uniform(0.55, 1.0)
        i = int(t * SR); y[i:i + len(k)] += k[: len(y) - i]
        t += rng.choice([rng.uniform(0.06, 0.11), rng.uniform(0.14, 0.24)], p=[0.8, 0.2])  # bursts + pauses
    return y
save(f"{out}/typing.wav", typing(1.6), peak_db=-4)
save(f"{out}/typing_short.wav", typing(0.5), peak_db=-4)
t = np.arange(int(SR * 0.7)) / SR
save(f"{out}/ding.wav", (np.sin(2*np.pi*1318*t) + 0.4*np.sin(2*np.pi*2636*t) + 0.15*np.sin(2*np.pi*3954*t))
     * env(len(t), 0.002, 0.18), peak_db=-6)
print(f"SFX kit -> {out}/ (pop, pop_hi, click, typing, typing_short, swoosh, swipe, ding)")
