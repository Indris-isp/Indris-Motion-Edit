import numpy as np, subprocess, sys, json
src, cutsf, out = sys.argv[1:4]
cuts=[tuple(map(float,l.split())) for l in open(cutsf) if l.strip()]
res=[]
for a,b in cuts:
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(a),"-i",src,"-t",str(b-a),"-vf","scale=64:36","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
    f=np.frombuffer(raw,np.uint8).reshape(-1,36,64,3).astype(float)
    sat=f.max(3)-f.min(3)
    Ls=sat[:,2:16,2:14].mean((1,2)); Rs=sat[:,2:16,50:62].mean((1,2))
    lab=[]
    for l,r in zip(Ls,Rs):
        if l<45 and r<45: lab.append('A')
        elif l<45: lab.append('S')
        else: lab.append('H')
    res.append({"a":a,"b":b,"lab":"".join(lab),"Ls":[round(x) for x in Ls[::15]],"Rs":[round(x) for x in Rs[::15]]})
    print(a,b,"".join(lab)[::3]); print("  L",res[-1]["Ls"]); print("  R",res[-1]["Rs"])
json.dump(res,open(out,"w"))
