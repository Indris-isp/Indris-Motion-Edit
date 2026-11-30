"""Tile the approval stills into labelled boards (one per act): beat, timestamp, VO, scene id, what the still shows.

    python3 board.py      -> out/boards/board_act1.jpg, board_act2.jpg, board_act3.jpg
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(HERE, 'out', 'stills')
OUT = os.path.join(HERE, 'out', 'boards')
os.makedirs(OUT, exist_ok=True)
F = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
f_b, f_m, f_s = ImageFont.truetype(F % 'Bold', 26), ImageFont.truetype(F % 'Medium', 21), ImageFont.truetype(F % 'SemiBold', 17)
INK, MUTED, BLUE, BG, LINE = (15, 23, 42), (71, 85, 105), (0, 123, 255), (248, 250, 252), (226, 232, 240)

idx = json.load(open(os.path.join(ST, 'index.json')))
ACTS = {'act1': ('Act 1 · Hook · 0–15 s', ['01', '02', '03', '04', '05', '06', '07', '08']),
        'act2': ('Act 2 · Walkthrough · 15–47 s', ['09', '10', '11', '12', '13', '14']),
        'act3': ('Act 3 · Proof and close · 47–60 s', ['15', '16', '17'])}
TW, TH, COLS, PAD, LAB = 760, 428, 3, 36, 112

for key, (title, beats) in ACTS.items():
    tiles = [(b, s) for b in beats for s in idx[b]['stills']]
    rows = (len(tiles) + COLS - 1) // COLS
    Wb, Hb = PAD + COLS * (TW + PAD), 120 + rows * (TH + LAB + PAD)
    im = Image.new('RGB', (Wb, Hb), BG); d = ImageDraw.Draw(im)
    d.text((PAD, 36), 'Druti IT · MediCare “How to create a prescription” · stills v1', font=f_s, fill=MUTED)
    d.text((PAD, 62), title, font=ImageFont.truetype(F % 'ExtraBold', 34), fill=INK)
    for i, (b, s) in enumerate(tiles):
        x, y = PAD + (i % COLS) * (TW + PAD), 120 + (i // COLS) * (TH + LAB + PAD)
        th = Image.open(os.path.join(ST, s['file'])).convert('RGB').resize((TW, TH), Image.LANCZOS)
        d.rounded_rectangle((x - 2, y - 2, x + TW + 1, y + TH + LAB), 14, fill=(255, 255, 255), outline=LINE, width=2)
        im.paste(th, (x, y))
        d.text((x + 16, y + TH + 14), f"{b}  ·  {s['t']:.2f} s", font=f_b, fill=INK)
        tw_ = d.textlength(f"{b}  ·  {s['t']:.2f} s", font=f_b)
        d.text((x + 28 + tw_, y + TH + 20), idx[b]['scene'], font=f_s, fill=BLUE)
        vo = idx[b]['vo'];  vo = vo if d.textlength(vo, font=f_m) < TW - 32 else vo[:58] + '…”'
        d.text((x + 16, y + TH + 50), vo, font=f_m, fill=INK)
        d.text((x + 16, y + TH + 80), s['note'], font=f_s, fill=MUTED)
    im.save(os.path.join(OUT, f'board_{key}.jpg'), quality=90)
    print(key, im.size, len(tiles), 'stills')
