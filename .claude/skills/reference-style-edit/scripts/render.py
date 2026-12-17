# Reference-style renderer. args: edl.json out.mp4 T0 DUR WOUT   (WOUT 1920 = 1080p preview, 3840 = 4K)
# EDL coords are authored on a 1920x1080 frame; everything scales by K=WOUT/1920.
import sys,os,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
SKILL=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
E=json.load(open(sys.argv[1])); OUT=sys.argv[2]; T0=float(sys.argv[3]); DUR=float(sys.argv[4]); WO=int(sys.argv[5])
FW,FH=E.get("frame",[1920,1080]); HO=WO*FH//FW      # 16:9 (1920x1080 EDL) or 9:16 (1080x1920 EDL; WOUT 1080 / 2160)
K=WO/FW; FPS=50
SRC=E["src"]
_p=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height:stream_side_data=rotation","-of","json",SRC],capture_output=True,text=True).stdout
_st=json.loads(_p)["streams"][0]; SW,SH=_st["width"],_st["height"]
if any(abs(int(float(d.get("rotation",0))))==90 for d in _st.get("side_data_list",[])): SW,SH=SH,SW   # phone footage: ffmpeg auto-rotates
BW=min(SW,SH*FW/FH); BH=BW*FH/FW        # largest output-shaped area of the source; cameras zoom inside it
def _inter(n):
    for d in ["/usr/share/fonts/opentype/inter/",SKILL+"assets/fonts/"]:
        if os.path.exists(d+f"Inter-{n}.otf"): return d+f"Inter-{n}.otf"
        if os.path.exists(d+f"Inter-{n}.ttf"): return d+f"Inter-{n}.ttf"
    raise SystemExit("Inter font missing: run scripts/setup.sh")
FONTS={"M":_inter("Medium"),"B":_inter("Bold"),"SB":_inter("SemiBold"),"R":_inter("Regular"),"A":SKILL+"assets/Anton-Regular.ttf"}
_fc={}
def F(k,s):
    s=int(round(s))
    if (k,s) not in _fc: _fc[k,s]=ImageFont.truetype(FONTS[k],s)
    return _fc[k,s]

# ---------- text sprites ----------
def sprite(it):
    """returns (rgba float32 premult-free arrays col(h,w,3), alpha(h,w)), x0,y0 top-left in output px, plus box"""
    f=F(it["font"],it["size"]*K); t=it["text"]
    b=f.getbbox(t,anchor="ls"); w=b[2]-b[0]; h=b[3]-b[1]
    pad=int(40*K)
    if it.get("anchor","l")=="c": xl=it["x"]*K-w/2
    elif it.get("anchor")=="r": xl=it["x"]*K-w
    else: xl=it["x"]*K
    yb=it["y"]*K
    X0=int(xl+b[0])-pad; Y0=int(yb+b[1])-pad; WW=w+2*pad; HH=h+2*pad
    trk=it.get("trk",0)*K
    if trk:
        cw_=[f.getlength(ch_) for ch_ in t]; w=int(sum(cw_)+trk*(len(t)-1)); b=(0,b[1],w,b[3]); h=b[3]-b[1]
        if it.get("anchor","l")=="c": xl=it["x"]*K-w/2
        X0=int(xl)-pad; WW=w+2*pad
    m=Image.new("L",(WW,HH),0); dr=ImageDraw.Draw(m)
    if trk:
        xx_=xl-X0
        for ch_,cwv in zip(t,cw_): dr.text((xx_,yb-Y0),ch_,font=f,fill=255,anchor="ls"); xx_+=cwv+trk
    else: dr.text((xl-X0,yb-Y0),t,font=f,fill=255,anchor="ls")
    a=np.asarray(m,np.float32)/255
    col=np.zeros((HH,WW,3),np.float32)+np.array(it.get("color",[250,246,238]),np.float32)
    sh=it.get("shadow",[3,4,5,0.45]); A=a*it.get("opacity",1.0)
    if sh:
        dx,dy,bl,op=sh[:4]; sc=np.array(sh[4] if len(sh)>4 else [0,0,0],np.float32)   # optional 5th value: shadow/glow colour
        s=cv2.GaussianBlur(a,(0,0),max(bl*K,0.5)); s=np.roll(np.roll(s,int(dy*K),0),int(dx*K),1)*op
        # merge: shadow under text
        Aout=A+s*(1-A); col=(col*A[...,None]+sc*(s*(1-A))[...,None])/np.maximum(Aout[...,None],1e-4); A=Aout
    box=(int(xl+b[0]),int(yb+b[1]),int(xl+b[2]),int(yb+b[3]))
    return col,A,X0,Y0,box
SPR=[sprite(it) for it in E["items"]]

def item_alpha(it,t):
    if t<it["t_in"] or t>=it["t_out"]: return 0.0,None
    fi=it.get("fade",0.16)
    a=1.0 if fi<=0 else min(1.0,(t-it["t_in"])/fi)
    fl=it.get("flash")          # list of [t,"box"|"text"] switch points before steady text
    mode="text"
    if fl:
        for ft,md in fl:
            if t>=ft: mode=md
    return a,mode

# ---------- segmentation (face centre + person mask) ----------
o=vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=SKILL+"assets/multiclass.tflite"),running_mode=vision.RunningMode.VIDEO,output_confidence_masks=True)
SEG=vision.ImageSegmenter.create_from_options(o)
def segment(small,ms):
    r=SEG.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(small)),int(ms))
    cm=[c.numpy_view().squeeze() for c in r.confidence_masks]
    person=1-cm[0]; face=cm[3] if len(cm)>3 else person
    return person,face

def cam_at(t):
    for c in E["cams"]:
        if c["t0"]<=t<c["t1"]: return c
    return E["cams"][-1]

GL=E.get("grade",SKILL+"assets/grade.cube")
vf=f"lut3d={GL}" if GL else "null"
dec=["ffmpeg","-v","error","-ss",str(T0),"-i",SRC,"-t",str(DUR),"-vf",f"fps={FPS},{vf}","-f","rawvideo","-pix_fmt","rgb24","-"]
enc=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{WO}x{HO}","-r",str(FPS),"-i","-","-ss",str(T0),"-t",str(DUR),"-i",SRC,"-map","0:v","-map","1:a","-shortest",
     "-c:v","libx264","-preset","medium",*(["-b:v","24M","-maxrate","30M","-bufsize","48M"] if WO>2000 else ["-crf","17"]),
     "-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",OUT]
pd=subprocess.Popen(dec,stdout=subprocess.PIPE,bufsize=10**8); pe=subprocess.Popen(enc,stdin=subprocess.PIPE)
n=0; prevcam=None; pm=None; fx=fy=None; ms=0
yy,xx=np.mgrid[0:HO//4,0:WO//4].astype(np.float32)
while True:
    buf=pd.stdout.read(SW*SH*3)
    if len(buf)<SW*SH*3: break
    src=np.frombuffer(buf,np.uint8).reshape(SH,SW,3); t=T0+n/FPS
    c=cam_at(t); z=c["z"]; cw,ch=BW/z,BH/z; x0=c["x0"]*SW; y0=c["y0"]*SH
    fr=cv2.resize(src[int(y0):int(y0+ch),int(x0):int(x0+cw)],(WO,HO),interpolation=cv2.INTER_LINEAR if z>1.0 else cv2.INTER_AREA)
    cut = prevcam is not c; prevcam=c
    SWs,SHs=(640,360) if FW>FH else (360,640)
    small=cv2.resize(fr,(SWs,SHs),interpolation=cv2.INTER_AREA); ms+=20
    person,face=segment(small,ms)
    if cut or pm is None: pm=person
    else: pm=0.5*pm+0.5*person
    ys_,xs_=np.where(face>0.5)
    if len(xs_)>50:
        cx,cy=xs_.mean()/SWs*WO,ys_.mean()/SHs*HO
        if cut or fx is None: fx,fy=cx,cy
        else: fx,fy=0.85*fx+0.15*cx,0.85*fy+0.15*cy
    elif fx is None: fx,fy=WO*0.47,HO*0.35
    out=fr.astype(np.float32)
    if c.get("blur"):
        q=cv2.resize(fr,(WO//4,HO//4),interpolation=cv2.INTER_AREA).astype(np.float32)
        sg=c.get("sigma",4.0)*WO/3840*4/ (WO/960) * (WO/960)  # sigma 4 at 960-wide
        sg=c.get("sigma",6.0)*(WO//4)/960
        bl=cv2.GaussianBlur(q,(0,0),sg)
        ca=c.get("ca",0.006)          # chromatic aberration: R out, B in, about frame centre
        if ca:
            h4,w4=bl.shape[:2]
            def rs(ch_,s):
                M_=np.float32([[s,0,(1-s)*w4/2],[0,s,(1-s)*h4/2]]); return cv2.warpAffine(ch_,M_,(w4,h4),borderMode=cv2.BORDER_REFLECT)
            bl[...,0]=rs(bl[...,0],1+ca); bl[...,2]=rs(bl[...,2],1-ca)
        # sharp oval around the face
        rx=c.get("rx",0.20)*WO/4; ry=c.get("ry",0.42)*HO/4
        d=np.hypot((xx-fx/4)/rx,(yy-(fy/4+ry*0.05))/ry)
        sharp=np.clip((1.35-d)/0.5,0,1)
        wgt=cv2.resize(1-sharp,(WO,HO),interpolation=cv2.INTER_LINEAR)[...,None]
        BL=cv2.resize(bl,(WO,HO),interpolation=cv2.INTER_LINEAR)
        out=out*(1-wgt)+BL*wgt
    pmF=None
    for it,(col,A,X0,Y0,box) in zip(E["items"],SPR):
        a,mode=item_alpha(it,t)
        if a<=0: continue
        if it.get("follow")=="face":   # single-word: centre under the face
            dx=int(np.clip(fx+it.get("fdx",0)*K,WO*0.2,WO*0.8)-it["x"]*K)
        else: dx=0
        if mode=="box":
            x1,y1,x2,y2=box; pdg=int(10*K)
            rr=Image.new("L",(x2-x1+2*pdg,y2-y1+2*pdg),0); ImageDraw.Draw(rr).rounded_rectangle((0,0,rr.width-1,rr.height-1),radius=int(8*K),fill=255)
            ra=np.asarray(rr,np.float32)/255; X1,Y1=x1-pdg+dx,y1-pdg
            sl=out[Y1:Y1+ra.shape[0],X1:X1+ra.shape[1]]; ra=ra[:sl.shape[0],:sl.shape[1],None]
            sl[:]=sl*(1-ra)+255*ra; continue
        h,w=A.shape; Xa,Ya=X0+dx,Y0
        xa0,ya0=max(Xa,0),max(Ya,0); xa1,ya1=min(Xa+w,WO),min(Ya+h,HO)
        if xa1<=xa0 or ya1<=ya0: continue
        aa=A[ya0-Ya:ya1-Ya,xa0-Xa:xa1-Xa]*a; cc=col[ya0-Ya:ya1-Ya,xa0-Xa:xa1-Xa]
        if it.get("behind"):
            if pmF is None:
                pmF=cv2.GaussianBlur(cv2.resize(np.clip((pm-0.35)/0.3,0,1).astype(np.float32),(WO,HO)),(0,0),2*K)
            aa=aa*(1-pmF[ya0:ya1,xa0:xa1])
        sl=out[ya0:ya1,xa0:xa1]; sl[:]=sl*(1-aa[...,None])+cc*aa[...,None]
    pe.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes()); n+=1
pe.stdin.close(); pe.wait(); print("done",n); os._exit(0)
