import json, sys, subprocess, numpy as np, cv2
RAW="../dl/raw.mp4"; FPS=50; OW,OH=1080,1920
W=[(s,e,t) for seg in json.load(open("raw.json")) for s,e,t in seg["w"]]
T=json.load(open("track.json"))
CLIPS=json.load(open("clips.json"))

def _unused():
    out=[]; prev=None
    for f in T:
        c=None
        if f:
            if prev is not None:
                best=min(f,key=lambda b:abs(b[0]+b[2]/2-prev[0])+0.5*abs(b[3]-prev[1]))
                if abs(best[0]+best[2]/2-prev[0])<260 and 0.65<best[3]/prev[1]<1.5: c=best
            if c is None:
                cand=[b for b in f if b[3]/max(b[2],1)>1.5] or f
                c=max(cand,key=lambda b:b[4]*b[3])
            prev=(c[0]+c[2]/2,c[3])
            out.append((c[0]+c[2]/2,c[1],c[3]))
        else: out.append(out[-1] if out else (960,100,800))
    return np.array(out)
def darkness(ranges):
    D={}
    for a,b in ranges:
        a=max(0,a-1); b=b+1
        p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{a:.2f}","-i",RAW,"-t",f"{b-a:.2f}","-vf","fps=5,scale=960:540","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
        k=int(round(a*5))
        while True:
            buf=p.stdout.read(960*540)
            if len(buf)<960*540: break
            g=np.frombuffer(buf,np.uint8).reshape(540,960)
            if k<len(T):
                for bi,bx in enumerate(T[k]):
                    x,y,w,h=[v/2 for v in bx[:4]]
                    r=g[int(max(0,y+0.25*h)):int(min(540,y+0.6*h)),int(max(0,x+0.25*w)):int(min(960,x+0.75*w))]
                    D[(k,bi)]=float((r<55).mean()) if r.size else 0
            k+=1
    return D
def choose_track(D):
    out=[]; prev=None
    for k,f0 in enumerate(T):
        f=[b for bi,b in enumerate(f0) if D.get((k,bi),1)>0.35 and (b[3]/max(b[2],1)>1.75 or b[1]+b[3]>1010)] if f0 else []
        c=None
        if f:
            if prev is not None:
                best=min(f,key=lambda b:abs(b[0]+b[2]/2-prev[0])+0.5*abs(b[3]-prev[1]))
                if abs(best[0]+best[2]/2-prev[0])<260 and 0.65<best[3]/prev[1]<1.5: c=best
            if c is None:
                c=max(f,key=lambda b:b[4]*b[3])
            prev=(c[0]+c[2]/2,c[3])
            out.append((c[0]+c[2]/2,c[1],c[3]))
        else: out.append(out[-1] if out else (960,100,800))
    return np.array(out)
names=sys.argv[1:]
D=darkness([(sp[0][0],sp[-1][1]) for n in names for sp in [CLIPS[n]]])
TR=choose_track(D)

def segments(spans):
    segs=[]
    for a,b in spans:
        ws=[w for w in W if w[0]>=a-0.01 and w[0]<=b+0.01]
        cur=[ws[0]]
        for w in ws[1:]:
            if w[0]-cur[-1][1]>0.35: segs.append(cur); cur=[w]
            else: cur.append(w)
        segs.append(cur)
    out=[]
    for i,s in enumerate(segs):
        st=s[0][0]-0.07; en=s[-1][1]+0.12
        out.append([st,en])
    # avoid overlaps
    for i in range(1,len(out)):
        if out[i][0]<out[i-1][1]: m=(out[i][0]+out[i-1][1])/2; out[i-1][1]=m; out[i][0]=m
    # merge tiny
    merged=[]
    for s in out:
        if merged and s[0]-merged[-1][1]<0.06: merged[-1][1]=s[1]
        else: merged.append(s)
    return merged

def crop_plan(st,en,zoom):
    i0,i1=int(st*5),int(np.ceil(en*5))+1
    tr=TR[i0:i1]
    # split into shots at jumps
    shots=[[0]]
    for k in range(1,len(tr)):
        if abs(tr[k,0]-tr[k-1,0])>300 or not (0.7<tr[k,2]/tr[k-1,2]<1.4): shots.append([k])
        else: shots[-1].append(k)
    nf=int(round((en-st)*FPS)); cx=np.zeros(nf); top=np.zeros(nf); hh=np.zeros(nf)
    times=(i0+np.arange(len(tr)))/5
    for sh in shots:
        xs=tr[sh,0]; ys=tr[sh,1]; hs=tr[sh,2]
        t0=times[sh[0]]-0.1; t1=times[sh[-1]]+0.1
        fidx=[f for f in range(nf) if t0<=st+f/FPS<t1+0.1]
        if not fidx: continue
        if xs.max()-xs.min()<140: fx=np.full(len(fidx),np.median(xs))
        else:
            k=np.convolve(xs,np.ones(5)/5,'same') if len(xs)>=5 else xs
            fx=np.interp([st+f/FPS for f in fidx],times[sh],k)
        cx[fidx]=fx; top[fidx]=np.median(ys); hh[fidx]=np.median(hs)
    # fill zeros
    for arr in (cx,top,hh):
        nz=np.nonzero(arr)[0]
        if len(nz): arr[:]=np.interp(np.arange(nf),nz,arr[nz])
        else: arr[:]=960 if arr is cx else (100 if arr is top else 800)
    ch=1080/zoom; cw=ch*9/16
    y0=np.clip(top-0.06*hh-(ch*0.04),0,1080-ch) if zoom>1 else np.zeros(nf)
    x0=np.clip(cx-cw/2,0,1920-cw)
    return nf,x0,y0,cw,ch

def render(name,spans):
    segs=segments(spans)
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{OW}x{OH}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",f"{name}_v.mp4"],stdin=subprocess.PIPE)
    alist=[]
    for i,(st,en) in enumerate(segs):
        zoom=1.0 if i%2==0 else 1.28
        nf,x0,y0,cw,ch=crop_plan(st,en,zoom)
        dec=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{st:.3f}","-i",RAW,"-frames:v",str(nf),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
        for f in range(nf):
            buf=dec.stdout.read(1920*1080*3)
            if len(buf)<1920*1080*3: buf=last
            last=buf
            img=np.frombuffer(buf,np.uint8).reshape(1080,1920,3)
            M=np.float32([[OW/cw,0,-x0[f]*OW/cw],[0,OH/ch,-y0[f]*OH/ch]])
            enc.stdin.write(cv2.warpAffine(img,M,(OW,OH),flags=cv2.INTER_LANCZOS4).tobytes())
        dec.stdout.close(); dec.wait()
        alist.append((st,nf/FPS))
    enc.stdin.close(); enc.wait()
    # audio: trim each with 8ms fades, concat
    fc=";".join(f"[0:a]atrim={s:.4f}:{s+d:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={d-0.008:.4f}:d=0.008[a{i}]" for i,(s,d) in enumerate(alist))
    fc+=";"+"".join(f"[a{i}]" for i in range(len(alist)))+f"concat=n={len(alist)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg","-v","error","-y","-i",RAW,"-filter_complex",fc,"-map","[a]","-c:a","aac","-b:a","192k",f"{name}_a.m4a"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{name}_v.mp4","-i",f"{name}_a.m4a","-c","copy","-shortest","-movflags","+faststart",f"out/{name}.mp4"],check=True)
    print(name,len(segs),"segs",sum(d for _,d in alist),"s",flush=True)

for name in names: render(name,CLIPS[name])
