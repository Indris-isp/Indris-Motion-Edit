"""Premium pass on the 16:9 raw cut, in the style of the client's caption reference R1
(docs/references/caption-animation-refs/README.md).

    python3 premium.py                 -> out/pricing_dead_zone_premium_1920x1080.mp4
    python3 premium.py --still 1,24.9  -> out/pstill_*.png (output-time stills)

Base: out/pricing_dead_zone_rawcut_v2_1920x1080.mp4 (built by edit.py). Everything here is in OUTPUT seconds.
Word times: analysis/rawcut_v2_words.json (re-transcription of the raw cut). The price-list onsets were measured on
the waveform, because Whisper's number timings drift.

R1 style:
- Captions are two-tier: small white Inter Bold carrier words, plus one big neon-lime (#DCFB56) Inter Display Black
  keyword with a soft glow. Words fade or blur in on their spoken frame. The keyword "blur-pops" (soft first frame,
  sharp second frame).
- Red (#E40025) is kept for negatives only: the strike-through, the error pills and the dead-zone band.
- Designed UI carries the nouns: price cards, error pills, a price ruler and a buy button.
- Transitions sit only at section changes: a blinds glitch at the two big changes and a blur-pop at the other joins.
- One "behind the head" keyword (rembg person mask), as in R1's "co[head]tent".
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'out/pricing_dead_zone_rawcut_v2_1920x1080.mp4')
OUT = os.path.join(HERE, 'out/pricing_dead_zone_premium_1920x1080.mp4')
W, H, FPS = 1920, 1080, 24
DUR = 62.5
NF = int(round(DUR * FPS))
LIME = (220, 251, 86)
RED = (228, 0, 37)
WHITE = (255, 255, 255)
FD = '/usr/share/fonts/opentype/inter/'
F_KEY = FD + 'InterDisplay-Black.otf'
F_CAR = FD + 'Inter-Bold.otf'
F_MED = FD + 'Inter-Medium.otf'
F_SEMI = FD + 'Inter-SemiBold.otf'

_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def back_out(u, s=1.8): u = clamp(u) - 1; return 1 + u * u * ((s + 1) * u + s)


# ------------------------------------------------------------------ text sprites
_txt = {}
def text_img(s, path, size, fill, track=0, tight=True):
    """Tight RGBA image of a string (cached)."""
    k = (s, path, size, fill, track, tight)
    if k in _txt: return _txt[k]
    f = font(path, size)
    if track:
        widths = [f.getlength(c) for c in s]
        wsum = int(sum(widths) + track * (len(s) - 1)) + 4
    else:
        wsum = int(f.getlength(s)) + 4
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (wsum + 40, asc + desc + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = 20
        for c, cw in zip(s, widths):
            d.text((x, 20), c, font=f, fill=fill); x += cw + track
    else:
        d.text((20, 20), s, font=f, fill=fill)
    bb = im.getbbox() or (0, 0, 1, 1)
    im = im.crop(bb if tight else (bb[0], 20, bb[2], 20 + asc + desc))
    _txt[k] = im
    return im


_glow = {}
def glow_img(s, path, size, color, track=0, radius=16, strength=0.55):
    k = (s, path, size, color, track, radius, strength)
    if k in _glow: return _glow[k]
    base = text_img(s, path, size, color + (255,), track)
    pad = radius * 3
    g = Image.new('RGBA', (base.width + 2 * pad, base.height + 2 * pad), (0, 0, 0, 0))
    g.paste(base, (pad, pad), base)
    g = g.filter(ImageFilter.GaussianBlur(radius))
    a = np.array(g); a[..., 3] = np.clip(a[..., 3] * strength * 2.2, 0, 255).astype(np.uint8)
    g = Image.fromarray(a)
    _glow[k] = (g, pad)
    return _glow[k]


def put(layer, im, x, y, alpha=1.0, blur=0.0, scale=1.0, anchor='lt'):
    """Alpha-composite sprite im onto layer at (x,y); anchor 'lt' | 'ct' | 'cc' | 'rt'."""
    if alpha <= 0.003: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if blur > 0.4:
        pad = int(blur * 3) + 2
        big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        big.paste(im, (pad, pad), im)
        im = big.filter(ImageFilter.GaussianBlur(blur)); x -= pad; y -= pad
        if anchor != 'lt':
            x += 0; y += 0
    if alpha < 0.999:
        a = np.array(im); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    if anchor == 'ct': x -= im.width // 2
    elif anchor == 'cc': x -= im.width // 2; y -= im.height // 2
    elif anchor == 'rt': x -= im.width
    layer.alpha_composite(im, (int(round(x)), int(round(y))))


# ------------------------------------------------------------------ captions (R1 two-tier system)
CAR = 44        # carrier word size
KEY = 128       # keyword size
GAP = 14        # px between carrier words

# (t_in, t_out, x, y, align, pre[(word, t)], key(text, t, size?), post[(word,t)], opts)
def P(t_in, t_out, x, y, align, pre, key, post=(), **o):
    return dict(t_in=t_in, t_out=t_out, x=x, y=y, align=align, pre=list(pre), key=key, post=list(post), o=o)

def ws(s, *times):
    return list(zip(s.split(), times))

PHRASES = [
    # HOOK (lower-left, over her shoulder; the source's own dashboard sits on the right)
    P(0.00, 3.40, 96, 690, 'l', ws("Now I've sold over", 0.00, 0.18, 0.40, 0.58), ('$24 MILLION', 0.94),
      ws("worth of digital products.", 1.96, 2.40, 2.58, 2.76), count=(24, 0.94, 0.46)),
    P(3.62, 6.30, 96, 690, 'l', ws("I've tried literally every", 3.62, 3.70, 3.90, 4.32), ('PRICE POINT', 4.98),
      ws("known to man.", 5.62, 5.78, 5.90)),
    # (6.4-15.1: price-card scene carries the words)
    P(13.54, 15.05, 960, 800, 'c', ws("and literally anything", 13.54, 13.62, 13.98), ('IN BETWEEN', 14.28),
      ws("that.", 14.72), ksize=96),
    # SET-UP
    P(15.20, 18.30, 1000, 650, 'l', ws("Now, the most important thing you need to", 15.20, 15.44, 15.54, 15.74, 15.98,
                                       16.20, 16.36, 16.46), ('UNDERSTAND', 16.60)),
    P(18.34, 20.42, 1000, 650, 'l', ws("is what I mean by the pricing", 17.90, 18.34, 18.56, 18.76, 18.98, 19.18, 19.34),
      ('DEAD ZONE', 19.76)),
    # PROBLEM
    P(20.48, 22.28, 1000, 650, 'l', ws("the reasons why your very good", 20.48, 20.56, 20.76, 21.04, 21.26, 21.56),
      ('PRODUCTS', 21.80)),
    P(22.30, 25.40, 1000, 650, 'l', ws("that have a lot of value aren't", 22.30, 22.52, 22.86, 23.02, 23.20, 23.36, 23.82),
      ('SELLING', 24.50), strike=24.80),
    P(25.44, 27.55, 960, 720, 'c', ws("is because you have chosen a", 25.02, 25.44, 25.66, 25.92, 26.12, 26.54),
      ('PRICE POINT', 26.82)),
    P(27.58, 28.66, 960, 720, 'c', ws("that is in the pricing", 27.32, 27.46, 27.60, 27.82, 27.94), ('DEAD ZONE', 28.22)),
    # (28.7-33.3: error pills carry the words)
    P(33.40, 36.44, 1130, 120, 'l', ws("your product will", 33.44, 33.66, 34.08), ('NOT SELL', 34.38),
      ws("if it's in the dead zone.", 34.94, 35.42, 35.58, 35.68, 35.78, 36.00)),
    # DEFINE (right side, above the ruler; she sits right, her whiteboard is left)
    P(36.62, 40.40, 1010, 600, 'l', ws("this pricing dead zone is anywhere from", 36.68, 36.88, 37.24, 37.48, 37.74, 38.24,
                                       38.62), ('$297', 38.98)),
    P(40.86, 44.82, 1010, 600, 'l', ws("so basically $300 to about right under", 40.88, 41.06, 41.58, 42.16, 43.08, 43.38,
                                       44.14), ('$1,000', 44.40)),
    P(44.96, 48.72, 1010, 600, 'l', ws("$197 and below is the pricing", 44.98, 45.30, 45.76, 46.00, 46.54, 46.70),
      ('SWEET SPOT', 46.98), ws("for volume.", 47.62, 48.14)),
    P(48.80, 50.26, 1010, 600, 'l', ws("and the", 48.80, 48.92), ('REASON WHY', 49.04)),
    P(50.28, 53.24, 1010, 600, 'l', ws("is because you're leveraging an", 49.74, 50.30, 50.74, 51.24, 51.72),
      ('IMPULSE', 52.26), ws("purchase.", 52.62)),
    # CLOSE (clean frame: no UI, R1 "off your plate" relief)
    P(53.40, 54.62, 960, 40, 'c', [], ('$25 MILLION', 53.44), ws("later,", 53.98), ksize=180, behind=True),
    P(54.66, 56.98, 960, 720, 'c', ws("I'm convinced that especially if you're a", 54.68, 54.82, 55.26, 55.76, 56.04, 56.20,
                                      56.32), ('BEGINNER', 56.44)),
    P(57.30, 58.98, 960, 720, 'c', ws("and you haven't made", 57.33, 57.54, 57.68, 57.98), ('MILLIONS', 58.10),
      ws("of dollars yet,", 58.36, 58.50, 58.68)),
    P(59.02, 60.80, 960, 720, 'c', ws("you should start at that", 59.04, 59.06, 59.20, 59.62, 59.98), ('LOWER END', 60.16)),
    P(60.82, 62.50, 960, 700, 'c', ws("you should start by", 60.84, 60.84, 60.96, 61.24), ('PRICING FOR VOLUME', 61.44),
      ksize=136, final=True),
]
LEAD = 1.0 / FPS        # words land 1 frame before they're spoken


def word_state(t, tw):
    """carrier word: 3-frame fade-in with blur and a small rise."""
    u = (t - (tw - LEAD)) * FPS / 3.0
    if u < 0: return None
    e = ease_out(u)
    return e, (1 - e) * 6.0, (1 - e) * 10.0


def key_state(t, tk):
    """keyword blur-pop: f0 soft and large, f1 near-sharp, f2+ settled."""
    f = (t - (tk - LEAD)) * FPS
    if f < 0: return None
    if f < 1: return 0.55, 10.0, 1.14
    if f < 2: return 0.92, 3.0, 1.04
    u = clamp((f - 2) / 4)
    return 1.0, 0.0, 1.04 - 0.04 * ease_out(u)


def draw_phrase(layer, ph, t, behind_layer=None):
    if not (ph['t_in'] - 0.2 <= t < ph['t_out']): return
    out_a = clamp((ph['t_out'] - t) * FPS / 3.0)          # 3-frame fade at the end
    out_b = (1 - out_a) * 6
    ksize = ph['o'].get('ksize', KEY)
    ktext, tk = ph['key']
    cnt = ph['o'].get('count')
    if cnt:
        n, t0, d = cnt
        if t < t0 + d:
            ktext = ktext.replace(str(n), str(int(round(n * ease_out((t - t0) / d)))), 1)
    kim = text_img(ktext, F_KEY, ksize, LIME + (255,), track=-2)
    kfull = text_img(ph['key'][0], F_KEY, ksize, LIME + (255,), track=-2)   # layout uses the final width
    pre_w = sum(text_img(w, F_CAR, CAR, WHITE + (255,), tight=False).width for w, _ in ph['pre']) + GAP * max(0, len(ph['pre']) - 1)
    post_w = sum(text_img(w, F_CAR, CAR - 4, WHITE + (255,), tight=False).width for w, _ in ph['post']) + GAP * max(0, len(ph['post']) - 1)
    al, x, y = ph['align'], ph['x'], ph['y']
    kx = x if al == 'l' else x - kfull.width // 2
    pre_x = kx + 6 if al == 'l' else x - pre_w // 2
    pre_y = y
    ky = y + (CAR + 22 if ph['pre'] else 0)
    post_x = kx + kfull.width - post_w - 4
    post_y = ky + kfull.height + 16
    # carriers
    cx = pre_x
    for w, tw in ph['pre']:
        im = text_img(w, F_CAR, CAR, WHITE + (255,), tight=False)
        st = word_state(t, tw)
        if st: put(layer, im, cx, pre_y - st[2] * 0 + st[2], st[0] * out_a, max(st[1], out_b))
        cx += im.width + GAP
    cx = post_x
    for w, tw in ph['post']:
        im = text_img(w, F_CAR, CAR - 4, WHITE + (235,), tight=False)
        st = word_state(t, tw)
        if st: put(layer, im, cx, post_y + st[2], st[0] * out_a, max(st[1], out_b))
        cx += im.width + GAP
    # keyword + glow
    ks = key_state(t, tk)
    if ks:
        a, b, s = ks
        tgt = behind_layer if (ph['o'].get('behind') and behind_layer is not None) else layer
        g, pad = glow_img(ktext, F_KEY, ksize, LIME, track=-2, radius=18 if ksize > 140 else 14)
        cxk, cyk = kx + kfull.width / 2, ky + kfull.height / 2
        gs = s
        put(tgt, g, cxk - g.width * gs / 2, cyk - g.height * gs / 2, a * out_a * 0.9, 0, gs)
        put(tgt, kim, cxk - kim.width * s / 2, cyk - kim.height * s / 2, a * out_a, max(b, out_b), s)
        # red strike-through (R1 "Content is failing")
        st = ph['o'].get('strike')
        if st and t >= st:
            u = ease_out((t - st) * FPS / 8.0)
            x0, x1 = kx - 18, kx + kfull.width + 18
            ym = ky + kfull.height * 0.55
            xe = x0 + (x1 - x0) * u
            d = ImageDraw.Draw(layer)
            d.line([(x0, ym + 6), (xe, ym - 6 * (2 * u - 1))], fill=RED + (int(255 * out_a),), width=11)


# ------------------------------------------------------------------ price-card scene (6.40-15.12)
PRICES = [('$27', 6.48), ('$57', 7.66), ('$197', 8.95), ('$1,000', 10.30), ('$75,000', 11.66)]
SCENE_A = (6.36, 15.12)
CARD_W, CARD_H, CARD_GAP = 318, 206, 26

_card_bg = None
def card_bg():
    global _card_bg
    if _card_bg is None:
        im = Image.new('RGBA', (CARD_W, CARD_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, CARD_W - 1, CARD_H - 1), 30, fill=(18, 20, 18, 205), outline=(255, 255, 255, 46), width=2)
        d.rounded_rectangle((2, 2, CARD_W - 3, CARD_H // 2), 28, fill=(255, 255, 255, 10))
        _card_bg = im
    return _card_bg


def draw_price_scene(layer, t):
    if not (SCENE_A[0] <= t < SCENE_A[1]): return
    n = len(PRICES)
    total = n * CARD_W + (n - 1) * CARD_GAP
    x0 = (W - total) // 2
    cy = 440
    for i, (p, tp) in enumerate(PRICES):
        f = (t - (tp - 3 * LEAD)) * FPS
        if f < 0: continue
        s = 0.7 + 0.3 * back_out(f / 7.0)
        a = clamp(f / 4.0)
        card = card_bg().copy()
        d = ImageDraw.Draw(card)
        lab = text_img(f'PRICE POINT  0{i + 1}', F_SEMI, 22, (170, 175, 165, 255), track=2)
        card.alpha_composite(lab, (28, 30))
        pim = text_img(p, F_KEY, 84 if len(p) < 7 else 70, LIME + (255,), track=-2)
        g, pad = glow_img(p, F_KEY, 84 if len(p) < 7 else 70, LIME, track=-2, radius=12, strength=0.45)
        card.alpha_composite(g, (28 - pad, CARD_H - 40 - pim.height - pad))
        card.alpha_composite(pim, (28, CARD_H - 40 - pim.height))
        cx = x0 + i * (CARD_W + CARD_GAP) + CARD_W / 2
        put(layer, card, cx - CARD_W * s / 2, cy - CARD_H * s / 2 + (1 - a) * 30, a, 0, s)
    # "anything in between": a lime rail with ticks under the cards
    t0 = 13.62
    if t >= t0:
        u = ease_out((t - t0) / 0.9)
        xa = x0 + CARD_W / 2
        xb = x0 + (n - 1) * (CARD_W + CARD_GAP) + CARD_W / 2
        y = cy + CARD_H / 2 + 54
        d = ImageDraw.Draw(layer)
        xe = xa + (xb - xa) * u
        d.line([(xa, y), (xe, y)], fill=LIME + (235,), width=5)
        for i in range(n):
            xi = x0 + i * (CARD_W + CARD_GAP) + CARD_W / 2
            if xi <= xe + 1: d.ellipse((xi - 9, y - 9, xi + 9, y + 9), fill=LIME + (255,))
        for k in range(1, 4 * (n - 1)):
            xi = xa + (xb - xa) * k / (4 * (n - 1))
            if xi <= xe and k % 4: d.line([(xi, y - 7), (xi, y + 7)], fill=LIME + (150,), width=2)


# ------------------------------------------------------------------ error pills (28.70-33.30), R1 "what to say?"
PILLS = [
    ws("no matter how much marketing you do,", 29.06, 29.20, 29.34, 29.58, 29.78, 30.06, 30.30),
    ws("no matter how much pitching you do,", 30.78, 30.78, 30.94, 31.14, 31.32, 31.56, 31.76),
    ws("no matter how much promotion you do,", 32.04, 32.04, 32.20, 32.36, 32.50, 32.84, 33.02),
]
PILL_VERB = {'marketing', 'pitching', 'promotion'}
PILL_END = 33.30
PILL_H, PILL_X, PILL_Y0, PILL_DY = 92, 70, 290, 118

_pill_bg = None
def pill_bg(width):
    im = Image.new('RGBA', (width, PILL_H), (0, 0, 0, 0))
    grad = np.zeros((PILL_H, width, 4), np.uint8)
    xs = np.linspace(0, 1, width)[None, :]
    grad[..., 0] = (120 * (1 - xs) + 46 * xs).astype(np.uint8)
    grad[..., 1] = (14 * (1 - xs) + 8 * xs).astype(np.uint8)
    grad[..., 2] = (26 * (1 - xs) + 14 * xs).astype(np.uint8)
    grad[..., 3] = 222
    g = Image.fromarray(grad)
    m = Image.new('L', (width, PILL_H), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, width - 1, PILL_H - 1), PILL_H // 2, fill=255)
    im.paste(g, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, width - 1, PILL_H - 1), PILL_H // 2, outline=(255, 95, 105, 120), width=2)
    # ✖ badge
    r = 25; cx, cy = 44, PILL_H // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,))
    k = 10
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=WHITE + (255,), width=5)
    d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=WHITE + (255,), width=5)
    return im


_pills_cache = {}
def draw_pills(layer, t):
    if not (28.9 <= t < PILL_END): return
    for i, words in enumerate(PILLS):
        t0 = words[0][1] - 0.12
        if t < t0: continue
        widths = [text_img(w, F_CAR if w.strip(',') in PILL_VERB else F_MED, 40, WHITE + (255,), tight=False).width for w, _ in words]
        pw = 84 + sum(widths) + 12 * (len(words) - 1) + 40
        if i not in _pills_cache: _pills_cache[i] = pill_bg(pw)
        u = ease_out((t - t0) * FPS / 6.0)
        x = PILL_X - 50 * (1 - u)
        y = PILL_Y0 + i * PILL_DY
        put(layer, _pills_cache[i], x, y, u)
        cx = x + 84
        for (w, tw), wd in zip(words, widths):
            verb = w.strip(',') in PILL_VERB
            st = word_state(t, tw)
            if st:
                im = text_img(w, F_CAR if verb else F_MED, 40, (WHITE + (255,)) if verb else (235, 210, 212, 255), tight=False)
                put(layer, im, cx, y + (PILL_H - im.height) / 2 + 2, st[0] * u, st[1])
            cx += wd + 12


# ------------------------------------------------------------------ price ruler (36.50-48.70)
RULER = (36.50, 48.72)
RX0, RX1, RY = 110, 1810, 960
SCALE = [(1, 0.0), (27, 0.13), (97, 0.24), (197, 0.33), (297, 0.42), (1000, 0.80), (5000, 1.0)]
def px(p):
    """piecewise-log price -> x: the $297-$1,000 dead zone gets a third of the rail"""
    p = max(1, p)
    for (pa, ua), (pb, ub) in zip(SCALE, SCALE[1:]):
        if p <= pb:
            u = ua + (ub - ua) * (math.log10(p) - math.log10(pa)) / (math.log10(pb) - math.log10(pa))
            return RX0 + (RX1 - RX0) * u
    return RX1
TICKS = [(1, '$1'), (27, '$27'), (97, '$97'), (197, '$197'), (297, '$297'), (1000, '$1,000'), (5000, '$5,000+')]

_scrim = None
def scrim():
    global _scrim
    if _scrim is None:
        a = np.zeros((H, W), np.float32)
        ys = np.arange(H)[:, None]
        a[:] = np.clip((ys - 0.52 * H) / (0.48 * H), 0, 1) ** 1.4 * 0.80
        im = np.zeros((H, W, 4), np.uint8); im[..., 3] = (a * 255).astype(np.uint8)
        _scrim = Image.fromarray(im)
    return _scrim


def band(layer, xa, xb, y, color, a, h=18):
    if xb <= xa + 1 or a <= 0: return
    pad = 30
    im = Image.new('RGBA', (int(xb - xa) + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + xb - xa, pad + h), h // 2, fill=color + (255,))
    gl = im.filter(ImageFilter.GaussianBlur(12))
    put(layer, gl, xa - pad, y - h / 2 - pad, a * 0.8)
    put(layer, im, xa - pad, y - h / 2 - pad, a)


def draw_ruler(layer, t):
    if not (RULER[0] <= t < RULER[1]): return
    a_in = clamp((t - RULER[0]) * FPS / 6.0) * clamp((RULER[1] - t) * FPS / 6.0)
    put(layer, scrim(), 0, 0, a_in)
    d = ImageDraw.Draw(layer)
    u = ease_out((t - 36.68) / 0.55)
    xe = RX0 + (RX1 - RX0) * u
    d.line([(RX0, RY), (xe, RY)], fill=(255, 255, 255, int(200 * a_in)), width=3)
    for i, (p, lab) in enumerate(TICKS):
        x = px(p)
        if x > xe: continue
        ta = clamp((t - 36.68 - 0.05 * i) * FPS / 4.0) * a_in
        d.line([(x, RY - 12), (x, RY + 12)], fill=(255, 255, 255, int(220 * ta)), width=3)
        im = text_img(lab, F_SEMI, 28, (255, 255, 255, 230))
        put(layer, im, x, RY + 26, ta, anchor='ct')
    # dead-zone band: grows from $297 on "$297", completes to just under $1,000 on "$1,000"
    if t >= 38.98:
        g1 = ease_out((t - 38.98) / 0.7)
        g2 = ease_out((t - 44.30) / 0.45)
        pr = 297 + (600 - 297) * g1 + (990 - 600) * g2
        band(layer, px(297), px(pr), RY, RED, a_in)
        la = clamp((t - 38.98) * FPS / 4.0) * a_in
        lab = text_img('DEAD ZONE', F_KEY, 40, RED + (255,), track=1)
        put(layer, lab, (px(297) + px(990)) / 2, RY - 70, la, (1 - la) * 6, anchor='ct')
    # sweet spot: lime band $1..$197 on "$197 and below", label on "sweet"
    if t >= 45.0:
        g = ease_out((t - 45.0) / 0.6)
        band(layer, px(1), px(1 + 196 * g), RY, LIME, a_in)
        la = clamp((t - (46.98 - LEAD)) * FPS / 4.0) * a_in
        lab = text_img('SWEET SPOT', F_KEY, 40, LIME + (255,), track=1)
        put(layer, lab, (px(1) + px(197)) / 2, RY - 70, la, (1 - la) * 6, anchor='ct')


# ------------------------------------------------------------------ impulse "Buy now" tap (51.2-53.24)
BUY = dict(t_in=51.10, tap=52.30, done=52.62, t_out=53.22, x=330, y=640)
def draw_buy(layer, t):
    if not (BUY['t_in'] <= t < BUY['t_out']): return
    u = ease_out((t - BUY['t_in']) * FPS / 7.0)
    out_a = clamp((BUY['t_out'] - t) * FPS / 3.0)
    done = t >= BUY['done']
    bw, bh = 470, 112
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), bh // 2, fill=LIME + (255,))
    label = 'PURCHASED' if done else 'BUY NOW  ·  $27'
    tim = text_img(label, F_KEY, 38, (14, 16, 10, 255), track=1)
    tx = (bw - tim.width) // 2 + (22 if done else 0)
    im.alpha_composite(tim, (tx, (bh - tim.height) // 2))
    if done:
        cx, cy = tx - 30, bh // 2
        d.line([(cx - 14, cy), (cx - 4, cy + 11), (cx + 14, cy - 12)], fill=(14, 16, 10, 255), width=6)
    press = 1.0
    if BUY['tap'] <= t < BUY['tap'] + 0.25:
        press = 1 - 0.06 * math.sin(math.pi * (t - BUY['tap']) / 0.25)
    g = im.filter(ImageFilter.GaussianBlur(16))
    s = (0.85 + 0.15 * back_out((t - BUY['t_in']) * FPS / 8.0)) * press
    put(layer, g, BUY['x'] - bw * s / 2, BUY['y'] - bh * s / 2 + (1 - u) * 40, 0.55 * u * out_a, 0, s)
    put(layer, im, BUY['x'] - bw * s / 2, BUY['y'] - bh * s / 2 + (1 - u) * 40, u * out_a, 0, s)
    # tap ripple
    if t >= BUY['tap']:
        r = (t - BUY['tap']) * FPS
        if r < 12:
            rr = 20 + r * 11
            d2 = ImageDraw.Draw(layer)
            cx, cy = BUY['x'] + 150, BUY['y']
            aa = int(200 * (1 - r / 12) * out_a)
            d2.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, aa), width=5)
            d2.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=(255, 255, 255, int(aa * 0.8)))


# ------------------------------------------------------------------ base treatment
JOINS_BLUR = [20.46, 36.46, 44.83, 48.79]        # blur-pop at these cuts (R1 "focus pull")
JOINS_BLINDS = [15.12, 53.29]                     # blinds glitch at the two big section changes
BAKED_TEXT = (33.30, 36.48, (1060, 30, 1920, 580))   # soften the source's "Your Product will NOT sell"

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r2 = ((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2
VIGNETTE = (1 - 0.26 * np.clip(_r2, 0, 1.6) ** 1.2)[..., None].astype(np.float32)


def grade(arr):
    f = arr.astype(np.float32) / 255.0
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    f = lum[..., None] + (f - lum[..., None]) * 0.84          # slight desaturation (R1 moody look)
    f = (f - 0.5) * 1.07 + 0.49                               # a touch of contrast
    f *= VIGNETTE
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def soft_blur(img, r):
    """Fast heavy blur: downscale -> blur -> upscale."""
    sm = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4))
    return sm.resize((W, H), Image.BILINEAR)


def treat_base(img, t):
    # price-card scene: blur + darken the footage behind the cards
    a = 0.0
    if SCENE_A[0] - 0.10 <= t < SCENE_A[1]:
        a = clamp((t - (SCENE_A[0] - 0.10)) * FPS / 4.0)
    if a > 0:
        bl = soft_blur(img, 26)
        bl = Image.fromarray((np.array(bl, np.float32) * 0.36).astype(np.uint8))
        img = Image.blend(img, bl, a)
    # blur-pop joins
    for tj in JOINS_BLUR:
        k = (t - tj) * FPS
        if -4 <= k <= 4:
            e = 1 - abs(k) / 4.5
            img = soft_blur(img, 22 * e) if e > 0.15 else img
            s = 1 + 0.035 * e
            cw, ch = W / s, H / s
            img = img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H - ch) / 2 + ch))
    # soften the source's own serif text so ours can sit there
    t0, t1, box = BAKED_TEXT
    if t0 <= t < t1:
        x0, y0, x1, y1 = box
        reg = img.crop(box).filter(ImageFilter.GaussianBlur(22))
        reg = Image.fromarray((np.array(reg.filter(ImageFilter.GaussianBlur(18)), np.float32) * 0.55).astype(np.uint8))
        m = Image.new('L', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).rounded_rectangle((40, 30, x1 - x0 - 1, y1 - y0 - 40), 80, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(30))
        img.paste(reg, (x0, y0), m)
    return img


def blinds(img, t):
    for tj in JOINS_BLINDS:
        k = (t - tj) * FPS
        if -6 <= k <= 6:
            e = 1 - abs(k) / 6.5
            a = np.array(img).astype(np.float32)
            sw = 14
            cols = (np.arange(W) // sw) % 2 == 1
            shift = int(46 * e)
            if shift:
                a[:, cols] = np.roll(a[:, cols], shift, axis=0)
            lines = (np.arange(W) % 9) < 2
            a[:, lines] = a[:, lines] * (1 - 0.55 * e) + 255 * 0.55 * e
            a = a * (1 - 0.5 * e) + 235 * 0.5 * e                       # white wash
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img


# ------------------------------------------------------------------ person mask for the "behind the head" keyword
MASK_RANGE = (53.36, 54.66)
MASK_CACHE = os.path.join(HERE, 'analysis/mask_close.npz')
_masks = None
def masks():
    global _masks
    if _masks is not None: return _masks
    if os.path.exists(MASK_CACHE):
        _masks = dict(np.load(MASK_CACHE)); return _masks
    from rembg import new_session, remove
    sess = new_session('u2net_human_seg')
    f0, f1 = int(MASK_RANGE[0] * FPS), int(MASK_RANGE[1] * FPS) + 1
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', BASE, '-frames:v', str(f1 - f0),
                          '-s', '960x540', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out = {}
    for f in range(f0, f1):
        b = p.stdout.read(960 * 540 * 3)
        if len(b) < 960 * 540 * 3: break
        im = Image.fromarray(np.frombuffer(b, np.uint8).reshape(540, 960, 3))
        out[str(f)] = np.array(remove(im, session=sess, only_mask=True))
    p.wait()
    np.savez_compressed(MASK_CACHE, **out)
    _masks = out
    return out


# ------------------------------------------------------------------ frame composition
def compose(base_arr, f):
    t = f / FPS
    img = Image.fromarray(grade(base_arr))
    img = treat_base(img, t)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    behind = None
    if MASK_RANGE[0] <= t < MASK_RANGE[1]:
        behind = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_ruler(layer, t)
    draw_price_scene(layer, t)
    draw_pills(layer, t)
    draw_buy(layer, t)
    for ph in PHRASES:
        draw_phrase(layer, ph, t, behind)
    out = img.convert('RGBA')
    if behind is not None:
        m = masks().get(str(f))
        if m is not None:
            mm = Image.fromarray(m).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
            ba = np.array(behind); ba[..., 3] = (ba[..., 3] * (1 - np.array(mm, np.float32) / 255)).astype(np.uint8)
            behind = Image.fromarray(ba)
        out.alpha_composite(behind)
    out.alpha_composite(layer)
    out = blinds(out.convert('RGB'), t)
    return out


def frames(f0=0, n=NF):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', BASE, '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for k in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield f0 + k, np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()


def main():
    if '--still' in sys.argv:
        for t in map(float, sys.argv[sys.argv.index('--still') + 1].split(',')):
            f = int(round(t * FPS))
            for k, arr in frames(f, 1):
                compose(arr, k).save(os.path.join(HERE, f'out/pstill_{t:05.2f}.png'))
        return
    masks()
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', BASE, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                            '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
    for f, arr in frames():
        enc.stdin.write(compose(arr, f).tobytes())
        if f % 120 == 0: print(f'{f / FPS:5.1f}s', flush=True)
    enc.stdin.close(); enc.wait()
    print(OUT)


if __name__ == '__main__':
    main()
