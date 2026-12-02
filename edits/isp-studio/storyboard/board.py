"""Builds out/board_1.png and out/board_2.png: reference frame | ISP still, one row per still."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
LABELS = ["1 Content moves daily","2 Let's talk about growing with video","3 So many editing tools everywhere","4 But today, we're using ISP Agency","5a From your footage","5b Edit a reel by using this footage","6-7 Just write what you want","8a ISP Agency (logo)","8b Untitled project","9 Pick your style. Share your thoughts.","10 Thinking / Cutting / Analysing","11 Then, press Generate","12 Start editing","13 Done.","14 Just post the video","15a Send","15b Finished edits fan out","16 You built this","17 Yeah, you did","18 ISP Agency (end card)"]
f = ImageFont.truetype(os.path.join(H,"../../../video/fonts/Inter-600.ttf"), 26)
W, h, pad, top = 800, 450, 24, 56
os.makedirs(os.path.join(H,"out"), exist_ok=True)
for part, rng in ((1, range(0,10)), (2, range(10,20))):
    img = Image.new("RGB", (pad*3+W*2, top + len(rng)*(h+top)), "#151312"); d = ImageDraw.Draw(img)
    d.text((pad, 14), "REFERENCE", font=f, fill="#8E867F"); d.text((pad*2+W, 14), "ISP AGENCY", font=f, fill="#FF821C")
    for r, i in enumerate(rng):
        y = top + r*(h+top)
        ref = Image.open(os.path.join(H,f"../reference/thumbs/r{i+1:02d}.jpg")).convert("RGB").resize((W,h))
        isp = Image.open(os.path.join(H,f"stills/s{i+1:02d}.png")).convert("RGB").resize((W,h), Image.LANCZOS)
        img.paste(ref, (pad, y)); img.paste(isp, (pad*2+W, y))
        d.text((pad, y+h+12), f"S{i+1:02d} · beat {LABELS[i]}", font=f, fill="#F2EDE8")
    img.save(os.path.join(H,f"out/board_{part}.png"))
print("ok")
