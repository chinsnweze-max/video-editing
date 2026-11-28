import json
TL=json.load(open("timeline.json"))
total=round(TL[-1]["out"]+TL[-1]["b"]-TL[-1]["a"],3)
joke=[t for t in TL if t["kind"]=="joke"][0]; J0,J1=joke["out"],joke["out"]+3.4
# words from the per-part transcripts, mapped through the cut timeline (exact; no re-transcription drift)
SRC={f"part{i}.mov":f"part{i}m.json" for i in range(1,6)}; SRC["assetV4.mov"]="assetV4_nv.json"
W=[]
for seg in TL:
    ws=[w for s_ in json.load(open(SRC[seg["src"]]))["segments"] for w in s_["words"]]
    for w in ws:
        if seg["a"]-0.02 <= w["start"] < seg["b"]-0.02:
            d=seg["out"]-seg["a"]
            W.append(dict(t=w["word"].strip(), start=round(w["start"]+d,3), end=round(min(w["end"],seg["b"])+d,3)))
def find(seq, after=0):
    for i in range(len(W)-len(seq)+1):
        if W[i]["start"]>=after and [W[i+k]["t"].strip(",.?!").lower() for k in range(len(seq))]==[x.lower() for x in seq]: return i
    return None
# ---- transcript corrections (Whisper mishearings / join artefacts) ----
def replace(seq, new, after=0):
    i=find(seq, after)
    if i is None: print("skip correction", seq); return
    n=len(seq); s,e=W[i]["start"],W[i+n-1]["end"]
    if len(new)==n:
        for k in range(n): W[i+k]["t"]=new[k]
    else:  # spread new words evenly over the old span
        d=(e-s)/len(new)
        W[i:i+n]=[dict(t=x,start=s+k*d,end=s+(k+1)*d) for k,x in enumerate(new)]
replace(["thought","there","today"],["thought","the","other","day"])
replace(["on"],["on?"], after=8)
replace(["generally"],["genuinely"])
replace(["short","to","boots"],["shorts","and","boots"])
replace(["And","it's","been","up","a","few","years","you"],["In","the","span","of","a","few","years,","we"])
i=find(["It","makes","me","wonder"])
if i is not None: del W[i:i+2]          # "Just be-" was trimmed; part 3 starts at "me wonder"
replace(["Take","it","all"],["TAKE","IT","OFF!"])
replace(["Take","it","all"],["TAKE","IT","OFF!"], after=40.5)
i=find(["got","to"], after=J0)
if i is not None: W[i]["t"]="GOTTA—"; del W[i+1]
W=[w for w in W if w["t"] not in ("-","—") and not (J1-0.08 <= w["start"] < J1)]   # drop the clipped last syllable of the joke clip
replace(["going","to","reach"],["gonna","reach"])
# ---- grouping: man's lines as short phrases, everything else one word at a time ----
caps=[]
def add(t,s,e,style="caps",y=0.62): caps.append(dict(text=t,start=round(s,3),end=round(e,3),style=style,y=y,scale=0.62 if y==0.50 else 1))
ACC={"hate":"pink","yesteryear":"yellow","eating":"pink","same person":"yellow","predict":"pink","oversized":"yellow",
     "silhouette":"pink","proportions":"yellow","change":"pink","conclusion":"yellow","2031":"yellow","comment":"pink"}
GRID=(None,None); SH=(None,None)
i0=find(["old","pictures"]); g_on=W[i0]["start"]
g_off=W[find(["putting","that","on"])+2]["end"]+0.12
sh0=W[find(["my","oversized"])]["start"]-0.06; sh1=sh0+3.4
k=0; used_acc=set()
while k<len(W):
    w=W[k]; s=w["start"]; key=w["t"].strip(",.?!").lower()
    two=(key+" "+W[k+1]["t"].strip(",.?!").lower()) if k+1<len(W) else ""
    y=0.50 if g_on<=s<g_off else (0.24 if (sh0<=s<sh1 or J0<=s<J1) else 0.62)
    if J0<=s<J1 and w["t"]=="TAKE":                      # "TAKE IT OFF!" as one caption
        n=3; txt=" ".join(W[k+j]["t"] for j in range(n)); style="pink" if any(c["text"]==txt for c in caps) else "caps"
        if style=="pink": txt=txt.lower()
    elif J0<=s<J1 and key=="how":
        n=2; txt="HOW MANY"; style="caps"
    elif two in ACC and two not in used_acc: n=2; txt=W[k]["t"]+" "+W[k+1]["t"]; style=ACC[two]; used_acc.add(two)
    elif key in ACC and key not in used_acc: n=1; txt=w["t"]; style=ACC[key]; used_acc.add(key)
    else: n=1; txt=w["t"]; style="caps"
    last=W[k+n-1]; nxt=W[k+n]["start"] if k+n<len(W) else total
    end=min(nxt, last["end"]+0.5)
    if J0<=s<J1: end=min(end,J1)
    elif s<J0: end=min(end,J0)          # talking captions never spill into the joke clip
    add(txt.strip() if style=="caps" else txt.strip(",.?! "), s, end, style, y)
    k+=n
gl=[c for c in caps if c["text"].lower()=="genuinely"][-1]; gl["style"]="yellow"
for c in caps:  # strip trailing commas/full stops on caps (B style), keep ? and !
    if c["style"]=="caps": c["text"]=c["text"].rstrip(",.")
# ---- tiles: 2x2 grid, videos diagonal, photos diagonal ----
g=16/1080; tw=(1-3*g)/2; gh=16/1920; band=0.085; th=(1-2*gh-band)/2   # clear band through the middle for captions
pos={"TL":(g,gh),"TR":(2*g+tw,gh),"BL":(g,gh+th+band),"BR":(2*g+tw,gh+th+band)}
pops=[W[i0]["start"], W[find(["videos"])]["start"], W[find(["myself"])]["start"], W[find(["thinking"])]["start"]]
spec=[("TL","video","media/green_vest.mov",dict(loopFrom=1.55,loopTo=2.80),"top left"),
      ("TR","image","media/yellow_cardigan.jpg",dict(position="center 55%"),"top right"),
      ("BL","image","media/mustard_coat.jpg",dict(position="center 70%"),"bottom left"),
      ("BR","video","media/argyle_vest.mov",dict(loopFrom=0.60,loopTo=2.85),"bottom right")]
tiles=[]
for (p,typ,src,extra,origin),t0 in zip(spec,pops):
    x,y=pos[p]; tiles.append(dict(type=typ,src=src,start=round(t0,3),end=round(g_off,3),x=x,y=y,w=tw,h=th,origin=origin,muted=True,**extra))
inserts=[dict(type="video",src="media/shorts_boots.mov",start=round(sh0,3),end=round(sh1,3),muted=True)]
lv=W[find(["Leave","a","comment"])]["start"]
callouts=[dict(text="drop your predictions",start=round(lv,3),end=round(total,3),x=0.28,y=0.40,w=0.68,size=84,
               arrow="arrow_curve_down",arrowW=320,arrowX=380)]
# ---- SFX: required grid pops + callout pop + light swipe into the shorts clip + sparse accent pops ----
sfx=[dict(t=round(p,3),name=n,volume=0.32) for p,n in zip(pops,["pop","pop_hi","pop","pop_hi"])]
sfx+= [dict(t=round(sh0-0.05,3),name="swipe",volume=0.22), dict(t=round(lv,3),name="pop",volume=0.32)]
taken=[x["t"] for x in sfx]+[J0,J1]
lastp=-9
for c in caps:
    if c["style"]!="caps" and c["start"]-lastp>=2.5 and all(abs(c["start"]-x)>=1.0 for x in taken) and not (J0<=c["start"]<J1):
        sfx.append(dict(t=c["start"],name="pop_hi" if len(sfx)%2 else "pop",volume=0.16)); lastp=c["start"]
title=dict(text="Can we predict our own cringe?",end=round(pops[0],3),y=0.075,size=124,color="#F7B3D3")
props=dict(durationInFrames=round(total*30),base="media/base.mp4",captions=caps,title=title,tiles=tiles,inserts=inserts,callouts=callouts,sfx=sorted(sfx,key=lambda x:x["t"]))
json.dump(props,open("edit.json","w"),indent=1)
print(f"total {total:.2f}s, {len(caps)} captions, accents {sum(c['style']!='caps' for c in caps)}, grid {g_off-pops[0]:.2f}s ({pops} -> {g_off:.2f}), shorts {sh0:.2f}-{sh1:.2f}, joke {J0:.2f}-{J1:.2f}, callout {lv:.2f}")
print("sfx:", [(s['t'],s['name']) for s in props['sfx']])
print(" ".join(f"{c['text']}{'' if c['style']=='caps' else '['+c['style'][0]+']'}" for c in caps))
