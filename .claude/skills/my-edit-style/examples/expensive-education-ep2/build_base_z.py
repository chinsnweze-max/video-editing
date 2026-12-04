import json, subprocess, numpy as np
from spans import spans_for
W,H,FPS=1080,1920,30
def words(i): return [w for s in json.load(open(f"t{i}m.json"))["segments"] for w in s["words"]]
def rms_min(path, a, b):
    sr=16000; hop=160
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",path,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)
    n=len(x)//hop; db=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1))
    return round(a+int(np.argmin(db))*hop/sr,3)
ENDS={}
# sentence-break zoom points: (part, after word index text, before next word)  -> find quietest point between
ZOOM_AT={1:[("validation.","My"),("free.","If"),("product.","Imagine"),("idea.","Now")],
         2:[("response","and"),("themselves.","And"),("nothing.","Spending")],
         3:[("it.","One"),("access.","And")]}
JOKE_AFTER=(0,"","")
segs=[]  # (src, a, b, kind)
for i in range(1,4):
    src=f"t{i}.mov"; ws=words(i)
    keep,_,_=spans_for(src, end=ENDS.get(i))
    pts=[]
    for a_,b_ in ZOOM_AT.get(i,[]):
        for k in range(len(ws)-1):
            if ws[k]["word"].strip()==a_ and ws[k+1]["word"].strip()==b_:
                pts.append(rms_min(src, ws[k]["end"]-0.05, ws[k+1]["start"]+0.05))
    joke=None
    if i==JOKE_AFTER[0]:
        for k in range(len(ws)-1):
            if ws[k]["word"].strip()==JOKE_AFTER[1] and ws[k+1]["word"].strip()==JOKE_AFTER[2]:
                joke=rms_min(src, ws[k]["end"]-0.05, ws[k+1]["start"]+0.08)
        pts.append(joke)
    for a,b in keep:
        cuts=[a]+[p for p in sorted(pts) if a<p<b]+[b]
        for x,y in zip(cuts,cuts[1:]):
            segs.append([src,x,y,"talk"])
            if joke and abs(y-joke)<1e-6: segs.append(["assetV4.mov",0,3.4,"joke"])
for s_ in segs:                                                 # part 2 ends with a cut-off "So when you're-": part 3 restarts it
    if s_[0] == "t2.mov" and s_[2] > 19.60: s_[2] = 19.60
segs = [s_ for s_ in segs if s_[2] - s_[1] > 0.05]
# snap every cut to an exact frame so video and audio segment lengths match (no A/V drift)
fr=lambda t: round(round(t*FPS)/FPS, 4)
for s_ in segs: s_[1], s_[2] = fr(s_[1]), fr(s_[2])
segs=[s_ for s_ in segs if s_[2]-s_[1] >= 1/FPS]
# zoom cycle on talking segments, keep short (<1.0s) segments at previous zoom
cycle=[1.0,1.08,1.0,1.12]; zi=0; prev=None
for s in segs:
    if s[3]!="talk": s.append(1.0); continue
    after_joke = prev is not None and segs.index(s)>0 and segs[segs.index(s)-1][3]=="joke"
    if prev is not None and (s[2]-s[1])>=1.0 and not after_joke: zi=(zi+1)%len(cycle)
    s.append(cycle[zi]); prev=s
# flat framing where TalkingEdit animates the camera (punch-in on "change", lean-in push after the joke)
FLAT=[]
for s_ in segs:
    if s_[3]=="talk" and any(s_[0]==src and lo<=s_[1]<hi for src,lo,hi in FLAT): s_[4]=1.0
# build filter graph
inputs=[]; idx={}
for s in segs:
    if s[0] not in idx: idx[s[0]]=len(inputs)//2; inputs+=["-i",s[0]]
fc=[]; lab=[]; tl=0.0; timeline=[]
GAIN={"talk":0.0,"joke":5.5}
SRC_GAIN={}   # measured -28.1/-30.1/-32.5 LUFS -> about -14 each
for n,(src,a,b,kind,z) in enumerate(segs):
    i=idx[src]; d=b-a
    v=f"[{i}:v]fps={FPS},trim=start_frame={round(a*FPS)}:end_frame={round(b*FPS)},setpts=PTS-STARTPTS"
    if z>1: v+=f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.35"
    fc.append(v+f",scale={W}:{H},setsar=1[v{n}]")
    fc.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume={GAIN[kind]+SRC_GAIN.get(src,0)}dB,"
              f"afade=t=in:d=0.008,afade=t=out:st={max(d-0.008,0):.3f}:d=0.008[a{n}]")
    lab.append(f"[v{n}][a{n}]")
    timeline.append(dict(src=src,a=a,b=b,kind=kind,zoom=z,out=round(tl,3)))
    tl+=d
fc.append("".join(lab)+f"concat=n={len(segs)}:v=1:a=1[vc][ac]")
fc.append("[ac]anull[a]")
open("base.filter.txt","w").write(";\n".join(fc))
subprocess.run(["ffmpeg","-v","error","-y",*inputs,"-filter_complex_script","base.filter.txt","-map","[vc]","-map","[a]",
    "-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","-r",str(FPS),"-c:a","aac","-b:a","256k","base.mp4"],check=True)
json.dump(timeline,open("timeline.json","w"),indent=1)
for t in timeline: print(f"out {t['out']:6.2f}  {t['src']:12s} {t['a']:6.2f}-{t['b']:6.2f} {t['kind']:5s} zoom {t['zoom']}")
print("total", round(tl,2))
