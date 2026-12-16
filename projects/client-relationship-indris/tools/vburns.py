# Film burns for the vertical edit (R&C rule): one of the user's "Flim Burn*.mp4" clips right after every
# wide -> punch-in cut. Light starts 2 frames after the cut, screen blend, clip's own whoosh at 70% under the voice,
# limiter on the mix. 16:9 burn clips are scaled to cover the 9:16 frame. Clips rotate in order.
# args: rendered.mp4 edl.json burns_dir out.mp4 [--width 1080|2160] [--bitrate 30M] [--t0 S]
import sys,json,glob,subprocess,numpy as np
a=sys.argv[1:]
def opt(n,d):
    if n in a: i=a.index(n); v=a[i+1]; del a[i:i+2]; return v
    return d
WO=int(opt("--width","1080")); BR=opt("--bitrate",None); T0=float(opt("--t0","0"))
SRC,EDL,BD,OUT=a[:4]; HO=WO*16//9
E=json.load(open(EDL)); FPS=E.get("fps",24)
clips=sorted(glob.glob(BD.rstrip("/")+"/*.mp4"))
def onset(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf","scale=64:36","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    f=np.frombuffer(r,np.uint8).reshape(-1,36,64).mean((1,2))
    fps=eval(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip())
    on=np.where(f>40)[0]; return float(on[0]/fps) if len(on) else 0.0
ON={c:onset(c) for c in clips}
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",SRC],capture_output=True,text=True).stdout)
cams=E["cams"]; cuts=[]
for k in range(1,len(cams)):
    if cams[k]["z"]>1.2 and cams[k-1]["z"]<1.2 and T0<=cams[k]["t0"]<T0+dur: cuts.append(cams[k]["t0"]-T0)
ins=["-i",SRC]; fc=[f"color=black:s={WO}x{HO}:r={FPS}:d={dur:.3f},format=gbrp[bk0]"]; am=[]; prev="bk0"
for k,t in enumerate(cuts):
    c=clips[k%len(clips)]; st=t+2/FPS-ON[c]; j=k+1; ins+=["-i",c]
    fc.append(f"[{j}:v]fps={FPS},scale=-2:{HO},crop={WO}:{HO},format=gbrp,setpts=PTS-STARTPTS+{st:.3f}/TB[f{j}]")
    fc.append(f"[{prev}][f{j}]overlay=eof_action=pass:format=gbrp[bk{j}]"); prev=f"bk{j}"
    d=int(max(st,0)*1000); fc.append(f"[{j}:a]aresample=48000,volume=0.7,adelay={d}|{d}[a{j}]"); am.append(f"[a{j}]")
    print(f"burn {k+1}: cut {t+T0:.2f}s  clip {c.split('/')[-1]}")
fc.append(f"[0:v]format=gbrp[base];[base][{prev}]blend=all_mode=screen:shortest=1,format=yuv420p[v]")
fc.append(f"[0:a]aresample=48000[a0];[a0]{''.join(am)}amix=inputs={len(am)+1}:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]")
vq=["-b:v",BR,"-maxrate",str(int(BR.rstrip('M'))*5//4)+"M","-bufsize",str(int(BR.rstrip('M'))*2)+"M"] if BR else ["-crf","16"]
cmd=["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-preset","medium",*vq,
     "-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",OUT]
r=subprocess.run(cmd); print("rc",r.returncode); sys.exit(r.returncode)
