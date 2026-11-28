# Subject matte with MODNet (Apache-2.0, Xenova/modnet ONNX). Usage: python3 segment.py FRAMES_DIR ALPHA_DIR
import onnxruntime as ort, numpy as np, cv2, glob, os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
M = glob.glob("/root/.cache/huggingface/hub/models--Xenova--modnet/snapshots/*/onnx/model.onnx")[0]
sess = ort.InferenceSession(M, providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0]
files = sorted(glob.glob(os.path.join(src, "*.png")))
for f in files:
    im = cv2.imread(f)[:, :, ::-1]; H, W = im.shape[:2]
    x = cv2.resize(im, (512, 896), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.
    x = ((x - 0.5) / 0.5).transpose(2, 0, 1)[None]
    a = sess.run(None, {inp.name: x})[0][0, 0]
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    a = np.clip((a - 0.08) / 0.84, 0, 1)
    cv2.imwrite(os.path.join(dst, os.path.basename(f)), (a * 255).astype(np.uint8))
print("matted", len(files), "frames")
