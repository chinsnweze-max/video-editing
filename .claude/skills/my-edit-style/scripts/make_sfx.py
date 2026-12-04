#!/usr/bin/env python3
"""Synthesise a small, original SFX kit modelled on what Ref B uses (short pops/clicks
on caption + pop-up entrances, quick airy swooshes on overlays and cuts, a ding for reveals).
Nothing is sampled, so the files are free to use anywhere.

Usage: python3 make_sfx.py OUTDIR
Writes pop.wav, pop_hi.wav, click.wav, typing.wav (~1.6 s of keystrokes, trim to taste),
typing_short.wav (0.5 s), swoosh.wav, swipe.wav, ding.wav, shutter(_b).wav, sparkle.wav, chime.wav,
impact_soft.wav, impact_deep.wav, boing.wav, swish_back.wav + swish_fwd.wav (matched pair),
whoosh_soft.wav (rise), scribble.wav (marker), thud.wav (jump-zoom hit) (48 kHz mono).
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
# ---- expanded kit (v2): shutters, sparkles, chimes, impacts, comedic, matched swishes ----
def noise(n): return rng.standard_normal(n)
def bandnoise(n, lo, hi):
    X = np.fft.rfft(noise(n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n)
def shutter(pitch=1.0):
    n = int(SR * 0.16); y = np.zeros(n)
    for t0, amp, br in [(0.0, 1.0, 3500), (0.075, 0.7, 2600)]:      # curtain open + close clicks
        i = int(t0 * SR); m = int(SR * 0.05)
        c = bandnoise(m, 800 * pitch, 9000) * env(m, 0.0004, 0.006) + 0.5 * sweep(br * pitch, br * 0.6 * pitch, 0.05) * env(m, 0.0004, 0.004)
        y[i:i + m] += amp * c[: n - i]
    y += 0.15 * bandnoise(n, 200, 1200) * env(n, 0.002, 0.03)         # body thunk
    return y
save(f"{out}/shutter.wav", shutter(1.0)); save(f"{out}/shutter_b.wav", shutter(1.12))
def sparkle(dur=0.9, n_pings=9):
    y = np.zeros(int(SR * dur)); t = np.arange(int(SR * 0.35)) / SR
    for k in range(n_pings):
        f0 = rng.uniform(2600, 5200); i = int(rng.uniform(0, dur * 0.55) * SR)
        p = (np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(2 * np.pi * f0 * 2.01 * t)) * env(len(t), 0.001, 0.06) * rng.uniform(0.4, 1)
        y[i:i + len(p)] += p[: len(y) - i]
    return y
save(f"{out}/sparkle.wav", sparkle(), peak_db=-6)
def bell(f0, dur):
    t = np.arange(int(SR * dur)) / SR
    return sum(a * np.sin(2 * np.pi * f0 * r * t) for r, a in [(1, 1), (2.0, 0.35), (3.01, 0.12), (4.2, 0.06)]) * env(len(t), 0.002, dur / 4)
c1, c2 = bell(1046.5, 0.9), bell(1568, 0.9)                           # C6 -> G6, soft two-note chime
ch = np.zeros(int(SR * 1.0)); ch[:len(c1)] += c1; i = int(0.09 * SR); ch[i:i + len(c2)] += c2[: len(ch) - i]
save(f"{out}/chime.wav", ch, peak_db=-6)
def impact(f0, f1, dur, grit):
    n = int(SR * dur)
    return sweep(f0, f1, dur) * env(n, 0.001, dur / 3.5) + grit * bandnoise(n, 60, 2500) * env(n, 0.0005, 0.015)
save(f"{out}/impact_soft.wav", impact(140, 55, 0.35, 0.35), peak_db=-4)
save(f"{out}/impact_deep.wav", impact(95, 38, 0.6, 0.5), peak_db=-3)
t = np.arange(int(SR * 0.45)) / SR
f_boing = 220 + 160 * np.exp(-t * 9) * np.cos(2 * np.pi * 14 * t)        # wobbling spring
save(f"{out}/boing.wav", np.sin(2 * np.pi * np.cumsum(f_boing) / SR) * env(len(t), 0.002, 0.14), peak_db=-6)
base_sw = noise(int(SR * 0.22))
def swish(rising):
    n = len(base_sw); tt = np.linspace(0, 1, n)
    fc = (900 + 6000 * tt) if rising else (6900 - 6000 * tt)
    return lowpass_sweep(base_sw.copy(), fc) * np.sin(np.pi * tt) ** 1.2
save(f"{out}/swish_back.wav", swish(False)); save(f"{out}/swish_fwd.wav", swish(True))
n = int(SR * 0.8); tt = np.linspace(0, 1, n)
save(f"{out}/whoosh_soft.wav", lowpass_sweep(noise(n), 300 + 3500 * tt ** 2) * (tt ** 1.5) * np.exp(-((tt - 0.85) ** 2) * 0), peak_db=-6)
def scribble(dur=0.5):
    n = int(SR * dur); y = bandnoise(n, 1500, 7000)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * np.arange(n) / SR + rng.uniform(0, 6))   # back-and-forth strokes
    return y * am * env(n, 0.01, dur)
save(f"{out}/scribble.wav", scribble(), peak_db=-8)
t = np.arange(int(SR * 0.7)) / SR
save(f"{out}/ding.wav", (np.sin(2*np.pi*1318*t) + 0.4*np.sin(2*np.pi*2636*t) + 0.15*np.sin(2*np.pi*3954*t))
     * env(len(t), 0.002, 0.18), peak_db=-6)
def thud(f0=150, f1=48, dur=0.2):                                     # short punchy thud for jump zooms
    n = int(SR * dur)
    body = sweep(f0, f1, dur) * env(n, 0.0008, 0.045)
    click = bandnoise(n, 300, 4000) * env(n, 0.0003, 0.004) * 0.5
    return np.tanh(2.2 * (body + click))                                    # a little saturation for punch
save(f"{out}/thud.wav", thud(), peak_db=-3)
# "correct answer" ding: two quick bright bell notes rising a major sixth (C6 -> A6), game-show style but soft
cn = np.zeros(int(SR * 0.9)); n1, n2 = bell(1046.5, 0.55) * 0.8, bell(1760.0, 0.75)
cn[:len(n1)] += n1; k = int(0.11 * SR); cn[k:k + len(n2)] += n2[: len(cn) - k]
save(f"{out}/correct.wav", cn, peak_db=-5)
print(f"SFX kit -> {out}/: " + ", ".join(sorted(f[:-4] for f in os.listdir(out) if f.endswith(".wav"))))
