import sys,os,json; sys.path.insert(0,"code"); from lp import *; from timeline import *; from scipy.ndimage import gaussian_filter1d as gf
torch.set_num_threads(4); D=sys.argv[1]; step=int(sys.argv[3]) if len(sys.argv)>3 else 1
import librosa; AL=json.load(open("work/align.json"))
VOW={**{c:(1,.1,0) for c in "aɑæʌɐ"},**{c:(.75,.0,.35) for c in "ɔɒ"},**{c:(.6,.45,0) for c in "eɛ"},**{c:(.45,.15,.1) for c in "əɚɜᵻ"},**{c:(.3,.8,0) for c in "iɪ"},**{c:(.3,0,1) for c in "uʊ"},**{c:(.55,0,.8) for c in "o"}}
CON={**{c:(-.12,0,.05) for c in "mbp"},**{c:(.08,.1,0) for c in "fv"},"w":(.12,0,.95),"ɹ":(.22,0,.5),"ʃ":(.18,0,.6),"ʒ":(.18,0,.6),"ʧ":(.18,0,.6),"ʤ":(.18,0,.6),**{c:(.2,.35,0) for c in "szʔ"},**{c:(.28,.2,0) for c in "tdnlɾθð"},**{c:(.3,.15,0) for c in "kɡgŋhj"}}
def curves(shot,a,b):
    n=round((b-a)*FPS); hi=8; N=n*hi; t=np.arange(N)/(FPS*hi)+a; o=np.zeros(N); w=np.zeros(N); u=np.zeros(N); L=LINE[shot]; t0=VO[L]
    for i,(c,p,q) in enumerate(AL[str(L)]["ph"]):
        if c=="ː" and i: v=last
        else: v=VOW.get(c) or CON.get(c) or (.2,.1,0)
        last=v; m=(t>=t0+p-.045)&(t<t0+q-.045); o[m],w[m],u[m]=v         # mouth leads sound slightly
    x,_=librosa.load(f"{D}/line{L}.wav",sr=16000); e=np.sqrt(gf((x**2).astype(float),400)); e=np.interp(t,t0+np.arange(len(x))/16000,e/e.max(),left=0,right=0)
    k=lambda y,ms:gf(y,ms/1000*FPS*hi)[::hi]
    return n,t[::hi],k(o,26)*(.7+.45*k(e,60)),k(w,42),k(u,42),k(e,90)
def pulse(t,c,s): return np.exp(-((t-c)/s)**2)
def ease(t,a,b): x=np.clip((t-a)/(b-a),0,1); return x*x*(3-2*x)
def nz(t,s,f): r=np.random.RandomState(s); return sum(np.sin(2*np.pi*f*k*t+r.rand()*6.28)/k for k in(1,1.73,2.9))/2
os.makedirs("work/face",exist_ok=True)
for shot in sys.argv[2].split(","):
    a,b=[(p,q) for s,p,q in SHOTS if s==shot][0]; n,t,o,w,u,e=curves(shot,a,b); T=t-a
    im=cv2.imread(f"work/{shot}.png")[:,:,::-1].copy()
    bl=sum(pulse(T,c,.055) for c in {"s1":[.42],"s3":[.95,2.6],"s4":[.75,2.9],"s5":[1.05,3.3],"s6":[.55,2.35,4.1]}[shot])
    oo,ww,uu=o*92-3*(e>.05),w*9*(1-.4*o),u*21; sm=.24-.2*np.clip(e*1.6,0,1); px=nz(t,3,.35)*1.2; py=nz(t,4,.3)*.8; br=e*5; dp=nz(t,5,.33)*1.3+e*2.2; dy=nz(t,6,.27)*2; dr=nz(t,7,.23)*1.3
    if shot=="s1":                                        # starts towards the lens, then her eyes and head go to the shelf
        g=1-ease(T,.25,.62); h=1-ease(T,.32,.95); oo=-36+o*78+26*ease(T,2.15,2.4); px=px*.5-13*g; dy=dy*.3+.9*h; br=br+6*ease(T,.4,.7); sm[:]=.1; dp-=.4*(1-h)
    if shot=="s3": sm+= .3*ease(T,2.0,2.4)
    if shot=="s4": py-=7*pulse(T,1.75,.5); dp+=3.5*pulse(T,1.75,.55); dy+=4*np.sin(np.clip((T-.6)/3.0,0,1)*2*np.pi); sm+=.25*ease(T,3.1,3.5)
    if shot=="s5": py-=11*pulse(T,1.6,.55); dp+=5*pulse(T,1.6,.6); sm+=.3*ease(T,3.1,3.5)
    if shot=="s6": q=ease(T,3.15,3.6); sm+=.12+.55*q; ww+=5*q; oo+=16*q+9*pulse(T,1.75,.2); dr+=2.5*pulse(T,1.75,.35); dp-=2.5*pulse(T,1.7,.3); br+=5*pulse(T,1.0,.4)+4*q
    os.makedirs(f"work/face/{shot}",exist_ok=True)
    with torch.autocast("cpu",dtype=torch.bfloat16):
        f=Face(im,BOX[shot]); cv2.imwrite(f"work/face/{shot}/ref.png",f.draw(torch.zeros(1,21,3))[:,:,::-1])
        for i in range(0,n,step):
            P=f"work/face/{shot}/{i:04d}.png"
            if os.path.exists(P): continue
            d=expr(open_=oo[i],wide=ww[i],woo=uu[i],smile=sm[i],blink=min(bl[i],1)*20,px=px[i],py=py[i],brow=br[i]).float()
            cv2.imwrite(P,f.draw(d,dp=dp[i],dy=dy[i],dr=dr[i])[:,:,::-1])
    print(shot,n,flush=True)
