"""Color Block cut soundtrack. Music + SFX only from the client's Drive (audio_src/), VO = client's ElevenLabs read (out/vo/1-9.wav).
Music: AShamaluev "Uprising" (Megacity before), its drop at 0.3 s; cuts sit on its beat grid (see cb_anim.js). -> out/cb_audio.wav"""
import json,numpy as np, soundfile as sf, subprocess, os
SR=48000; BEAT=0.4155; T0=0.3; BI=[0,5,11,17,25,33,38,42,47]; ENDB=56; XF=0.36
START=[0]+[T0+b*BEAT for b in BI[1:]]; DUR=round(T0+ENDB*BEAT,3)
T=lambda i,L:(0 if i==0 else START[i]-XF/2)+L          # scene-local time -> absolute
N=int(SR*DUR)
def load(f,ss=0,t=None,af=None):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f'audio_src/{f}']+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
peak_t=lambda x:int(np.argmax(np.abs(x).mean(1)))
# AShamaluev "Uprising": beat 0.418 s, final-chorus drop at 110.752 s; stretched 0.6% so its beat matches the cut grid
# override with env MUSIC / DROP / ATEMPO / OUT to try other beds from the client's Drive
MUS=os.environ.get('MUSIC','m_uprising.mp3'); DROP=float(os.environ.get('DROP','110.752')); AT=os.environ.get('ATEMPO','1.006')
m=load(MUS,DROP-T0*float(AT),DUR+1,af=f'atempo={AT}')[:N]; m=np.pad(m,((0,N-len(m)),(0,0)))
# loudness-match every bed so options compare fairly (MGAIN raises the music against the VO)
m*=0.2/max(1e-4,np.sqrt(np.mean(m**2)))
MG=float(os.environ.get('MGAIN','0.30')); DK=float(os.environ.get('DUCK','0.55'))
t=np.arange(N)/SR; m*=np.clip(t/0.05,0,1)[:,None]*np.clip((DUR-t)/0.9,0,1)[:,None]
sfx=np.zeros((N,2))
def place(f,at,g=1.0,align_peak=False,ss=0,dur=None):
    x=load(f,ss,dur)*g
    if dur: n=len(x); x*=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(0.03*SR))[:,None]
    a=int(at*SR)-(peak_t(x) if align_peak else 0)
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a); sfx[a:a+n]+=x[:n]
for i,s in enumerate(START[1:]): place('s_whoosh_deep.mp3' if i%2 else 's_whoosh.mp3',s,0.2,True)   # quieter whooshes
EV=[('s_notify.mp3',0,0.7,.45),('s_pop.mp3',1,0.3,.5),
    ('s_shine.mp3',2,0.0,.35),('s_tap.mp3',2,0.38,.7),('s_tap.mp3',2,1.15,.7),('s_riser.mp3',2,1.45,.3),
    ('s_pop.mp3',3,0.45,.4),('s_pop.mp3',3,0.62,.4),('s_tap.mp3',3,1.05,.7),('s_levelup.mp3',3,1.15,.3),
    ('s_pop.mp3',4,0.75,.5),('s_tap.mp3',4,1.35,.7),
    ('s_tap.mp3',5,0.32,.7),('s_notif2.mp3',5,1.45,.4),
    ('s_pop.mp3',6,0.6,.5),
    ('s_pop.mp3',7,0.5,.4),('s_pop.mp3',7,0.58,.4),('s_pop.mp3',7,0.66,.4),('s_pop.mp3',7,0.74,.4),
    ('s_shine.mp3',8,0.0,.35),('s_click.mp3',8,0.8,.6)]
for f,i,L,g in EV: place(f,T(i,L),g)
place('s_typing.mp3',T(5,0.65),0.3,ss=1.0,dur=0.7)
vo=np.zeros(N); VO_AT=[0.15]+[x+0.05 for x in START[1:]]
if os.path.exists('out/vo/at.json'): VO_AT=json.load(open('out/vo/at.json'))  # per-line VO starts (J-cuts where a line runs long)
for i,at in enumerate(VO_AT,1):
    x,sr=sf.read(f'out/vo/{i}.wav',dtype='float32')
    if x.ndim>1: x=x.mean(1)
    x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x); a=int(at*SR); n=min(len(x),N-a); vo[a:a+n]+=x[:n]
    print(i,'vo %.2f-%.2f'%(at,at+len(x)/SR),'next cut',round(START[i],2) if i<9 else DUR)
vo=vo/np.abs(vo).max()*0.9
e=np.abs(vo); k=int(0.12*SR); env=np.convolve(e,np.ones(k)/k,'same'); duck=1-DK*np.clip(env/0.05,0,1)
mix=m*MG*duck[:,None]+sfx*0.8+vo[:,None]
mix=np.tanh(mix*1.05)/np.tanh(1.05); mix*=0.93/np.abs(mix).max()
sf.write(os.environ.get('OUT','out/cb_audio.wav'),mix,SR,subtype='PCM_16'); print('ok',DUR)
