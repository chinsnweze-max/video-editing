# CTC forced alignment of the approved caption text against the voice track (MMS multilingual aligner, ONNX) -> per-word times
import json, subprocess, unicodedata, re, numpy as np, onnxruntime as ort, sys
M = sys.argv[2] if len(sys.argv) > 2 else "mms/"   # folder with model_int8.onnx + vocab.json from huggingface.co/onnx-community/mms-300m-1130-forced-aligner-ONNX
voc = json.load(open(M + "vocab.json"))
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
sess = ort.InferenceSession(M + "model_int8.onnx", providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0].name
CH, PAD = 16000 * 20, 16000 * 2   # 20 s chunks, 2 s context each side
em = []
for s in range(0, len(a), CH):
    lo, hi = max(0, s - PAD), min(len(a), s + CH + PAD)
    x = a[lo:hi]; x = (x - x.mean()) / (x.std() + 1e-7)
    lg = sess.run(None, {inp: x[None].astype(np.float32)})[0][0]
    fps = lg.shape[0] / ((hi - lo) / 16000)
    em.append(lg[int(round((s - lo) / 16000 * fps)):int(round((min(s + CH, len(a)) - lo) / 16000 * fps))])
lg = np.concatenate(em); lg = lg - np.logaddexp.reduce(lg, axis=1, keepdims=True)
fdur = len(a) / 16000 / lg.shape[0]
words = [t for L in json.load(open("lines.json")) for t in L["text"].split()]
toks, own = [], []
for i, w in enumerate(words):
    c = re.sub(r"[^a-z']", "", unicodedata.normalize("NFKD", w.lower().replace("’", "'")).encode("ascii", "ignore").decode())
    for ch in c: toks.append(voc[ch]); own.append(i)
S = 2 * len(toks) + 1; lab = np.zeros(S, int); lab[1::2] = toks
T = lg.shape[0]; NEG = -1e9
dp = np.full(S, NEG); dp[0] = lg[0, 0]; dp[1] = lg[0, lab[1]]
bp = np.zeros((T, S), np.int8)
skip = np.zeros(S, bool); skip[3::2] = lab[3::2] != lab[1:-2:2]
for t in range(1, T):
    c0 = dp; c1 = np.concatenate([[NEG], dp[:-1]]); c2 = np.where(skip, np.concatenate([[NEG, NEG], dp[:-2]]), NEG)
    st = np.stack([c0, c1, c2]); k = st.argmax(0); bp[t] = k; dp = st[k, np.arange(S)] + lg[t, lab]
s = S - 1 if dp[S - 1] > dp[S - 2] else S - 2
path = np.zeros(T, int)
for t in range(T - 1, -1, -1): path[t] = s; s -= int(bp[t, s])
first, last = {}, {}
for t, s in enumerate(path):
    if s % 2: i = own[s // 2]; first.setdefault(i, t); last[i] = t
out = [dict(word=" " + w, start=round(first[i] * fdur, 3), end=round((last[i] + 1) * fdur, 3)) for i, w in enumerate(words) if i in first]
json.dump(dict(segments=[dict(words=out)]), open("base_aligned.json", "w"), indent=1)
print(len(out), "of", len(words), "words aligned; frame", round(fdur * 1000, 1), "ms")
