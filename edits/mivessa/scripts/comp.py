# put each generated face back on the full-res still: warp the ORIGINAL pixels by the generated motion (keeps freckles / hair), use generated pixels only where the warp can't explain them (inside of mouth, eyelids)
import sys,cv2,numpy as np,glob,os; sys.path.insert(0,"code"); cv2.setNumThreads(2)
from box import BOX
U=1.35
MO={"s3":(266,328),"s4":(267,294),"s5":(268,294),"s6":(267,322)}
def teeth(g,n):                                   # clean the enamel: fill thin dark cracks, smooth, warm-white; lips and gaps untouched
    if n not in MO: return g,None
    cx,cy=MO[n]; y0,y1,x0,x1=cy-48,cy+52,cx-76,cx+76; r=g[y0:y1,x0:x1]; big=cv2.resize(r,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); yc=cv2.cvtColor(big,cv2.COLOR_BGR2YCrCb).astype(np.float32); Y,Cr=yc[...,0],yc[...,1]
    seed=((Cr<147)&(Y>78)).astype(np.uint8); H,W=Y.shape; yy,xx=np.mgrid[:H,:W]; el=(((xx-W/2)/(W*.44))**2+((yy-H/2)/(H*.40))**2<1).astype(np.uint8); lip=cv2.morphologyEx((Cr>152).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,41)))
    seed=cv2.morphologyEx(seed&el&lip,cv2.MORPH_OPEN,np.ones((5,5))); k,l,st,_=cv2.connectedComponentsWithStats(seed)
    if k<2: return g,None
    m=np.isin(l,[i for i in range(1,k) if st[i,4]>60]).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,15)))
    q=cv2.morphologyEx(big,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))); q=cv2.bilateralFilter(cv2.GaussianBlur(q,(0,0),2.2),0,22,9); qy=cv2.cvtColor(q,cv2.COLOR_BGR2YCrCb).astype(np.float32)
    qy[...,0]=np.minimum(qy[...,0]*1.10+4,215); qy[...,1]=128+(qy[...,1]-128)*.62; qy[...,2]=128+(qy[...,2]-128)*.72; q=cv2.cvtColor(qy.clip(0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR).astype(np.float32); q=q*.86+big*.14
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.6)[...,None]; o=big*(1-a)+q*a; g=g.copy(); g[y0:y1,x0:x1]=cv2.resize(o,(r.shape[1],r.shape[0]),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8); M=np.zeros(g.shape[:2],np.float32); M[y0:y1,x0:x1]=cv2.resize(a[...,0],(r.shape[1],r.shape[0]),interpolation=cv2.INTER_AREA); return g,M
def crop(im,b,d):
    cx,cy,s=b; return cv2.warpAffine(im,np.float32([[d/s,0,d/2-cx*d/s],[0,d/s,d/2-cy*d/s]]),(d,d),flags=cv2.INTER_LINEAR)
def up(i): r=cv2.resize(i,None,fx=U,fy=U,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(r,(0,0),1.3); return cv2.addWeighted(r,1.2,b,-.2,0)
for n in sys.argv[1].split(","):
    base=up(cv2.imread(f"work/{n}_body.png" if n in("s3","s6") else f"work/{n}.png")).astype(np.float32); orig=up(cv2.imread(f"work/{n}.png")).astype(np.float32)
    cx,cy,s=BOX[n]; S=round(s*U); x0,y0=round(cx*U-S/2),round(cy*U-S/2); pad=cv2.copyMakeBorder(orig,400,400,400,400,cv2.BORDER_REPLICATE); src=pad[400+y0:400+y0+S,400+x0:400+x0+S]
    ref=cv2.imread(f"work/face/{n}/ref.png"); rg=cv2.cvtColor(ref,6); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); X,Y=np.meshgrid(np.arange(S,dtype=np.float32),np.arange(S,dtype=np.float32)); gx,gy=np.meshgrid(np.arange(512,dtype=np.float32),np.arange(512,dtype=np.float32))
    lo=cv2.GaussianBlur(cv2.resize(src,(512,512),interpolation=cv2.INTER_AREA)-ref.astype(np.float32),(0,0),9)
    e=np.minimum.reduce([gx,gy,511-gx,511-gy]); edge=np.clip((e-10)/50,0,1)
    if n=="s3": edge*=np.clip((372-gy)/30,0,1)              # below this the garment layer owns the pixels
    if n=="s6": hm=crop(cv2.dilate(cv2.imread("work/s6_hand.png",0),np.ones((15,15))),BOX[n],512); edge*=1-cv2.GaussianBlur(hm.astype(np.float32)/255,(0,0),4)
    if n=="s5": edge=np.clip(np.minimum(np.minimum(gx,511-gx),511-gy)/50-.2,0,1)
    edge=cv2.resize(edge,(S,S))[...,None]
    hand=None
    if n=="s1": hand=cv2.resize(cv2.imread(f"work/{n}_hand.png",0),None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC).astype(np.float32)[...,None]/255
    os.makedirs(f"web/f/{n}",exist_ok=True); st=int(sys.argv[2]) if len(sys.argv)>2 else 1
    for p in sorted(glob.glob(f"work/face/{n}/0*.png"))[::st]:
        g=cv2.imread(p); fl=dis.calc(cv2.cvtColor(g,6),rg,None); w5=cv2.remap(ref,gx+fl[...,0],gy+fl[...,1],1,borderMode=cv2.BORDER_REPLICATE)
        res=cv2.GaussianBlur(np.abs(w5.astype(np.float32)-g).max(2),(0,0),2.2); k=np.clip((res-7)/12,0,1); k=cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5))),(0,0),2)
        gt,tm=teeth(g,n)
        if tm is not None: k=np.maximum(k,tm)
        F=cv2.resize(fl,(S,S),interpolation=cv2.INTER_CUBIC)*(S/512); hi=cv2.remap(src,X+F[...,0],Y+F[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        G=cv2.resize(gt.astype(np.float32)+lo,(S,S),interpolation=cv2.INTER_LANCZOS4); sh=.45 if tm is None else .45*(1-cv2.resize(tm,(S,S)))[...,None]; G=G+(G-cv2.GaussianBlur(G,(0,0),1.6*S/512))*sh; K=cv2.resize(k,(S,S))[...,None]
        o=base.copy(); a=hi*(1-K)+G*K; ya,xa=max(y0,0),max(x0,0); yb,xb=min(y0+S,o.shape[0]),min(x0+S,o.shape[1]); sl=np.s_[ya-y0:yb-y0,xa-x0:xb-x0]; E=edge[sl]; o[ya:yb,xa:xb]=o[ya:yb,xa:xb]*(1-E)+a[sl]*E
        if hand is not None: o=o*(1-hand)+orig*hand
        cv2.imwrite(f"web/f/{n}/{os.path.basename(p)[:4]}.jpg",o.clip(0,255).astype(np.uint8),[1,95])
    print(n,flush=True)
