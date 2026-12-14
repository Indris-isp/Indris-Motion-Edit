# usage: mkspec.py words_ms.json capdir nframes plan.json
# plan.json: list of groups; each group is a list of [role, nwords] with role s|b|r|c, consumed in word order.
import json,sys
W=json.load(open(sys.argv[1])); V=sys.argv[2]; NF=int(sys.argv[3]); P=json.load(open(sys.argv[4]))
T=lambda i: W[i]["cut_start_ms"]
groups=[]; i=0
for k,lines in enumerate(P):
    gl=[]
    for j,(r,n) in enumerate(lines):
        a,b=i,i+n-1; i+=n
        role={"s":"small","r":"small","b":"big","c":"caps"}[r]; tx=" ".join(W[x]["word"] for x in range(a,b+1))
        if role=="caps": tx=tx.upper()
        elif W[a]["word"].rstrip(",.?!") not in ("I","I'm","I've","I'll","I'd") and tx[:1].isupper() and not tx[1:2].isupper() and (a==0 or W[a-1]["word"][-1:] in ".?!"): tx=tx[0].lower()+tx[1:]
        gl.append(dict(text=tx,t=T(a),role=role,word_t=[T(x) for x in range(a,b+1)],key=f"H{k+1}_{j}",**({"align":"right"} if r=="r" else {})))
    if k==0: gl[0]["t"]=0; gl[0]["word_t"][0]=0
    fb=next((j for j,l in enumerate(gl) if l["role"]=="big"),None)
    for j,l in enumerate(gl):
        if "align" in l: continue
        l["align"]="center" if (l["role"]=="caps" or fb is None) else ("left" if l["role"]=="big" or j<fb else "right")
    groups.append(dict(id=f"H{k+1}",zone="center",blend="normal",mode="subj",behind=False,lines=gl))
assert i==len(W), (i,len(W))
DUR=NF*20
for k,g in enumerate(groups): g["t0"]=g["lines"][0]["t"]; g["t1"]=groups[k+1]["lines"][0]["t"] if k+1<len(groups) else DUR
json.dump({"duration":DUR,"fps":50,"groups":groups},open(f"{V}/spec.json","w"),indent=1)
STY={"small":(500,-0.02),"big":(700,-0.045),"caps":(700,-0.03)}
json.dump([{"key":l["key"],"text":l["text"],"weight":STY[l["role"]][0],"ls":STY[l["role"]][1]} for g in groups for l in g["lines"]],open(f"{V}/items.json","w"))
print(len(groups),"groups; max words:",max(sum(len(l["text"].split()) for l in g["lines"]) for g in groups))
print(" | ".join(" / ".join(l["text"] for l in g["lines"]) for g in groups))
