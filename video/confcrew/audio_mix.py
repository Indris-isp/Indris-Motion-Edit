"""Soundtrack from the user's own Drive assets only (audio_src/): music bed + SFX + VO, music ducked under VO.
-> out/audio.wav (48 kHz stereo)"""
import numpy as np, soundfile as sf, subprocess, json
SR=48000; DUR=26.3
START=[0, 2.8, 5.6, 8.6, 12.0, 15.15, 17.9, 20.5, 22.9]; XF=0.5; SP=1.28
T=lambda i,L:(0 if i==0 else START[i]-XF/2)+L/SP   # scene-local motion time -> absolute
N=int(SR*DUR)
def load(f, ss=0, t=None, mono=False):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f'audio_src/{f}','-ac','2','-ar',str(SR),'-f','f32le','-']
    x=np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
    return x
def peak_t(x): e=np.abs(x).mean(1); return int(np.argmax(e))
out=np.zeros((N,2)); sfx=np.zeros((N,2))
# music: Pixabay "intro" (nastelbom), high-energy; drop (~10.45 s in track) lands on the first cut at 2.8 s
MUSIC_OFF=7.65
m=load('m_intro.mp3',MUSIC_OFF,DUR+0.5)[:N]; m=np.pad(m,((0,N-len(m)),(0,0)))
t=np.arange(N)/SR; m*=np.clip(t/0.4,0,1)[:,None]*np.clip((DUR-t)/1.6,0,1)[:,None]
def place(f,at,g=1.0,align_peak=False,ss=0,dur=None):
    x=load(f,ss,dur)*g
    if dur: n=len(x); fade=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(0.03*SR)); x*=fade[:,None]
    a=int(at*SR)-(peak_t(x) if align_peak else 0)
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a); sfx[a:a+n]+=x[:n]
# transitions: whoosh peak on each cut
for i,s in enumerate(START[1:]): place('s_whoosh_deep.mp3' if i%2 else 's_whoosh.mp3',s,0.55,True)
EV=[('s_whoosh.mp3',0,0.0,.35),('s_notify.mp3',0,1.0,.5),('s_pop.mp3',1,0.55,.6),('s_notif2.mp3',1,1.2,.35),
    ('s_shine.mp3',2,0.0,.45),('s_tap.mp3',2,0.6,.8),('s_tap.mp3',2,2.1,.8),('s_riser.mp3',2,2.6,.5),
    ('s_tap.mp3',3,1.6,.8),('s_levelup.mp3',3,1.75,.35),('s_pop.mp3',3,0.9,.45),('s_pop.mp3',3,1.15,.45),
    ('s_pop.mp3',4,1.0,.6),('s_tap.mp3',4,1.7,.8),
    ('s_tap.mp3',5,0.6,.8),('s_notif2.mp3',5,2.75,.5),
    ('s_pop.mp3',6,1.5,.6),('s_click.mp3',6,0.9,.5),
    ('s_pop.mp3',7,1.0,.5),('s_pop.mp3',7,1.14,.5),('s_pop.mp3',7,1.28,.5),('s_pop.mp3',7,1.42,.5),
    ('s_shine.mp3',8,0.0,.4),('s_click.mp3',8,1.4,.7)]
for f,i,L,g in EV: place(f,T(i,L),g)
place('s_typing.mp3',T(5,1.2),0.35,ss=1.0,dur=1.3/SP)
# VO
vo=np.zeros(N); VO_AT=[0.2]+[x+0.05 for x in START[1:]]
for i,at in enumerate(VO_AT,1):
    x,sr=sf.read(f'out/vo/{i}.wav',dtype='float32'); x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    a=int(at*SR); n=min(len(x),N-a); vo[a:a+n]+=x[:n]
vo=vo/np.abs(vo).max()*0.9
# duck music under the voice (smoothed envelope, ~-8 dB)
e=np.abs(vo); k=int(0.12*SR); env=np.convolve(e,np.ones(k)/k,'same'); duck=1-0.65*np.clip(env/0.05,0,1)
mix=m*0.24*duck[:,None]+sfx*0.8+vo[:,None]
mix=np.tanh(mix*1.05)/np.tanh(1.05); mix*=0.93/np.abs(mix).max()
sf.write('out/audio.wav',mix,SR,subtype='PCM_16'); print('ok')
