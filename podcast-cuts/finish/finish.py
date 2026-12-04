#!/usr/bin/env python3
"""Finishing pass for the vertical raw cut: captions, motion elements, film-burn
transitions and sound design, following the reference breakdown
(../reference-analysis/README.md).

  * captions  - "On Air Neon" (option 1), now with smoother motion: every word
                eases in with a soft blur-to-sharp, a small rise and sub-pixel
                positioning; hero words settle from 90% with a short glow bloom;
                captions ease out instead of cutting off.
  * elements  - brand-name cards (KitKat ... Nespresso), a stacked "working x3",
                a 3-card well-being checklist, an on/off toggle for "switch off",
                punch-ins on both "burnout" moments, fade to black at the end.
  * transitions - film burns only, at the three chapter changes.
  * sound     - SFX from the supplied library, placed on the events above.

usage: finish.py RAWCUT.mp4 WORDS.json FONT_DIR ASSET_DIR OUT.mp4 [--still T OUT.png ...]
       ASSET_DIR holds burn/fbNNN.mp4 and sfx/<name>.wav
"""
import json, math, os, re, subprocess, sys, tempfile
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import broll

RAW, WORDS, FONTS, ASSETS, OUT = sys.argv[1:6]
W, H, FPS = 1080, 1920, 24
INTER_SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
HERO_FONT = f'{FONTS}/DMSerifDisplay-Italic.ttf'

# ---------------------------------------------------------------- look
BASE_SIZE, HERO_SIZE, HERO_MAX_W = 54, 150, 940
CREAM, PEACH, AMBER, INK = (255, 252, 218), (255, 211, 168), (240, 138, 62), (15, 21, 30)
GLOW_OUTER = (AMBER, 16, 0.85)
GLOW_INNER = ((255, 178, 122), 5, 0.55)
SHADOW = (INK, 16, 0.80, 4)
HERO_SHADOW = (INK, 22, 0.95, 5)
POS_NORMAL = (1290, 1410)          # baselines: setup line / hero word
POS_SPLIT = (932, 1052)            # on the split-screen divider
SPLITS = [(12.625, 18.625), (49.25, 53.375)]

# ---------------------------------------------------------------- timeline
# film burns: (cut time, clip, brightest frame in the clip)
BURNS = [(4.042, 'fb188', 17), (12.625, 'fb222', 19), (49.25, 'fb300', 24)]
# punch-ins on "burnout": (start, end = next cut, zoom centre y)
PUNCHES = [(3.40, 4.042, 760), (38.78, 39.292, 760)]
FADE_OUT = 0.45                     # fade to black over the last 0.45 s
TR = 3.5 / FPS                      # half-length of a flash / whip transition


class BRoll:
    def __init__(self):
        broll.FONT_DIR = FONTS
        bg, gr = broll.make_background(), broll.Grain()
        self.scenes = [
            broll.Globe(bg, gr, 10.38, 12.625, cue=0.55),
            broll.Gauge(bg, gr, 24.54, 27.10, cue=0.4),
            broll.Clock(bg, gr, 27.10, 29.042),
            broll.Calendar(bg, gr, 40.20, 42.583, 40.54, 41.74, 42.04),
            broll.Phone(bg, gr, 53.375, 56.90, 54.08, 55.12, 56.46),
        ]
        # (time, kind): flash = over-exposure push + defocus, whip = vertical whip pan
        self.trans = [(10.38, 'flash'), (24.54, 'flash'), (27.10, 'whip'), (29.042, 'flash'),
                      (40.20, 'flash'), (42.583, 'flash'), (53.375, 'flash'), (56.90, 'flash')]
        self.battery = broll.Battery(38.24, 39.92, 38.40, 39.00)

    def active(self, t):
        return next((s for s in self.scenes if s.t0 <= t < s.t1), None)

    def compose(self, frame, t):
        sc = self.active(t)
        if sc is not None:
            frame = sc.render(t)
        else:
            self.battery.draw(frame, t)
        for T, kind in self.trans:
            if T - TR <= t < T + TR:
                k = (t - (T - TR)) / TR if t < T else (T + TR - t) / TR
                k = min(max(k, 0.0), 1.0)
                if kind == 'flash':
                    frame = broll.flash_zoom(frame, k)
                else:
                    frame = broll.whip(frame, k, -1 if t < T else 1)
        return frame


# (time, sfx, peak level dBFS, max length s) - aligned on the sound's own peak
SFX = [
    (3.46, 'drum-deep-impact', -8, 1.6),       # hook: "burnout"
    (4.042, 'short-wind-swoosh', -9, 1.0),     # film burn -> host question
    (12.625, 'quick-air-woosh', -12, 1.0),      # film burn -> brand list
    *[(t, 'pops-whoosh-light-pop', -11, 0.3) for t in (13.14, 14.36, 15.54, 16.20, 17.18, 18.02)],
    *[(t, 'quick-swoosh-accent', -13, 0.6) for t in (27.12, 27.68, 28.16)],   # working x3
    (38.84, 'short-bass-hit', -14, 1.0),        # "burnout" (in context)
    *[(t, 'click-box-check', -7, 0.3) for t in (46.08, 47.12, 48.28)],       # checklist
    (49.25, 'quick-swoosh', -11, 1.0),          # film burn -> "my advice"
    (55.12, 'light-switch-tap', -2, 0.6),      # "switch off"
    (60.70, 'undertone-bass', -5, 1.8),        # "your best" -> end
    # B-roll transitions and graphics
    *[(t, 'quick-swoosh-accent', -10, 0.6) for t in (10.38, 24.54, 29.042, 40.20, 42.583, 53.375, 56.90)],
    (11.20, 'sweeping-sparkle', -14, 1.2),      # globe pins
    (25.0, 'pulsating-bass-transition', -18, 2.0),   # pressure builds
    (42.04, 'pops-whoosh-light-pop', -11, 0.3),  # out-of-office pill
    *[(53.375 + 0.06 + 0.17 * i, 'message-pop', -7, 0.4) for i in range(4)],   # notifications
    (56.46, 'electric-pop', -9, 0.5),          # disconnected
]

SPEC = """I should have|stopped
and say, Anna,
you are in a|burnout.
Is there one thing
that you would have done|differently?
This is quite|personal
for me because it's my own|experience
of having worked for|global brands
like|KitKat,
like|Rothmans,
|Dunhill,
|Vogue,
|Heineken,
|Nespresso.
What I would have done|differently,
I would have left|much earlier
without compromising|my health.
The|pressure,
sometimes you get into
|working,
|working,
|working,
enjoying what you do,
as I enjoyed what I did
and I was doing|great job.
But I would have|stopped,
I should have|stopped
and say, Anna,
you are in a|burnout.
You know, take a|break
or take a|longer holiday
because value is|self-worth.
It's your|health,
|mental well-being,
|physical well-being.
My advice to the people
who work in the|corporate,
the pressure is|high,
but|stop,
|switch off
and really|disconnect
and look after|yourself.
You cannot deliver|value
if you're not at|your best."""
BRANDS = range(8, 14)        # chunk indices shown as brand cards instead of captions
WORKING = range(19, 22)      # stacked
CHECKS = range(32, 35)       # checklist cards
TOGGLE = (39, 40)            # toggle shown above these captions
TOGGLE_ON = False            # replaced by the phone B-roll

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
tidy = lambda s: s.rstrip('.,')
clamp = lambda p: min(max(p, 0.0), 1.0)
out_cubic = lambda p: 1 - (1 - clamp(p)) ** 3
out_quint = lambda p: 1 - (1 - clamp(p)) ** 5
in_out = lambda p: (lambda q: 3 * q * q - 2 * q * q * q)(clamp(p))


def out_back(p, s=1.25):
    p = clamp(p) - 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


# ---------------------------------------------------------------- words / chunks
def load_words():
    ws = []
    for w in json.load(open(WORDS)):
        if w['w'].startswith('-') and ws:
            ws[-1] = dict(ws[-1], w=ws[-1]['w'] + w['w'], e=w['e'])
        else:
            ws.append(dict(w))
    return ws


def build_chunks(words):
    chunks, i = [], 0
    for line in SPEC.splitlines():
        base_txt, _, hero_txt = line.partition('|')
        parts = []
        for role, txt in (('base', base_txt), ('hero', hero_txt)):
            toks = txt.split()
            if not toks:
                continue
            got = words[i:i + len(toks)]
            assert [norm(t) for t in toks] == [norm(g['w']) for g in got], (line, [g['w'] for g in got])
            parts.append(dict(role=role, words=[dict(g, w=t) for t, g in zip(toks, got)]))
            i += len(toks)
        chunks.append(parts)
    assert i == len(words)
    out = []
    for k, c in enumerate(chunks):
        allw = [w for p in c for w in p['words']]
        nxt = chunks[k + 1] if k + 1 < len(chunks) else None
        end = nxt[0]['words'][0]['s'] - 0.06 if nxt else 1e9
        end = min(end, allw[-1]['e'] + 0.8)
        out.append(dict(parts=c, start=allw[0]['s'] - 0.08, end=end))
    return out


# ---------------------------------------------------------------- sprites
class Sprite:
    """Premultiplied RGBA float32 image with an anchor point; optional blurred twin
    (for blur-to-sharp reveals) and separate glow layer (for the bloom)."""

    def __init__(self, img, anchor, glow=None):
        self.a = to_premul(img)
        self.blur = to_premul(img.filter(ImageFilter.GaussianBlur(7)))
        self.glow = to_premul(glow) if glow is not None else None
        self.ax, self.ay = anchor


def to_premul(img):
    a = np.asarray(img, np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return a


def text_sprite(txt, fnt, col, hero):
    pad = 70
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=fnt, anchor='ls')
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    mask = Image.new('L', (w, h))
    ImageDraw.Draw(mask).text((pad - x0, pad - y0), txt, font=fnt, fill=255, anchor='ls')
    body = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sc, sr, so, sdy = HERO_SHADOW if hero else SHADOW
    sl = Image.new('RGBA', (w, h), sc + (0,))
    sl.putalpha(mask.filter(ImageFilter.GaussianBlur(sr)).point(lambda v: int(v * so)))
    body.alpha_composite(sl, (0, sdy))
    glow = None
    if hero:
        glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for gc, gr, gs in (GLOW_OUTER, GLOW_INNER):
            gl = Image.new('RGBA', (w, h), gc + (0,))
            gl.putalpha(mask.filter(ImageFilter.GaussianBlur(gr)).point(lambda v, gs=gs: min(255, int(v * gs))))
            glow.alpha_composite(gl)
    tl = Image.new('RGBA', (w, h), col + (0,))
    tl.putalpha(mask)
    body.alpha_composite(tl)
    return Sprite(body, (pad - x0, pad - y0), glow), x1 - x0


def card_sprite(w, h, label, icon=None, index=None, active=True, size=58):
    """Rounded glass card with optional index number or check icon. Drawn at 2x."""
    S, pad = 2, 40
    cw, ch = (w + 2 * pad) * S, (h + 2 * pad) * S
    img = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    box = (pad * S, pad * S, (pad + w) * S, (pad + h) * S)
    r = h * S // 2 if h < 100 else 28 * S
    # soft shadow
    sh = Image.new('L', (cw, ch))
    ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 6 * S, box[2], box[3] + 6 * S), r, fill=150)
    sl = Image.new('RGBA', (cw, ch), INK + (0,))
    sl.putalpha(sh.filter(ImageFilter.GaussianBlur(14 * S)))
    img.alpha_composite(sl)
    if active:                      # amber halo on the current card
        gm = Image.new('L', (cw, ch))
        ImageDraw.Draw(gm).rounded_rectangle(box, r, outline=255, width=6 * S)
        gl = Image.new('RGBA', (cw, ch), AMBER + (0,))
        gl.putalpha(gm.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * 0.55)))
        img.alpha_composite(gl)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, r, fill=INK + (200,),
                        outline=(PEACH + (235,)) if active else ((228, 171, 135, 110)), width=2 * S)
    x = box[0] + 30 * S
    cy = (box[1] + box[3]) // 2
    if index is not None:
        f = ImageFont.truetype(INTER_SEMI, 24 * S)
        d.text((x, cy), f'{index:02d}', font=f, fill=CREAM + (150,), anchor='lm')
        x += 56 * S
    if icon == 'check':
        rr = 21 * S
        d.ellipse((x, cy - rr, x + 2 * rr, cy + rr), fill=PEACH + (255,))
        d.line([(x + 0.55 * rr, cy + 0.02 * rr), (x + 0.9 * rr, cy + 0.4 * rr), (x + 1.5 * rr, cy - 0.4 * rr)],
               fill=INK + (255,), width=5 * S, joint='curve')
        x += 2 * rr + 22 * S
    f = ImageFont.truetype(HERO_FONT, size * S)
    d.text((x, cy + 2 * S), label, font=f, fill=(PEACH if active else CREAM) + (255,), anchor='lm')
    img = img.resize((cw // S, ch // S), Image.LANCZOS)
    return Sprite(img, (pad, pad))


def toggle_sprite(on):
    S, pad, w, h = 2, 30, 132, 70
    img = Image.new('RGBA', ((w + 2 * pad) * S, (h + 2 * pad) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    box = (pad * S, pad * S, (pad + w) * S, (pad + h) * S)
    d.rounded_rectangle(box, h * S // 2, fill=(PEACH + (255,)) if on else ((70, 74, 80, 235)),
                        outline=CREAM + (90,), width=2 * S)
    img = img.resize((img.width // S, img.height // S), Image.LANCZOS)
    return Sprite(img, (pad, pad))


def knob_sprite():
    S, pad, r = 2, 30, 29
    img = Image.new('RGBA', ((2 * r + 2 * pad) * S,) * 2, (0, 0, 0, 0))
    sh = Image.new('L', img.size)
    ImageDraw.Draw(sh).ellipse((pad * S, (pad + 3) * S, (pad + 2 * r) * S, (pad + 2 * r + 3) * S), fill=140)
    sl = Image.new('RGBA', img.size, INK + (0,))
    sl.putalpha(sh.filter(ImageFilter.GaussianBlur(6 * S)))
    img.alpha_composite(sl)
    ImageDraw.Draw(img).ellipse((pad * S, pad * S, (pad + 2 * r) * S, (pad + 2 * r) * S), fill=CREAM + (255,))
    img = img.resize((img.width // S, img.height // S), Image.LANCZOS)
    return Sprite(img, (pad + r, pad + r))


# ---------------------------------------------------------------- compositing
def blit(frame, arr, x, y, s=1.0, op=1.0):
    """Composite premultiplied arr so its (0,0) lands at float (x, y), scaled by s."""
    if op <= 0.003:
        return
    h0, w0 = arr.shape[:2]
    ix, iy = int(math.floor(x)), int(math.floor(y))
    exact = s == 1.0 and x == ix and y == iy
    ow, oh = (w0, h0) if exact else (int(math.ceil(w0 * s)) + 2, int(math.ceil(h0 * s)) + 2)
    fx0, fy0, fx1, fy1 = max(ix, 0), max(iy, 0), min(ix + ow, W), min(iy + oh, H)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    if exact:
        src = arr
    else:
        M = np.float32([[s, 0, x - ix], [0, s, y - iy]])
        src = cv2.warpAffine(arr, M, (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = src[fy0 - iy:fy1 - iy, fx0 - ix:fx1 - ix] * op
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= 1 - a[..., 3:4]
    reg += a[..., :3] * 255


def draw_sprite(frame, sp, x, y, s=1.0, op=1.0, sharp=1.0, glow=1.0):
    """Place sprite with its anchor at (x, y); sharp<1 mixes in the blurred twin."""
    sx, sy = x - sp.ax * s, y - sp.ay * s
    arr = sp.a if sharp >= 0.999 else sp.a * sharp + sp.blur * (1 - sharp)
    if sp.glow is not None and glow > 0:
        blit(frame, sp.glow, sx, sy, s, op * min(glow, 1.0))
        if glow > 1.0:
            blit(frame, sp.glow, sx, sy, s, op * (glow - 1.0))
    blit(frame, arr, sx, sy, s, op)


# ---------------------------------------------------------------- caption layer
class Captions:
    def __init__(self, chunks):
        self.chunks = chunks
        self.cache = {}
        self.fb = ImageFont.truetype(INTER_SEMI, BASE_SIZE)

    def layout(self, k, split):
        key = (k, split)
        if key in self.cache:
            return self.cache[key]
        yb, yh = POS_SPLIT if split else POS_NORMAL
        if k in CHECKS:
            yb = 1118
        items = []
        for p in self.chunks[k]['parts']:
            if p['role'] == 'base':
                sps = [text_sprite(tidy(w['w']) if j == len(p['words']) - 1 else w['w'], self.fb, CREAM, False)
                       for j, w in enumerate(p['words'])]
                space = self.fb.getlength(' ')
                total = sum(tw for _, tw in sps) + space * (len(sps) - 1)
                x = W / 2 - total / 2
                for w, (sp, tw) in zip(p['words'], sps):
                    items.append(dict(sp=sp, x=x, y=yb, s=w['s'], hero=False))
                    x += tw + space
            elif k not in CHECKS:
                txt = tidy(' '.join(w['w'] for w in p['words']))
                size = HERO_SIZE
                while ImageFont.truetype(HERO_FONT, size).getlength(txt) > HERO_MAX_W:
                    size -= 6
                sp, tw = text_sprite(txt, ImageFont.truetype(HERO_FONT, size), PEACH, True)
                items.append(dict(sp=sp, tw=tw, y=yh, s=p['words'][0]['s'], hero=True))
        self.cache[key] = items
        return items

    def draw(self, frame, t, split):
        for k, c in enumerate(self.chunks):
            if k in BRANDS:
                continue
            if k in WORKING:
                continue
            if not (c['start'] <= t < c['end']):
                continue
            # caption exit: ease out over the last 0.16 s (drift up, soften)
            ex = clamp((c['end'] - t) / 0.16)
            ex_e = in_out(ex)
            for it in self.layout(k, split):
                dt = t - (it['s'] - 0.08)
                if dt <= 0:
                    continue
                if it['hero']:
                    hero_scale_draw(frame, it['sp'], W / 2, it['y'], it['tw'], dt,
                                    op_mul=ex_e, extra_y=-(1 - ex_e) * 10)
                else:
                    e = out_quint(dt / 0.32)
                    op = out_cubic(dt / 0.20) * ex_e
                    draw_sprite(frame, it['sp'], it['x'], it['y'] + (1 - e) * 22 - (1 - ex_e) * 10,
                                op=op, sharp=out_cubic(dt / 0.24) * (0.5 + 0.5 * ex_e))


def hero_scale_draw(frame, sp, cx, y, tw, dt, op_mul=1.0, extra_y=0.0, scale=1.0):
    """Hero word centred at cx with the standard settle-in."""
    e = out_quint(dt / 0.40)
    s = (0.90 + 0.10 * e) * scale
    bloom = 1.0 + 0.7 * math.exp(-((dt - 0.20) / 0.14) ** 2)
    # scaling about the word's visual centre: compute top-left so centre stays put
    x = cx - tw * s / 2
    draw_sprite(frame, sp, x, y + (1 - e) * 16 + extra_y, s=s,
                op=clamp(dt / 0.18) * op_mul, sharp=out_cubic(dt / 0.22), glow=bloom)


# ---------------------------------------------------------------- elements
class Elements:
    def __init__(self, chunks):
        self.ch = chunks
        # brand cards (top-right of the split screen, beside the host)
        self.brands = []
        for i, k in enumerate(BRANDS):
            hero = [p for p in chunks[k]['parts'] if p['role'] == 'hero'][0]['words'][0]
            name = tidy(hero['w'])
            self.brands.append(dict(t=hero['s'] - 0.04, on=card_sprite(430, 74, name, index=i + 1, size=48),
                                    off=card_sprite(430, 74, name, index=i + 1, active=False, size=48)))
        lab = Image.new('RGBA', (600, 120), (0, 0, 0, 0))
        f = ImageFont.truetype(INTER_SEMI, 26)
        ImageDraw.Draw(lab).text((40, 70), 'G L O B A L   B R A N D S', font=f, fill=PEACH + (255,), anchor='ls')
        sh = Image.new('RGBA', lab.size, INK + (0,))
        sh.putalpha(lab.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.8)))
        sh.alpha_composite(lab)
        self.brand_label = Sprite(sh, (40, 70))
        # working x3 (stack)
        fh = ImageFont.truetype(HERO_FONT, HERO_SIZE)
        self.work = []
        for k in WORKING:
            w = chunks[k]['parts'][0]['words'][0]
            sp, tw = text_sprite('working', fh, PEACH, True)
            self.work.append(dict(t=w['s'] - 0.08, sp=sp, tw=tw))
        self.work_end = chunks[WORKING[-1]]['end']
        # checklist cards
        labels = ['Health', 'Mental well-being', 'Physical well-being']
        self.checks = []
        for k, lab_ in zip(CHECKS, labels):
            hero = [p for p in chunks[k]['parts'] if p['role'] == 'hero'][0]['words'][0]
            self.checks.append(dict(t=hero['s'] - 0.06, on=card_sprite(640, 92, lab_, icon='check', size=56),
                                    off=card_sprite(640, 92, lab_, icon='check', active=False, size=56)))
        self.check_end = SPLITS[1][0]          # cards leave under the film burn
        # toggle
        self.tog_on, self.tog_off, self.knob = toggle_sprite(True), toggle_sprite(False), knob_sprite()
        sw = chunks[TOGGLE[0]]['parts'][0]['words']
        self.tog_t0 = chunks[TOGGLE[0]]['start']
        self.tog_flip = sw[1]['s']               # "off"
        self.tog_end = chunks[TOGGLE[1]]['end']

    @staticmethod
    def card_state(c, t, nxt):
        """(appear progress, active-ness) for a card in a list."""
        dt = t - c['t']
        act = 1.0 if nxt is None else 1 - out_cubic((t - nxt['t']) / 0.25)
        return dt, act

    def draw(self, frame, t):
        # --- brand cards
        a, b = SPLITS[0]
        if a <= t < b:
            lt = t - a
            e = out_quint(lt / 0.45)
            draw_sprite(frame, self.brand_label, 588 + (1 - e) * 40, 96, op=out_cubic(lt / 0.3))
            for i, c in enumerate(self.brands):
                nxt = self.brands[i + 1] if i + 1 < len(self.brands) else None
                dt, act = self.card_state(c, t, nxt)
                if dt <= 0:
                    continue
                e = out_back(dt / 0.36, 1.1)
                x = 588 + (1 - e) * 120
                y = 122 + i * 88
                op = out_cubic(dt / 0.2)
                sh = out_cubic(dt / 0.2)
                if act > 0.003:
                    draw_sprite(frame, c['on'], x, y, op=op * act, sharp=sh)
                if act < 0.997:
                    draw_sprite(frame, c['off'], x, y, op=op * (1 - act) * 0.85, sharp=sh)
        # --- working x3: each new one lands on the hero line, older ones step up and dim
        if self.work[0]['t'] <= t < self.work_end:
            ex = in_out(clamp((self.work_end - t) / 0.16))
            n = sum(1 for w in self.work if t >= w['t'])
            for i, w in enumerate(self.work[:n]):
                dt = t - w['t']
                ups = 0.0       # how many lines this one has been pushed up (eased)
                for j in range(i + 1, n):
                    ups += out_quint((t - self.work[j]['t']) / 0.30)
                op = (1.0 - 0.32 * ups) * ex
                hero_scale_draw(frame, w['sp'], W / 2, POS_NORMAL[1] - ups * 118, w['tw'], dt,
                                op_mul=op, scale=1.0 - 0.10 * ups)
        # --- checklist cards
        if self.checks[0]['t'] <= t < self.check_end:
            for i, c in enumerate(self.checks):
                nxt = self.checks[i + 1] if i + 1 < len(self.checks) else None
                dt, act = self.card_state(c, t, nxt)
                if dt <= 0:
                    continue
                e = out_back(dt / 0.38, 1.1)
                x = W / 2 - 320
                y = 1158 + i * 110 + (1 - e) * 40
                s = 0.94 + 0.06 * e
                op = out_cubic(dt / 0.22)
                sh = out_cubic(dt / 0.22)
                cx = W / 2
                xx = cx - (cx - x) * s
                if act > 0.003:
                    draw_sprite(frame, c['on'], xx, y, s=s, op=op * act, sharp=sh)
                if act < 0.997:
                    draw_sprite(frame, c['off'], xx, y, s=s, op=op * (1 - act) * 0.9, sharp=sh)
        # --- toggle (pops in ON, flips OFF on "off")
        if TOGGLE_ON and self.tog_t0 <= t < self.tog_end:
            dt = t - self.tog_t0
            ex = in_out(clamp((self.tog_end - t) / 0.16))
            e = out_back(dt / 0.30, 1.4)
            s = 0.6 + 0.4 * e
            op = out_cubic(dt / 0.18) * ex
            f = out_cubic((t - self.tog_flip) / 0.18) if t >= self.tog_flip else 0.0
            cx, cy = W / 2, 1172
            tx, ty = cx - 66 * s, cy - 35 * s
            draw_sprite(frame, self.tog_on, tx, ty, s=s, op=op * (1 - f))
            draw_sprite(frame, self.tog_off, tx, ty, s=s, op=op * f)
            kx = cx + (31 - 62 * f) * s
            draw_sprite(frame, self.knob, kx, cy, s=s, op=op)


# ---------------------------------------------------------------- camera fx
def punch(frame, t):
    for a, b, cy in PUNCHES:
        if a <= t < b:
            e = out_cubic((t - a) / 0.14)
            z = 1 + 0.085 * e
            M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * cy]])
            frame = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            frame *= 1 - 0.07 * e            # a touch darker while punched in
    return frame


class Burns:
    def __init__(self):
        self.clips = []
        for tc, name, peak in BURNS:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ASSETS}/burn/{name}.mp4',
                                '-vf', 'scale=-2:1920,crop=1080:1920', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               capture_output=True, check=True).stdout
            fr = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
            lum = fr[:, ::16, ::16].mean(axis=(1, 2, 3))
            act = np.nonzero(lum > 1.5)[0]
            f0, f1 = act[0], act[-1] + 1
            self.clips.append(dict(t0=tc - (peak - f0) / FPS, frames=fr[f0:f1]))

    def apply(self, frame, n):
        t = n / FPS
        for c in self.clips:
            k = int(round((t - c['t0']) * FPS))
            if 0 <= k < len(c['frames']):
                b = c['frames'][k].astype(np.float32)
                frame[:] = 255 - (255 - frame) * (255 - b) / 255     # screen blend
        return frame


# ---------------------------------------------------------------- sound
def mix_audio(path_out, dur):
    sr = 48000
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', RAW, '-vn', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    mix = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    for t, name, peak_db, maxlen in SFX:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ASSETS}/sfx/{name}.wav', '-ac', '2', '-ar', str(sr),
                            '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        s = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
        env = np.convolve(np.abs(s).mean(1), np.ones(480) / 480, 'same')
        pk = int(env.argmax())
        s = s[:pk + int(maxlen * sr)]
        fade = min(len(s), int(0.25 * sr))
        s[-fade:] *= np.linspace(1, 0, fade)[:, None]
        s *= 10 ** (peak_db / 20) / max(np.abs(s).max(), 1e-6)
        st = int(round(t * sr)) - pk
        a0, b0 = max(st, 0), min(st + len(s), len(mix))
        mix[a0:b0] += s[a0 - st:b0 - st]
    tmp = path_out + '.f32'
    mix.astype(np.float32).tofile(tmp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', tmp,
                    '-af', f'alimiter=limit=0.75:attack=1:release=40:level=false,afade=t=out:st={dur - FADE_OUT:.3f}:d={FADE_OUT}',
                    '-c:a', 'pcm_s16le', path_out], check=True)
    os.remove(tmp)


# ---------------------------------------------------------------- main
def main():
    chunks = build_chunks(load_words())
    caps, els, burns, br = Captions(chunks), Elements(chunks), Burns(), BRoll()
    stills = {}
    args = sys.argv[6:]
    while '--still' in args:
        k = args.index('--still')
        stills[int(round(float(args[k + 1]) * FPS))] = args[k + 2]
        args = args[:k] + args[k + 3:]
    nframes = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets',
                                  '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', RAW],
                                 capture_output=True, text=True).stdout.strip())
    dur = nframes / FPS
    enc = None
    if not stills:
        wav = tempfile.mktemp(suffix='.wav')
        mix_audio(wav, dur)
        enc = subprocess.Popen(
            ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
             '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
             '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT],
            stdin=subprocess.PIPE)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', RAW, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if stills and n not in stills:
            n += 1
            if n > max(stills):
                break
            continue
        t = n / FPS
        frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        frame = punch(frame, t)
        frame = br.compose(frame, t)
        split = any(a <= t < b for a, b in SPLITS)
        caps.draw(frame, t, split)
        els.draw(frame, t)
        burns.apply(frame, n)
        if t > dur - FADE_OUT:
            frame *= in_out((dur - t) / FADE_OUT)
        out = np.clip(frame + 0.5, 0, 255).astype(np.uint8)
        if stills:
            Image.fromarray(out).save(stills[n])
        else:
            enc.stdin.write(out.tobytes())
        n += 1
    dec.stdout.close()
    dec.wait()
    if enc:
        enc.stdin.close()
        enc.wait()
        os.remove(wav)
    print(f'{len(chunks)} captions, {n} frames')


if __name__ == '__main__':
    main()
