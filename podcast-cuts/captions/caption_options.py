#!/usr/bin/env python3
"""Render 4 caption colour options, built from the CVO studio's own palette,
onto real frames of the raw cut, plus a palette swatch sheet.

usage: caption_options.py RAWCUT.mp4 FONT_DIR OUT_DIR
FONT_DIR must hold PlayfairDisplay.ttf, PlayfairDisplay-Italic.ttf,
DMSerifDisplay-Italic.ttf (Google Fonts, OFL). Inter comes from the system.
"""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAW, FONTS, OUT = sys.argv[1:4]
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
W, H = 1080, 1920

# ---- palette sampled from the raw podcast footage (see README) -------------
PALETTE = [
    ('Neon Cream',  '#FFFCDA', '"on air" sign, core of the neon tube'),
    ('Neon Peach',  '#E4AB87', 'inner glow around the neon'),
    ('Copper',      '#BD8062', 'mic arms'),
    ('Amber Halo',  '#976040', 'outer glow of the neon on the wall'),
    ('Cognac',      '#743C28', 'leather chairs'),
    ('Walnut',      '#9F6F5D', 'table top'),
    ('Slat Sage',   '#646969', 'slatted acoustic wall'),
    ('Studio Ink',  '#0F151E', "host's black shirt / shadows"),
]


def rgb(h, a=255):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def lum(h):
    c = [v / 255 for v in rgb(h)[:3]]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + 0.05) / (lb + 0.05)


def font(path, size):
    return ImageFont.truetype(path, size)


def grab(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', RAW, '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).convert('RGBA')


def text_layer(txt, fnt, fill, xy, anchor='ms', stroke=0, stroke_fill=None):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, txt, font=fnt, fill=fill, anchor=anchor,
                             stroke_width=stroke, stroke_fill=stroke_fill)
    return lay


def glow(lay, color, radius, strength=1.0):
    a = lay.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: min(255, int(v * strength)))
    g = Image.new('RGBA', (W, H), rgb(color)); g.putalpha(a); return g


def shadow(lay, radius=16, opacity=0.75, dy=4, color='#0F151E'):
    a = lay.split()[3].filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * opacity))
    s = Image.new('RGBA', (W, H), rgb(color)); s.putalpha(a)
    return s.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -dy))


# Caption block sits at chest height, ~55% down; the source's burned-in
# subtitles are already cropped out of the vertical frame.
Y_BASE, Y_HERO = 990, 1150


def opt1(img, base, hero):     # ON AIR NEON
    b = text_layer(base, font(INTER.format('SemiBold'), 54), rgb('#FFFCDA'), (540, Y_BASE))
    h = text_layer(hero, font(f'{FONTS}/DMSerifDisplay-Italic.ttf', 150), rgb('#FFD3A8'), (540, Y_HERO))
    for lay in (b, h):
        img = Image.alpha_composite(img, shadow(lay, 18, 0.8))
    img = Image.alpha_composite(img, glow(h, '#F08A3E', 28, 2.2))     # amber neon halo
    img = Image.alpha_composite(img, glow(h, '#FFB27A', 8, 1.6))
    return Image.alpha_composite(Image.alpha_composite(img, b), h)


def opt2(img, base, hero):     # COGNAC EDITORIAL
    scrim = np.zeros((H, W), np.float32)
    ys = np.arange(H)[:, None]
    scrim[:] = np.clip(1 - np.abs(ys - 1080) / 330, 0, 1) ** 1.6 * 0.70
    s = Image.new('RGBA', (W, H), rgb('#0F151E')); s.putalpha(Image.fromarray((scrim * 255).astype(np.uint8)))
    img = Image.alpha_composite(img, s)
    b = text_layer(base, font(f'{FONTS}/PlayfairDisplay.ttf', 60), rgb('#F6EEDC'), (540, Y_BASE))
    h = text_layer(hero, font(f'{FONTS}/PlayfairDisplay-Italic.ttf', 160), rgb('#E39A6E'), (540, Y_HERO))
    img = Image.alpha_composite(img, shadow(h, 12, 0.5))
    return Image.alpha_composite(Image.alpha_composite(img, b), h)


def opt3(img, base, hero):     # STUDIO SLATE BOX
    fb, fh = font(INTER.format('Medium'), 52), font(INTER.format('Black'), 118)
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    wb = d.textbbox((0, 0), base, font=fb)[2]; wh = d.textbbox((0, 0), hero, font=fh)[2]
    bw = max(wb, wh) + 96
    box = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([540 - bw / 2, Y_BASE - 78, 540 + bw / 2, Y_HERO + 46],
                                          radius=34, fill=rgb('#262C2B', 214))
    ImageDraw.Draw(box).rounded_rectangle([540 - bw / 2, Y_BASE - 78, 540 + bw / 2, Y_HERO + 46],
                                          radius=34, outline=rgb('#E4AB87', 120), width=2)
    img = Image.alpha_composite(img, shadow(box, 30, 0.5, 10))
    img = Image.alpha_composite(img, box)
    b = text_layer(base, fb, rgb('#F4F1EC'), (540, Y_BASE))
    h = text_layer(hero, fh, rgb('#F2B48A'), (540, Y_HERO - 4))
    return Image.alpha_composite(Image.alpha_composite(img, b), h)


def opt4(img, base, hero):     # COGNAC HIGHLIGHT (bold social)
    fb, fh = font(INTER.format('ExtraBold'), 58), font(INTER.format('Black'), 112)
    b = text_layer(base, fb, rgb('#FFFFFF'), (540, Y_BASE), stroke=6, stroke_fill=rgb('#0F151E'))
    img = Image.alpha_composite(img, shadow(b, 10, 0.6))
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    x0, y0, x1, y1 = d.textbbox((540, Y_HERO), hero.upper(), font=fh, anchor='ms')
    pill = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle([x0 - 34, y0 - 22, x1 + 34, y1 + 26], radius=24, fill=rgb('#8A4A30'))
    pill = pill.rotate(-2.5, center=(540, (y0 + y1) / 2), resample=Image.BICUBIC)
    img = Image.alpha_composite(img, shadow(pill, 20, 0.55, 8))
    img = Image.alpha_composite(img, pill)
    h = text_layer(hero.upper(), fh, rgb('#FFFCDA'), (540, Y_HERO)).rotate(-2.5, center=(540, (y0 + y1) / 2),
                                                                          resample=Image.BICUBIC)
    return Image.alpha_composite(Image.alpha_composite(img, b), h)


OPTIONS = [
    ('1  ON AIR NEON', opt1,
     ['Base: Neon Cream #FFFCDA, Inter SemiBold', 'Hero: Peach #FFD3A8 + amber glow #F08A3E,',
      'DM Serif Display Italic', 'Backing: soft Studio Ink shadow']),
    ('2  COGNAC EDITORIAL', opt2,
     ['Base: Cream #F6EEDC, Playfair Display', 'Hero: Copper #E39A6E, Playfair Italic',
      'Backing: soft ink scrim band (70%)', 'Most premium / magazine look']),
    ('3  STUDIO SLATE BOX', opt3,
     ['Base: Off-white #F4F1EC, Inter Medium', 'Hero: Neon Peach #F2B48A, Inter Black',
      'Backing: Slat-Sage box #262C2B @84%', 'Most legible on every shot']),
    ('4  COGNAC HIGHLIGHT', opt4,
     ['Base: White, Inter ExtraBold, 6px ink outline', 'Hero: Cream #FFFCDA on Cognac pill #8A4A30',
      'tilted -2.5 degrees', 'Loudest / most "social" energy']),
]

SHOTS = [  # (time in raw cut, base line, hero word)
    (2.0, 'Anna, you are in a', 'burnout'),
    (5.0, 'would have done', 'differently?'),
    (60.5, "if you're not at", 'your best'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    frames = [grab(t) for t, _, _ in SHOTS]
    # per-option full-res frames + a combined sheet
    TW, TH = 360, 640
    lab = 420
    sheet = Image.new('RGB', (lab + 3 * (TW + 12) + 12, 4 * (TH + 24) + 24), '#141414')
    sd = ImageDraw.Draw(sheet)
    for r, (name, fn, notes) in enumerate(OPTIONS):
        y = 24 + r * (TH + 24)
        sd.text((16, y + 8), name, font=font(INTER.format('Bold'), 24), fill='#FFFFFF')
        for i, ln in enumerate(notes):
            sd.text((16, y + 52 + i * 26), ln, font=font(INTER.format('Regular'), 17), fill='#C8C8C8')
        for c, (frame, (t, base, hero)) in enumerate(zip(frames, SHOTS)):
            im = fn(frame.copy(), base, hero).convert('RGB')
            if c == 0:
                im.save(f'{OUT}/option{r + 1}_full.jpg', quality=90)
            sheet.paste(im.resize((TW, TH), Image.LANCZOS), (lab + 12 + c * (TW + 12), y))
    sheet.save(f'{OUT}/caption_options_sheet.jpg', quality=90)

    # palette swatches
    sw, shh = 260, 300
    pal = Image.new('RGB', (4 * sw + 50, 2 * shh + 110), '#141414')
    pd = ImageDraw.Draw(pal)
    pd.text((25, 20), 'Palette sampled from the CVO studio footage', font=font(INTER.format('Bold'), 30),
            fill='#FFFFFF')
    for i, (n, hx, src) in enumerate(PALETTE):
        x, y = 25 + (i % 4) * sw, 80 + (i // 4) * shh
        pd.rounded_rectangle([x, y, x + sw - 20, y + 180], radius=18, fill=hx)
        pd.text((x, y + 192), n, font=font(INTER.format('Bold'), 24), fill='#FFFFFF')
        pd.text((x, y + 224), hx, font=font(INTER.format('Medium'), 20), fill='#BBBBBB')
        pd.text((x, y + 252), src, font=font(INTER.format('Regular'), 15), fill='#8C8C8C')
    pal.save(f'{OUT}/palette.jpg', quality=92)

    print('contrast ratios (text vs its own backing):')
    for a, b, what in [('#FFFCDA', '#0F151E', 'opt1 base on shadow core'),
                       ('#F6EEDC', '#33363A', 'opt2 base on scrim over white shirt (approx)'),
                       ('#E39A6E', '#33363A', 'opt2 hero on scrim over white shirt (approx)'),
                       ('#F4F1EC', '#262C2B', 'opt3 base on box'), ('#F2B48A', '#262C2B', 'opt3 hero on box'),
                       ('#FFFCDA', '#8A4A30', 'opt4 hero on cognac pill'),
                       ('#FFFCDA', '#D8D3DA', 'any light text on bare white shirt (why a backing is needed)')]:
        print(f'  {contrast(a, b):5.2f}:1  {what}')


if __name__ == '__main__':
    main()
