"""Synthesized music bed + UI SFX + VO, ducked under the voice -> out/audio.wav (48 kHz stereo)."""
import numpy as np, soundfile as sf, json
SR=48000; DUR=30.0; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def lp(x,fc):  # one-pole lowpass
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); s=0.0
    for i in range(len(x)): s=(1-a)*x[i]+a*s; y[i]=s
    return y
def env(n,a,d): e=np.ones(n); A=int(a*SR); e[:A]=np.linspace(0,1,A); e*=np.exp(-np.arange(n)/(d*SR)); return e
BPM=112; beat=60/BPM; bar=4*beat
f=lambda m:440*2**((m-69)/12)
CH=[[53,57,60,64],[57,60,64,67],[50,53,57,60],[46,50,53,57]]  # Fmaj7 Am7 Dm7 Bbmaj7
L=np.zeros(N); Rr=np.zeros(N)
# pad
pad=np.zeros(N)
for k in range(int(DUR/bar)+1):
    c=CH[k%4]; a=int(k*bar*SR); b=min(N,int((k+1)*bar*SR)+SR//4)
    if a>=N: break
    tt=np.arange(b-a)/SR; seg=np.zeros(b-a)
    for m in c:
        for dt in (-0.08,0.08): seg+=np.sign(np.sin(2*np.pi*f(m)*(1+dt/100)*tt))*0.5+np.sin(2*np.pi*f(m)*tt)
    w=np.minimum(1,np.minimum(tt/.25,(tt[::-1])/.25)); pad[a:b]+=seg*w
pad=lp(pad,900)*0.05
# arp plucks (8ths) from 4s
arp=np.zeros(N); n8=int(DUR/(beat/2))
for k in range(n8):
    st=k*beat/2
    if st<4 or st>29: continue
    c=CH[int(st/bar)%4]; m=c[[0,2,1,3,2,1,3,2][k%8]]+12
    a=int(st*SR); n=min(int(.45*SR),N-a); tt=np.arange(n)/SR
    arp[a:a+n]+=np.sin(2*np.pi*f(m)*tt)*env(n,.004,.16)*(0.6+0.4*np.sin(2*np.pi*f(m)*2*tt))
arp*=0.09
# kick from 8s, hats from 12s, sub bass
drum=np.zeros(N); bass=np.zeros(N)
for k in range(int(DUR/beat)):
    st=k*beat
    if 8<=st<29.4:
        a=int(st*SR); n=min(int(.35*SR),N-a); tt=np.arange(n)/SR
        drum[a:a+n]+=np.sin(2*np.pi*(45+90*np.exp(-tt*30))*tt)*np.exp(-tt*9)*0.55
        c=CH[int(st/bar)%4]; nb=min(int(beat*SR),N-a); tb=np.arange(nb)/SR
        bass[a:a+nb]+=np.sin(2*np.pi*f(c[0]-12)*tb)*env(nb,.01,.35)*0.16
    if 12<=st<29.4:
        a=int((st+beat/2)*SR); n=min(int(.06*SR),N-a)
        if n>0: drum[a:a+n]+=np.diff(rng.standard_normal(n+1))*np.exp(-np.arange(n)/(0.012*SR))*0.05
music=pad+arp+drum+bass
# end: let the last chord ring, fade out the bed from 29.2
music*=np.clip((30-t)/0.8,0,1)
# SFX
sfx=np.zeros(N)
def whoosh(at,d=.45,g=.12):
    a=int((at-d)*SR); n=int(d*SR); x=rng.standard_normal(n); e=np.sin(np.linspace(0,np.pi,n))**2
    sfx[a:a+n]+=lp(x,2500)*e*g*3
def popi(at,g=.25,fr=900):
    a=int(at*SR); n=int(.09*SR); tt=np.arange(n)/SR
    sfx[a:a+n]+=np.sin(2*np.pi*fr*(1+2*np.exp(-tt*60))*tt)*np.exp(-tt*45)*g
for s in (4,8,12,17,22,26): whoosh(s)
for at,fr in [(1.0,700),(1.6,500),(4.9,1100),(6.3,800),(8.8,1000),(10.5,1000),(14.0,1000),(14.45,800),(17.9,1000),(21.5,1200),(24.2,900),(24.35,1000),(24.8,1100),(26.1,600),(27.9,1000)]: popi(at,fr=fr)
# VO
vo=np.zeros(N); VO_AT=[0.25,4.25,8.35,12.25,17.25,22.25,26.35]
for i,at in enumerate(VO_AT,1):
    x,sr=sf.read(f'out/vo/{i}.wav',dtype='float32'); x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    a=int(at*SR); n=min(len(x),N-a); vo[a:a+n]+=x[:n]
vo=vo/np.abs(vo).max()*0.85
# duck music under voice
venv=lp(np.abs(vo),6); duck=1-0.55*np.clip(venv/0.08,0,1)
mix_m=music*duck
L=mix_m+sfx*0.9+vo; R=mix_m+sfx*0.9+vo
# tiny stereo width on arp
L+=arp*0.15*duck; R-=arp*0.15*duck
st=np.stack([L,R],1); st=np.tanh(st*1.1)/np.tanh(1.1); st*=0.92/np.abs(st).max()
sf.write('out/audio.wav',st,SR,subtype='PCM_16'); print('ok')
