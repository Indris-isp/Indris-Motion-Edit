import cv2,numpy as np,json,os
os.makedirs("web/a",exist_ok=True); GX,GY=150,266; U=1.35
def nconv(d,m,s): return cv2.GaussianBlur(d*m,(0,0),s)/(cv2.GaussianBlur(m,(0,0),s)+1e-6)
def fill(d0,m0):                                 # extend depth past the mask edge (quarter-res)
    h,w=d0.shape; d=cv2.resize(d0,(w//4,h//4),interpolation=cv2.INTER_AREA); m=(cv2.resize(m0.astype(np.float32),(w//4,h//4),interpolation=cv2.INTER_AREA)>.99); o=np.where(m,d,0).astype(np.float32); done=m.copy(); M=m.astype(np.float32)
    for s in(1,2.5,7,20,60):
        W=cv2.GaussianBlur(M,(0,0),s); f=cv2.GaussianBlur(o*M,(0,0),s)/(W+1e-6); k=(W>.02)&~done; o[k]=f[k]; done|=k
    o[~done]=o[done].mean(); r=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC); return np.where(m0>.5,d0,r).astype(np.float32)
def grid(d):                                     # sample on [-.08,1.08] grid
    h,w=d.shape; u=np.linspace(-.08,1.08,GX+1); v=np.linspace(-.08,1.08,GY+1); X,Y=np.meshgrid(np.clip(u,0,1)*(w-1),np.clip(v,0,1)*(h-1)); return cv2.remap(d,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR)
def up(i): r=cv2.resize(i,None,fx=U,fy=U,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(r,(0,0),1.3); return cv2.addWeighted(r,1.2,b,-.2,0)
for n in "s1 s2 s3 s4 s5 s6".split():
    d=cv2.imread(f"work/{n}_depth.png",-1).astype(np.float32)/65535; a=cv2.imread(f"work/{n}_matte.png",0).astype(np.float32)/255
    im=cv2.imread(f"work/{n}.png"); core=cv2.erode((a>.6).astype(np.float32),np.ones((7,7))); back=cv2.erode((a<.05).astype(np.float32),np.ones((9,9)))
    F=cv2.GaussianBlur(fill(d,core),(0,0),5); B=cv2.GaussianBlur(fill(d,back),(0,0),16 if n=="s2" else 7)
    grid(F).astype(np.float32).tofile(f"web/a/{n}_fg.bin"); grid(B).astype(np.float32).tofile(f"web/a/{n}_bg.bin")
    cv2.imwrite(f"web/a/{n}_bg.jpg",up(cv2.imread(f"work/{n}_bg.png")),[1,96]); cv2.imwrite(f"web/a/{n}_fg.jpg",up(im if n!="s3" else cv2.imread("work/s3_body.png")),[1,96])
    if n=="s6": hm=cv2.dilate((cv2.imread("work/s6_hand.png",0)>20).astype(np.uint8),np.ones((21,21))).astype(np.float32); hd=fill(d,core*(1-hm)); F=cv2.GaussianBlur(hd,(0,0),9)+.03*cv2.GaussianBlur(hm,(0,0),22); grid(F).astype(np.float32).tofile("web/a/s6_fg.bin")
    A=np.clip((a-.06)/.88,0,1)
    if n=="s3":
        g=cv2.imread("work/s3_gar.png",0)/255.; r=cv2.imread("work/s3_arm.png",0)/255.; L=np.maximum(g,r).astype(np.float32)
        La=np.clip(cv2.GaussianBlur(L,(0,0),1.6)*2-.75,0,1); cv2.imwrite("web/a/s3_gar_a.png",cv2.resize((La*255).astype(np.uint8),None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC)); cv2.imwrite("web/a/s3_gar.jpg",up(im),[1,96])
        grid(cv2.GaussianBlur(fill(d,cv2.erode(L,np.ones((5,5)))),(0,0),6)).astype(np.float32).tofile("web/a/s3_gar.bin")
        hole=((cv2.dilate(L,np.ones((9,9)))>0)&(np.arange(1672)[:,None]>0)).astype(np.float32); bd=fill(d,core*(1-hole)); grid(cv2.GaussianBlur(bd,(0,0),6)).astype(np.float32).tofile("web/a/s3_fg.bin")
        arm_only=(r>0)&(g==0); k=cv2.dilate(arm_only.astype(np.float32),np.ones((5,5))); gd=cv2.dilate(g.astype(np.float32),np.ones((5,5))); out=(k>0)&(gd==0)&((np.arange(941)[None]<285)|(np.arange(941)[None]>735)); A=A*(1-cv2.GaussianBlur(out.astype(np.float32),(0,0),2))
    if n=="s6":
        h=cv2.imread("work/s6_hand.png",0).astype(np.float32)/255; h=np.clip(h*1.9-.6,0,1)*np.clip((1062-np.arange(1672)[:,None])/55,0,1); cv2.imwrite("web/a/s6_hand_a.png",cv2.resize((h*255).astype(np.uint8),None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC)); cv2.imwrite("web/a/s6_hand.jpg",up(im),[1,96])
    cv2.imwrite(f"web/a/{n}_a.png",cv2.resize((A*255).astype(np.uint8),None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC))
# tabletop mask + plane for the planar reflection in shot 2
m=np.zeros((1672,941),np.uint8); cv2.fillPoly(m,[np.int32([(0,1192),(180,1180),(560,1230),(600,1255),(941,1200),(941,1530),(560,1440),(0,1330)])],255)
im=cv2.imread("work/s2.png"); lum=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); m[(lum<115)]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))); cv2.ellipse(m,(368,1360),(166,48),0,0,360,0,-1); cv2.imwrite("web/a/s2_table.png",cv2.GaussianBlur(m,(0,0),3))
cv2.imwrite("work/table.png",cv2.resize(np.where(m[...,None]>0,im,im//4),None,fx=.4,fy=.4)); print(os.listdir("web/a"))
