"""ConfCrew VO with Kokoro TTS (Apache-2.0). Usage: python3 vo.py <model_dir> [voice] [speed]
Writes out/vo/<n>.wav and out/vo/durations.json"""
import sys, os, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M=sys.argv[1]; V=sys.argv[2] if len(sys.argv)>2 else 'af_bella'; S=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
LINES=["You've got your CES ticket...","...but nobody to walk the floor with.","Open ConfCrew and pick your conference.",
"See who's attending, and who's going solo like you.","Jump into rooms with people just like you.","Send a message and make a plan.",
"Then meet up in real life.","Works for any conference.","ConfCrew. Never go solo again."]
k=Kokoro(os.path.join(M,'kokoro.onnx'),os.path.join(M,'voices-v1.0.bin'))
os.makedirs('out/vo',exist_ok=True); d={}
for i,t in enumerate(LINES,1):
    a,sr=k.create(t,voice=V,speed=S,lang='en-us'); a=np.asarray(a,np.float32)
    nz=np.where(np.abs(a)>0.01*np.abs(a).max())[0]; a=a[max(0,nz[0]-int(.01*sr)):nz[-1]+int(.08*sr)]
    sf.write(f'out/vo/{i}.wav',a,sr); d[i]=round(len(a)/sr,3); print(i,d[i],t)
json.dump(d,open('out/vo/durations.json','w'))
