# txt2plan.py plan.txt words_ms.json plan.json : "s:words|b:words" per group -> plan.json, checks words match in order
import json,sys,re
W=[w["word"] for w in json.load(open(sys.argv[2]))]; P=[]; toks=[]
for ln in open(sys.argv[1]):
    ln=ln.strip()
    if not ln: continue
    g=[]
    for part in ln.split("|"):
        r,t=part.split(":",1); ws=t.split(); g.append([r,len(ws)]); toks+=ws
    assert sum(n for _,n in g)<=5, ln
    P.append(g)
n=lambda s: re.sub(r"[^a-z0-9']","",s.lower())
bad=[(i,a,b) for i,(a,b) in enumerate(zip(toks,W)) if n(a)!=n(b)]
assert len(toks)==len(W) and not bad, (len(toks),len(W),bad[:5])
json.dump(P,open(sys.argv[3],"w")); print(len(P),"groups ok")
