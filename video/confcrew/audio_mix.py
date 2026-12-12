"""Soundtrack from the user's own Drive assets only (audio_src/): music bed + SFX + VO, music ducked under VO.
-> out/audio.wav (48 kHz stereo)"""
import numpy as np, soundfile as sf, subprocess, json
SR=48000; DUR=30.0; N=int(SR*DUR)
def load(f, ss=0, t=None, mono=False):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f'audio_src/{f}','-ac','2','-ar',str(SR),'-f','f32le','-']
    x=np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
    return x
def peak_t(x): e=np.abs(x).mean(1); return int(np.argmax(e))
out=np.zeros((N,2)); sfx=np.zeros((N,2))
# music: Pixabay "fashion lounge" (the_mountain), from 12 s so the fuller section lands at ~8 s
MUSIC_OFF=12.0
m=load('m_lounge.mp3',MUSIC_OFF,DUR+0.5)[:N]; m=np.pad(m,((0,N-len(m)),(0,0)))
t=np.arange(N)/SR; m*=np.clip(t/0.4,0,1)[:,None]*np.clip((DUR-t)/1.6,0,1)[:,None]
def place(f,at,g=1.0,align_peak=False,ss=0,dur=None):
    x=load(f,ss,dur)*g
    if dur: n=len(x); fade=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(0.03*SR)); x*=fade[:,None]
    a=int(at*SR)-(peak_t(x) if align_peak else 0)
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a); sfx[a:a+n]+=x[:n]
# transitions: whoosh peak on each cut
for i,s in enumerate((4,8,12,17,22,26)): place('s_whoosh_deep.mp3' if i%2 else 's_whoosh.mp3',s-0.05,0.55,True)
EV=[('s_notify.mp3',1.0,.5),('s_pop.mp3',2.4,.6),('s_pop.mp3',4.9,.6),('s_notif2.mp3',6.3,.5),
    ('s_shine.mp3',8.05,.45),('s_tap.mp3',8.75,.8),('s_tap.mp3',10.5,.8),('s_riser.mp3',11.0,.5),
    ('s_click.mp3',14.0,.7),('s_pop.mp3',14.45,.6),('s_tap.mp3',17.9,.8),('s_notif2.mp3',20.5,.5),
    ('s_pop.mp3',24.2,.55),('s_pop.mp3',24.35,.55),('s_pop.mp3',24.8,.6),('s_levelup.mp3',26.05,.45),('s_click.mp3',27.9,.7)]
for f,at,g in EV: place(f,at,g)
place('s_typing.mp3',18.6,0.35,ss=1.0,dur=1.55)
# VO
vo=np.zeros(N); VO_AT=[0.25,4.25,8.35,12.25,17.25,22.25,26.35]
for i,at in enumerate(VO_AT,1):
    x,sr=sf.read(f'out/vo/{i}.wav',dtype='float32'); x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    a=int(at*SR); n=min(len(x),N-a); vo[a:a+n]+=x[:n]
vo=vo/np.abs(vo).max()*0.9
# duck music under the voice (smoothed envelope, ~-8 dB)
e=np.abs(vo); k=int(0.12*SR); env=np.convolve(e,np.ones(k)/k,'same'); duck=1-0.6*np.clip(env/0.05,0,1)
mix=m*0.42*duck[:,None]+sfx*0.8+vo[:,None]
mix=np.tanh(mix*1.05)/np.tanh(1.05); mix*=0.93/np.abs(mix).max()
sf.write('out/audio.wav',mix,SR,subtype='PCM_16'); print('ok')
