import sys,os,glob,numpy as np,librosa,soundfile as sf; sys.path.insert(0,"code"); from timeline import VO
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
SR=48000;D=25;N=SR*D;r=np.random.RandomState(1);V=sys.argv[1];FX="/home/user/Indris-Motion-Edit/.claude/skills/sound-effects/sfx/"
def f(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,"hp",fs=SR,output="sos"),x)
    if hi: x=sosfilt(butter(o,hi,"lp",fs=SR,output="sos"),x)
    return x
def rd(p): return librosa.load(p,sr=SR,mono=True)[0].astype(float)
def ir(t,hi,seed): q=np.random.RandomState(seed); n=int(t*SR*1.3); return f(q.randn(n)*10**(-3*np.arange(n)/SR/t),200,hi)/np.sqrt(n)*6
def add(b,x,t,g=1): i=int(t*SR); n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
def seg(a,b,fi=.05,fo=.05): t=np.arange(N)/SR; return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
# --- voice: hp, gentle compression, phone-mic presence, small room
dry=np.zeros(N); wet=np.zeros((2,N)); key=np.zeros(N)
for i,t in VO.items():
    p=[q for e in("wav","mp3","m4a") for q in glob.glob(f"{V}/line{i}.{e}")][0]; x=f(rd(p),95,None); x/=np.sqrt(np.mean(x[np.abs(x)>.02*abs(x).max()]**2))/.13
    e=np.sqrt(f(x**2,None,12,1).clip(1e-9)); x*=(np.maximum(e,.11)/.11)**-.45; x+=.22*f(x,2600,7500); x*=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/240)
    add(dry,x,t); add(key,np.ones(len(x)),t)
    for c in(0,1): add(wet[c],fftconvolve(x,ir(.75 if i==1 else .28,5200,10+c))[:len(x)+SR//2],t,.050 if i==1 else (.012 if i==2 else .042))
vo=np.stack([dry,dry])+wet
# --- ambience: mall murmur 0-6, room tone 6-25
b=rd("voice/babble.wav"); b=np.tile(b,2)[:N]; b=np.pad(b,(0,N-len(b))); amb=np.zeros((2,N)); pk=np.cumsum(r.randn(2,N),1); pk=np.stack([f(p,60,900) for p in pk]); pk/=pk.std()
for c in(0,1): w=fftconvolve(np.roll(b,c*9000),ir(1.9,2400,20+c))[:N]; w=f(w,180,2200); amb[c]+=(w/w.std()*.0105+pk[c]*.0042)*seg(0,6.05,.02,.12)
rt=rd(FX+"ambience/fs-329569-roomtone-bedroom-yew.ogg"); rt=np.tile(rt,1+N//len(rt)); 
for c in(0,1): q=np.roll(rt,c*20011)[:N]; amb[c]+=q/q.std()*.0030*seg(5.95,23.4,.12,.6)
# --- music: own composition, 120 bpm, D major, I-V-vi-IV; plucks, bass, kick, clap, shaker
mu=np.zeros((2,N)); m2=lambda n:440*2**((n-69)/12)
def pluck(n,d,br=.5):
    p=int(SR/m2(n)); y=np.zeros(int(d*SR)); y[:p]=f(r.uniform(-1,1,p),None,2500+5000*br,1)
    from scipy.signal import lfilter
    a=np.zeros(p+2); a[0]=1; a[p]=-.4985; a[p+1]=-.4985; y=lfilter([1],a,y); k=np.arange(len(y))/SR; return y*np.exp(-k*2.2)*np.minimum(1,(len(y)-np.arange(len(y)))/900)
def bass(n,d): k=np.arange(int(d*SR))/SR; w=2*np.pi*m2(n)*k; return (np.sin(w)+.25*np.sin(2*w)+.08*np.sin(3*w))*np.minimum(1,k/.008)*np.exp(-k*2.6)*np.minimum(1,(d-k)/.02)
k_=np.arange(int(.22*SR))/SR; kick=np.sin(2*np.pi*(48*k_+7*(1-np.exp(-k_*38))))*np.exp(-k_*17); sh=f(r.randn(int(.05*SR)),6500)*np.exp(-np.arange(int(.05*SR))/SR*75)
cp=sum(np.pad(f(r.randn(int(.13*SR)),900,5200)*np.exp(-np.arange(int(.13*SR))/SR*32),(o,2000-o)) for o in(0,480,1010))
CH=[(38,[62,66,69,74]),(45-12,[61,64,69,73]),(47-12,[62,66,71,74]),(43-12,[62,67,71,74])]; pat=[0,2,1,3,2,1,3,2]; mel={0:[(0,78),(1.5,76),(2.5,74)],1:[(0,76),(1.5,73),(3,69)],2:[(.5,74),(1.5,76),(2.5,78)],3:[(0,79),(1.5,78),(2.5,76),(3.5,74)]}
for bar in range(10):
    T=3+bar*2; bs,ch=CH[bar%4]
    if T>=23: break
    full=T>=5
    for e in range(8): x=pluck(ch[pat[e]],.9,.35); l=.62 if e%2 else .38; add(mu[0],x,T+e*.25,.26*l*1.6); add(mu[1],x,T+e*.25,.26*(1-l)*1.6)
    for q in(0,1.5,2.5): add(mu[0],bass(bs+(12 if bs<34 else 0),.55),T+q*.5,.30); add(mu[1],bass(bs+(12 if bs<34 else 0),.55),T+q*.5,.30)
    if full:
        for q in range(4):
            for c in(0,1): add(mu[c],kick,T+q*.5,.34); add(mu[c],sh,T+q*.5+.25,.055); add(mu[c],sh,T+q*.5+.125,.02); q%2 and add(mu[c],cp,T+q*.5,.075)
        for o,n in mel[bar%4]: x=pluck(n+12,.8,.7); add(mu[0],x,T+o*.5,.085); add(mu[1],np.roll(x,200),T+o*.5,.11)
for j,n in enumerate([50,57,62,66,69,74,78,86]): x=pluck(n,1.98,.55); kk=np.arange(len(x))/SR; x=x*np.exp(kk*1.25)+.10*np.sin(2*np.pi*m2(n)*kk)*np.minimum(1,kk/.25)*np.exp(-kk*.9)*(n<80); add(mu[0],x,23+j*.035,.24); add(mu[1],x,23+j*.035+.006,.24)
for c in(0,1): add(mu[c],bass(38+12,1.6),23,.3); add(mu[c],kick,23,.35)
for c in(0,1): mu[c]=f(mu[c]+.10*fftconvolve(mu[c],ir(.9,6000,40+c))[:N],70,11000)
duck=f(np.convolve(key,np.ones(4800)/4800,"same"),None,4,1).clip(0,1); mu*=seg(3,25,.01,.7)*(1-.42*duck)
# --- foley
fx=np.zeros(N); w=rd(FX+"whoosh/fs-264777-swoosh.ogg"); w=w[:int(.8*SR)]; pk_=np.argmax(np.abs(f(np.abs(w),None,15,1)))/SR; add(fx,w/abs(w).max(),max(0,2.86-pk_),.13)
def rust(d,s): q=np.random.RandomState(s); n=int(d*SR); g=np.interp(np.arange(n),np.linspace(0,n,14),q.rand(14)**1.5)*np.hanning(n); return f(q.randn(n),700,5200)*g
for t,d,s,g in((6.05,.5,1,.012),(8.7,.9,2,.030),(10.05,.65,3,.034),(12.2,.9,4,.012),(15.0,.55,5,.016),(16.35,.16,6,.03)): add(fx,rust(d,s),t,g)
g=lambda x:np.sqrt(np.mean(x**2)); v=g(vo[0][key>0]); mu*=v*10**(-15.5/20)/g(mu[0][int(5*SR):int(22*SR)]); mu[:,23*SR:]*=1.5
mix=vo+amb*1.0+mu+fx; mix=np.tanh(mix*1.15)/1.15; sf.write("work/mix.wav",mix.T,SR,subtype="PCM_24"); print("vo/music dB",round(20*np.log10(v/g(mu[0][int(6*SR):int(22*SR)])),1))
