# Build the edit list (EDL) for the reference style, then check it.
# args: source.mp4 words.json face.json keys.txt out_edl.json [--start T] [--end T]
#   words.json : [{"w": "Neega", "s": 0.06, "e": 0.20}, ...]  final caption spelling, punctuation kept ("panneenga,")
#   keys.txt   : one keyword per line (lower-case, as spelled in words.json) -> big red words.
#                Optional display name after a tab: "contract-padi<TAB>CONTRACT"
# Cycle: A1 (small words around the head + big red word BEHIND the head)
#        A2 (row of small words under the chin + red word flashing IN FRONT)
#        B  (1.32x punch-in close-up, stacked mixed-weight text beside the face)
#        C  (wide shot, one bold word at a time on the chest, follows the face)
# Exits 1 if the checker finds a caption on the face/chin or two captions touching.
import json,re,sys,subprocess,os,numpy as np
from PIL import ImageFont
SKILL=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
a=sys.argv[1:]
def opt(n,d):
    if n in a: i=a.index(n); v=float(a[i+1]); del a[i:i+2]; return v
    return d
START=opt("--start",0.0); END_O=opt("--end",None)
STRONG="--strong-shadow" in a      # darker text shadow for bright backgrounds (sky, windows)
if STRONG: a.remove("--strong-shadow")
BLACK="--black-text" in a          # black captions with a soft light glow instead of white ones
if BLACK: a.remove("--black-text")
SRC,WJ,FJ,KJ,OUT=a[:5]
W=json.load(open(WJ)); FACE=json.load(open(FJ))
KEYS={};
for l in open(KJ,encoding="utf-8"):
    l=l.rstrip("\n")
    if l.strip():
        k,_,n=l.partition("\t"); KEYS[k.strip().lower()]=n.strip() or None
pr=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height:stream_side_data=rotation:format=duration","-select_streams","v:0","-of","json",SRC],capture_output=True,text=True).stdout)
st=pr["streams"][0]; SW,SH=st["width"],st["height"]
if any(abs(int(float(d.get("rotation",0))))==90 for d in st.get("side_data_list",[])): SW,SH=SH,SW
DURV=float(pr["format"]["duration"]); END=min(END_O or 1e9,DURV-0.05)
VERT=SH>SW            # phone footage in portrait: 9:16 output (1080x1920), layout below the chin
FW,FH=(1080,1920) if VERT else (1920,1080)
BW=min(SW,SH*FW/FH); BH=BW*FH/FW
SAFE_B=FH-400 if VERT else FH     # vertical: keep captions above the Instagram caption/UI zone
def inter(n):
    for d in ["/usr/share/fonts/opentype/inter/",SKILL+"assets/fonts/"]:
        for e in ("otf","ttf"):
            if os.path.exists(d+f"Inter-{n}.{e}"): return d+f"Inter-{n}.{e}"
    raise SystemExit("Inter font missing: run scripts/setup.sh")
FN={"M":inter("Medium"),"B":inter("Bold"),"SB":inter("SemiBold"),"R":inter("Regular"),"A":SKILL+"assets/Anton-Regular.ttf"}
_f={}
def font(k,s):
    s=max(8,int(round(s)))
    if (k,s) not in _f: _f[k,s]=ImageFont.truetype(FN[k],s)
    return _f[k,s]
def wid(k,s,t): return font(k,s).getlength(t)
WH=[250,246,238]; RED=[226,18,27]
LAG=0.02   # captions appear on the word (never before it is spoken); user asked for this
def clean(w): return re.sub(r"[.,?!]+$","",w)
def disp(w,cap=False):
    t=clean(w)
    if cap and t: t=t[0].upper()+t[1:]
    return t

# ---------- cameras (fractions of the source frame; crop = (BW/z) x (BH/z)) ----------
CWF=lambda z: BW/z/SW; CHF=lambda z: BH/z/SH
def face_src(t0,t1,pad=0.3):     # layout keeps clear of the face from pad s before to pad s after
    v=[r for r in FACE if t0-pad<=r[0]<=t1+pad and r[1] is not None]
    if not v:      # gap in the face track (e.g. past its last sample): use the nearest tracked face
        g=[r for r in FACE if r[1] is not None]
        v=[min(g,key=lambda r:abs(r[0]-(t0+t1)/2))] if g else [[0,0.45,0.4,0.34,0.06,0.56,0.70]]
    v=np.array(v)
    return dict(cx=float(np.median(v[:,1])),cy=float(np.median(v[:,2])),x0=float(v[:,3].min()),y0=float(v[:,4].min()),x1=float(v[:,5].max()),y1=float(v[:,6].max()))
def mkcam(z,fx_out,fy_out,t0,t1,**kw):
    f=face_src(t0,t1); cw,ch=CWF(z),CHF(z)
    x0=min(max(f["cx"]-fx_out*cw,0),1-cw); y0=min(max(f["cy"]-fy_out*ch,0),1-ch)
    return dict(z=z,x0=x0,y0=y0,blur=1,rx=kw.get("rx",0.36 if VERT else 0.16),ry=kw.get("ry",0.30 if VERT else 0.40),sigma=5.5)
def to_out(x,y,c): return ((x-c["x0"])/CWF(c["z"])*FW,(y-c["y0"])/CHF(c["z"])*FH)
def face_out(t0,t1,c,pad=0.3):
    f=face_src(t0,t1,pad); p=to_out(f["x0"],f["y0"],c); q=to_out(f["x1"],f["y1"],c); m=to_out(f["cx"],f["cy"],c)
    return dict(L=p[0],T=p[1],R=q[0],B=q[1],cx=m[0],cy=m[1])

# ---------- phrases ----------
ws=[w for w in W if START<=w["s"]<END]
PH=[];cur=[]
for w in ws:
    if cur and (w["s"]-cur[-1]["e"]>0.45 or len(cur)>=6): PH.append(cur);cur=[]
    cur.append(w)
    if w["w"][-1:] in ".,?!": PH.append(cur);cur=[]
if cur: PH.append(cur)
M=[]
for ph in PH:
    if M and (M[-1][-1]["e"]-M[-1][0]["s"]<1.3 or ph[-1]["e"]-ph[0]["s"]<0.7) and len(M[-1])+len(ph)<=8: M[-1]=M[-1]+ph
    else: M.append(ph)
PH=M

cams=[]; items=[]
def add_cam(t,c):
    if cams: cams[-1]["t1"]=t
    c=dict(c); c["t0"]=t if cams else 0.0; c["t1"]=999; cams.append(c)
def sm(t,ti,to,x,y,anchor="l",size=62):
    d={"text":t,"t_in":ti,"t_out":to,"x":x,"y":y,"font":"M","size":size,"color":WH,"anchor":anchor,"fade":0.16,"opacity":0.96}
    if STRONG: d["shadow"]=[2,3,10,0.85]
    return d
def keyidx(ph):
    for i,w in enumerate(ph):
        if clean(w["w"]).lower() in KEYS: return i
    return None
def bigtext(ph,i):
    k=clean(ph[i]["w"]).lower()
    if i+1<len(ph) and f"{k} {clean(ph[i+1]['w']).lower()}" in KEYS:      # two-word keys, e.g. "video editing"
        kk=f"{k} {clean(ph[i+1]['w']).lower()}"; return (KEYS[kk] or kk).upper(),2
    return (KEYS[k] or k.split("-")[0]).upper(),1
def fit(k,s,t,maxw):
    w=wid(k,s,t); return s if w<=maxw else s*maxw/w
for k in list(KEYS):
    if " " in k: KEYS[k.split()[0]]=KEYS.get(k.split()[0])   # first word triggers the pair

def A1(ph,te,c):
    fo=face_out(ph[0]["s"],te,c); Lx=fo["L"]-45; Rx=fo["R"]+45
    k=keyidx(ph); out=[]; skip=set(); kin=None
    if k is not None:
        t,n=bigtext(ph,k); skip={k+j for j in range(n)}
        size=min(540,540*1505/wid("A",540,t)); wn=wid("A",size,t)
        trk=max(0,(1380-wn)/max(len(t)-1,1)) if len(t)>1 else 0
        side=min(Lx-50,1870-Rx)<260 and max(Lx-50,1870-Rx)>=520     # head near an edge (e.g. side-on shot)
        if side:      # no extra tracking: put the word in the open side, tucked a little behind the head
            trk=0; left=(Lx-50)>(1870-Rx)
            bx=(fo["L"]+170-wn/2) if left else (fo["R"]-170+wn/2)
        else: bx=fo["cx"]
        tot=wn+trk*(len(t)-1); half=max(0,(FW-tot)/2-40)      # keep the whole word on screen
        bx=min(max(bx,FW/2-half),FW/2+half)
        out.append({"text":t,"t_in":ph[k]["s"]+LAG,"t_out":te,"x":bx,"y":727,"font":"A","size":size,"color":RED,"anchor":"c","fade":0.06,"opacity":0.9,"behind":1,"shadow":None,"trk":trk})
        kin=ph[k]["s"]+LAG; rows_pre=[566]; rows_post=[150]
    else: rows_pre=[566,150,360]; rows_post=[]
    sides=[sd for sd,rm in ((True,Lx-50),(False,1870-Rx)) if rm>=260] or [Lx-50>=1870-Rx]
    if len(sides)==1:                     # head near one edge: use only the open side, one word per row
        rows_pre=[y for r in rows_pre for y in (r,r-100)]; rows_post=[y for r in rows_post for y in (r-10,r+70)]
    ns=len(sides)
    pend=[]; slot=0; post=False
    for i,w in enumerate(ph):
        if i in skip: continue
        if kin is not None and i>k and not post:
            for it in pend: it["t_out"]=min(it["t_out"],kin-0.02)
            pend=[]; slot=0; post=True
        rows=rows_post if post else rows_pre
        if slot>=ns*len(rows):
            nxt=w["s"]-0.02
            for it in pend: it["t_out"]=nxt
            pend=[]; slot=0
        r=rows[slot//ns]; left=sides[slot%ns]; slot+=1
        t=disp(w["w"],cap=(i==0)); room=(Lx-50) if left else (1870-Rx)
        it=sm(t,w["s"]+LAG,te,(Lx if left else Rx),r+(0 if left else -10),"r" if left else "l",fit("M",62,t,max(room,180)))
        out.append(it); pend.append(it)
    if kin is not None and not post:
        for it in pend: it["t_out"]=min(it["t_out"],kin-0.02)
    return out
def A2(ph,te,c):
    fo=face_out(ph[0]["s"],te,c); rowy=max(690,fo["B"]+75)
    X0,X1=80,1840
    if BLACK:      # black text needs the bright part of the frame: beside the head on its open side, not below the chin
        lo,ro=fo["L"]-45-60,1860-(fo["R"]+45)
        if max(lo,ro)>=700 and min(lo,ro)<260:
            X0,X1=(80,fo["L"]-60) if lo>ro else (fo["R"]+60,1840); rowy=330
    CX,RW=(X0+X1)/2,X1-X0
    k=keyidx(ph); out=[]; small=list(enumerate(ph))
    if k is not None:
        t,n=bigtext(ph,k); skip={k+j for j in range(n)}; small=[(i,w) for i,w in small if i not in skip]
        cap=min(210,1060-(rowy+38)); size=fit("A",240*cap/210,t,min(1500,RW-40)); capr=size*210/240
        ts=ph[k]["s"]+LAG
        out.append({"text":t,"t_in":ts,"t_out":te,"x":CX,"y":rowy+38+capr,"font":"A","size":size,"color":RED,"anchor":"c","fade":0,"shadow":[6,6,6,0.6],
                    "flash":[[ts,"box"],[ts+0.02,"text"],[ts+0.04,"box"],[ts+0.06,"text"]]})
    nr=4 if RW>1500 else 3; rowsets=[small[i:i+nr] for i in range(0,len(small),nr)]
    jit=[0,12,18,-14] if rowy<=700 else [0,6,10,-6]
    for ri,rs in enumerate(rowsets):
        texts=[disp(w["w"],cap=(i==0)) for i,w in rs]; fs=62; widths=[wid("M",fs,t) for t in texts]
        gap=(min(1480,RW-60)-sum(widths))/max(len(rs)-1,1) if len(rs)>1 else 0
        gap=max(60 if RW>1500 else 40,min(gap,260)); total=sum(widths)+gap*(len(rs)-1)
        if total>RW-40: sc=(RW-40)/total; fs=62*sc; widths=[wid("M",fs,t) for t in texts]; gap=gap*sc; total=sum(widths)+gap*(len(rs)-1)
        x=CX-total/2
        tend=rowsets[ri+1][0][1]["s"]+LAG-0.02 if ri+1<len(rowsets) else te
        for j,((i,w),t) in enumerate(zip(rs,texts)):
            out.append(sm(t,w["s"]+LAG,tend,x,rowy+jit[j],size=fs)); x+=widths[j]+gap
    return out
def Bstack(ph,te):
    cam=mkcam(1.32,0.33,0.36,ph[0]["s"],te,rx=0.22,ry=0.45)
    fo=face_out(ph[0]["s"]-0.2,te+0.2,cam)
    spec=[("B",95,0,470),("R",66,None,470),("SB",92,-30,570),("R",72,300,662)]
    out=[]; groups=[ph[i:i+4] for i in range(0,len(ph),4)]; right_side=fo["R"]+60<1250
    for gi,g in enumerate(groups):
        tend=groups[gi+1][0]["s"]+LAG-0.02 if gi+1<len(groups) else te
        texts=[disp(w["w"],cap=(j in (0,2))) for j,w in enumerate(g)]; sizes=[spec[j][1] for j in range(len(g))]
        def layout(sizes,left):
            xs=[left+wid("B",sizes[0],texts[0])+28*sizes[0]/95 if spec[j][2] is None else left+spec[j][2]*sizes[0]/95 for j in range(len(texts))]
            return xs,max(x+wid(spec[j][0],sizes[j],t) for j,(x,t) in enumerate(zip(xs,texts)))
        for _ in range(8):
            if right_side:
                xs,right=layout(sizes,fo["R"]+70)
                if right<=1870: break
            else:
                xs,right=layout(sizes,0); xs,right=layout(sizes,fo["L"]-70-right)
                if min(xs)>=50: break
            sizes=[s*0.9 for s in sizes]
        for j,(w,t) in enumerate(zip(g,texts)):
            out.append({"text":t,"t_in":w["s"]+LAG,"t_out":tend,"x":xs[j],"y":470+(spec[j][3]-470)*sizes[0]/95,"font":spec[j][0],"size":sizes[j],"color":WH,"fade":0.12 if j else 0.10})
    return cam,out
def Csingle(wl,te,c):
    out=[]
    for j,w in enumerate(wl):
        nx=wl[j+1]["s"] if j+1<len(wl) else te
        a_,b_=w["s"]+LAG,min(nx+LAG-0.02,w["s"]+1.0)
        fo=face_out(a_,b_,c); y=max(905,fo["B"]+95); t=disp(w["w"],cap=True)
        if y<=1045 and not BLACK:
            out.append({"text":t,"t_in":a_,"t_out":b_,"x":960,"y":y,"font":"B","size":fit("B",92,t,900),"color":[255,255,255],"anchor":"c","fade":0,"follow":"face","shadow":[2,4,8,0.5]})
        else:
            r=fo["R"]+60<1500
            out.append({"text":t,"t_in":a_,"t_out":b_,"x":fo["R"]+60 if r else fo["L"]-60,"y":fo["cy"]+40,"font":"B","size":fit("B",92,t,600),"color":[255,255,255],"anchor":"l" if r else "r","fade":0,"shadow":[2,4,8,0.5]})
    return out

# ---------- vertical (9:16) blocks: the same four looks, laid out for a portrait frame ----------
# The head fills most of the width, so the small words go in rows on the chest under the chin,
# the A1 red word sits behind the top of the head, the B stack builds under the chin.
def capr_(k,s,t): b=font(k,s).getbbox(t,anchor="ls"); return -b[1]
def rows_v(small,rowy,te,X0=70,X1=None,nr=3,cut=None):
    X1=X1 or FW-70; CX,RW=(X0+X1)/2,X1-X0; out=[]
    rowsets=[small[i:i+nr] for i in range(0,len(small),nr)]
    for ri,rs in enumerate(rowsets):
        texts=[disp(w["w"],cap=(i==0)) for i,w in rs]; fs=62; widths=[wid("M",fs,t) for t in texts]
        gap=(min(860,RW-40)-sum(widths))/max(len(rs)-1,1) if len(rs)>1 else 0
        gap=max(36,min(gap,120)); total=sum(widths)+gap*(len(rs)-1)
        if total>RW: sc=RW/total; fs=62*sc; widths=[wid("M",fs,t) for t in texts]; gap=gap*sc; total=RW
        x=CX-total/2
        tend=rowsets[ri+1][0][1]["s"]+LAG-0.02 if ri+1<len(rowsets) else te
        if cut is not None: tend=min(tend,cut)
        for j,((i,w),t) in enumerate(zip(rs,texts)):
            out.append(sm(t,w["s"]+LAG,tend,x,rowy+[0,8,-6][j%3],size=fs)); x+=widths[j]+gap
    return out
def A1v(ph,te,c):
    fo=face_out(ph[0]["s"],te,c); fh=fo["B"]-fo["T"]; out=[]
    k=keyidx(ph); small=list(enumerate(ph)); rowy=min(fo["B"]+95,SAFE_B-140)
    if k is None: return rows_v(small,rowy,te)
    t,n=bigtext(ph,k); skip={k+j for j in range(n)}
    size=270*100/capr_("A",100,t); wn=wid("A",size,t)        # cap height ~270 px
    if wn>FW-70: size*=(FW-70)/wn; wn=FW-70
    trk=max(0,(960-wn)/max(len(t)-1,1)) if len(t)>1 else 0
    cr=capr_("A",size,t); y=max(fo["T"]+0.10*fh,150+cr)   # mostly above the hair, the bottom tucked behind the head
    kin=ph[k]["s"]+LAG
    out.append({"text":t,"t_in":kin,"t_out":te,"x":FW/2,"y":y,"font":"A","size":size,"color":RED,"anchor":"c","fade":0.06,"opacity":0.9,"behind":1,"shadow":None,"trk":trk})
    pre=[(i,w) for i,w in small if i<k]; post=[(i,w) for i,w in small if i>=k and i not in skip]
    return out+rows_v(pre,rowy,te,cut=kin-0.02)+rows_v(post,rowy,te)
def A2v(ph,te,c):
    fo=face_out(ph[0]["s"],te,c); rowy=min(fo["B"]+90,SAFE_B-260)
    k=keyidx(ph); out=[]; small=list(enumerate(ph))
    if k is not None:
        t,n=bigtext(ph,k); skip={k+j for j in range(n)}; small=[(i,w) for i,w in small if i not in skip]
        size=fit("A",250,t,FW-110); cr=capr_("A",size,t)
        room=SAFE_B-(rowy+40)
        if cr>room: size*=room/cr; cr=room
        ts=ph[k]["s"]+LAG
        out.append({"text":t,"t_in":ts,"t_out":te,"x":FW/2,"y":rowy+40+cr,"font":"A","size":size,"color":RED,"anchor":"c","fade":0,"shadow":[6,6,6,0.6],
                    "flash":[[ts,"box"],[ts+0.02,"text"],[ts+0.04,"box"],[ts+0.06,"text"]]})
    return out+rows_v(small,rowy,te)
def Bv(ph,te):
    cam=mkcam(1.32,0.5,0.33,ph[0]["s"],te,rx=0.45,ry=0.34)
    fo=face_out(ph[0]["s"]-0.2,te+0.2,cam)
    spec=[("B",95,0,0),("R",66,None,0),("SB",92,-30,100),("R",72,300,192)]
    out=[]; groups=[ph[i:i+4] for i in range(0,len(ph),4)]; left=110
    for gi,g in enumerate(groups):
        tend=groups[gi+1][0]["s"]+LAG-0.02 if gi+1<len(groups) else te
        texts=[disp(w["w"],cap=(j in (0,2))) for j,w in enumerate(g)]; sizes=[spec[j][1] for j in range(len(g))]
        for _ in range(10):
            xs=[left+wid("B",sizes[0],texts[0])+28*sizes[0]/95 if spec[j][2] is None else left+max(spec[j][2],0)*sizes[0]/95 for j in range(len(texts))]
            if max(x+wid(spec[j][0],sizes[j],t) for j,(x,t) in enumerate(zip(xs,texts)))<=FW-70: break
            sizes=[s_*0.9 for s_ in sizes]
        sc=sizes[0]/95; y0=min(fo["B"]+60+sizes[0]*0.75,SAFE_B-192*sc-20)
        for j,(w,t) in enumerate(zip(g,texts)):
            out.append({"text":t,"t_in":w["s"]+LAG,"t_out":tend,"x":xs[j],"y":y0+spec[j][3]*sc,"font":spec[j][0],"size":sizes[j],"color":WH,"fade":0.12 if j else 0.10})
    return cam,out
def Cv(wl,te,c):
    out=[]
    for j,w in enumerate(wl):
        nx=wl[j+1]["s"] if j+1<len(wl) else te
        a_,b_=w["s"]+LAG,min(nx+LAG-0.02,w["s"]+1.0)
        fo=face_out(a_,b_,c); t=disp(w["w"],cap=True); size=fit("B",92,t,FW-160); ww=wid("B",size,t)
        y=min(fo["B"]+150,SAFE_B-10); x=min(max(fo["cx"],ww/2+70),FW-70-ww/2)
        out.append({"text":t,"t_in":a_,"t_out":b_,"x":x,"y":y,"font":"B","size":size,"color":[255,255,255],"anchor":"c","fade":0,"shadow":[2,4,8,0.5]})
    return out
if VERT: A1,A2,Csingle=A1v,A2v,Cv; Bstack=Bv

# ---------- plan: A1,A2 -> B -> C (~4.3 s) -> repeat ----------
i=0; state="A"; plan=[]
while i<len(PH):
    if state=="C":
        wl=[]; cs=PH[i][0]["s"]
        while i<len(PH) and (not wl or PH[i][-1]["e"]-cs<4.3): wl+=PH[i]; i+=1
        plan.append(("C",wl)); state="A"
    elif state=="A":
        plan.append(("A1",PH[i])); i+=1
        if i<len(PH): plan.append(("A2",PH[i])); i+=1
        state="B"
    else: plan.append(("B",PH[i])); i+=1; state="C"
for pi,(m,ph) in enumerate(plan):
    nxt=plan[pi+1][1] if pi+1<len(plan) else None
    te=(nxt[0]["s"]-0.06) if nxt else END
    t0=ph[0]["s"]-0.04
    if m=="C": cam=mkcam(1.12,0.5 if VERT else 0.49,0.38 if VERT else 0.39,t0,te); add_cam(t0,cam); items+=Csingle(ph,te,cam)
    elif m=="A1":
        span_end=(plan[pi+1][1][-1]["e"] if pi+1<len(plan) and plan[pi+1][0]=="A2" else te)
        cam=mkcam(1.12,0.5 if VERT else 0.455,0.44 if VERT else 0.425,t0,span_end); add_cam(t0,cam); items+=A1(ph,te,cam)
    elif m=="A2": items+=A2(ph,te,cams[-1])
    else: cam,its=Bstack(ph,te); add_cam(t0,cam); items+=its
if STRONG:
    for it in items:
        if it["color"]!=RED and not it.get("flash"): it["shadow"]=[2,3,10,0.85]
if BLACK:
    for it in items:
        if it["color"]!=RED and not it.get("flash"): it["color"]=[14,14,14]; it["shadow"]=[0,0,9,0.9,[255,255,255]]
EDL={"src":os.path.abspath(SRC),"frame":[FW,FH],"cams":cams,"items":items}
json.dump(EDL,open(OUT,"w"),indent=1)
print(f"{len(plan)} blocks, {len(cams)} cameras, {len(items)} captions")
for m,ph in plan: print(f"{ph[0]['s']:7.2f} {m:3s} "+" ".join(w['w'] for w in ph))

# ---------- checker ----------
def cam_at(t):
    for c in cams:
        if c["t0"]<=t<c["t1"]: return c
    return cams[-1]
def bbox(it,t):
    f=font(it["font"],it["size"]); tx=it["text"]; b=f.getbbox(tx,anchor="ls"); w=b[2]-b[0]
    if it.get("trk"): w=sum(f.getlength(ch) for ch in tx)+it["trk"]*(len(tx)-1)
    x=it["x"]
    if it.get("follow")=="face": fo=face_out(t-0.1,t+0.1,cam_at(t),0); x=min(max(fo["cx"],FW*0.2),FW*0.8)
    an=it.get("anchor","l"); xl=x-w/2 if an=="c" else (x-w if an=="r" else x)
    return (xl,it["y"]+b[1],xl+w,it["y"]+b[3])
def inter_(p,q,pad=6): return p[0]<q[2]+pad and q[0]<p[2]+pad and p[1]<q[3]+pad and q[1]<p[3]+pad
seen=set()
for t in np.arange(START+0.05,END,0.1):
    act=[it for it in items if it["t_in"]<=t<it["t_out"] and it["text"]]
    fo=face_out(t-0.1,t+0.1,cam_at(t),0); fb=(fo["L"],fo["T"],fo["R"],fo["B"])
    bx=[(it,bbox(it,t)) for it in act]
    for j,(p,bp) in enumerate(bx):
        if not p.get("behind") and inter_(bp,fb,0) and ("FACE",p["text"]) not in seen: seen.add(("FACE",p["text"])); print(f"ISSUE {t:.1f}s caption on face: {p['text']}")
        if bp[0]<0 or bp[2]>FW or bp[1]<0 or bp[3]>SAFE_B:
            if ("EDGE",p["text"]) not in seen: seen.add(("EDGE",p["text"])); print(f"ISSUE {t:.1f}s off-frame: {p['text']}")
        for q,bq in bx[j+1:]:
            k_=("OVL",p["text"],q["text"])
            if inter_(bp,bq) and k_ not in seen: seen.add(k_); print(f"ISSUE {t:.1f}s overlap: {p['text']} / {q['text']}")
print("issues:",len(seen))
sys.exit(1 if seen else 0)
