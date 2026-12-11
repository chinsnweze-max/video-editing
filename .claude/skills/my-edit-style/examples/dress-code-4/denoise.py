# Gentle spectral gate: learn the room hiss from the quietest frames, pull only bins near that level down (max -10 dB).
# Voice, pen and notebook sounds sit well above the hiss, so they pass untouched.
import numpy as np, wave, sys
src, dst, floor_db = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else -10
w = wave.open(src); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64).reshape(-1, ch) / 32768
N, H = 2048, 512; win = np.hanning(N)
def stft(s):
    s = np.pad(s, (N, N)); n = 1 + (len(s) - N) // H
    return np.stack([np.fft.rfft(s[i*H:i*H+N] * win) for i in range(n)])
def istft(S, L):
    out = np.zeros((len(S) - 1) * H + N); norm = np.zeros_like(out)
    for i, F in enumerate(S): out[i*H:i*H+N] += np.fft.irfft(F, N) * win; norm[i*H:i*H+N] += win ** 2
    return (out / np.maximum(norm, 1e-8))[N:N + L]
gmin = 10 ** (floor_db / 20); y = np.zeros_like(x)
for c in range(ch):
    S = stft(x[:, c]); M = np.abs(S)
    e = M.sum(1); q = np.argsort(e)[:max(20, len(e) // 50)]          # quietest 2% frames = room tone
    noise = np.median(M[q], 0) * float(sys.argv[4] if len(sys.argv) > 4 else 1.6)
    snr = M / (noise + 1e-12)
    g = np.clip((snr - 1) / 2.0, 0, 1)                                 # 0 at noise level, 1 at 3x noise
    k = 5; gs = np.copy(g)                                             # smooth over time to avoid warbling
    for i in range(1, len(g)): gs[i] = np.maximum(g[i], gs[i-1] * 0.6)
    g = gmin + (1 - gmin) * gs
    y[:, c] = istft(S * g, len(x))
o = wave.open(dst, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()); o.close()
