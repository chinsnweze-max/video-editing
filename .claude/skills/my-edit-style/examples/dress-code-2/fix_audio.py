# Remove the chest-touch / mic-muffle burst (~85.88-86.10 s and rustle ~86.22-86.33 s), keep the voice, lift voice ~+4 dB with a soft limiter.
import numpy as np, wave, sys
w = wave.open("a.wav"); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64).reshape(-1, ch) / 32768
def hp(seg, fc):                       # FFT highpass with smooth edge
    S = np.fft.rfft(seg, axis=0); f = np.fft.rfftfreq(len(seg), 1 / sr)
    S *= (1 / (1 + (fc / np.maximum(f, 1)) ** 4))[:, None]; return np.fft.irfft(S, len(seg), axis=0)
def lp(seg, fc):
    S = np.fft.rfft(seg, axis=0); f = np.fft.rfftfreq(len(seg), 1 / sr)
    S *= (1 / (1 + (f / fc) ** 4))[:, None]; return np.fft.irfft(S, len(seg), axis=0)
def ramp(n, k):                        # 1 inside, smooth edges of k samples
    r = np.ones(n); e = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)); r[:k] = e; r[-k:] = e[::-1]; return r
def region(t0, t1, fn, pad=0.012):
    a, b = int((t0 - pad) * sr), int((t1 + pad) * sr); seg = x[a:b].copy(); new = fn(seg)
    m = ramp(b - a, int(pad * sr))[:, None]; x[a:b] = seg * (1 - m) + new * m
def limit_rms(seg, target_db, win=0.01):  # per-10 ms gain so rms never exceeds target
    n = int(win * sr); out = seg.copy()
    for i in range(0, len(seg), n):
        s = seg[i:i + n]; r = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
        if r > target_db: out[i:i + n] = s * 10 ** ((target_db - r) / 20)
    return out
# 1) the thump itself: strip lows/highs, hold it at voice level, then fade it right out where no voice is left
region(85.875, 86.00, lambda s: limit_rms(lp(hp(s, 180), 4500), -36))
region(86.00, 86.105, lambda s: lp(hp(s, 250), 3500) * 0.06)
# 2) cloth rustle in the gap before "sorry"
region(86.215, 86.325, lambda s: s * 0.08)
region(86.325, 86.52, lambda s: hp(s, 140))
print("burst rms after:", [round(20 * np.log10(np.sqrt((x[int(t * sr):int((t + .02) * sr)] ** 2).mean()) + 1e-9), 1) for t in (85.90, 85.94, 85.98, 86.03, 86.07, 86.25)])
# 2b) leave room for the punch sfx: dip the hand-slap bump under it
region(86.66, 86.95, lambda s: s * 0.5, pad=0.02)
# 3) voice lift, soft-limited
g = 10 ** (4.0 / 20); y = x * g; th = 0.55
over = np.abs(y) > th; y[over] = np.sign(y[over]) * (th + (1 - th) * np.tanh((np.abs(y[over]) - th) / (1 - th)))
y = np.clip(y, -0.89, 0.89)
o = wave.open("a2.wav", "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y * 32767).astype("<i2").tobytes()); o.close()
print("peak", round(20 * np.log10(np.abs(y).max()), 1), "dBFS")
