# Layout + checker for the combined vertical style. args: plan.json words.json face.json edl.json [--start S --end E]
# plan.json: {"src":..., "blocks":[{"type":..., "w":[i0,i1], ...}]}  (word indexes inclusive, into words.json)
# Block types
#   chest : reference A-roll captions. 1-3 word chunks, Inter Display SemiBold, centred under the chin on the shirt,
#           words build on their spoken frame, hard cut out.                                  (wide camera)
#   red   : chest captions + the block's keyword "key" as huge red Anton tucked BEHIND the top of the head (R&C A1 /
#           reference 'unfair' behind the subject). Optional "disp" text.                    (wide camera)
#   stack : punch-in. small Inter Display line + huge Inter Display Bold keyword under it (reference 'own work.'
#           lockup / R&C B stack), keyword enters with white-box flashes.                   (close camera)
#   card  : 1-frame negative flash, then a white full-frame card with black words building (reference interstitial).
#   hook  : big Inter Display words in the top band, keyword with box flash, camera re-frames every phrase.
#   pill  : extra element {"type":"pill","at":word_index,"text":"...","dur":1.4}  (reference '$10,000 Received')
import sys,json,subprocess,numpy as np
from PIL import ImageFont
a=sys.argv[1:]
def opt(n,d):
    if n in a: i=a.index(n); v=a[i+1]; del a[i:i+2]; return float(v)
    return d
TS=opt("--start",None); TE=opt("--end",None)
PJ,WJ,FJ,OJ=a[:4]
P=json.load(open(PJ)); W=json.load(open(WJ)); FACE=json.load(open(FJ))
SRC=P["src"]; FPS=P.get("fps",24); FR=1/FPS
st=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",SRC],capture_output=True,text=True).stdout)["streams"][0]
SW,SH=st["width"],st["height"]; OW,OH=1080,1920
ID="/usr/share/fonts/opentype/inter/"; AN="/home/user/Indris-Motion-Edit/.claude/skills/reference-style-edit/assets/Anton-Regular.ttf"
FF={"DM":ID+"InterDisplay-Medium.otf","DSB":ID+"InterDisplay-SemiBold.otf","DB":ID+"InterDisplay-Bold.otf","DXB":ID+"InterDisplay-ExtraBold.otf","A":AN}
def width(font,size,text,trk=0):
    f=ImageFont.truetype(FF[font],int(size)); return f.getlength(text)+trk*size*(len(text)-1)
def cap(font,size):   # cap-height and descender (px) for boxes
    f=ImageFont.truetype(FF[font],int(size)); b=f.getbbox("Hgy",anchor="ls"); return -b[1],b[3]
RED=[226,18,27]; WH=[255,255,255]
SAFE_T,SAFE_B,SAFE_X=150,1560,60       # Instagram reel UI: keep text inside

def face_at(t0,t1):
    """union face box (source fractions) over [t0,t1]"""
    rows=[r for r in FACE if r[1] is not None and t0-0.2<=r[0]<=t1+0.2]
    if not rows: rows=[r for r in FACE if r[1] is not None]
    A_=np.array([r[1:] for r in rows])
    return dict(cx=float(np.median(A_[:,0])),cy=float(np.median(A_[:,1])),x0=float(A_[:,2].min()),y0=float(A_[:,3].min()),x1=float(A_[:,4].max()),y1=float(A_[:,5].max()))
def make_cam(kind,fb,t0,t1):
    if kind=="wide": z=P.get("wide_z",1.0); cx=0.5; cy=0.5
    else:
        z=P.get("close_z",1.3); cx=fb["cx"]; cy=fb["cy"]+0.07          # face slightly above centre in the punch-in
    cw,ch=1/z,1/z; cx=min(max(cx,cw/2),1-cw/2); cy=min(max(cy,ch/2),1-ch/2)
    return dict(t0=round(t0,4),t1=round(t1,4),z=z,cx=cx,cy=cy,kind=kind)
def to_out(cam,x,y):
    cw=1/cam["z"]; x0=cam["cx"]-cw/2; y0=cam["cy"]-cw/2
    return (x-x0)/cw*OW,(y-y0)/cw*OH
def face_out(cam,fb):
    X0,Y0=to_out(cam,fb["x0"],fb["y0"]); X1,Y1=to_out(cam,fb["x1"],fb["y1"]); CX,CY=to_out(cam,fb["cx"],fb["cy"])
    return dict(x0=X0,y0=Y0,x1=X1,y1=Y1,cx=CX,cy=CY)

def chunks(i0,i1,maxw=3,maxc=16):
    out=[];cur=[]
    for i in range(i0,i1+1):
        w=W[i]["w"]
        if cur and (len(cur)>=maxw or len(" ".join(W[j]["w"] for j in cur+[i]))>maxc or W[i]["s"]-W[cur[-1]]["e"]>0.45): out.append(cur);cur=[]
        cur.append(i)
        if w[-1] in ".,?!": out.append(cur);cur=[]
    if cur: out.append(cur)
    return out

items=[];cams=[];inv=[];plan_txt=[];BRT=[]
def line_items(idx,font,size,cx,yb,t_out,trk=-0.02,color=WH,shadow=None,anchor_c=True,key=None,flash_key=False,behind=False,opacity=1.0,disp=None):
    """one line of words at final positions; each word appears on its own start"""
    txt=[disp.get(i,W[i]["w"]) if disp else W[i]["w"] for i in idx]
    full=" ".join(txt); tw=width(font,size,full,trk)
    if anchor_c: cx=min(max(cx,SAFE_X+tw/2+4),OW-SAFE_X-tw/2-4)
    x=cx-tw/2 if anchor_c else cx
    for k,i in enumerate(idx):
        pre=" ".join(txt[:k])+(" " if k else ""); xi=x+(width(font,size,pre,trk)+(trk*size if k else 0) if k else 0)
        it=dict(text=txt[k],font=font,size=size,x=round(xi,1),y=round(yb,1),anchor="l",trk=trk,color=color,
                t_in=round(W[i]["s"]+0.02,4),t_out=round(t_out,4),opacity=opacity)
        if shadow is not None: it["shadow"]=shadow
        if behind: it["behind"]=True
        if flash_key and i==key: t=it["t_in"]; it["flash"]=[[t,"box"],[t+FR,"text"],[t+2*FR,"box"],[t+3*FR,"text"]]
        items.append(it)
    return x,tw

def chest(idx_all,cam,fo,t_end,size=None):
    size=size or P.get("chest_size",64); asc,desc=cap("DSB",size)
    yb=max(fo["y1"]+P.get("chest_gap",70)+asc, 0)    # baseline: cap top sits chest_gap px under the chin
    cs=chunks(idx_all[0],idx_all[-1])
    for k,c in enumerate(cs):
        tout=W[cs[k+1][0]]["s"]+0.02 if k+1<len(cs) else t_end
        tout=min(tout,W[c[-1]]["e"]+1.0) if k+1<len(cs) else tout
        line_items(c,"DSB",size,fo["cx"],yb,tout,trk=-0.02,shadow=[0,3,8,0.45])
    return yb

B=P["blocks"]; nb=len(B)
def _idx(b):
    if "t" in b:
        ii=[i for i,w in enumerate(W) if b["t"][0]-0.005<=w["s"]<b["t"][1]-0.005]; b["w"]=[ii[0],ii[-1]]
    for k_ in ("key","kend"):
        if isinstance(b.get(k_),str):
            m=[i for i in range(b["w"][0],b["w"][1]+1) if W[i]["w"].lower().strip(".,?!")==b[k_].lower()]
            if not m: raise SystemExit(f"{k_} '{b[k_]}' not in block {b}")
            b[k_]=m[0] if k_=="key" else m[-1]
    if isinstance(b.get("at"),(float,)): b["at"]=min(range(len(W)),key=lambda i:abs(W[i]["s"]-b["at"]))
    if "lines" in b and b["lines"] and isinstance(b["lines"][0],str):   # card lines as text split points
        i0,i1=b["w"]; cut=[i for i in range(i0,i1+1) if W[i]["w"].lower().strip(".,?!")==b["lines"][1].lower()][0]
        b["lines"]=[list(range(i0,cut)),list(range(cut,i1+1))]
for b in B: _idx(b)
def bstart(b): return W[b["w"][0]]["s"] if "w" in b else None
for bi,b in enumerate(B):
    if b["type"]=="pill": continue
    i0,i1=b["w"]; t0=W[i0]["s"]
    nxt=[x for x in B[bi+1:] if "w" in x]
    t1=bstart(nxt[0]) if nxt else W[i1]["e"]+0.6
    if TS is not None and t1<TS: continue
    if TE is not None and t0>TE: continue
    t0c=0.0 if bi==0 else t0                      # cameras start on the block's first word
    kind={"stack":"close","hook":"close"}.get(b["type"],"wide")
    if b.get("cam"): kind=b["cam"]
    fb=face_at(t0c,t1); cam=make_cam(kind,fb,t0c,t1); fo=face_out(cam,fb)
    plan_txt.append(f"{t0:6.2f}-{t1:6.2f} {b['type']:6s} {kind:5s} | "+" ".join(W[i]["w"] for i in range(i0,i1+1)))
    T=b["type"]; key=b.get("key")
    if T=="card":
        # last frame before the card: negative flash; card covers the block; black words build in the centre
        cams.append(cam); inv.append([round(t0-FR+0.02,4),round(t0+0.02,4)])
        items.append(dict(type="card",t_in=round(t0+0.02,4),t_out=round(t1+0.02,4)))
        size=P.get("card_size",64); lines=b.get("lines") or [list(range(i0,i1+1))]
        for li,ln in enumerate(lines):
            yb=960+(li-(len(lines)-1)/2)*size*1.35+size*0.35
            line_items(ln,"DM",size,540,yb,t1+0.02,trk=-0.03,color=[12,12,12],shadow=0)
        continue
    if T=="broll":
        # client B-roll full frame (reference B-roll), lockup or chest line placed in the clip's open space
        cams.append(cam)
        items.append(dict(type="broll",src=P["clips"][b["clip"]],ss=b.get("ss",0),t_in=round(t0+0.02,4),t_out=round(t1+0.02,4),fade=b.get("fade",0.25),mode=b.get("mode","split"),panel=b.get("panel","fit"),face_y=b.get("face_y",0.25),top_blur=b.get("top_blur",P.get("top_blur",10)),**({"zoom":b["zoom"]} if "zoom" in b else {})))
        ty=b.get("ty",1480 if b.get("mode")=="full" else 0); ws=list(range(i0,i1+1))
        if key is not None:
            ke=b.get("kend",i1); small=[i for i in ws if i<key]; big=[i for i in ws if key<=i<=ke]; after=[i for i in ws if i>ke]; ss=P.get("stack_small",62); bs=b.get("big",150)
            bw=width("DB",bs," ".join(W[i]["w"] for i in big),-0.045)
            if bw>OW-2*SAFE_X-10: bs=bs*(OW-2*SAFE_X-10)/bw
            a1,_=cap("DM",ss); a2,_=cap("DB",bs)
            if not ty: ty=960-a2*0.45
            if after: line_items(after,"DM",ss,540,ty+a2-int(ss*0.05)+a1+int(bs*0.32),t1+0.02,trk=-0.03,shadow=[0,4,16,0.75])
            if small: line_items(small,"DM",ss,540,ty,t1+0.02,trk=-0.03,shadow=[0,4,16,0.75])
            line_items(big,"DB",bs,540,ty+a2-int(ss*0.05),t1+0.02,trk=-0.045,shadow=[0,6,22,0.8],key=key,flash_key=True)
        else:
            for c in chunks(i0,i1):
                tout=W[c[-1]]["e"]+0.5
                nx=[cc for cc in chunks(i0,i1) if W[cc[0]]["s"]>W[c[-1]]["s"]]
                if nx: tout=W[nx[0][0]]["s"]+0.02
                line_items(c,"DSB",b.get("size",64),540,ty or 960+cap("DSB",b.get("size",64))[0]/2,min(tout,t1+0.02),trk=-0.02,shadow=[0,4,16,0.75])
        BRT.append((t0+0.02,t1+0.02))
        continue
    if T=="hook":
        # reference hook: big display words build in the top band, keyword box flash; camera re-frames per phrase
        cams_h=b.get("frames",[[t0c,"close"]])
        for k,(ts,kd) in enumerate(cams_h):
            te=cams_h[k+1][0] if k+1<len(cams_h) else t1
            c2=make_cam(kd,face_at(ts,te),ts,te)
            if kd=="close2": c2=make_cam("close",face_at(ts,te),ts,te); c2["z"]=P.get("close2_z",1.5); c2["kind"]="close2"
            cams.append(c2)
        lines=b["lines"]; size=b.get("size",104); asc,_=cap("DM",size)
        fo2=face_out(cams[-len(cams_h)],fb); top=max(SAFE_T+asc, fo2["y0"]-40-(len(lines)-1)*size*1.0)
        for li,ln in enumerate(lines):
            tl=W[lines[li+1][0]]["s"]+0.02 if (b.get("swap") and li+1<len(lines)) else t1+0.02
            yb=top+(0 if b.get("swap") else li*size*1.0)
            line_items(ln,"DM" if key not in ln else "DM",size,540,yb,tl,trk=-0.035,shadow=[0,4,14,0.4],key=key,flash_key=True)
        continue
    cams.append(cam)
    if T=="chest":
        chest(list(range(i0,i1+1)),cam,fo,t1+0.02)
    elif T=="red":
        chest([i for i in range(i0,i1+1)],cam,fo,t1+0.02)
        disp=b.get("disp",W[key]["w"].strip(".,?!").upper())
        size=P.get("red_size",360); tw=width("A",size,disp)
        LIM=OW-2*SAFE_X-10
        if tw>LIM: size=size*LIM/tw; tw=LIM
        trk=0.0
        if tw<OW*0.80: trk=(OW*0.82-tw)/max(len(disp)-1,1)/size; tw=OW*0.82   # short words spread so they span the head
        f_=ImageFont.truetype(FF["A"],int(size)); hcap=-f_.getbbox("H",anchor="ls")[1]
        yb=max(fo["y0"]+P.get("red_tuck",0.06)*(fo["y1"]-fo["y0"]), SAFE_T+hcap)
        items.append(dict(text=disp,font="A",size=round(size,1),x=540,y=round(yb,1),anchor="c",trk=trk,color=RED,opacity=0.92,
                          behind=True,shadow=0,t_in=round(W[key]["s"]+0.02,4),t_out=round(t1+0.02,4),red=True))
    elif T=="stack":
        ke=b.get("kend",i1); small=[i for i in range(i0,i1+1) if i<key]; big=[i for i in range(i0,i1+1) if key<=i<=ke]; after=[i for i in range(i0,i1+1) if i>ke]
        ss=P.get("stack_small",62); bs=P.get("stack_big",150)
        bw=width("DB",bs," ".join(W[i]["w"] for i in big),-0.045)
        if bw>OW-2*SAFE_X-10: bs=bs*(OW-2*SAFE_X-10)/bw
        a1,_=cap("DM",ss); a2,_=cap("DB",bs)
        y_small=fo["y1"]+P.get("chest_gap",70)+a1; y_big=y_small+a2-int(ss*0.05)   # big word tucks right under the small line
        if small: line_items(small,"DM",ss,fo["cx"],y_small,t1+0.02,trk=-0.03,shadow=[0,3,10,0.45])
        line_items(big,"DB",bs,fo["cx"],y_big,t1+0.02,trk=-0.045,shadow=[0,5,16,0.5],key=key,flash_key=True)
        if after: line_items(after,"DM",ss,fo["cx"],y_big+a1+int(bs*0.32),t1+0.02,trk=-0.03,shadow=[0,3,10,0.45])
for b in B:
    if b["type"]!="pill": continue
    t=W[b["at"]]["s"]+0.02
    items.append(dict(type="pill",text=b["text"],icon=b.get("icon","✓"),x=b.get("x",780),y=b.get("y",420),size=b.get("size",46),t_in=round(t,4),t_out=round(t+b.get("dur",1.5),4)))
cams.sort(key=lambda c:c["t0"])
for c in cams[1:]: c["t0"]=round(c["t0"]+0.02,4)    # cut on the same frame as the captions change
for k in range(len(cams)-1): cams[k]["t1"]=cams[k+1]["t0"]
json.dump(dict(src=SRC,fps=FPS,cams=cams,items=items,invert=inv),open(OJ,"w"),indent=0)
print("\n".join(plan_txt))

# ---------------- checker ----------------
fontsz={}
def box(it):
    if it.get("type")=="pill":
        h=it["size"]*1.9; w=width("DSB",it["size"],it["text"])+h*1.4; return (it["x"]-w/2,it["y"]-h/2,it["x"]+w/2,it["y"]+h/2)
    a_,d_=cap(it["font"],it["size"]); w=width(it["font"],it["size"],it["text"],it.get("trk",0))
    x=it["x"]-(w/2 if it.get("anchor")=="c" else 0); return (x,it["y"]-a_,x+w,it["y"]+d_)
def cam_at(t):
    for c in cams:
        if c["t0"]-1e-6<=t<c["t1"]-1e-6: return c
    return cams[-1]
issues=0; T_=np.arange(TS or 0, (TE or W[-1]["e"]+0.5), 1/FPS)
seen=set()
for t in T_:
    vis=[it for it in items if it["t_in"]-1e-6<=t<it["t_out"]-1e-6 and it.get("type") not in("card","broll")]
    card=any(it.get("type")=="card" and it["t_in"]-1e-6<=t<it["t_out"]-1e-6 for it in items) or any(a_-1e-6<=t<b_-1e-6 for a_,b_ in BRT)
    c=cam_at(t); fb=face_at(t,t); fo=face_out(c,fb)
    for it in vis:
        x0,y0,x1,y1=box(it)
        if x0<SAFE_X-2 or x1>OW-SAFE_X+2 or y0<SAFE_T-30 or y1>SAFE_B:
            k=("off",id(it))
            if k not in seen: seen.add(k); issues+=1; print(f"  off-frame/unsafe {t:.2f} '{it['text']}' {int(x0)},{int(y0)},{int(x1)},{int(y1)}")
        if not card and not it.get("behind") and not(x1<fo["x0"]-8 or x0>fo["x1"]+8 or y1<fo["y0"]-8 or y0>fo["y1"]+8):
            k=("face",id(it))
            if k not in seen: seen.add(k); issues+=1; print(f"  caption on face {t:.2f} '{it['text']}' box {int(x0)},{int(y0)},{int(x1)},{int(y1)} face {int(fo['x0'])},{int(fo['y0'])},{int(fo['x1'])},{int(fo['y1'])}")
    for p in range(len(vis)):
        for q in range(p+1,len(vis)):
            A_,B_=box(vis[p]),box(vis[q])
            if vis[p].get("behind") or vis[q].get("behind"): continue
            if vis[p]["y"]==vis[q]["y"] and vis[p].get("type")!="pill": continue      # same line, built word by word
            if not(A_[2]<B_[0] or B_[2]<A_[0] or A_[3]<B_[1]-0 or B_[3]<A_[1]-0):
                big=max(vis[p]["size"],vis[q]["size"])
                if big>=140 and abs(vis[p]["y"]-vis[q]["y"])<big*1.2: continue    # designed lockup (small line + big word)
                k=("ov",id(vis[p]),id(vis[q]))
                if k not in seen: seen.add(k); issues+=1; print(f"  overlap {t:.2f} '{vis[p]['text']}' / '{vis[q]['text']}'")
print("issues:",issues); sys.exit(1 if issues else 0)
