# sheet.py capdir basedir nframes video -> capdir/sheet.jpg + per-frame face-overlap report (detected faces >=170px)
import json,sys,subprocess,numpy as np
from PIL import Image, ImageDraw
V,B,NF,VID=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
e=json.load(open(f"{V}/elements.json"))["elements"]; spec=json.load(open(f"{V}/spec.json"))
F={int(k):[b for b in v if b[2]-b[0]>=170] for k,v in json.load(open(f"{B}/faces.json"))["faces"].items()}
bad={}
for f,bs in F.items():
    t=f*20
    for x in e:
        if not (x["t_in"]<=t<x["t_out"]): continue
        for b in bs:
            ix=max(0,min(x["x"]+x["w"],b[2])-max(x["x"],b[0])); iy=max(0,min(x["y"]+x["h"],b[3])-max(x["y"],b[1]))
            if ix*iy>2000: bad.setdefault(x["group"],set()).add(f)
print("caption boxes touching a detected face:",{k:len(v) for k,v in bad.items()} or "none")
t1={g["id"]:g["t1"] for g in spec["groups"]}; tiles=[]
for g in spec["groups"]:
    gid=g["id"]; xs=[x for x in e if x["group"]==gid]; lw=max(w[0] for x in xs for w in x["words"]); f=min(NF-1,int(((lw+160)+t1[gid])/2/20))
    p=f"{V}/s_{gid}.png"; subprocess.run(["ffmpeg","-v","error","-y","-i",VID,"-vf",f"select=eq(n\\,{f}),scale=270:480","-frames:v","1",p],check=True)
    im=Image.open(p); ImageDraw.Draw(im).text((6,6),f"{gid} {f/50:.2f}s",fill=(255,255,0)); tiles.append(im)
cols=8; s=Image.new("RGB",(270*cols,480*((len(tiles)+cols-1)//cols)))
for k,im in enumerate(tiles): s.paste(im,((k%cols)*270,(k//cols)*480))
s.save(f"{V}/sheet.jpg",quality=88)
