import json, subprocess, sys
src, layf, out = sys.argv[1:4]
CX={'H':700,'S':1440,'A':950}   # face centre x in 1920 frame per layout
W=608
lay=json.load(open(layf)); FPS=30
pieces=[]
for c in lay:
    lab=list(c["lab"]); n=len(lab)
    # runs
    runs=[];s=0
    for i in range(1,n+1):
        if i==n or lab[i]!=lab[s]: runs.append([s,i,lab[s]]); s=i
    # merge short runs (<12 frames) into previous (or next)
    m=[]
    for r in runs:
        if m and (r[1]-r[0]<12): m[-1][1]=r[1]
        elif m and (m[-1][1]-m[-1][0]<12): m[-1][1]=r[1]; m[-1][2]=r[2]
        else: m.append(r)
    for i,(s,e,l) in enumerate(m):
        a=c["a"]+s/FPS; b=c["a"]+e/FPS if i<len(m)-1 else c["b"]
        pieces.append((a,b,l,i==0,i==len(m)-1))
args=["ffmpeg","-nostdin","-v","error","-y"]
fc=[]
for k,(a,b,l,first,last) in enumerate(pieces):
    args+=["-ss",f"{a:.3f}","-t",f"{b-a:.3f}","-i",src]
    x=max(0,min(1920-W,CX[l]-W//2))
    fc.append(f"[{k}:v]crop={W}:1080:{x}:0,scale=1080:1920:flags=lanczos,setsar=1,fps=30,setpts=PTS-STARTPTS[v{k}]")
    af="asetpts=PTS-STARTPTS"
    if first: af+=",afade=t=in:d=0.01"
    if last: af+=f",afade=t=out:st={b-a-0.01:.3f}:d=0.01"
    fc.append(f"[{k}:a]{af}[a{k}]")
    print(f"{a:8.2f}-{b:8.2f} {l}")
fc.append("".join(f"[v{k}][a{k}]" for k in range(len(pieces)))+f"concat=n={len(pieces)}:v=1:a=1[v][a]")
args+=["-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-preset","slow","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart",out]
subprocess.run(args,check=True)
