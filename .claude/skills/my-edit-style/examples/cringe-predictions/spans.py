import subprocess, numpy as np, json, sys
def spans_for(path, max_gap=0.15, pad=0.04, drop_db=24, end=None):
    sr=16000; hop=320  # 20ms
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    if end: x=x[:int(end*sr)]
    n=len(x)//hop; fr=x[:n*hop].reshape(n,hop)
    db=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
    thr=np.median(db)-drop_db
    quiet=db<thr
    dur=n*hop/sr
    cuts=[]; i=0
    while i<n:
        if quiet[i]:
            j=i
            while j<n and quiet[j]: j+=1
            s,e=i*hop/sr,j*hop/sr
            if e-s>max_gap: cuts.append((s,e))
            i=j
        else: i+=1
    keep=[]; t=0.0
    for s,e in cuts:
        s2=s+pad if s>0 else 0; e2=e-pad if e<dur else dur
        if s2>t: keep.append([round(t,3),round(s2,3)])
        t=e2
    if t<dur: keep.append([round(t,3),round(dur,3)])
    return keep, cuts, thr
if __name__=="__main__":
    ends={2:9.88}
    for i in range(1,6):
        k,c,thr=spans_for(f"part{i}.mov", end=ends.get(i))
        print(f"part{i}: thr={thr:.1f} cuts={[(round(a,2),round(b,2)) for a,b in c]} kept={sum(e-s for s,e in k):.2f}")
