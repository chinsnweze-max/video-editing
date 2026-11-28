# Track the main face in base.mp4: normalized box per output frame (30 fps), smoothed + interpolated.
import cv2, json, numpy as np, subprocess, sys
src=sys.argv[1]; out=sys.argv[2]
cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
casc=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
raw={}
for i in range(N):
    ok,fr=cap.read()
    if not ok: break
    if i%3: continue
    g=cv2.cvtColor(cv2.resize(fr,(540,960)),cv2.COLOR_BGR2GRAY)
    faces=casc.detectMultiScale(g,1.1,6,minSize=(70,70))
    if len(faces):
        x,y,w,h=max(faces,key=lambda f:f[2]*f[3])
        raw[i]=(x/540,y/960,w/540,h/960)
keys=sorted(raw); arr=np.array([raw[k] for k in keys])
# median filter to kill false positives, then interpolate to every frame
from collections import deque
med=np.array([np.median(arr[max(0,j-3):j+4],axis=0) for j in range(len(arr))])
full=np.stack([np.interp(range(N),keys,med[:,c]) for c in range(4)],1)
# gaps longer than 0.5 s (no face, e.g. inserted clips) -> null
valid=np.zeros(N,bool)
for k in keys: valid[max(0,k-8):k+9]=True
json.dump({"fps":fps,"n":N,"faces":[[round(v,4) for v in full[i]] if valid[i] else None for i in range(N)]},open(out,"w"))
print(f"{N} frames, detections on {len(keys)} sampled frames")
