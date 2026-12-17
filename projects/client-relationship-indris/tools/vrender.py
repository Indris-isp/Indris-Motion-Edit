# Vertical (9:16) renderer for the combined style: R&C look (grade, lens blur, red Anton behind the head,
# white-box flashes, film burns afterwards) + the new reference's A-roll placement (small chest captions under
# the chin, big display words, white cards, 1-frame negative flash, UI pill pop, hard-cut word builds).
# args: edl.json out.mp4 T0 DUR WOUT     (WOUT 1080 = 1080x1920 preview, 2160 = 4K 2160x3840)
# EDL coordinates are authored on a 1080x1920 frame; everything scales by K=WOUT/1080.
import sys,os,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
SK="/home/user/Indris-Motion-Edit/.claude/skills/reference-style-edit/assets/"
E=json.load(open(sys.argv[1])); OUT=sys.argv[2]; T0=float(sys.argv[3]); DUR=float(sys.argv[4]); WO=int(sys.argv[5]); HO=WO*16//9
K=WO/1080; FPS=E.get("fps",24); SRC=E["src"]
st=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",SRC],capture_output=True,text=True).stdout)["streams"][0]
SW,SH=st["width"],st["height"]
ID="/usr/share/fonts/opentype/inter/"
FONTS={"R":ID+"Inter-Regular.otf","M":ID+"Inter-Medium.otf","SB":ID+"Inter-SemiBold.otf","B":ID+"Inter-Bold.otf",
       "DR":ID+"InterDisplay-Regular.otf","DM":ID+"InterDisplay-Medium.otf","DSB":ID+"InterDisplay-SemiBold.otf","DB":ID+"InterDisplay-Bold.otf",
       "DXB":ID+"InterDisplay-ExtraBold.otf","A":SK+"Anton-Regular.ttf"}
_fc={}
def F(k,s):
    s=int(round(s))
    if (k,s) not in _fc: _fc[k,s]=ImageFont.truetype(FONTS[k],s)
    return _fc[k,s]

def layout(it):
    """glyph positions with tracking; returns font, list of (char,x), width"""
    f=F(it["font"],it["size"]*K); t=it["text"]; trk=it.get("trk",0)*it["size"]*K   # trk = fraction of size (e.g. -0.03)
    xs=[];x=0.0
    for i,ch in enumerate(t):
        xs.append(x); x+=f.getlength(ch)+(trk if i<len(t)-1 else 0)
        if i<len(t)-1: x+=f.getlength(t[i:i+2])-f.getlength(t[i])-f.getlength(t[i+1])   # kerning
    return f,list(zip(t,xs)),x

def sprite(it):
    f,gl,w=layout(it)
    a_=it.get("anchor","c"); xl=it["x"]*K-(w/2 if a_=="c" else w if a_=="r" else 0); yb=it["y"]*K
    asc,desc=f.getmetrics(); pad=int(50*K)
    X0=int(xl)-pad; Y0=int(yb-asc)-pad; WW=int(w)+2*pad; HH=asc+desc+2*pad
    m=Image.new("L",(WW,HH),0); dr=ImageDraw.Draw(m)
    for ch,x in gl: dr.text((xl-X0+x,yb-Y0),ch,font=f,fill=255,anchor="ls")
    a=np.asarray(m,np.float32)/255
    col=np.zeros((HH,WW,3),np.float32)+np.array(it.get("color",[255,255,255]),np.float32)
    A=a*it.get("opacity",1.0); sh=it.get("shadow",[0,3,6,0.35])
    if sh:
        dx,dy,bl,op=sh[:4]; sc=np.array(sh[4] if len(sh)>4 else [0,0,0],np.float32)
        s=cv2.GaussianBlur(a,(0,0),max(bl*K,0.5)); s=np.roll(np.roll(s,int(dy*K),0),int(dx*K),1)*op
        Ao=A+s*(1-A); col=(col*A[...,None]+sc*(s*(1-A))[...,None])/np.maximum(Ao[...,None],1e-4); A=Ao
    ys,xs=np.where(a>0.3)
    box=(X0+xs.min(),Y0+ys.min(),X0+xs.max(),Y0+ys.max()) if len(xs) else (X0,Y0,X0,Y0)
    return col,A,X0,Y0,box

ITEMS=E["items"]; SPR=[sprite(it) if it.get("type","text")=="text" else None for it in ITEMS]

def pill_sprite(it,s):
    """UI notification pill (reference '$10,000 Received'): green rounded box, dark text, small icon dot"""
    f=F("SB",it.get("size",34)*K*s); t=it["text"]; tw=f.getlength(t); h=int(it.get("size",34)*K*s*1.9); ic=int(h*0.55)
    w=int(tw+h*0.5+ic+h*0.35); im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),radius=int(h*0.22),fill=tuple(it.get("bg",[134,224,120]))+(255,))
    cx=int(h*0.3+ic/2); d.ellipse((cx-ic//2,h//2-ic//2,cx+ic//2,h//2+ic//2),fill=(20,40,20,255))
    d.text((cx,h//2),it.get("icon","✓"),font=F("B",ic*0.7),fill=tuple(it.get("bg",[134,224,120]))+(255,),anchor="mm")
    d.text((cx+ic//2+h*0.2,h//2),t,font=f,fill=(16,28,16,255),anchor="lm")
    return np.asarray(im,np.float32)

def active(it,t):
    if t<it["t_in"]-1e-6 or t>=it["t_out"]-1e-6: return None
    mode="text"
    for ft,md in it.get("flash",[]):
        if t>=ft-1e-6: mode=md
    return mode

# ---------- segmentation ----------
o=vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=SK+"multiclass.tflite"),running_mode=vision.RunningMode.VIDEO,output_confidence_masks=True)
SEG=vision.ImageSegmenter.create_from_options(o)
def cam_at(t):
    for c in E["cams"]:
        if c["t0"]-1e-6<=t<c["t1"]-1e-6: return c
    return E["cams"][-1]
BR={}
def top_blur(img,it):
    # split screen: the top (client) half is always blurred (user rule); reflect at the seam so the speaker never bleeds in
    sg=it.get("top_blur",10)*K
    return cv2.GaussianBlur(img,(0,0),sg,borderType=cv2.BORDER_REFLECT) if sg>0 else img
def broll_frame(it,t):
    # lazily stream the clip segment (cover-fit 9:16, no grade, no blur); returns float32 frame
    k=id(it)
    if k not in BR:
        bh=HO//2 if it.get("panel")=="fill" else HO
        cmd=["ffmpeg","-v","error","-ss",str(it["ss"]+max(0,t-it["t_in"])),"-i",it["src"],"-vf",f"fps={FPS},scale={WO}:{bh}:force_original_aspect_ratio=increase,crop={WO}:{bh}","-f","rawvideo","-pix_fmt","rgb24","-"]
        BR[k]=[subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=10**8),None,bh]
    b=BR[k]; raw=b[0].stdout.read(WO*b[2]*3)
    if len(raw)==WO*b[2]*3: b[1]=np.frombuffer(raw,np.uint8).reshape(b[2],WO,3).astype(np.float32)
    return b[1]
def in_rng(lst,t): return any(a-1e-6<=t<b-1e-6 for a,b in lst)

GL=E.get("grade",SK+"grade.cube")
dec=["ffmpeg","-v","error","-ss",str(T0),"-i",SRC,"-t",str(DUR),"-vf",f"fps={FPS},lut3d={GL}","-f","rawvideo","-pix_fmt","rgb24","-"]
enc=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{WO}x{HO}","-r",str(FPS),"-i","-","-ss",str(T0),"-t",str(DUR),"-i",SRC,
     "-map","0:v","-map","1:a","-shortest","-c:v","libx264","-preset","medium",*(["-b:v","30M","-maxrate","38M","-bufsize","60M"] if WO>1500 else ["-crf","16"]),
     "-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",OUT]
pd=subprocess.Popen(dec,stdout=subprocess.PIPE,bufsize=10**8); pe=subprocess.Popen(enc,stdin=subprocess.PIPE)
n=0; prev=None; pm=None; fx=fy=None
q4=(WO//4,HO//4); yy,xx=np.mgrid[0:q4[1],0:q4[0]].astype(np.float32)
while True:
    buf=pd.stdout.read(SW*SH*3)
    if len(buf)<SW*SH*3: break
    src=np.frombuffer(buf,np.uint8).reshape(SH,SW,3); t=round(T0+n/FPS,4)
    c=cam_at(t); z=c["z"]; cw,ch=SW/z,SH/z
    x0=float(np.clip(c.get("cx",0.5)*SW-cw/2,0,SW-cw)); y0=float(np.clip(c.get("cy",0.5)*SH-ch/2,0,SH-ch))
    M=np.float32([[WO/cw,0,-x0*WO/cw],[0,HO/ch,-y0*HO/ch]])
    fr=cv2.warpAffine(src,M,(WO,HO),flags=cv2.INTER_CUBIC if z>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    cut=prev is not c; prev=c
    small=cv2.resize(fr,(256,456),interpolation=cv2.INTER_AREA)
    cm=SEG.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(small)),int(n*1000/FPS)).confidence_masks
    person=1-cm[0].numpy_view().squeeze(); face=cm[3].numpy_view().squeeze()
    pm=person if (cut or pm is None) else 0.5*pm+0.5*person
    ys_,xs_=np.where(face>0.5)
    if len(xs_)>30:
        cx_,cy_=xs_.mean()/256*WO,ys_.mean()/456*HO
        fx,fy=(cx_,cy_) if (cut or fx is None) else (0.85*fx+0.15*cx_,0.85*fy+0.15*cy_)
    elif fx is None: fx,fy=WO*0.45,HO*0.39
    out=fr.astype(np.float32)
    # ---- lens blur: sharp oval around the face, Gaussian + slight chromatic fringe outside (R&C, never off)
    if c.get("blur",True):
        q=cv2.resize(fr,q4,interpolation=cv2.INTER_AREA).astype(np.float32)
        bl=cv2.GaussianBlur(q,(0,0),c.get("sigma",5.5)*q4[0]/540)
        h4,w4=bl.shape[:2]; ca=0.006
        for chn,s in ((0,1+ca),(2,1-ca)):
            Mx=np.float32([[s,0,(1-s)*w4/2],[0,s,(1-s)*h4/2]]); bl[...,chn]=cv2.warpAffine(bl[...,chn],Mx,(w4,h4),borderMode=cv2.BORDER_REFLECT)
        rx=c.get("rx",0.40)*q4[0]; ry=c.get("ry",0.30)*q4[1]
        d=np.hypot((xx-fx/4)/rx,(yy-(fy/4+ry*0.25))/ry); sharp=np.clip((1.3-d)/0.5,0,1)
        wgt=cv2.resize(1-sharp,(WO,HO))[...,None]; out=out*(1-wgt)+cv2.resize(bl,(WO,HO))*wgt
    # ---- B-roll (client footage): replaces the A-roll, fades up like the reference's article page
    for it in ITEMS:
        if it.get("type")=="broll" and active(it,t) is not None:
            bf=broll_frame(it,t)
            if bf is not None:
                fa=min(1.0,(t-it["t_in"]+1/FPS)/it.get("fade",0.25)) if it.get("fade",0.25)>0 else 1.0
                if "zoom" in it:   # slow push-in
                    zz=1+it["zoom"]*(t-it["t_in"])/max(it["t_out"]-it["t_in"],0.1); Mz=np.float32([[zz,0,(1-zz)*WO/2],[0,zz,(1-zz)*HO/2]])
                    bf=cv2.warpAffine(bf,Mz,(WO,HO),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                if it.get("mode")=="split" and it.get("panel")=="fill":
                    H2=HO//2; ys=int(np.clip(fy-HO*it.get("face_y",0.25),0,HO-H2))
                    new=np.empty_like(out); new[:H2]=top_blur(bf[:H2],it); new[H2:]=out[ys:ys+H2][:HO-H2]
                    out=out*(1-fa)+new*fa if fa<1 else new
                elif it.get("mode")=="split":
                    # top half: client clip contained, on a blurred + dimmed copy of itself; bottom half: the speaker
                    H2=HO//2; bg=cv2.resize(bf,(WO//8,HO//8),interpolation=cv2.INTER_AREA)
                    bg=cv2.GaussianBlur(bg,(0,0),6)*0.55; bg=cv2.resize(bg,(WO,HO))
                    sc=H2*0.92/HO; pw,ph=int(WO*sc),int(HO*sc); px,py=(WO-pw)//2,(H2-ph)//2
                    panel=cv2.resize(bf,(pw,ph),interpolation=cv2.INTER_AREA)
                    top=bg[(HO-H2)//2:(HO-H2)//2+H2].copy()
                    m=np.zeros((ph,pw),np.uint8); r_=int(28*K); cv2.rectangle(m,(r_,0),(pw-r_,ph),255,-1); cv2.rectangle(m,(0,r_),(pw,ph-r_),255,-1)
                    for cx_,cy_ in ((r_,r_),(pw-r_,r_),(r_,ph-r_),(pw-r_,ph-r_)): cv2.circle(m,(cx_,cy_),r_,255,-1,cv2.LINE_AA)
                    mf=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),0.8)
                    sh_=cv2.GaussianBlur(np.pad(mf,((0,0),(0,0))),(0,0),18*K)*0.55
                    sl=top[py+int(10*K):py+int(10*K)+ph,px:px+pw]; sl[:]=sl*(1-sh_[:sl.shape[0],:,None])
                    sl=top[py:py+ph,px:px+pw]; sl[:]=sl*(1-mf[...,None])+panel*mf[...,None]
                    ys=int(np.clip(fy-HO*it.get("face_y",0.20),0,HO-H2))
                    bot=out[ys:ys+H2].copy()
                    new=np.empty_like(out); new[:H2]=top_blur(top,it); new[H2:]=bot[:HO-H2]
                    out=out*(1-fa)+new*fa if fa<1 else new
                else:
                    out=out*(1-fa)+bf*fa
    # ---- negative flash (reference: 1 frame before a white card)
    if in_rng(E.get("invert",[]),t): out=255-out
    pmF=None
    for it,spr in zip(ITEMS,SPR):
        mode=active(it,t)
        if mode is None: continue
        ty=it.get("type","text")
        if ty=="broll": continue
        if ty=="card":     # full-frame white card (reference)
            out[:]=np.array(it.get("color",[255,255,255]),np.float32); continue
        if ty=="pill":     # pop: 0.55 -> 1.08 -> 1.0 over 3 frames
            k=int(round((t-it["t_in"])*FPS)); s=[0.55,0.85,1.08][k] if k<3 else 1.0
            P=pill_sprite(it,s); h,w=P.shape[:2]; Xa=int(it["x"]*K-w/2); Ya=int(it["y"]*K-h/2)
            sl=out[Ya:Ya+h,Xa:Xa+w]; a=P[:sl.shape[0],:sl.shape[1],3:4]/255; sl[:]=sl*(1-a)+P[:sl.shape[0],:sl.shape[1],:3]*a; continue
        col,A,X0,Y0,box=spr
        dx=int(np.clip(fx-it["x"]*K,-WO*0.2,WO*0.2)) if it.get("follow")=="face" else 0
        if mode=="box":    # white highlight box with the word knocked out in black (both references)
            x1,y1,x2,y2=box; pg=int(it.get("boxpad",12)*K)
            rr=Image.new("L",(x2-x1+2*pg,y2-y1+2*pg),0); ImageDraw.Draw(rr).rectangle((0,0,rr.width-1,rr.height-1),fill=255)
            ra=np.asarray(rr,np.float32)/255; X1,Y1=x1-pg+dx,y1-pg
            sl=out[max(Y1,0):Y1+ra.shape[0],max(X1,0):X1+ra.shape[1]]; ra=ra[max(-Y1,0):max(-Y1,0)+sl.shape[0],max(-X1,0):max(-X1,0)+sl.shape[1],None]
            sl[:]=sl*(1-ra)+255*ra
            h,w=A.shape; Xa,Ya=X0+dx,Y0; xa0,ya0=max(Xa,0),max(Ya,0); xa1,ya1=min(Xa+w,WO),min(Ya+h,HO)
            ab=A[ya0-Ya:ya1-Ya,xa0-Xa:xa1-Xa]   # text alpha (shadow included) drawn black on the white box
            sl=out[ya0:ya1,xa0:xa1]; sl[:]=sl*(1-ab[...,None])+np.float32(10)*ab[...,None]
            continue
        h,w=A.shape; Xa,Ya=X0+dx,Y0; xa0,ya0=max(Xa,0),max(Ya,0); xa1,ya1=min(Xa+w,WO),min(Ya+h,HO)
        if xa1<=xa0 or ya1<=ya0: continue
        aa=A[ya0-Ya:ya1-Ya,xa0-Xa:xa1-Xa].copy(); cc=col[ya0-Ya:ya1-Ya,xa0-Xa:xa1-Xa]
        if it.get("behind"):
            if pmF is None: pmF=cv2.GaussianBlur(cv2.resize(np.clip((pm-0.35)/0.3,0,1).astype(np.float32),(WO,HO)),(0,0),2*K)
            aa*=1-pmF[ya0:ya1,xa0:xa1]
        sl=out[ya0:ya1,xa0:xa1]; sl[:]=sl*(1-aa[...,None])+cc*aa[...,None]
    pe.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes()); n+=1
pe.stdin.close(); pe.wait(); print("done",n); os._exit(0)
