# Film burns + their sounds on every zoom change: wide -> close-up AND close-up -> wide.
# Cuts that keep the same zoom get no burn.
# args: rendered.mp4 edl.json burns_dir out.mp4 [--width 1920|3840] [--bitrate 19M]
# burns_dir: the user's "Flim Burn*.mp4" clips (light leak on black, ~1.5 s, with a whoosh).
# Light starts 2 frames AFTER the cut; screen blend (black disappears); sound at 70 % under the voice;
# limiter so a whoosh on a loud word never clips. Clips rotate in order.
import sys,json,glob,subprocess,numpy as np
a=sys.argv[1:]
def opt(n,d):
    if n in a: i=a.index(n); v=a[i+1]; del a[i:i+2]; return v
    return d
WO=int(opt("--width","1920")); BR=opt("--bitrate",None)
SRC,EDL,BD,OUT=a[:4]; HO=WO*9//16
clips=sorted(glob.glob(BD.rstrip("/")+"/*.mp4"))
if not clips: raise SystemExit("no burn clips in "+BD)
def onset(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf","scale=64:36","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    f=np.frombuffer(r,np.uint8).reshape(-1,36,64).mean((1,2))
    fps=eval(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip())
    on=np.where(f>40)[0]; return float(on[0]/fps) if len(on) else 0.0
ON={c:onset(c) for c in clips}
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",SRC],capture_output=True,text=True).stdout)
cams=json.load(open(EDL))["cams"]
cuts=[(q["t0"],"in" if q["z"]>p["z"] else "out") for p,q in zip(cams,cams[1:]) if abs(q["z"]-p["z"])>0.05]
ins=["-i",SRC]; fc=[]; am=[]
# two light layers, used in turn: a zoom-out comes 1-2 s after its zoom-in, and on one layer the
# dark start of the second clip would cut off the end of the first
prev=["bkA","bkB"]
for n in prev: fc.append(f"color=black:s={WO}x{HO}:r=50:d={dur:.3f},format=gbrp[{n}]")
for k,(t,kind) in enumerate(cuts):
    c=clips[k%len(clips)]; st=t+0.04-ON[c]; j=k+1; ins+=["-i",c]
    fc.append(f"[{j}:v]fps=50,scale={WO}:{HO},format=gbrp,setpts=PTS-STARTPTS+{st:.3f}/TB[f{j}]")
    fc.append(f"[{prev[k%2]}][f{j}]overlay=eof_action=pass:format=gbrp[bk{j}]"); prev[k%2]=f"bk{j}"
    d=int(max(st,0)*1000); fc.append(f"[{j}:a]aresample=48000,volume=0.7,adelay={d}|{d}[a{j}]"); am.append(f"[a{j}]")
    print(f"burn {k+1}: zoom {kind} {t:.2f}s  clip {c.split('/')[-1]}")
fc.append(f"[{prev[0]}][{prev[1]}]blend=all_mode=screen[light]")
fc.append("[0:v]format=gbrp[base];[base][light]blend=all_mode=screen:shortest=1,format=yuv420p[v]")
fc.append(f"[0:a]aresample=48000[a0];[a0]{''.join(am)}amix=inputs={len(am)+1}:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]")
vq=["-b:v",BR,"-maxrate",str(int(BR.rstrip('M'))*5//4)+"M","-bufsize",str(int(BR.rstrip('M'))*2)+"M"] if BR else ["-crf","17"]
cmd=["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-preset","medium",*vq,
     "-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",OUT]
r=subprocess.run(cmd); print("rc",r.returncode); sys.exit(r.returncode)
