import json, sys, subprocess, numpy as np, cv2, wave
from scipy.ndimage import gaussian_filter1d
RAW="../dl/raw.mp4"; FPS=50; OW,OH=1080,1920; TF=25
W=[(s,e,t) for seg in json.load(open("raw.json")) for s,e,t in seg["w"]]
CL=json.load(open("clips2.json"))
net=cv2.dnn.readNetFromONNX("../models/pose/pose.onnx")
# ---------- audio energy (10ms frames)
w=wave.open("raw.wav"); A=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
n=len(A)//160; E=10*np.log10((A[:n*160].reshape(n,160)**2).mean(1)+1)
def floor_at(t): i=int(t*100); return np.percentile(E[max(0,i-500):i+500],10)
def ev(t): return E[min(len(E)-1,max(0,int(t*100)))]

ES=np.convolve(E,np.ones(4)/4,'same')
def es(t): return ES[min(len(ES)-1,max(0,int(round(t*100))))]
def best_quiet(lo,hi,ref,fl):
    ts=np.arange(lo,hi,0.01); v=np.array([es(t) for t in ts])
    q=np.nonzero(v<fl+12)[0]
    if len(q): return float(ts[q[np.argmin(np.abs(ts[q]-ref))]])
    return float(ts[np.argmin(v)])
def segments(spans,G):
    segs=[]
    for sp in spans:
        a,b=sp[0],sp[1]
        idx=[i for i,(s,e,t) in enumerate(W) if a-0.01<=s<=b+0.01]
        s0=W[idx[0]][0]; e1=W[idx[-1]][1]; fl=floor_at(s0)
        S=sp[2] if len(sp)>2 and sp[2] else best_quiet(s0-0.3,s0+0.12,s0-0.05,fl)
        nxt=W[idx[-1]+1][0] if idx[-1]+1<len(W) else e1+1
        Ee=sp[3] if len(sp)>3 and sp[3] else best_quiet(e1-0.1,min(e1+0.45,max(nxt+0.15,e1+0.1)),e1+0.08,fl)
        # silence removal inside [S,Ee]
        ts=np.arange(S,Ee,0.01); quiet=np.array([es(t)<fl+12 for t in ts])
        cur=[S,None]; k=0
        while k<len(ts):
            if quiet[k]:
                j=k
                while j<len(ts) and quiet[j]: j+=1
                if (j-k)*0.01>G and k>0 and j<len(ts):
                    cur[1]=ts[k]+0.07; segs.append(cur); cur=[ts[j-1]-0.05,None]
                k=j
            else: k+=1
        cur[1]=Ee; segs.append(cur)
    return [s for s in segs if s[1]-s[0]>0.15]

# ---------- pose tracking at 25fps over a range
def pose_frame(img):
    pad=np.zeros((640,640,3),np.uint8); pad[:360]=cv2.resize(img,(640,360))
    net.setInput(cv2.dnn.blobFromImage(pad,1/255,(640,640),swapRB=True)); o=net.forward()[0].T
    m=o[:,4]>0.3; o=o[m]
    if not len(o): return []
    boxes=[[float(x-w/2),float(y-h/2),float(w),float(h)] for x,y,w,h in o[:,:4]]
    keep=np.array(cv2.dnn.NMSBoxes(boxes,o[:,4].tolist(),0.3,0.5)).flatten()
    res=[]
    for k in keep:
        x,y,w,h=[v*3 for v in boxes[k]]; kp=o[k,5:].reshape(17,3).copy(); kp[:,:2]*=3
        res.append((x,y,w,h,float(o[k,4]),kp))
    return res
def track(a,b):
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{a:.3f}","-i",RAW,"-t",f"{b-a:.3f}","-vf",f"fps={TF},scale=960:540","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    rows=[]; prevg=None; prev=None; shot=0
    while True:
        buf=p.stdout.read(960*540*3)
        if len(buf)<960*540*3: break
        img=np.frombuffer(buf,np.uint8).reshape(540,960,3); g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
        sm=cv2.resize(g,(64,36)).astype(np.float32)
        if prevg is not None and np.abs(sm-prevg).mean()>18: shot+=1; prev=None
        prevg=sm
        cands=[]
        for (x,y,w,h,c,kp) in pose_frame(img):
            r=g[int(max(0,(y+0.25*h)/2)):int(min(540,(y+0.6*h)/2)),int(max(0,(x+0.25*w)/2)):int(min(960,(x+0.75*w)/2))]
            dark=(r<55).mean() if r.size else 0
            if dark>0.3 and (h/max(w,1)>1.6 or y+h>1010): cands.append((x,y,w,h,c,kp))
        ch=None
        if cands:
            def cxof(d):
                kp=d[5]; pts=[kp[j,0] for j in (5,6,11,12) if kp[j,2]>0.5]
                return float(np.mean(pts)) if len(pts)>=2 else d[0]+d[2]/2
            if prev is not None:
                best=min(cands,key=lambda d:abs(cxof(d)-prev[0]))
                if abs(cxof(best)-prev[0])<250 and 0.6<best[3]/prev[1]<1.6: ch=best
            if ch is None: ch=max(cands,key=lambda d:d[4]*d[3])
            kp=ch[5]; cx=cxof(ch)
            ny=kp[0,1] if kp[0,2]>0.5 else ch[1]+0.08*ch[3]
            prev=(cx,ch[3]); rows.append([cx,ny,ch[3],shot,1])
        else: rows.append([np.nan,np.nan,np.nan,shot,0])
    R=np.array(rows,dtype=float)
    # fill + smooth within shots
    for s in np.unique(R[:,3]):
        m=R[:,3]==s; idx=np.nonzero(m)[0]
        for c in (0,1,2):
            v=R[idx,c]; ok=~np.isnan(v)
            if ok.sum()==0: v[:]= {0:960,1:150,2:900}[c]
            else: v[:]=np.interp(np.arange(len(v)),np.nonzero(ok)[0],v[ok])
            R[idx,c]=gaussian_filter1d(v,sigma=8 if c==0 else 10,mode='nearest')
    return R

def render(name,cfg):
    spans=cfg["spans"]; G=cfg.get("gap",0.35)
    segs=segments(spans,G)
    a=segs[0][0]-0.5; b=segs[-1][1]+0.5
    import os
    cf=f"trk_{name}.npy"
    sa=min(sp[0] for sp in spans)-1.5; sb=max(sp[1] for sp in spans)+1.5
    if os.path.exists(cf): R=np.load(cf)
    else: R=track(sa,sb); np.save(cf,R)
    a=sa
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{OW}x{OH}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",f"{name}_v.mp4"],stdin=subprocess.PIPE)
    alist=[]
    used={}
    for st,en in segs:
        for t in np.arange(st,en,0.04):
            k=int(np.clip((t-a)*TF,0,len(R)-1)); used.setdefault(R[k,3],[]).append(k)
    SHOTCW={}; SHOTY={}
    for sid,ks in used.items():
        xs=R[ks,0]; room=2*min(xs.min(),1920-xs.max())
        cw=max(min(1080*9/16,room),340.0); SHOTCW[sid]=cw; ch=cw*16/9
        SHOTY[sid]=float(np.clip(np.median(R[ks,1]-0.10*R[ks,2])-0.06*ch,0,1080-ch))
    for i,(st,en) in enumerate(segs):
        zoom=1.0 if i%2==0 else 1.28
        nf=int(round((en-st)*FPS))
        CX=np.zeros(nf); NY=np.zeros(nf); HH=np.zeros(nf); SH=np.zeros(nf)
        for f in range(nf):
            t=st+f/FPS; q=(t-a)*TF; k=int(np.clip(np.floor(q),0,len(R)-1)); k2=min(k+1,len(R)-1)
            fr=q-k if R[k,3]==R[k2,3] else 0
            CX[f]=R[k,0]*(1-fr)+R[k2,0]*fr; NY[f]=R[k,1]*(1-fr)+R[k2,1]*fr; HH[f]=R[k,2]; SH[f]=R[k,3]
        CW=np.array([SHOTCW.get(sh,1080*9/16) for sh in SH])
        dec=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{st:.3f}","-i",RAW,"-frames:v",str(nf),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
        for f in range(nf):
            buf=dec.stdout.read(1920*1080*3)
            if len(buf)<1920*1080*3: buf=last
            last=buf
            cw=CW[f]; ch=cw*16/9
            x0=float(np.clip(CX[f]-cw/2,0,1920-cw)); y0=SHOTY.get(SH[f],0.0) if ch<1079 else 0.0
            img=np.frombuffer(buf,np.uint8).reshape(1080,1920,3)
            M=np.float32([[OW/cw,0,-x0*OW/cw],[0,OH/ch,-y0*OH/ch]])
            enc.stdin.write(cv2.warpAffine(img,M,(OW,OH),flags=cv2.INTER_LANCZOS4).tobytes())
        dec.stdout.close(); dec.wait(); alist.append((st,nf/FPS))
    enc.stdin.close(); enc.wait()
    fc=";".join(f"[0:a]atrim={s:.4f}:{s+d:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={d-0.01:.4f}:d=0.01[a{i}]" for i,(s,d) in enumerate(alist))
    fc+=";"+"".join(f"[a{i}]" for i in range(len(alist)))+f"concat=n={len(alist)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg","-v","error","-y","-i",RAW,"-filter_complex",fc,"-map","[a]","-c:a","aac","-b:a","192k",f"{name}_a.m4a"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{name}_v.mp4","-i",f"{name}_a.m4a","-c","copy","-shortest","-movflags","+faststart",f"out3/{name}.mp4"],check=True)
    print(name,len(segs),"segs",round(sum(d for _,d in alist),2),"s",flush=True)

for name in sys.argv[1:]: render(name,CL[name])
