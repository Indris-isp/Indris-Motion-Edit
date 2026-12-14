# Render a still at time t: B-roll frame (9:16 crop, light grade) or speaker frame, plus the caption state at t.
import sys, json, subprocess, numpy as np
from PIL import Image
V, B, BR, t, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
plan = json.load(open(f"{BR}/plan.json")); els = json.load(open(f"{V}/elements.json"))["elements"]
seg = next((p for p in plan if p["t0"] <= t < p["t1"]), None)
if seg:
    src = f"{BR}/{seg.get('dir','clips')}/{seg['clip']}.mp4"; ts = seg["in"] + (t - seg["t0"])
    w = int(subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width","-of","csv=p=0",src],capture_output=True,text=True).stdout)
    cx = seg.get("cx", 0.5)
    crop = f"crop=ih*9/16:ih:'max(0,min(iw-ih*9/16,{cx}*iw-ih*9/32))':0," if w > 1100 else ""
    vf = crop + "scale=1080:1920,eq=contrast=1.05:saturation=0.92:brightness=-0.03"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{ts:.3f}","-i",src,"-frames:v","1","-vf",vf,"/tmp/_bg.png"],check=True)
else:
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{B}/base.mov","-vf",f"select=eq(n\\,{int(t*50)})","-frames:v","1","/tmp/_bg.png"],check=True)
bg = np.asarray(Image.open("/tmp/_bg.png").convert("RGB")).astype(np.float32) / 255; out_ = bg.copy(); T = t * 1000
for e in els:
    if not (e["t_in"] <= T < e["t_out"]): continue
    a_ = np.asarray(Image.open(f"{V}/lines/{e['key']}.png").convert("RGBA")).astype(np.float32) / 255
    x, y = int(e["x"]), int(e["y"]); h, w = a_.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(1080, x + w), min(1920, y + h)
    sub = a_[y0 - y:y1 - y, x0 - x:x1 - x]; col, a = sub[..., :3], sub[..., 3:4]
    cols = np.arange(x0 - x, x1 - x)[None, :, None]; mask = np.zeros_like(cols, dtype=np.float32); prev = -1e9
    for wt, cut in e["words"]:
        if T < wt: break
        mask = np.where((cols > prev) & (cols <= cut), 1.0, mask); prev = cut
    a = a * mask; reg = out_[y0:y1, x0:x1]
    lum = (reg * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True); k = np.clip((lum - 0.62) / 0.18, 0, 1)
    out_[y0:y1, x0:x1] = reg * (1 - a) + (col * (1 - k) + np.abs(reg - col) * k) * a
Image.fromarray((out_ * 255).astype(np.uint8)).save(out)
