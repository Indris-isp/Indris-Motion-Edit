import sys, json, re, subprocess, os
out_dir = sys.argv[1]; queries = sys.argv[2:]
allc = {}
for q in queries:
    slug = q.replace(" ", "-")
    p = f"{out_dir}/pages/{slug}.html"
    subprocess.run(["curl", "-s", "-L", "-m", "40", "-o", p, f"https://mixkit.co/free-stock-video/discover/{slug}/"])
    h = open(p, errors="ignore").read()
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try: d = json.loads(m.group(1))
        except Exception: continue
        items = d.get("@graph", d if isinstance(d, list) else [d])
        for it in items if isinstance(items, list) else [items]:
            if isinstance(it, dict) and it.get("@type") == "VideoObject":
                vid = re.search(r"/videos/(\d+)/", it.get("contentUrl", ""))
                if not vid: continue
                k = vid.group(1)
                allc.setdefault(k, {"id": k, "name": it.get("name"), "desc": it.get("description"), "thumb": it.get("thumbnailUrl"), "url": it.get("contentUrl"), "queries": []})["queries"].append(q)
    print(q, "->", sum(1 for c in allc.values() if q in c["queries"]))
json.dump(allc, open(f"{out_dir}/candidates.json", "w"), indent=1)
print("total", len(allc))
