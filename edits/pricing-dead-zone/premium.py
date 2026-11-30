"""Premium pass v2 on the 16:9 raw cut: the client's brand green, a premium caption system, and gradient panels that
replace the source's own overlays.

    python3 premium.py --frames         -> out/approval/*.png  (style frames + animation strips for client approval)
    python3 premium.py --still 1,24.9   -> out/pstill_*.png
    python3 premium.py                  -> out/pricing_dead_zone_premium_v2_1920x1080.mp4

v1 feedback this pass answers:
- "captions are not premium": a gradient-filled green keyword with per-letter spring animation, soft shadowed carrier
  words, one fixed lower-centre position, and phrases that never overlap.
- "her brand colour is bright green": #6CFC0B, sampled from her own on-screen prices (#68FA00).
- "where she has her own edit, add a gradient solid and play our animation there": every window where the source shows
  its own graphic (dashboard, green price numbers, whiteboard, "Your Product will NOT sell") is covered by a
  dark-green gradient panel (or a full-frame gradient), and our animation plays inside it.
- "don't add captions while B-roll and A-roll share the frame": in those split windows the panel carries the words and
  there are no captions over her.
- "more dynamic": springs, per-letter cascades, counters, card throws, shakes, stamp hits and panel slide/blur moves.
- "can you crop her and show it in a frame while the design is running": during the full-frame price design she sits in
  a framed window (plain face-tracked crop, kept inside the band that is free of her own green text).
- "don't add roto for her": no rotoscoping anywhere (no cut-outs, no text behind her).

Times are OUTPUT seconds of out/pricing_dead_zone_rawcut_v2_1920x1080.mp4.
The source-overlay windows were measured by frame analysis (white-panel and green-pixel detection at 8 fps).
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'out/pricing_dead_zone_rawcut_v2_hardcuts_1920x1080.mp4')   # edit.py --hardcuts
OUT = os.path.join(HERE, 'out/pass1_premium_v3.mp4')      # graphics pass; finish.py adds transitions + SFX
W, H, FPS = 1920, 1080, 24
DUR = 62.5
NF = int(round(DUR * FPS))
LEAD = 1.0 / FPS

GREEN = (108, 252, 11)          # brand green
GREEN_HI = (196, 255, 150)      # gradient top
GREEN_LO = (70, 214, 0)         # gradient bottom
RED = (255, 52, 64)
WHITE = (255, 255, 255)
INK = (6, 16, 9)

FD = '/usr/share/fonts/opentype/inter/'
F_KEY = FD + 'InterDisplay-Black.otf'
F_DISP = FD + 'InterDisplay-Bold.otf'
F_CAR = FD + 'Inter-SemiBold.otf'
F_MED = FD + 'Inter-Medium.otf'
F_BOLD = FD + 'Inter-Bold.otf'

_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def ease_io(u): u = clamp(u); return u * u * (3 - 2 * u)
def back_out(u, s=2.0): u = clamp(u) - 1; return 1 + u * u * ((s + 1) * u + s)
def spring(u, k=7.5, d=4.2):
    """0 -> 1 with a damped overshoot (u in seconds-ish units, ~1 = settled)."""
    if u <= 0: return 0.0
    return 1 - math.exp(-d * u) * math.cos(k * u)


# ------------------------------------------------------------------ sprites
_txt = {}
def text_img(s, path, size, fill, track=0, tight=False):
    """RGBA sprite. tight=False keeps the full ascent+descent box so words share a baseline."""
    k = (s, path, size, fill, track, tight)
    if k in _txt: return _txt[k]
    f = font(path, size)
    if track:
        ws_ = [f.getlength(c) for c in s]
        wsum = int(sum(ws_) + track * max(0, len(s) - 1)) + 4
    else:
        wsum = int(f.getlength(s)) + 4
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (wsum + 40, asc + desc + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = 20
        for c, cw in zip(s, ws_):
            d.text((x, 20), c, font=f, fill=fill); x += cw + track
    else:
        d.text((20, 20), s, font=f, fill=fill)
    bb = im.getbbox() or (0, 0, 1, 1)
    im = im.crop(bb if tight else (bb[0], 20, bb[2], 20 + asc + desc))
    _txt[k] = im
    return im


def grad_text(s, path, size, top=GREEN_HI, bot=GREEN_LO, track=0, tight=False):
    """Text filled with a vertical gradient (the premium keyword fill)."""
    k = ('G', s, path, size, top, bot, track, tight)
    if k in _txt: return _txt[k]
    m = text_img(s, path, size, (255, 255, 255, 255), track, tight)
    a = np.zeros((m.height, m.width, 4), np.float32)
    ys = np.linspace(0, 1, m.height)[:, None]
    # bright top third, saturated body
    mix = np.clip((ys - 0.18) / 0.62, 0, 1)
    for c in range(3): a[..., c] = top[c] * (1 - mix) + bot[c] * mix
    a[..., 3] = np.array(m)[..., 3]
    im = Image.fromarray(a.astype(np.uint8))
    _txt[k] = im
    return im


def glow_of(im, radius=14, strength=0.6, color=GREEN):
    k = ('glow', id(im), radius, strength, color)
    if k in _txt: return _txt[k]
    pad = radius * 3
    a = np.array(im)[..., 3]
    g = np.zeros((im.height + 2 * pad, im.width + 2 * pad, 4), np.uint8)
    g[..., 0], g[..., 1], g[..., 2] = color
    al = Image.new('L', (g.shape[1], g.shape[0]), 0); al.paste(Image.fromarray(a), (pad, pad))
    al = al.filter(ImageFilter.GaussianBlur(radius))
    g[..., 3] = np.clip(np.array(al, np.float32) * strength * 2.0, 0, 255).astype(np.uint8)
    out = (Image.fromarray(g), pad)
    _txt[k] = out
    return out


def shadow_of(im, radius=10, strength=0.55, dy=6):
    k = ('shadow', id(im), radius, strength, dy)
    if k in _txt: return _txt[k]
    pad = radius * 3
    a = np.array(im)[..., 3]
    al = Image.new('L', (im.width + 2 * pad, im.height + 2 * pad), 0); al.paste(Image.fromarray(a), (pad, pad))
    al = al.filter(ImageFilter.GaussianBlur(radius))
    g = np.zeros((al.height, al.width, 4), np.uint8)
    g[..., 3] = (np.array(al, np.float32) * strength).astype(np.uint8)
    out = (Image.fromarray(g), pad, dy)
    _txt[k] = out
    return out


def put(layer, im, x, y, alpha=1.0, blur=0.0, scale=1.0, anchor='lt', rot=0.0):
    if alpha <= 0.003 or im is None: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot:
        w0, h0 = im.size
        im = im.rotate(rot, Image.BICUBIC, expand=True)
        x -= (im.width - w0) / 2; y -= (im.height - h0) / 2
    if blur > 0.4:
        pad = int(blur * 3) + 2
        big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        big.paste(im, (pad, pad), im)
        im = big.filter(ImageFilter.GaussianBlur(blur)); x -= pad; y -= pad
    if alpha < 0.999:
        a = np.array(im); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    if anchor == 'ct': x -= im.width / 2
    elif anchor == 'cc': x -= im.width / 2; y -= im.height / 2
    elif anchor == 'rt': x -= im.width
    layer.alpha_composite(im, (int(round(x)), int(round(y))))


def rrect(w, h, r, fill, outline=None, width=2):
    im = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=width)
    return im


# ------------------------------------------------------------------ keyword (per-letter spring cascade)
CAP_STYLE = os.environ.get('PDZ_CAP_STYLE', 'rise')      # client pick: rise (alternatives: mask | cascade | punch | track | sweep)
# house "rise" values (edits/gambling, edits/dad-interest): 6-frame ease-out, blur 12 -> 0, rise 30 px (carrier) / 40 px (key)
RISE_N, RISE_BLUR, RISE_CAR, RISE_KEY = 6, 12, 30, 40


def draw_keyword(layer, text, size, cx, top, t, tk, alpha=1.0, exit_u=0.0, align='c', left=0):
    fn = {'rise': _kw_rise, 'mask': _kw_mask, 'punch': _kw_punch, 'track': _kw_track, 'sweep': _kw_sweep}.get(CAP_STYLE, _kw_cascade)
    return fn(layer, text, size, cx, top, t, tk, alpha, exit_u, align, left)


def _kw_base(layer, full, x0, top, land, alpha, exit_u):
    g, pad = glow_of(full, radius=16, strength=0.42)
    put(layer, g, x0 - pad, top - pad, 0.85 * land * alpha * (1 - exit_u))
    sh, spad, dy = shadow_of(full, 12, 0.5, 8)
    put(layer, sh, x0 - spad, top - spad + dy, land * alpha * (1 - exit_u))


def _kw_rise(layer, text, size, cx, top, t, tk, alpha, exit_u, align, left):
    """Rise: the whole keyword starts 40 px low and blurred, then slides up, fades in and sharpens over 6 frames."""
    full = grad_text(text, F_KEY, size, track=-3)
    x0 = cx - full.width / 2 if align == 'c' else left
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    u = clamp(f / RISE_N); e = ease_out(u)
    a = min(1.0, u * 1.6) * alpha * (1 - exit_u)
    _kw_base(layer, full, x0, top + RISE_KEY * (1 - e), e, alpha, exit_u)
    put(layer, full, x0, top + RISE_KEY * (1 - e) - exit_u * 20, a, RISE_BLUR * (1 - e) + exit_u * 8)
    return (x0, top, full.width, full.height)


def _kw_mask(layer, text, size, cx, top, t, tk, alpha, exit_u, align, left):
    """Mask reveal: each letter slides up out of an invisible line (clipped to the word's box), 0.6 frame apart,
    with a soft overshoot. Clean and editorial; no blur."""
    full = grad_text(text, F_KEY, size, track=-3)
    x0 = cx - full.width / 2 if align == 'c' else left
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    _kw_base(layer, full, x0, top, clamp((f - 3) / 5), alpha, exit_u)
    pad = 12
    tmp = Image.new('RGBA', (full.width + 2 * pad, full.height + 2 * pad), (0, 0, 0, 0))
    fnt = font(F_KEY, size); x = pad
    for i, ch in enumerate(text):
        cw = fnt.getlength(ch) - 3
        if ch != ' ':
            li = f - i * 0.6
            if li > 0:
                e = back_out(clamp(li / 7), 1.4)
                lim = grad_text(ch, F_KEY, size)
                yy = pad + (1 - e) * (full.height + 10) - exit_u * 20
                tmp.alpha_composite(lim, (int(x), int(yy))) if yy < tmp.height else None
        x += cw
    put(layer, tmp, x0 - pad, top - pad, alpha * (1 - exit_u), exit_u * 6)
    return (x0, top, full.width, full.height)


def _kw_punch(layer, text, size, cx, top, t, tk, alpha, exit_u, align, left):
    """Scale punch: the whole word slams in from 145% with motion blur in 4 frames, a white flash on impact
    that cools into the green gradient, and a 1-frame micro shake."""
    full = grad_text(text, F_KEY, size, track=-3)
    x0 = cx - full.width / 2 if align == 'c' else left
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    u = clamp(f / 4)
    sc = 1.45 - 0.45 * ease_out(u)
    blur = (1 - u) * 9 + exit_u * 8
    a = clamp(f / 1.5) * alpha * (1 - exit_u)
    _kw_base(layer, full, x0, top, clamp((f - 3) / 3), alpha, exit_u)
    sh = (math.sin(f * 3.1) * 6) if 4 <= f < 7 else 0
    im = full
    if f < 7:
        wf = text_img(text, F_KEY, size, (240, 255, 230, 255), -3)
        k = clamp((f - 3) / 4)
        im = Image.blend(wf, full, k) if wf.size == full.size else full
    put(layer, im, x0 + full.width * (1 - sc) / 2 + sh, top + full.height * (1 - sc) / 2 - exit_u * 20, a, blur, sc)
    return (x0, top, full.width, full.height)


def _kw_track(layer, text, size, cx, top, t, tk, alpha, exit_u, align, left):
    """Tracking-in: letters start spread wide, soft and transparent, and glide together into the word over
    8 frames (cinematic title feel)."""
    full = grad_text(text, F_KEY, size, track=-3)
    x0 = cx - full.width / 2 if align == 'c' else left
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    u = ease_out(clamp(f / 8))
    _kw_base(layer, full, x0, top, clamp((f - 4) / 4), alpha, exit_u)
    fnt = font(F_KEY, size)
    n = len(text); xs = []; x = x0
    for ch in text: xs.append(x); x += fnt.getlength(ch) - 3
    mid = x0 + full.width / 2
    for i, ch in enumerate(text):
        if ch == ' ': continue
        lim = grad_text(ch, F_KEY, size)
        xi = xs[i] + (xs[i] + lim.width / 2 - mid) * 0.55 * (1 - u)
        put(layer, lim, xi, top - exit_u * 20, u * alpha * (1 - exit_u), (1 - u) * 10 + exit_u * 8)
    return (x0, top, full.width, full.height)


def _kw_sweep(layer, text, size, cx, top, t, tk, alpha, exit_u, align, left):
    """Highlight sweep: the word lands in white (2-frame fade-up), then a green gradient fill sweeps across it
    left to right with a bright leading edge, like a marker filling the word."""
    full = grad_text(text, F_KEY, size, track=-3)
    white = text_img(text, F_KEY, size, (255, 255, 255, 255), -3)
    x0 = cx - full.width / 2 if align == 'c' else left
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    a = clamp(f / 2) * alpha * (1 - exit_u)
    yo = (1 - ease_out(clamp(f / 3))) * 18 - exit_u * 20
    u = ease_io(clamp((f - 2) / 7))
    _kw_base(layer, full, x0, top, u, alpha, exit_u)
    if white.size != full.size: white = white.resize(full.size)
    comp = white.copy()
    xe = int(full.width * u)
    if xe > 0:
        comp.paste(full.crop((0, 0, xe, full.height)), (0, 0))
        if u < 1:
            edge = Image.new('RGBA', (10, full.height), (230, 255, 200, 0))
            m = np.array(full.crop((max(0, xe - 10), 0, xe, full.height)))[..., 3]
            e = np.zeros((full.height, m.shape[1], 4), np.uint8); e[..., :3] = (235, 255, 210); e[..., 3] = m
            comp.alpha_composite(Image.fromarray(e), (max(0, xe - 10), 0))
    put(layer, comp, x0, top + yo, a, exit_u * 8)
    return (x0, top, full.width, full.height)


def _kw_cascade(layer, text, size, cx, top, t, tk, alpha=1.0, exit_u=0.0, align='c', left=0):
    """Letters cascade up from below with a spring, 1 frame apart; a white flash settles into the gradient fill."""
    full = grad_text(text, F_KEY, size, track=-3)
    if align == 'c': x0 = cx - full.width / 2
    else: x0 = left
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    # glow behind the whole word once most letters have landed
    g, pad = glow_of(full, radius=16, strength=0.42)
    land = clamp((f - 1) / 4)
    put(layer, g, x0 - pad, top - pad, 0.85 * land * alpha * (1 - exit_u))
    sh, spad, dy = shadow_of(full, 12, 0.5, 8)
    put(layer, sh, x0 - spad, top - spad + dy, land * alpha * (1 - exit_u))
    fnt = font(F_KEY, size)
    x = x0
    for i, ch in enumerate(text):
        cw = fnt.getlength(ch) - 3
        if ch != ' ':
            li = f - i * 0.45
            if li > 0:
                u = li / FPS * 4.0
                sp = spring(u)
                a = clamp(li / 2.5) * alpha * (1 - exit_u)
                yoff = (1 - sp) * 54 - exit_u * 30
                sc = 1.0 + (1 - clamp(li / 4)) * 0.25
                blur = max(0, 6 - li * 2.2) + exit_u * 8
                lim = grad_text(ch, F_KEY, size, track=0)
                if li < 3:      # white flash on landing
                    lim = text_img(ch, F_KEY, size, (240, 255, 230, 255))
                put(layer, lim, x + lim.width * (1 - sc) / 2, top + yoff + lim.height * (1 - sc) / 2, a, blur, sc)
        x += cw
    return (x0, top, full.width, full.height)


# ------------------------------------------------------------------ captions (A-roll only, lower centre)
CAR_SIZE = 42
KEY_SIZE = 112
CAP_Y = 792            # carrier baseline row (top of carrier line)

def ws(s, *times): return list(zip(s.split(), times))
def C(t_in, t_out, pre, key, post=(), **o): return dict(t_in=t_in, t_out=t_out, pre=list(pre), key=key, post=list(post), o=o)

CAPTIONS = [
    C(0.00, 3.40, ws("Now I've sold over", 0.00, 0.18, 0.40, 0.58), ('$24,401,888', 0.94),
      ws("worth of digital products.", 1.96, 2.40, 2.58, 2.76), y=640, size=150, count=(24401888, 0.94, 1.02, 'full'),
      plate=True),
    C(4.80, 6.34, ws("I've tried literally every", 4.80, 4.80, 4.80, 4.80), ('PRICE POINT', 4.98), ws("known to man.", 5.62, 5.78, 5.90)),
    C(15.20, 17.95, ws("Now, the most important thing you need to", 15.20, 15.44, 15.54, 15.74, 15.98, 16.20, 16.36, 16.46),
      ('UNDERSTAND', 16.60)),
    C(25.30, 27.50, ws("is because you have chosen a", 25.30, 25.44, 25.66, 25.92, 26.12, 26.54), ('PRICE POINT', 26.82)),
    C(27.54, 28.88, ws("that is in the pricing", 27.54, 27.54, 27.60, 27.82, 27.94), ('DEAD ZONE', 28.22)),
    C(53.36, 54.62, [], ('$25 MILLION', 53.44), ws("later,", 53.98), y=800, size=124, count=(25, 53.44, 0.50, 'm')),
    C(54.66, 56.96, ws("I'm convinced that especially if you're a", 54.68, 54.82, 55.26, 55.76, 56.04, 56.20, 56.32),
      ('BEGINNER', 56.44)),
    C(57.30, 58.96, ws("and you haven't made", 57.33, 57.54, 57.68, 57.98), ('MILLIONS', 58.10), ws("of dollars yet,", 58.36, 58.50, 58.68)),
    C(59.00, 60.78, ws("you should start at that", 59.04, 59.06, 59.20, 59.62, 59.98), ('LOWER END', 60.16)),
    C(60.80, 62.50, ws("you should start by", 60.84, 60.84, 60.96, 61.24), ('PRICING FOR VOLUME', 61.44), size=124, final=True),
]


def rise_word(layer, im, x, y, f, alpha, exit_u, rise=None):
    """carrier word rise: starts 30 px low and blurred, slides up, fades in and sharpens over 6 frames"""
    if f < 0 or alpha <= 0: return
    u = clamp(f / RISE_N); e = ease_out(u)
    r = RISE_CAR if rise is None else rise
    a = min(1.0, u * 1.6) * alpha * (1 - exit_u)
    sh, spad, dy = shadow_of(im, 8, 0.6, 4)
    put(layer, sh, x - spad, y - spad + dy + r * (1 - e) - exit_u * 18, a)
    put(layer, im, x, y + r * (1 - e) - exit_u * 18, a, RISE_BLUR * (1 - e) + exit_u * 6)


def mask_word(layer, im, x, y, f, alpha, exit_u):
    """carrier word mask reveal: slides up from below its own baseline, clipped to its line box"""
    if f < 0 or alpha <= 0: return
    e = back_out(clamp(f / 6), 1.3)
    pad = 4
    tmp = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh, spad, dy = shadow_of(im, 6, 0.55, 3)
    yy = pad + (1 - e) * (im.height + 6) - exit_u * (im.height + 6)
    tmp.alpha_composite(im, (pad, int(round(yy)))) if -im.height < yy < tmp.height else None
    put(layer, sh, x - spad, y - spad + dy, alpha * clamp(f / 4) * (1 - exit_u))
    put(layer, tmp, x - pad, y - pad, alpha * (1 - exit_u * 0.6))


_plate = None
def draw_caption(layer, c, t, behind_layer=None):
    if not (c['t_in'] <= t < c['t_out']): return
    if c['o'].get('plate'):
        # soft dark plate so the centred counter reads over her own (white) dashboard
        global _plate
        if _plate is None:
            p_ = Image.new('RGBA', (1500, 560), (0, 0, 0, 0))
            ImageDraw.Draw(p_).ellipse((150, 90, 1350, 470), fill=(0, 0, 0, 150))
            _plate = p_.filter(ImageFilter.GaussianBlur(70))
        ea = clamp((t - c['t_in']) * FPS / 6) * clamp((c['t_out'] - t) * FPS / 5)
        put(layer, _plate, W / 2 - 750, c['o'].get('y', CAP_Y) + 90 - 280, ea)
    exit_u = clamp((t - (c['t_out'] - 4 / FPS)) * FPS / 4.0)          # 4-frame blur-up exit
    if c['o'].get('final'): exit_u = 0.0
    size = c['o'].get('size', KEY_SIZE)
    y0 = c['o'].get('y', CAP_Y)
    # carrier line, centred
    words = [(w, tw, text_img(w, F_CAR, CAR_SIZE, WHITE + (255,))) for w, tw in c['pre']]
    gap = 13
    total = sum(im.width for _, _, im in words) + gap * max(0, len(words) - 1)
    CXc = c['o'].get('cx', W / 2)
    x = CXc - total / 2
    for w, tw, im in words:
        f = (t - (max(tw, c['t_in']) - LEAD)) * FPS
        if CAP_STYLE == 'rise':
            rise_word(layer, im, x, y0, f, 1.0, exit_u)
        elif CAP_STYLE == 'mask':
            mask_word(layer, im, x, y0, f, 1.0, exit_u)
        elif f >= 0:
            e = ease_out(f / 5)
            sh, spad, dy = shadow_of(im, 8, 0.6, 4)
            a = e * (1 - exit_u)
            put(layer, sh, x - spad, y0 - spad + dy + (1 - e) * 22 - exit_u * 18, a)
            put(layer, im, x, y0 + (1 - e) * 22 - exit_u * 18, a, (1 - e) * 5 + exit_u * 6)
        x += im.width + gap
    if not c['key']: return
    ktext, tk = c['key']
    ktop = y0 + (CAR_SIZE + 6 if words else 0)
    tgt = behind_layer if (c['o'].get('behind') and behind_layer is not None) else layer
    cnt = c['o'].get('count')
    if cnt:
        # money counter: digits roll up to the spoken figure; anchored on the final width so it doesn't jitter
        n, t0, d, kind = cnt
        v = int(round(n * ease_io((t - t0) / d)))
        cur = ('$' + f'{v:,}') if kind == 'full' else f'${v} MILLION'
        fw = grad_text(ktext, F_KEY, size, track=-3).width
        box = draw_keyword(tgt, cur, size, 0, ktop, t, tk, 1.0, exit_u, align='l', left=CXc - fw / 2)
        if box: box = (CXc - fw / 2, box[1], fw, box[3])
    else:
        box = draw_keyword(tgt, ktext, size, CXc, ktop, t, tk, 1.0, exit_u)
    # post words: small, right-aligned under the keyword (R1)
    if box and c['post']:
        kx, ky, kw, kh = box
        pw = [(w, tw, text_img(w, F_CAR, CAR_SIZE - 6, (235, 245, 230, 255))) for w, tw in c['post']]
        tot = sum(im.width for _, _, im in pw) + 11 * (len(pw) - 1)
        x = kx + kw - tot
        for w, tw, im in pw:
            f = (t - (tw - LEAD)) * FPS
            if CAP_STYLE == 'rise':
                rise_word(layer, im, x, ky + kh + 4, f, 1.0, exit_u, rise=20)
            elif CAP_STYLE == 'mask':
                mask_word(layer, im, x, ky + kh + 4, f, 1.0, exit_u)
            elif f >= 0:
                e = ease_out(f / 5)
                put(layer, im, x, ky + kh + 4 + (1 - e) * 16 - exit_u * 18, e * (1 - exit_u), (1 - e) * 4 + exit_u * 6)
            x += im.width + 11


# ------------------------------------------------------------------ gradient panels (cover the source's own graphics)
_noise = None
def noise(w, h):
    global _noise
    if _noise is None:
        rng = np.random.default_rng(7)
        _noise = rng.normal(0, 1, (1100, 1940)).astype(np.float32)
    return _noise[:h, :w]

_panels = {}
def panel_bg(w, h, glow_xy=(0.85, 0.1), r=38, full=False):
    k = (w, h, glow_xy, r, full)
    amp = 0.30 if full else 0.55
    if k in _panels: return _panels[k]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    # deep green-black base with a brand-green bloom in one corner and a faint second bloom opposite
    gx, gy = glow_xy[0] * w, glow_xy[1] * h
    d1 = np.sqrt(((xs - gx) / w) ** 2 + ((ys - gy) / h) ** 2)
    d2 = np.sqrt(((xs - (w - gx)) / w) ** 2 + ((ys - (h - gy)) / h) ** 2)
    b1 = np.exp(-(d1 / 0.42) ** 2) * amp
    b2 = np.exp(-(d2 / 0.35) ** 2) * 0.16
    base = np.array([7, 18, 10], np.float32)
    col = np.array([60, 170, 20], np.float32)
    img = base[None, None, :] + (b1 + b2)[..., None] * col[None, None, :]
    img += noise(w, h)[..., None] * 3.2          # fine grain
    a = np.full((h, w), 255, np.float32)
    out = np.dstack([np.clip(img, 0, 255), a]).astype(np.uint8)
    im = Image.fromarray(out)
    if not full:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        im.putalpha(m)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), r, outline=(130, 255, 60, 70), width=2)
        d.rounded_rectangle((3, 3, w - 4, h // 2), r - 3, outline=(255, 255, 255, 18), width=1)
    _panels[k] = im
    return im


# panels: (t_in, t_out, x, y, w, h, side) -- side = direction it slides from
MORPH = (-1.0, -1.0)        # (v2 panel sweep; not used now that 36.5-53.3 is left as her own edit)
PANELS = [
    # t_in: starts sliding in (5 frames, solid before the source graphic appears)
    # t_out: the source graphic is gone; only then does the panel slide out (5 frames)
     # over the dashboard
    dict(t_in=17.84, t_out=25.26, rect=(990, 36, 896, 1008), side='r', glow=(0.9, 0.1)),     # over the right whiteboard
    dict(t_in=33.32, t_out=36.46, rect=(1040, 36, 920, 1008), side='r', glow=(0.85, 0.12), no_in=True, no_out=True),  # "NOT sell"
    # 36.46-53.29: her own whiteboard explanation is left untouched (client note 5)
]
FULL = (6.34, 15.12)        # full-frame gradient for the price list (covers the green number overlay)


def panel_state(p, t):
    """in: 5-frame slide/fade from its side, finishing before the source graphic shows;
    out: starts only once the source graphic is gone, 5-frame slide/fade outwards. Returns (alpha, dx, blur) or None."""
    nin = 0 if p.get('no_in') else p.get('nin', 5)
    nout = 0 if p.get('no_out') else 5
    if t < p['t_in'] or t >= p['t_out'] + nout / FPS: return None
    u_in = 1.0 if nin == 0 else clamp((t - p['t_in']) * FPS / nin)
    u_out = 1.0 if t < p['t_out'] else (0.0 if nout == 0 else 1 - clamp((t - p['t_out']) * FPS / nout))
    e = ease_out(u_in) * ease_io(u_out)
    sgn = 1 if p['side'] == 'r' else -1
    dx = sgn * (1 - ease_out(u_in)) * 140 + sgn * (1 - ease_io(u_out)) * 220
    return e, dx, (1 - e) * 8


_fullbg = None
def draw_morph(layer, t):
    """36.22-36.70: the right panel's left edge sweeps to x=0 (whole frame solid while the base dissolves),
    then its right edge sweeps back to the left panel's edge -> the panel 'travels' across the cut."""
    global _fullbg
    if not (MORPH[0] <= t < MORPH[1]): return False
    if _fullbg is None: _fullbg = panel_bg(W, H, (0.5, 0.12), full=True)
    r0 = PANELS[2]['rect']; r1 = PANELS[3]['rect']
    e1 = ease_io((t - MORPH[0]) / 0.11)            # expand  36.22 -> 36.33
    e2 = ease_io((t - 36.58) / 0.12)               # contract 36.58 -> 36.70
    xl = r0[0] + (0 - r0[0]) * e1; xl = xl + (r1[0] - 0) * e2
    xr = (r0[0] + r0[2]) + (W - (r0[0] + r0[2])) * e1; xr = xr + ((r1[0] + r1[2]) - W) * e2
    yt = r0[1] + (0 - r0[1]) * e1 + (r1[1] - 0) * e2
    yb = (r0[1] + r0[3]) + (H - (r0[1] + r0[3])) * e1 + ((r1[1] + r1[3]) - H) * e2
    rad = 38 * (1 - min(e1, 1 - e2) * 1.0) if e2 > 0 else 38 * (1 - e1)
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((xl, yt, xr, yb), max(0, int(rad)), fill=255)
    bg = _fullbg.copy(); bg.putalpha(m)
    layer.alpha_composite(bg)
    return True


def draw_panels(layer, t):
    """returns the content layer + offset for the active panel, so content moves with it"""
    if draw_morph(layer, t): return None, 0, 0
    for p in PANELS:
        st = panel_state(p, t)
        if st:
            a, dx, b = st
            x, y, w, h = p['rect']
            bg = panel_bg(w, h, p['glow'])
            # soft drop shadow
            sh = rrect(w, h, 38, (0, 0, 0, 150)).filter(ImageFilter.GaussianBlur(24))
            put(layer, sh, x + dx, y + 18, a * 0.8)
            put(layer, bg, x + dx, y, a, b)
            return p, a, dx
    return None, 0, 0


# ------------------------------------------------------------------ panel contents
def label(s, size=26, color=(150, 230, 110, 255), track=4):
    return text_img(s, F_BOLD, size, color, track)


def content_revenue(L, t, ox, oy, a):
    """0.80-4.76: 'Now I've sold over $24 MILLION worth of digital products.  I've tried literally every...'"""
    x, y = ox + 80, oy + 96
    put(L, label('TOTAL REVENUE  ·  DIGITAL PRODUCTS'), x, y, a * clamp((t - 0.86) * FPS / 5))
    # counter
    u = ease_io((t - 0.94) / 1.05)
    val = int(24401888 * u)
    s = '$' + f'{val:,}'
    if t >= 0.92:
        im = grad_text(s, F_KEY, 118, track=-3)
        g, pad = glow_of(grad_text('$24,401,888', F_KEY, 118, track=-3), 18, 0.35)
        put(L, g, x - pad, y + 50 - pad, a * clamp((t - 0.94) * FPS / 6))
        put(L, im, x, y + 50, a * clamp((t - 0.92) * FPS / 3), max(0, 4 - (t - 0.92) * FPS))
    # big bars growing, one per "year", 2014 -> 2026
    vals = [0.02, 0.03, 0.05, 0.06, 0.08, 0.1, 0.16, 0.18, 0.19, 0.22, 0.43, 0.78, 1.0]
    bx0, by = x, oy + 840
    bw, gapb, hmax = 58, 22, 470
    for i, v in enumerate(vals):
        ti = 1.0 + i * 0.11
        g = spring((t - ti) * 2.2) if t > ti else 0
        hh = max(2, hmax * v * g)
        col = GREEN + (255,) if i >= 10 else (60, 150, 30, 255)
        bar = rrect(bw, hh, 10, col)
        put(L, bar, bx0 + i * (bw + gapb), by - hh, a)
        yr = text_img(str(2014 + i), F_MED, 18, (140, 170, 140, 255))
        put(L, yr, bx0 + i * (bw + gapb) + bw / 2, by + 14, a * clamp((t - 1.0) * FPS / 6), anchor='ct')
    # sub-line typed: worth of digital products
    for k, (w, tw) in enumerate(ws("worth of digital products.", 1.96, 2.40, 2.58, 2.76)):
        pass
    line = [('worth', 1.96), ('of', 2.40), ('digital', 2.58), ('products.', 2.76)]
    xx = x
    for w, tw in line:
        im = text_img(w, F_CAR, 40, (235, 245, 230, 255))
        f = (t - (tw - LEAD)) * FPS
        if f >= 0:
            e = ease_out(f / 5)
            put(L, im, xx, y + 190 + (1 - e) * 16, a * e, (1 - e) * 4)
        xx += im.width + 12
    # "I've tried literally every..." chip at the end
    if t >= 3.58:
        e = spring((t - 3.58) * 2.5)
        chip = rrect(420, 64, 32, (108, 252, 11, 38), outline=GREEN + (160,), width=2)
        put(L, chip, x, y + 260 - (1 - e) * 20, a * clamp((t - 3.58) * FPS / 4))
        put(L, text_img("I've tried every price point", F_CAR, 28, WHITE + (255,)), x + 26, y + 277 - (1 - e) * 20,
            a * clamp((t - 3.62) * FPS / 4))


PRICES = [('$27', 6.48), ('$57', 7.66), ('$197', 8.95), ('$1,000', 10.30), ('$75,000', 11.66)]

PRICE_CX = 712                       # centre of the design area when she is framed on the right
PIP = dict(x=1418, y=210, w=470, h=620, r=36)
_ptrack = None
_audio = None
_pipglow = None


def pip_track(t):
    """face centre/size from analysis/face_price_scene.json, smoothed inside runs (no smoothing across camera cuts)"""
    global _ptrack
    if _ptrack is None:
        raw = json.load(open(os.path.join(HERE, 'analysis/face_price_scene.json')))
        ts = np.array([r[0] for r in raw]); arr = np.array([[np.nan if v is None else v for v in r[1:]] for r in raw], float)
        for c in range(3):
            ok = ~np.isnan(arr[:, c]); arr[~ok, c] = np.interp(ts[~ok], ts[ok], arr[ok, c])
        brk = [0] + [i for i in range(1, len(ts)) if abs(arr[i, 2] - arr[i - 1, 2]) > 45 or abs(arr[i, 1] - arr[i - 1, 1]) > 70] + [len(ts)]
        sm = arr.copy()
        for a_, b_ in zip(brk, brk[1:]):
            for i in range(a_, b_):
                lo, hi = max(a_, i - 3), min(b_, i + 4)
                sm[i] = np.median(arr[lo:hi], axis=0)
        _ptrack = (ts, sm)
    ts, sm = _ptrack
    i = int(np.clip(np.searchsorted(ts, t), 0, len(ts) - 1))
    return sm[i]


def speech_level(t):
    global _audio
    if _audio is None:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', BASE, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
                             capture_output=True).stdout
        _audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    i = int(t * 8000)
    seg = _audio[max(0, i - 400): i + 400]
    return float(np.sqrt((seg ** 2).mean())) if len(seg) else 0.0


def pip_band(t):
    """keep the window above the source's big "$1000" line (y >= ~898 from 12.0 s, measured)"""
    return (0.0, 860.0) if t >= 12.0 else (0.0, 1080.0)


def clean_overlay(crop):
    """Remove the source's own green price lettering from the window crop (overlay cleanup, not a cut-out):
    detect the bright-green letters and their glow, then fill them from the surrounding background."""
    import cv2
    c = crop.astype(np.int16)
    core = (c[..., 1] > 140) & (c[..., 1] - c[..., 0] > 55) & (c[..., 1] - c[..., 2] > 55)
    glow = (c[..., 1] - c[..., 0] > 28) & (c[..., 1] - c[..., 2] > 22) & (c[..., 1] > 90)
    m = ((core | glow).astype(np.uint8)) * 255
    if m.sum() == 0: return crop
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    return cv2.inpaint(crop, m, 9, cv2.INPAINT_TELEA)


def draw_pip(L, base_arr, f, t):
    """She stays on screen during the full-frame design: a plain face-tracked crop in a framed window (no roto)."""
    if not (FULL[0] + 0.06 <= t < FULL[1]): return
    u_in = (t - (FULL[0] + 0.06)) * 2.6
    sp = spring(u_in)
    u_out = clamp((FULL[1] - t) * FPS / 5)
    a = clamp((t - FULL[0] - 0.06) * FPS / 4) * u_out
    X, Y, Wp, Hp, r = PIP['x'], PIP['y'], PIP['w'], PIP['h'], PIP['r']
    cx, cy, fw = pip_track(t)
    ymin, ymax = pip_band(t)
    ch_ = min(fw * 2.75, ymax - ymin); cw_ = ch_ * Wp / Hp
    x0 = float(np.clip(cx - cw_ / 2, 0, W - cw_)); y0 = float(np.clip(cy - 0.40 * ch_, ymin, ymax - ch_))
    box = (x0, y0, x0 + cw_, y0 + ch_)
    # plain crop of the graded footage (no rotoscoping), with a soft inner vignette
    xi0, yi0, xi1, yi1 = int(x0), int(y0), int(math.ceil(x0 + cw_)), int(math.ceil(y0 + ch_))
    crop = np.ascontiguousarray(base_arr[yi0:yi1, xi0:xi1])
    if t >= 7.7: crop = clean_overlay(crop)          # her green price overlay starts appearing around 7.8 s
    f_ = crop.astype(np.float32) / 255.0
    lum = f_ @ np.array([0.299, 0.587, 0.114], np.float32)
    f_ = (lum[..., None] + (f_ - lum[..., None]) * 0.86 - 0.5) * 1.06 + 0.49      # same grade, no frame vignette
    card = Image.fromarray(np.clip(f_ * 255, 0, 255).astype(np.uint8)).resize((Wp, Hp), Image.LANCZOS).convert('RGBA')
    vg = panel_bg(Wp, Hp, (0.5, 0.0), r)
    v = np.array(vg).astype(np.float32); v[..., 3] = 0
    yy = np.linspace(0, 1, Hp)[:, None]; v[..., 3] = (np.clip((yy - 0.72) / 0.28, 0, 1) ** 1.5 * 150)[..., 0][:, None] * np.ones((1, Wp))
    card.alpha_composite(Image.fromarray(v.astype(np.uint8)))
    # live speech meter (real audio level)
    d = ImageDraw.Draw(card)
    lvl = speech_level(t)
    for k in range(9):
        hh = 6 + min(40, lvl * 260 * (0.55 + 0.45 * math.sin(t * 17 + k * 1.3) ** 2))
        bx = 28 + k * 11
        d.rounded_rectangle((bx, Hp - 34 - hh, bx + 6, Hp - 34), 3, fill=GREEN + (235,))
    # clip to rounded rect + border
    m2 = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(m2).rounded_rectangle((0, 0, Wp - 1, Hp - 1), r, fill=255)
    ca = np.array(card); ca[..., 3] = np.minimum(ca[..., 3], np.array(m2)); card = Image.fromarray(ca)
    ImageDraw.Draw(card).rounded_rectangle((0, 0, Wp - 1, Hp - 1), r, outline=GREEN + (200,), width=3)
    global _pipglow
    if _pipglow is None:
        g = Image.new('RGBA', (Wp + 160, Hp + 160), (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((70, 70, Wp + 90, Hp + 90), r + 10, fill=GREEN + (110,))
        _pipglow = g.filter(ImageFilter.GaussianBlur(26))
    sc = 0.86 + 0.14 * sp
    dx = (1 - sp) * 160
    put(L, _pipglow, X - 80 + Wp * (1 - sc) / 2 + dx, Y - 80 + Hp * (1 - sc) / 2, a * 0.75, 0, sc)
    put(L, card, X + Wp * (1 - sc) / 2 + dx, Y + Hp * (1 - sc) / 2, a, 0, sc)


def content_prices(L, t):
    """6.34-15.12 full frame: price cards thrown in one per spoken number, then a rail 'anything in between'."""
    a_scene = clamp((t - FULL[0]) * FPS / 6) * clamp((FULL[1] - t) * FPS / 4)
    CX = PRICE_CX
    put(L, label("I'VE TRIED EVERY PRICE POINT", 30), CX, 300, a_scene * clamp((t - 6.4) * FPS / 6), anchor='ct')
    cw, ch, gap = 238, 206, 18
    n = len(PRICES)
    x0 = CX - (n * cw + (n - 1) * gap) / 2
    cy = 520
    for i, (p, tp) in enumerate(PRICES):
        f = (t - (tp - 3 * LEAD)) * FPS
        if f < 0: continue
        sp = spring(f / FPS * 2.6)
        rot = (1 - clamp(f / 8)) * (12 if i % 2 else -12)
        card = rrect(cw, ch, 30, (14, 30, 16, 236), outline=(130, 255, 60, 90), width=2)
        d = ImageDraw.Draw(card)
        d.rounded_rectangle((2, 2, cw - 3, ch // 2), 28, fill=(255, 255, 255, 9))
        card.alpha_composite(text_img(f'0{i + 1}', F_BOLD, 20, (120, 200, 90, 255), 3), (22, 22))
        size = 70 if len(p) < 6 else (58 if len(p) < 7 else 50)
        target = int(p.replace('$', '').replace(',', ''))
        cu = ease_out((t - (tp - 3 * LEAD)) / 0.55)                 # money counter: $0 -> price in 0.55 s
        shown = p if cu >= 1 else '$' + f'{int(round(target * cu)):,}'
        pim = grad_text(shown, F_KEY, size, track=-2)
        g, pad = glow_of(grad_text(p, F_KEY, size, track=-2), 12, 0.4)
        card.alpha_composite(g, (22 - pad, ch - 30 - pim.height - pad))
        card.alpha_composite(pim, (22, ch - 30 - pim.height))
        cx = x0 + i * (cw + gap) + cw / 2
        yoff = (1 - sp) * 260
        sc = 0.75 + 0.25 * sp
        put(L, card, cx - cw * sc / 2, cy - ch * sc / 2 + yoff, a_scene * clamp(f / 3), max(0, 5 - f), sc, rot=rot)
        # flash ring when it lands
        if 4 <= f < 12:
            rr = 40 + (f - 4) * 30
            dd = ImageDraw.Draw(L)
            dd.ellipse((cx - rr, cy - rr * 0.6, cx + rr, cy + rr * 0.6), outline=GREEN + (int(150 * (1 - (f - 4) / 8) * a_scene),), width=3)
    # rail + "IN BETWEEN"
    if t >= 13.58:
        u = ease_io((t - 13.58) / 0.8)
        xa = x0 + cw / 2; xb = x0 + (n - 1) * (cw + gap) + cw / 2; yr = cy + ch / 2 + 70
        d = ImageDraw.Draw(L)
        xe = xa + (xb - xa) * u
        d.line([(xa, yr), (xe, yr)], fill=GREEN + (int(255 * a_scene),), width=6)
        for k in range(0, 4 * (n - 1) + 1):
            xi = xa + (xb - xa) * k / (4 * (n - 1))
            if xi <= xe:
                big = k % 4 == 0
                r_ = 10 if big else 4
                d.ellipse((xi - r_, yr - r_, xi + r_, yr + r_), fill=GREEN + (int(255 * a_scene),))
        head = (xe, yr)
        g = rrect(40, 40, 20, GREEN + (255,)).filter(ImageFilter.GaussianBlur(10))
        if u < 1: put(L, g, head[0] - 20, head[1] - 20, a_scene)
    cap = dict(t_in=13.54, t_out=15.10, pre=ws("and literally anything", 13.54, 13.62, 13.98), key=('IN BETWEEN', 14.28),
               post=ws("that.", 14.72), o=dict(size=96, y=800, cx=PRICE_CX))
    draw_caption(L, cap, t)


def content_deadzone(L, t, ox, oy, a):
    """17.90-25.28 (panel right): 'what I mean by the pricing DEAD ZONE' -> 'your very good PRODUCTS ... aren't SELLING'"""
    x0, w = ox + 70, 760
    # part 1: title + a mini price bar with the danger band
    if t < 20.46:
        e_out = clamp((20.46 - t) * FPS / 4)
        put(L, label('WHAT I MEAN BY THE'), x0, oy + 300, a * e_out * clamp((t - 18.3) * FPS / 5))
        put(L, text_img('PRICING', F_KEY, 96, WHITE + (255,), -3), x0, oy + 340, a * e_out * clamp((t - 19.30) * FPS / 4),
            max(0, 5 - (t - 19.30) * FPS * 1.5))
        draw_keyword(L, 'DEAD ZONE', 132, 0, oy + 440, t, 19.76, a * e_out, align='l', left=x0)
        # mini bar
        if t >= 18.5:
            u = ease_io((t - 18.5) / 0.6)
            by = oy + 660
            d = ImageDraw.Draw(L)
            d.line([(x0, by), (x0 + w * u, by)], fill=(255, 255, 255, int(150 * a * e_out)), width=3)
            if t >= 19.8:
                g = spring((t - 19.8) * 2.4)
                bx0, bx1 = x0 + w * 0.42, x0 + w * (0.42 + 0.36 * g)
                pulse = 0.75 + 0.25 * math.sin((t - 19.8) * 9)
                band = rrect(max(2, bx1 - bx0), 22, 11, WHITE + (int(235 * pulse),))
                put(L, band, bx0, by - 11, a * e_out)
            for p, fx in (('$1', 0.0), ('$297', 0.42), ('$1,000', 0.78)):
                put(L, text_img(p, F_MED, 24, (200, 220, 200, 255)), x0 + w * fx, by + 22, a * e_out * clamp((t - 18.8) * FPS / 5), anchor='ct' if fx else 'lt')
        return
    # part 2: product card
    e_in = clamp((t - 20.46) * FPS / 6)
    cy = oy + 230
    card = rrect(w, 540, 30, (16, 34, 18, 240), outline=(130, 255, 60, 80))
    put(L, card, x0, cy + (1 - ease_out(e_in)) * 60, a * e_in)
    cyy = cy + (1 - ease_out(e_in)) * 60
    thumb = Image.new('RGBA', (220, 220), (0, 0, 0, 0))
    td = ImageDraw.Draw(thumb)
    td.rounded_rectangle((0, 0, 219, 219), 22, fill=(40, 90, 25, 255))
    td.polygon([(88, 70), (88, 150), (152, 110)], fill=GREEN + (255,))
    put(L, thumb, x0 + 40, cyy + 40, a * e_in)
    put(L, label('YOUR DIGITAL PRODUCT', 22), x0 + 290, cyy + 52, a * e_in)
    put(L, text_img('Very good.', F_DISP, 52, WHITE + (255,)), x0 + 290, cyy + 88, a * clamp((t - 21.26) * FPS / 4))
    # stars fill on "very good"
    for i in range(5):
        ts = 21.30 + i * 0.07
        s = spring((t - ts) * 3) if t > ts else 0
        cx, cy2 = x0 + 306 + i * 54, cyy + 186
        r = 20 * s
        if r > 1:
            pts = [(cx + r * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
                    cy2 - r * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
            ImageDraw.Draw(L).polygon(pts, fill=GREEN + (int(255 * a),))
    # value chips on "a lot of value"
    for i, (s_, tv) in enumerate((('HIGH VALUE', 23.36), ('PROVEN', 23.50), ('WORTH IT', 23.64))):
        if t >= tv:
            e = spring((t - tv) * 3)
            chip = rrect(200, 54, 27, (108, 252, 11, 40), outline=GREEN + (170,))
            put(L, chip, x0 + 40 + i * 220, cyy + 300 + (1 - e) * 24, a * clamp((t - tv) * FPS / 3))
            put(L, text_img(s_, F_BOLD, 22, WHITE + (255,), 2), x0 + 140 + i * 220, cyy + 316 + (1 - e) * 24,
                a * clamp((t - tv) * FPS / 3), anchor='ct')
    # sales readout: SELLING, then struck
    if t >= 24.46:
        put(L, label('SALES', 22, (200, 200, 200, 255)), x0 + 40, cyy + 396, a)
        box = draw_keyword(L, 'SELLING', 92, 0, cyy + 424, t, 24.50, a, align='l', left=x0 + 40)
        if box and t >= 24.80:
            u = ease_out((t - 24.80) * FPS / 6)
            kx, ky, kw, kh = box
            d = ImageDraw.Draw(L)
            ym = ky + kh * 0.55
            d.line([(kx - 14, ym + 8), (kx - 14 + (kw + 28) * u, ym + 8 - 16 * u)], fill=RED + (int(255 * a),), width=12)
        if t >= 24.86:
            st = spring((t - 24.86) * 3)
            stamp = text_img('0 SOLD', F_KEY, 40, WHITE + (255,), 2)
            put(L, stamp, x0 + w - 50, cyy + 436, a * clamp((t - 24.86) * FPS / 2), 0, 1.6 - 0.6 * st, anchor='rt', rot=-8)


def content_notsell(L, t, ox, oy, a):
    """33.30-36.48 (panel right): 'your product will NOT SELL if it's in the dead zone.'"""
    x0 = ox + 70
    put(L, label('YOUR PRODUCT', 30), x0, oy + 330, a * clamp((t - 33.44) * FPS / 5))
    put(L, text_img('WILL', F_KEY, 110, WHITE + (255,), -3), x0, oy + 380, a * clamp((t - 34.08) * FPS / 3),
        max(0, 5 - (t - 34.08) * FPS * 1.5))
    if t >= 34.38 - LEAD:
        f = (t - (34.38 - LEAD)) * FPS
        sc = 1.9 - 0.9 * spring(f / FPS * 3)
        shake = (math.sin(f * 2.7) * 10 * max(0, 1 - f / 10)) if f < 10 else 0
        no = text_img('NOT', F_KEY, 150, WHITE + (255,), -4)
        put(L, no, x0 + 300 + shake, oy + 360, a * clamp(f / 2), 0, sc)
    draw_keyword(L, 'SELL', 150, 0, oy + 520, t, 34.64, a, align='l', left=x0)
    # "if it's in the dead zone" tag
    if t >= 34.94:
        e = spring((t - 34.94) * 2.6)
        tag = rrect(520, 70, 35, (255, 255, 255, 22), outline=(255, 255, 255, 120))
        put(L, tag, x0, oy + 730 + (1 - e) * 30, a * clamp((t - 34.94) * FPS / 3))
        pulse = 0.6 + 0.4 * math.sin((t - 34.94) * 10)
        ImageDraw.Draw(L).ellipse((x0 + 26, oy + 755 + (1 - e) * 30, x0 + 46, oy + 775 + (1 - e) * 30),
                                  fill=WHITE + (int(255 * a * pulse),))
        xx = x0 + 64
        for w, tw in ws("if it's in the dead zone", 34.94, 35.42, 35.58, 35.68, 35.78, 36.00):
            im = text_img(w, F_CAR, 32, WHITE + (255,))
            if t >= tw - LEAD:
                put(L, im, xx, oy + 747 + (1 - e) * 30, a * ease_out((t - tw + LEAD) * FPS / 4))
            xx += im.width + 10


# left-panel ruler: piecewise-log price -> u
SCALE = [(1, 0.0), (27, 0.14), (97, 0.25), (197, 0.34), (297, 0.43), (1000, 0.80), (5000, 1.0)]
def pu(p):
    p = max(1, p)
    for (pa, ua), (pb, ub) in zip(SCALE, SCALE[1:]):
        if p <= pb:
            return ua + (ub - ua) * (math.log10(p) - math.log10(pa)) / (math.log10(pb) - math.log10(pa))
    return 1.0


def content_ruler(L, t, ox, oy, a):
    """36.44-53.27 (panel left): dead-zone band -> sweet spot -> volume orders -> impulse checkout."""
    x0, rw = ox + 70, 790
    rx = lambda p: x0 + rw * pu(p)
    ry = oy + 610
    d = ImageDraw.Draw(L)
    # heading changes with the beat
    if t < 44.96:
        head = ('THE PRICING', 'DEAD ZONE', 36.88, 37.24, RED)
    elif t < 48.80:
        head = ('$197 & BELOW', 'SWEET SPOT', 45.30, 46.98, GREEN)
    else:
        head = ('THE REASON', 'IMPULSE', 49.04, 52.26, GREEN)
    small, big, ts, tb, col = head
    put(L, label(small, 30), x0, oy + 120, a * clamp((t - ts) * FPS / 5))
    if col == RED:
        f = (t - (tb - LEAD)) * FPS
        if f >= 0:
            im = text_img(big, F_KEY, 126, RED + (255,), -3)
            g, pad = glow_of(im, 16, 0.4, RED)
            sc = 1.25 - 0.25 * spring(f / FPS * 3)
            put(L, g, x0 - pad, oy + 160 - pad, a * clamp(f / 3))
            put(L, im, x0, oy + 160, a * clamp(f / 2), max(0, 5 - f * 1.5), sc)
    else:
        draw_keyword(L, big, 126, 0, oy + 160, t, tb, a, align='l', left=x0)
    if t >= 48.80:
        content_checkout(L, t, x0, oy, a)
        return
    # ruler
    u = ease_io((t - 36.68) / 0.6)
    d.line([(x0, ry), (x0 + rw * u, ry)], fill=(255, 255, 255, int(170 * a)), width=3)
    for i, (p, lab) in enumerate([(1, '$1'), (27, '$27'), (197, '$197'), (297, '$297'), (1000, '$1K'), (5000, '$5K+')]):
        xx = rx(p)
        if xx > x0 + rw * u + 1: continue
        ta = clamp((t - 36.70 - 0.04 * i) * FPS / 4) * a
        d.line([(xx, ry - 14), (xx, ry + 14)], fill=(255, 255, 255, int(200 * ta)), width=3)
        put(L, text_img(lab, F_MED, 26, (215, 230, 215, 255)), xx, ry + 30, ta, anchor='ct')
    # dead-zone band grows on "$297", completes on "$1,000"
    if t >= 38.98:
        show_red = t < 44.96
        g1 = spring((t - 38.98) * 2.0); g2 = ease_io((t - 44.28) / 0.45)
        pr = 297 + 340 * min(g1, 1.05) + (990 - 637) * g2
        xa, xb = rx(297), rx(pr)
        pulse = 0.82 + 0.18 * math.sin((t - 38.98) * 8)
        band = rrect(max(2, xb - xa), 26, 13, RED + (int(255 * pulse),))
        put(L, band.filter(ImageFilter.GaussianBlur(12)), xa, ry - 13, a)
        put(L, band, xa, ry - 13, a)
        # live readout under the band
        val = '$297' if t < 41.5 else ('$300' if t < 44.30 else '$1,000')
        if show_red:
            put(L, text_img('DEAD ZONE RANGE', F_BOLD, 22, (255, 150, 155, 255), 3), xa, ry + 96, a)
            put(L, text_img('$297 – ' + ('$1,000' if t >= 44.30 else '…'), F_KEY, 58, (255, 110, 120, 255), -1), xa, ry + 128,
                a * clamp((t - 38.98) * FPS / 4))
    # sweet spot band + volume orders
    if t >= 45.0:
        g = ease_out((t - 45.0) / 0.55)
        xa, xb = rx(1), rx(1 + 196 * g)
        band = rrect(max(2, xb - xa), 26, 13, GREEN + (255,))
        put(L, band.filter(ImageFilter.GaussianBlur(12)), xa, ry - 13, a)
        put(L, band, xa, ry - 13, a)
        put(L, text_img('SWEET SPOT RANGE', F_BOLD, 22, (160, 240, 120, 255), 3), xa, ry + 96, a * clamp((t - 45.3) * FPS / 4))
        put(L, grad_text('$1 – $197', F_KEY, 58, track=-1), xa, ry + 128, a * clamp((t - 45.3) * FPS / 4))
    if t >= 47.62:
        # "for volume": a grid of order dots pops in
        n = 48
        for k in range(n):
            tk = 47.62 + k * 0.018
            if t < tk: continue
            s = spring((t - tk) * 3)
            cx = x0 + 10 + (k % 16) * 30
            cy = oy + 860 + (k // 16) * 30
            r = 9 * s
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN + (int(230 * a),))
        put(L, text_img('ORDERS AT VOLUME', F_BOLD, 24, (150, 230, 110, 255), 3), x0, oy + 960, a * clamp((t - 47.8) * FPS / 5))


def content_checkout(L, t, x0, oy, a):
    """48.80-53.27: impulse purchase -> tap -> purchased -> orders stack."""
    e = spring((t - 50.30) * 2.4) if t > 50.30 else 0
    if e <= 0: return
    cw, chh = 790, 360
    cy = oy + 330 + (1 - e) * 120
    card = rrect(cw, chh, 32, (16, 34, 18, 245), outline=(130, 255, 60, 90))
    put(L, card, x0, cy, a * clamp((t - 50.30) * FPS / 4))
    thumb = rrect(150, 150, 20, (40, 90, 25, 255))
    put(L, thumb, x0 + 34, cy + 34, a)
    put(L, label('DIGITAL PRODUCT', 22), x0 + 214, cy + 46, a)
    put(L, text_img('The Starter Kit', F_DISP, 46, WHITE + (255,)), x0 + 214, cy + 78, a)
    put(L, grad_text('$27', F_KEY, 64, track=-2), x0 + 214, cy + 130, a)
    # button
    done = t >= 52.62
    press = 1 - 0.07 * math.sin(math.pi * clamp((t - 52.26) / 0.22)) if 52.26 <= t < 52.48 else 1.0
    bw, bh = cw - 68, 100
    btn = rrect(bw, bh, 50, GREEN + (255,))
    txt = text_img('PURCHASED' if done else 'BUY NOW', F_KEY, 40, INK + (255,), 2)
    btn.alpha_composite(txt, ((bw - txt.width) // 2 + (24 if done else 0), (bh - txt.height) // 2))
    if done:
        bd = ImageDraw.Draw(btn)
        cx0 = (bw - txt.width) // 2 - 8
        bd.line([(cx0 - 14, bh / 2), (cx0 - 4, bh / 2 + 12), (cx0 + 16, bh / 2 - 13)], fill=INK + (255,), width=7)
    put(L, btn.filter(ImageFilter.GaussianBlur(18)), x0 + 34, cy + 226, a * 0.5)
    put(L, btn, x0 + 34 + bw * (1 - press) / 2, cy + 226 + bh * (1 - press) / 2, a, 0, press)
    # tap ripple + finger dot
    if 52.20 <= t < 52.80:
        r = (t - 52.26) * FPS
        dd = ImageDraw.Draw(L)
        cx, cyy = x0 + 34 + bw * 0.72, cy + 226 + bh / 2
        if r >= 0:
            rr = 18 + r * 12
            aa = int(220 * max(0, 1 - r / 12) * a)
            dd.ellipse((cx - rr, cyy - rr, cx + rr, cyy + rr), outline=(255, 255, 255, aa), width=5)
        dd.ellipse((cx - 22, cyy - 22, cx + 22, cyy + 22), fill=(255, 255, 255, int(200 * a)))
    # order toasts stack above the card after the purchase
    for k in range(3):
        tk = 52.70 + k * 0.16
        if t < tk: continue
        s = spring((t - tk) * 3)
        toast = rrect(560, 64, 32, (255, 255, 255, 235))
        td = ImageDraw.Draw(toast)
        td.ellipse((16, 14, 52, 50), fill=GREEN + (255,))
        toast.alpha_composite(text_img('New order  ·  $27', F_BOLD, 28, INK + (255,)), (68, 16))
        put(L, toast, x0 + 40, cy + chh + 26 + k * 76 + (1 - s) * 40, a * clamp((t - tk) * FPS / 3))


# ------------------------------------------------------------------ error pills (28.66-33.30, A-roll only)
PILLS = [
    ws("no matter how much marketing you do,", 29.06, 29.20, 29.34, 29.58, 29.78, 30.06, 30.30),
    ws("no matter how much pitching you do,", 30.78, 30.78, 30.94, 31.14, 31.32, 31.56, 31.76),
    ws("no matter how much promotion you do,", 32.04, 32.04, 32.20, 32.36, 32.50, 32.84, 33.02),
]
VERBS = {'marketing', 'pitching', 'promotion'}

_pillbg = {}
def pill_bg(w, h=78):
    if w in _pillbg: return _pillbg[w]
    grad = np.zeros((h, w, 4), np.uint8)
    xs = np.linspace(0, 1, w)[None, :]
    grad[..., 0] = (92 * (1 - xs) + 30 * xs).astype(np.uint8)       # dark-red glass (client: "use red here")
    grad[..., 1] = (12 * (1 - xs) + 8 * xs).astype(np.uint8)
    grad[..., 2] = (20 * (1 - xs) + 12 * xs).astype(np.uint8)
    grad[..., 3] = 228
    im = Image.fromarray(grad)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(m), 228).astype(np.uint8)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, outline=(255, 90, 100, 130), width=2)
    r, cx, cy = 22, 40, h // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,))
    k = 8
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=WHITE + (255,), width=5)
    d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=WHITE + (255,), width=5)
    _pillbg[w] = im
    return im


def draw_pills(L, t):
    if not (28.90 <= t < 33.30): return
    exit_u = clamp((t - 33.14) * FPS / 4)
    for i, words in enumerate(PILLS):
        t0 = words[0][1] - 0.10
        if t < t0: continue
        sizes = [text_img(w, F_BOLD if w.strip(',') in VERBS else F_MED, 31,
                          (WHITE + (255,)) if w.strip(',') in VERBS else (240, 205, 208, 255)) for w, _ in words]
        pw = 78 + sum(s.width for s in sizes) + 10 * (len(words) - 1) + 34
        f = (t - t0) * FPS
        sp = spring(f / FPS * 2.8)
        shake = math.sin(f * 2.2) * 9 * max(0, 1 - f / 9) if f < 9 else 0
        x = 64 - (1 - sp) * 120 + shake
        y = 300 + i * 100
        put(L, pill_bg(pw), x, y, clamp(f / 3) * (1 - exit_u), exit_u * 8)
        cx = x + 78
        for (w, tw), im in zip(words, sizes):
            if t >= tw - LEAD:
                e = ease_out((t - tw + LEAD) * FPS / 4)
                put(L, im, cx, y + (78 - im.height) / 2 + (1 - e) * 10, e * (1 - exit_u), (1 - e) * 4 + exit_u * 8)
            cx += im.width + 10


# ------------------------------------------------------------------ base treatment
JOINS_BLINDS = []
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r2 = ((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2
VIGNETTE = (1 - 0.24 * np.clip(_r2, 0, 1.6) ** 1.2)[..., None].astype(np.float32)
# soft dark gradient under the lower-centre captions
_cap = np.clip((_yy - 0.58 * H) / (0.42 * H), 0, 1) ** 1.6 * 0.55
CAP_SCRIM = _cap[..., None].astype(np.float32)


def grade(arr, cap=0.0):
    f = arr.astype(np.float32) / 255.0
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    f = lum[..., None] + (f - lum[..., None]) * 0.86
    f = (f - 0.5) * 1.06 + 0.49
    f *= VIGNETTE
    if cap > 0: f *= (1 - CAP_SCRIM * cap)
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def blinds(img, t):
    for tj in JOINS_BLINDS:
        k = (t - tj) * FPS
        if -6 <= k <= 6:
            e = 1 - abs(k) / 6.5
            a = np.array(img).astype(np.float32)
            cols = (np.arange(W) // 14) % 2 == 1
            sh = int(50 * e)
            if sh: a[:, cols] = np.roll(a[:, cols], sh, axis=0)
            lines = (np.arange(W) % 9) < 2
            a[:, lines] = a[:, lines] * (1 - 0.5 * e) + np.array([170, 255, 120]) * 0.5 * e
            a = a * (1 - 0.45 * e) + np.array([200, 255, 170]) * 0.45 * e
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img


def full_bg(t):
    """animated full-frame gradient for the price scene"""
    w, h = W, H
    drift = (t - FULL[0]) * 0.02
    bg = panel_bg(w, h, (round(0.75 - drift, 2), round(0.15 + drift, 2)), full=True)
    return bg


MASK_RANGE = (-1.0, -1.0)      # no rotoscoped (behind-the-head) text in this version
MASK_CACHE = os.path.join(HERE, 'analysis/mask_close.npz')
_masks = None
def masks():
    global _masks
    if _masks is None: _masks = dict(np.load(MASK_CACHE)) if os.path.exists(MASK_CACHE) else {}
    return _masks


def cap_active(t):
    return any(c['t_in'] <= t < c['t_out'] and c['pre'] for c in CAPTIONS)


RAIN = os.path.join(HERE, 'src/money_rain.mov')     # Money_Rain_1.mov from the client's Drive (not in git)
RAIN_T0 = 0.90                                     # starts as the counter starts rolling; clip is 3.04 s
_rain = dict(p=None, k=-1, img=None)
def rain_frame(t):
    """sequential RGBA reader for the money rain (24000/1001 fps source, sampled at our 24 fps timeline)"""
    k = int((t - RAIN_T0) * 24000 / 1001)
    if k < 0 or k >= 72 or not os.path.exists(RAIN): return None
    r = _rain
    if r['p'] is None or k < r['k']:
        if r['p']: r['p'].kill()
        r['p'] = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{k * 1001 / 24000:.4f}', '-i', RAIN,
                                   '-vf', 'scale=1920:1080', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        r['k'] = k - 1; r['img'] = None
    while r['k'] < k:
        b = r['p'].stdout.read(W * H * 4)
        if len(b) < W * H * 4: return r['img']
        r['img'] = Image.frombuffer('RGBA', (W, H), b); r['k'] += 1
    return r['img']


def compose(base_arr, f):
    t = f / FPS
    capw = 1.0          # bottom shadow stays on through the whole A-roll
    img = Image.fromarray(grade(base_arr, capw)).convert('RGBA')
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    behind = Image.new('RGBA', (W, H), (0, 0, 0, 0)) if MASK_RANGE[0] <= t < MASK_RANGE[1] else None
    # full-frame price scene
    if FULL[0] <= t < FULL[1]:
        img.alpha_composite(full_bg(t))
        draw_pip(L, base_arr, f, t)
        content_prices(L, t)
    # side panels with content
    p, a, dx = draw_panels(L, t)
    if p is not None:
        x, y, w, h = p['rect']
        C_ = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if p is PANELS[0]: content_deadzone(C_, t, x, y, a)
        elif p is PANELS[1]: content_notsell(C_, t, x, y, a)
        # clip content to the panel and move it with the panel
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle((x, y, x + w, y + h), 38, fill=255)
        ca = np.array(C_); ca[..., 3] = (ca[..., 3].astype(np.float32) * np.array(m) / 255).astype(np.uint8)
        C_ = Image.fromarray(ca)
        L.alpha_composite(C_, (int(dx), 0)) if dx >= 0 else L.alpha_composite(C_.crop((int(-dx), 0, W, H)), (0, 0))
    rf = rain_frame(t)
    if rf is not None: img.alpha_composite(rf)
    draw_pills(L, t)
    for c in CAPTIONS:
        draw_caption(L, c, t, behind)
    if behind is not None:
        m = masks().get(str(f))
        if m is not None:
            mm = Image.fromarray(m).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
            ba = np.array(behind); ba[..., 3] = (ba[..., 3] * (1 - np.array(mm, np.float32) / 255)).astype(np.uint8)
            behind = Image.fromarray(ba)
        img.alpha_composite(behind)
    img.alpha_composite(L)
    return blinds(img.convert('RGB'), t)


def frames(f0=0, n=NF):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', BASE, '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for k in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield f0 + k, np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()


APPROVAL = [  # (name, time)  style frames for client sign-off
    ('01_caption_aroll', 5.70), ('02_split_revenue', 2.90), ('03_price_cards', 12.40), ('04_in_between', 14.62), ('03b_pip_enter', 6.72),
    ('05_panel_deadzone', 20.30), ('06_panel_not_selling', 25.05), ('07_caption_dead_zone', 28.70),
    ('08_error_pills', 33.10), ('09_panel_not_sell', 36.20), ('10_ruler_dead_zone', 44.70),
    ('11_ruler_sweet_spot', 48.40), ('12_impulse_checkout', 52.98), ('13_twenty_five_million', 54.20),
    ('14_final_thesis', 62.20),
]
STRIPS = [('A_keyword_pop', 16.52, 10), ('B_card_throw', 10.18, 10), ('C_strike', 24.40, 12), ('D_not_stamp', 34.30, 10)]


def main():
    if '--frames' in sys.argv:
        od = os.path.join(HERE, 'out/approval'); os.makedirs(od, exist_ok=True)
        for name, t in APPROVAL:
            f = int(round(t * FPS))
            for k, arr in frames(f, 1):
                compose(arr, k).save(os.path.join(od, f'{name}.png'))
            print(name, flush=True)
        for name, t, n in STRIPS:
            f = int(round(t * FPS))
            tiles = [compose(arr, k).resize((480, 270), Image.LANCZOS) for k, arr in frames(f, n)]
            sheet = Image.new('RGB', (480 * 5, 270 * ((n + 4) // 5)))
            for i, im in enumerate(tiles):
                sheet.paste(im, ((i % 5) * 480, (i // 5) * 270))
            sheet.save(os.path.join(od, f'strip_{name}.jpg'), quality=90)
            print(name, flush=True)
        return
    if '--still' in sys.argv:
        for t in map(float, sys.argv[sys.argv.index('--still') + 1].split(',')):
            f = int(round(t * FPS))
            for k, arr in frames(f, 1):
                compose(arr, k).save(os.path.join(HERE, f'out/pstill_{t:05.2f}.png'))
        return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', BASE, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                            '-movflags', '+faststart', '-t', f'{NF / FPS:.4f}', OUT], stdin=subprocess.PIPE)
    for f, arr in frames():
        enc.stdin.write(compose(arr, f).tobytes())
        if f % 120 == 0: print(f'{f / FPS:5.1f}s', flush=True)
    enc.stdin.close(); enc.wait()
    print(OUT)


if __name__ == '__main__':
    main()
