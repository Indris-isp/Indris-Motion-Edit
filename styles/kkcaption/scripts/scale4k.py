# scale4k.py capdir cap4kdir  (env S = styles/kkcaption): re-render every line at 2x size, scale element geometry 2x
import json,sys,subprocess,os,numpy as np
from PIL import Image
V,O=sys.argv[1:3]; S=os.environ["S"]; os.makedirs(f"{O}/lines",exist_ok=True)
subprocess.run(["cp",f"{V}/line.html",O],check=True)
R=json.load(open(f"{V}/render.json")); R2=[dict(r,size=r["size"]*2) for r in R]
json.dump(R2,open(f"{O}/render.json","w"))
subprocess.run(["node",f"{S}/scripts/lines.cjs","render",f"{O}/render.json",f"{O}/rendered.json",O],check=True)
for r in R:
    im=Image.open(f"{O}/lines/{r['key']}.png").convert("RGBA"); a=np.asarray(im)[...,3]
    ys,xs=np.nonzero(a>6); im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)).save(f"{O}/lines/{r['key']}_t.png")
D=json.load(open(f"{V}/elements.json"))
for e in D["elements"]:
    if e["key"].endswith("_sc"):   # place.py scaled copy: resize the sharp 2x line to the placed size
        im=Image.open(f"{O}/lines/{e['key'][:-3]}.png"); im.resize((e["w"]*2,e["h"]*2),Image.LANCZOS).save(f"{O}/lines/{e['key']}.png")
    else: assert e["key"].endswith("_t"), e["key"]
    e["x"]*=2; e["y"]*=2; e["w"]*=2; e["h"]*=2
    e["words"]=[[t,c*2+1 if c<99999 else c] for t,c in e["words"]]
json.dump(D,open(f"{O}/elements.json","w"),indent=1); print("scaled",len(D["elements"]))
