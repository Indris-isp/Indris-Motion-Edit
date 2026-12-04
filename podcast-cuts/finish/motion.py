"""Reference-style motion graphics for edit v3.

Built to the reference breakdown (../reference-analysis/README.md, QA.md):
  * PEACH world  (refs 1 & 2): bright peach-cream gradient with drifting blobs, white
    rounded cards with a thin peach border and a warm soft shadow, orange serif type,
    3D floating cards with depth of field, fly-ins with motion blur.
  * DARK world   (ref 1, sound-design section): warm brown-black with orange glow,
    thin glowing orange line art (clock / gauge / battery).
  * WHITE world  (ref 3, "Social Media"): huge heavy type sliding in with motion blur.
Text on a graphic is part of the graphic (centre, scene typography), not a chest caption.
"""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 24
FONT_DIR = '.'
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'

ORANGE, ORANGE_L, ORANGE_D = (234, 98, 30), (255, 142, 66), (196, 72, 22)
INK2, GREY, GREY_L = (52, 32, 24), (150, 126, 114), (226, 212, 202)
CREAM2, BORDER, WARM_SH = (246, 232, 216), (246, 204, 180), (176, 96, 56)
RED = (226, 62, 40)

clamp = lambda p: min(max(p, 0.0), 1.0)
out_cubic = lambda p: 1 - (1 - clamp(p)) ** 3
out_quint = lambda p: 1 - (1 - clamp(p)) ** 5
in_out = lambda p: (lambda q: q * q * (3 - 2 * q))(clamp(p))
in_out_cubic = lambda p: (lambda q: 4 * q ** 3 if q < 0.5 else 1 - (-2 * q + 2) ** 3 / 2)(clamp(p))
lerp = lambda a, b, k: a + (b - a) * k


def out_back(p, s=1.3):
    p = clamp(p) - 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


def mix(c1, c2, k):
    return tuple(int(round(lerp(a, b, clamp(k)))) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- fonts
_fc = {}


def F(kind, size):
    """kind: inter:<Weight> | play:<Weight> | playi:<Weight> | dms | dmsi"""
    k = (kind, size)
    if k in _fc:
        return _fc[k]
    if kind.startswith('inter:'):
        f = ImageFont.truetype(INTER.format(kind[6:]), size)
    elif kind.startswith('play'):
        it = kind.startswith('playi')
        f = ImageFont.truetype(f'{FONT_DIR}/PlayfairDisplay{"-Italic" if it else ""}.ttf', size)
        wname = kind.split(':')[1] if ':' in kind else ('Italic' if it else 'Regular')
        f.set_variation_by_name(wname)
    elif kind == 'dms':
        f = ImageFont.truetype(f'{FONT_DIR}/DMSerifDisplay-Regular.ttf', size)
    else:
        f = ImageFont.truetype(f'{FONT_DIR}/DMSerifDisplay-Italic.ttf', size)
    _fc[k] = f
    return f


# ---------------------------------------------------------------- sprites
def premul(img):
    a = np.asarray(img, np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return np.ascontiguousarray(a)


class BS:
    """Premultiplied sprite with a blur pyramid. Anchor (ax, ay) is in image pixels."""

    def __init__(self, img, anchor=None, sig=(0, 3, 6, 10, 16, 24)):
        self.sig = list(sig)
        pad = int(self.sig[-1] * 2.2) + 2
        w, h = img.size
        big = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        big.paste(img, (pad, pad))
        base = premul(big)
        self.lv = [base if s == 0 else cv2.GaussianBlur(base, (0, 0), s) for s in self.sig]
        ax, ay = anchor if anchor is not None else (w / 2, h / 2)
        self.ax, self.ay = ax + pad, ay + pad

    def get(self, b):
        if b <= 0.05 or len(self.sig) == 1:
            return self.lv[0]
        b = min(b, self.sig[-1])
        i = max(k for k, s in enumerate(self.sig) if s <= b)
        if i == len(self.sig) - 1:
            return self.lv[i]
        k = (b - self.sig[i]) / (self.sig[i + 1] - self.sig[i])
        return self.lv[i] * (1 - k) + self.lv[i + 1] * k


def motion_blur(arr, dx, dy):
    L = int(math.hypot(dx, dy))
    if L < 3:
        return arr, 0
    k = L | 1
    ker = np.zeros((k, k), np.float32)
    c = k // 2
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    cv2.line(ker, (int(round(c - ux * c)), int(round(c - uy * c))), (int(round(c + ux * c)), int(round(c + uy * c))),
             1.0, 1, cv2.LINE_AA)
    ker /= ker.sum()
    p = c + 1
    a = cv2.copyMakeBorder(arr, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    return cv2.filter2D(a, -1, ker), p


def comp_affine(frame, arr, M, op):
    if op <= 0.003:
        return
    h, w = arr.shape[:2]
    c = np.array([[0, 0], [w, 0], [0, h], [w, h]], np.float64)
    pts = c @ M[:, :2].T + M[:, 2]
    x0, y0 = max(int(math.floor(pts[:, 0].min())) - 1, 0), max(int(math.floor(pts[:, 1].min())) - 1, 0)
    x1, y1 = min(int(math.ceil(pts[:, 0].max())) + 1, W), min(int(math.ceil(pts[:, 1].max())) + 1, H)
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M.copy()
    M2[0, 2] -= x0
    M2[1, 2] -= y0
    src = cv2.warpAffine(arr, M2.astype(np.float32), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT)
    a = src * op
    reg = frame[y0:y1, x0:x1]
    reg *= 1 - a[..., 3:4]
    reg += a[..., :3] * 255


def draw(frame, bs, x, y, s=1.0, op=1.0, blur=0.0, rot=0.0, mb=(0.0, 0.0)):
    """Draw sprite so its anchor lands at (x, y); scale s, rotation rot (deg), motion blur vector mb (px)."""
    if op <= 0.003 or s <= 0.001:
        return
    arr = bs.get(blur)
    ax, ay = bs.ax, bs.ay
    if abs(mb[0]) + abs(mb[1]) > 2:
        arr, p = motion_blur(arr, mb[0] / s, mb[1] / s)
        ax, ay = ax + p, ay + p
    r = math.radians(rot)
    ca, sa = math.cos(r) * s, math.sin(r) * s
    M = np.array([[ca, -sa, 0], [sa, ca, 0]], np.float64)
    M[0, 2] = x - (ca * ax - sa * ay)
    M[1, 2] = y - (sa * ax + ca * ay)
    comp_affine(frame, arr, M, op)


def text_img(txt, fnt, col, tracking=0, glow=None, shadow=None, pad=60):
    """PIL RGBA image of text + (anchor at left baseline, advance width)."""
    widths = [fnt.getlength(c) + tracking for c in txt] if tracking else None
    tw = (sum(widths) - tracking) if tracking else fnt.getlength(txt)
    asc, desc = fnt.getmetrics()
    w, h = int(math.ceil(tw)) + 2 * pad, asc + desc + 2 * pad
    m = Image.new('L', (w, h))
    d = ImageDraw.Draw(m)
    if tracking:
        x = pad
        for c, cw in zip(txt, widths):
            d.text((x, pad + asc), c, font=fnt, fill=255, anchor='ls')
            x += cw
    else:
        d.text((pad, pad + asc), txt, font=fnt, fill=255, anchor='ls')
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sc, sr, so, sdy = shadow
        sl = Image.new('RGBA', (w, h), tuple(sc) + (0,))
        sl.putalpha(m.filter(ImageFilter.GaussianBlur(sr)).point(lambda v: int(v * so)))
        img.alpha_composite(sl, (0, sdy))
    if glow:
        for gc, gr, gs in glow:
            gl = Image.new('RGBA', (w, h), tuple(gc) + (0,))
            gl.putalpha(m.filter(ImageFilter.GaussianBlur(gr)).point(lambda v, gs=gs: min(255, int(v * gs))))
            img.alpha_composite(gl)
    tl = Image.new('RGBA', (w, h), tuple(col) + (0,))
    tl.putalpha(m)
    img.alpha_composite(tl)
    return img, (pad, pad + asc), tw


class T:
    """Text sprite with blur pyramid. draw at baseline: align l / c / r."""

    def __init__(self, txt, fnt, col, tracking=0, glow=None, shadow=None, sig=(0, 3, 6, 10, 16, 24)):
        img, anc, self.w = text_img(txt, fnt, col, tracking, glow, shadow)
        self.bs = BS(img, anc, sig)

    def put(self, frame, x, y, align='c', s=1.0, op=1.0, blur=0.0, mb=(0, 0), rot=0.0):
        """(x, y) = baseline point given by align; scale around the text centre."""
        cx = x + {'l': self.w / 2, 'c': 0, 'r': -self.w / 2}[align]
        draw(frame, self.bs, cx - self.w * s / 2, y, s=s, op=op, blur=blur, mb=mb, rot=rot)


def blur_in(lt, dur=0.55, blur=16, rise=14):
    """Standard reference word/element reveal: (op, blur, dy, scale)."""
    e = out_cubic(lt / dur)
    return in_out(lt / (dur * 0.7)), blur * (1 - e), rise * (1 - e), 1.04 - 0.04 * e


# ---------------------------------------------------------------- vector layer (AA, sub-pixel)
def P(pts):
    return np.round(np.asarray(pts, np.float64) * 16).astype(np.int32)


class Layer:
    def __init__(self, box):
        self.x0, self.y0 = int(max(box[0], 0)), int(max(box[1], 0))
        self.x1, self.y1 = int(min(box[2], W)), int(min(box[3], H))
        h, w = max(self.y1 - self.y0, 1), max(self.x1 - self.x0, 1)
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.m = np.zeros((h, w), np.uint8)

    def _o(self, pts):
        return P(np.asarray(pts, np.float64).reshape(-1, 2) - [self.x0, self.y0])

    def lines(self, polys, col, th, cov=255, closed=False):
        ps = [self._o(p).reshape(-1, 1, 2) for p in polys if len(p) > 1]
        if ps:
            cv2.polylines(self.rgb, ps, closed, col, max(int(th), 1), cv2.LINE_AA, 4)
            cv2.polylines(self.m, ps, closed, int(cov), max(int(th), 1), cv2.LINE_AA, 4)

    def fill(self, poly, col, cov=255):
        p = self._o(poly).reshape(-1, 1, 2)
        cv2.fillPoly(self.rgb, [p], col, cv2.LINE_AA, 4)
        cv2.fillPoly(self.m, [p], int(cov), cv2.LINE_AA, 4)

    def circle(self, c, r, col, th=-1, cov=255):
        cc = tuple(int(v) for v in self._o([c])[0])
        cv2.circle(self.rgb, cc, int(round(max(r, 0.1) * 16)), col, int(th), cv2.LINE_AA, 4)
        cv2.circle(self.m, cc, int(round(max(r, 0.1) * 16)), int(cov), int(th), cv2.LINE_AA, 4)

    def rrect(self, box, r, col, cov=255, th=-1):
        pts = rrect_pts(box, r)
        if th < 0:
            self.fill(pts, col, cov)
        else:
            self.lines([pts], col, th, cov, closed=True)

    def comp(self, frame, op=1.0, glow=None):
        reg = frame[self.y0:self.y1, self.x0:self.x1]
        if reg.size == 0:
            return
        if glow is not None:
            gc, gr, gs = glow
            sm = cv2.resize(self.m, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA).astype(np.float32)
            sm = cv2.GaussianBlur(sm, (0, 0), max(gr / 4, 0.5))
            g = cv2.resize(sm, (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_LINEAR) / 255 * gs * op
            reg += g[..., None] * (np.array(gc, np.float32) - reg * 0.3)
            np.clip(reg, 0, 255, out=reg)
        a = self.m.astype(np.float32)[..., None] * (op / 255)
        reg *= 1 - a
        reg += self.rgb.astype(np.float32) * a


def rrect_pts(box, r, n=10):
    x0, y0, x1, y1 = box
    r = max(min(r, (x1 - x0) / 2, (y1 - y0) / 2), 0.5)
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---------------------------------------------------------------- cards (ref 2 look)
def card_img(w, h, r=30, fill=(255, 255, 255), border=BORDER, bw=2, shadow=(WARM_SH, 24, 0.26, 14), fn=None,
             grad=None):
    """White rounded card, thin peach border, warm soft shadow. fn(draw, img, ox, oy, S) adds content.
    Returns (PIL RGBA, anchor at card centre)."""
    S, pad = 2, 70
    iw, ih = (w + 2 * pad) * S, (h + 2 * pad) * S
    img = Image.new('RGBA', (iw, ih), (0, 0, 0, 0))
    box = (pad * S, pad * S, (pad + w) * S, (pad + h) * S)
    if shadow:
        sc, sr, so, sdy = shadow
        m = Image.new('L', (iw, ih))
        ImageDraw.Draw(m).rounded_rectangle((box[0] + 8 * S, box[1] + sdy * S, box[2] - 8 * S, box[3] + sdy * S),
                                            r * S, fill=int(255 * so))
        sl = Image.new('RGBA', (iw, ih), tuple(sc) + (0,))
        sl.putalpha(m.filter(ImageFilter.GaussianBlur(sr * S)))
        img.alpha_composite(sl)
    body = Image.new('RGBA', (iw, ih), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle(box, r * S, fill=tuple(fill) + (255,))
    if grad is not None:                       # subtle top light on coloured tiles
        g = Image.new('L', (iw, ih))
        gd = ImageDraw.Draw(g)
        for k in range(box[3] - box[1]):
            gd.line([(box[0], box[1] + k), (box[2], box[1] + k)], fill=int(grad * 255 * (1 - k / (box[3] - box[1]))))
        mm = Image.new('L', (iw, ih))
        ImageDraw.Draw(mm).rounded_rectangle(box, r * S, fill=255)
        from PIL import ImageChops
        g = ImageChops.multiply(g, mm)
        wl = Image.new('RGBA', (iw, ih), (255, 255, 255, 0))
        wl.putalpha(g)
        body.alpha_composite(wl)
    if border:
        bd.rounded_rectangle(box, r * S, outline=tuple(border) + (255,), width=bw * S)
    img.alpha_composite(body)
    if fn:
        fn(ImageDraw.Draw(img), img, box[0], box[1], S)
    img = img.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS)
    return img, (pad + w / 2, pad + h / 2)


def ctext(d, xy, txt, fnt, col, anchor='mm', tracking=0):
    if not tracking:
        d.text(xy, txt, font=fnt, fill=tuple(col) + (255,) if len(col) == 3 else col, anchor=anchor)
        return
    widths = [fnt.getlength(c) + tracking for c in txt]
    tw = sum(widths) - tracking
    x = xy[0] - (tw / 2 if anchor[0] == 'm' else 0)
    for c, cw in zip(txt, widths):
        d.text((x, xy[1]), c, font=fnt, fill=tuple(col) + (255,), anchor='l' + anchor[1])
        x += cw


# ---------------------------------------------------------------- backdrops
class Backdrop:
    def __init__(self, top, bot, blobs, grain=3.0):
        self.lw, self.lh = 216, 384
        y = np.linspace(0, 1, self.lh, dtype=np.float32)[:, None, None]
        self.base = (np.array(top, np.float32) * (1 - y) + np.array(bot, np.float32) * y) * np.ones(
            (self.lh, self.lw, 3), np.float32)
        yy, xx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        self.xx, self.yy = xx / self.lw, yy / self.lh * (H / W)
        self.blobs = blobs
        rng = np.random.default_rng(3)
        self.grain = [cv2.resize(rng.normal(0, grain, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
                      for _ in range(6)]

    def __call__(self, t):
        img = self.base.copy()
        for col, cx, cy, r, ax, ay, sp, ph, st in self.blobs:
            px = cx + ax * math.sin(sp * t + ph)
            py = (cy + ay * math.cos(sp * 0.8 * t + ph * 1.3)) * (H / W)
            a = st * np.exp(-((self.xx - px) ** 2 + (self.yy - py) ** 2) / (r * r))[..., None]
            img += (np.array(col, np.float32) - img) * a
        return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)

    def add_grain(self, fr, t):
        fr += self.grain[int(t * FPS) % len(self.grain)]


PEACH = dict(top=(255, 248, 242), bot=(255, 236, 224),
             blobs=[((255, 198, 166), 0.10, 0.22, 0.42, 0.08, 0.05, 0.35, 0.0, 0.75),
                    ((255, 212, 184), 0.95, 0.70, 0.48, 0.06, 0.07, 0.28, 1.7, 0.70),
                    ((255, 184, 146), 0.45, 1.02, 0.45, 0.10, 0.03, 0.30, 2.9, 0.60),
                    ((255, 255, 255), 0.60, 0.45, 0.32, 0.08, 0.06, 0.25, 0.9, 0.55)])
DARK = dict(top=(30, 15, 10), bot=(9, 6, 5),
            blobs=[((150, 56, 20), 0.15, 0.18, 0.50, 0.08, 0.05, 0.30, 0.0, 0.60),
                   ((118, 40, 14), 0.90, 0.80, 0.55, 0.07, 0.06, 0.26, 1.9, 0.55),
                   ((64, 22, 9), 0.50, 0.50, 0.60, 0.05, 0.05, 0.20, 3.1, 0.45)])
WHITE = dict(top=(252, 250, 247), bot=(247, 242, 237),
             blobs=[((255, 224, 204), 0.92, 0.95, 0.45, 0.05, 0.04, 0.25, 0.0, 0.55),
                    ((255, 236, 222), 0.05, 0.10, 0.40, 0.05, 0.04, 0.22, 2.0, 0.45)])
_bk = {}


def backdrop(name):
    if name not in _bk:
        _bk[name] = Backdrop(**{'peach': PEACH, 'dark': DARK, 'white': WHITE}[name])
    return _bk[name]


# ---------------------------------------------------------------- scene base
class Scene:
    world = 'peach'
    push = 0.035

    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.bg = backdrop(self.world)

    def render(self, t):
        lt = t - self.t0
        fr = self.bg(t)
        self.draw(fr, lt, t)
        z = 1 + self.push * in_out(lt / max(self.t1 - self.t0, 0.1))
        if z > 1.0005:
            M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 860]])
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        self.bg.add_grain(fr, t)
        return fr

    def draw(self, fr, lt, t):
        pass


GLOW_O = [((255, 120, 40), 16, 0.9), ((255, 170, 110), 5, 0.6)]


# ================================================================ G1  burnout (dark)
class Burnout(Scene):
    """Glowing line-art battery drains to 3% with embers rising (ref 1 dark world)."""
    world = 'dark'

    def __init__(self, t0, t1, hit):
        super().__init__(t0, t1)
        self.hit = hit - t0
        self.nums = {}
        rng = np.random.default_rng(11)
        self.emb = [(rng.uniform(140, 940), rng.uniform(0, 1), rng.uniform(1.5, 4.5), rng.uniform(60, 160),
                     rng.uniform(0, 6.28)) for _ in range(34)]
        self.label = T('E N E R G Y', F('inter:SemiBold', 30), CREAM2, glow=[((255, 120, 40), 8, 0.5)])

    def level(self, lt):
        return 1 - 0.97 * in_out_cubic((lt - 0.15) / (self.hit + 0.25 - 0.15))

    def draw(self, fr, lt, t):
        op, b, dy, s = blur_in(lt, 0.5, 18, 30)
        cx, cy = 540, 700
        lv = self.level(lt)
        col = mix(ORANGE_L, RED, (0.5 - lv) / 0.4)
        L = Layer((cx - 300, cy - 170, cx + 300, cy + 170))
        bw, bh = 400 * s, 180 * s
        x0, y0 = cx - bw / 2 - 20, cy - bh / 2 + dy
        L.rrect((x0, y0, x0 + bw, y0 + bh), 34, ORANGE_L, th=6)
        L.rrect((x0 + bw + 8, cy - 36 + dy, x0 + bw + 30, cy + 36 + dy), 8, ORANGE_L)
        fw = (bw - 40) * lv
        if fw > 3:
            L.rrect((x0 + 20, y0 + 20, x0 + 20 + fw, y0 + bh - 20), 18, col)
        blink = 1.0 if lt < self.hit + 0.3 else 0.6 + 0.4 * math.cos((lt - self.hit - 0.3) * 18)
        L.comp(fr, op * blink, glow=((255, 110, 40), 26, 1.0))
        pct = int(round(lv * 100))
        if pct not in self.nums:
            self.nums[pct] = T(f'{pct}%', F('inter:SemiBold', 120), mix(ORANGE_L, RED, (40 - pct) / 30),
                               glow=GLOW_O, sig=(0, 4, 8, 14))
        self.label.put(fr, cx, cy - 150 + dy, op=op, blur=b)
        self.nums[pct].put(fr, cx, cy + 250 + dy, op=op, blur=b)
        # embers rising
        E = Layer((0, 200, W, 1700))
        for x, ph, r, sp, wob in self.emb:
            yy = 1650 - ((ph * 1400 + lt * sp * 3.2) % 1400)
            xx = x + 18 * math.sin(lt * 2 + wob)
            k = clamp((lt - 0.1) / 0.4) * (0.4 + 0.6 * ((yy - 200) / 1450))
            E.circle((xx, yy), r, (255, 150, 70), cov=int(255 * k))
        E.comp(fr, 0.9, glow=((255, 110, 40), 14, 0.9))


# ================================================================ G2  experience -> global brands -> brand spotlight
BRANDS = [  # name, fill, style
    ('KitKat', (214, 22, 28), 'kitkat'), ('Rothmans', (16, 56, 138), 'rothmans'),
    ('Dunhill', (88, 16, 22), 'dunhill'), ('Vogue', (16, 16, 16), 'vogue'),
    ('Heineken', (12, 104, 50), 'heineken'), ('Nespresso', (26, 21, 19), 'nespresso')]
GOLD = (206, 170, 98)


def _play(size, wname):
    f = ImageFont.truetype(f'{FONT_DIR}/PlayfairDisplay.ttf', size)
    f.set_variation_by_name(wname)
    return f


def fit_text(d, xy, txt, mk, size, col, maxw, tracking=0.0):
    """Draw txt centred at xy, shrinking the font until it fits maxw (tracking is per-size)."""
    while True:
        f = mk(int(size))
        tw = sum(f.getlength(c) for c in txt) + tracking * size * (len(txt) - 1)
        if tw <= maxw or size < 10:
            break
        size *= 0.96
    ctext(d, xy, txt, f, col, tracking=tracking * size if tracking else 0)
    return tw


def brand_tile(name, fill, style, w=440, h=270, shadow=(WARM_SH, 26, 0.38, 18), raw=False):
    """Brand-identity tile: brand colour + lettering style (no logos). Lettering always keeps
    a safe margin inside the tile."""
    def fn(d, img, ox, oy, S):
        cx, cy = ox + w * S / 2, oy + h * S / 2
        mw = (w - 120) * S                       # 60 px safe margin each side
        if style == 'kitkat':
            fit_text(d, (cx, cy), 'KitKat', lambda z: F('inter:Black', z), 104 * S, (255, 255, 255), mw)
        elif style == 'rothmans':
            tw = fit_text(d, (cx, cy + 2 * S), 'ROTHMANS', lambda z: _play(z, 'Bold'), 60 * S, (255, 255, 255),
                          mw, tracking=0.08)
            for yy in (cy - 56 * S, cy + 56 * S):
                d.line([(cx - tw / 2, yy), (cx + tw / 2, yy)], fill=GOLD + (255,), width=3 * S)
        elif style == 'dunhill':
            fit_text(d, (cx, cy - 8 * S), 'dunhill', lambda z: _play(z, 'Medium'), 100 * S, GOLD, mw)
        elif style == 'vogue':
            fit_text(d, (cx, cy + 6 * S), 'VOGUE', lambda z: _play(z, 'Bold'), 104 * S, (255, 255, 255), mw,
                     tracking=0.04)
        elif style == 'heineken':
            fit_text(d, (cx, cy), 'Heineken', lambda z: F('inter:ExtraBold', z), 88 * S, (255, 255, 255), mw)
        elif style == 'nespresso':
            fit_text(d, (cx, cy - 6 * S), 'NESPRESSO', lambda z: F('inter:Regular', z), 50 * S, (255, 255, 255),
                     mw, tracking=0.2)
            d.line([(cx - 60 * S, cy + 42 * S), (cx + 60 * S, cy + 42 * S)], fill=GOLD + (255,), width=3 * S)
    img, anc = card_img(w, h, 34, fill, border=None, shadow=shadow, fn=fn, grad=0.10)
    if raw:
        return img, anc
    return BS(img, anc, sig=(0, 4, 8, 13, 20))


class Brands(Scene):
    world = 'peach'
    push = 0.05
    ORBIT = [(255, 470, 0.62), (825, 330, 0.40), (845, 1440, 0.72), (225, 1330, 0.46), (565, 220, 0.22),
             (620, 1680, 0.95)]

    def __init__(self, t0, t1, fly0, spots):
        super().__init__(t0, t1)
        self.fly0, self.spots = fly0, spots              # absolute times
        self.tiles = [brand_tile(*b) for b in BRANDS]
        self.backs = [brand_tile(n, c, 'back') for n, c, _ in BRANDS]     # plain reverse side
        self.idx = [T(f'0{i + 1}  /  06', F('inter:SemiBold', 38), ORANGE, tracking=3) for i in range(6)]
        self.names = [T(n, F('inter:Medium', 30), GREY, tracking=3) for n, _, _ in BRANDS]

    def tile_state(self, i, t):
        ox, oy, z = self.ORBIT[i]
        ox += 16 * math.sin(0.55 * t + i * 1.3)
        oy += 12 * math.cos(0.47 * t + i * 2.1)
        cam = 70 * math.sin(0.3 * (t - self.t0))
        ox += cam * (z - 0.5)
        # fly-in from outside, along the ray from centre
        ta = self.fly0 + 0.12 * i
        k = (t - ta) / 0.75
        if k <= 0:
            return None
        e = out_quint(k)
        dx, dy = ox - 540, oy - 900
        n = math.hypot(dx, dy) + 1e-6
        sx, sy = ox + dx / n * 900, oy + dy / n * 900
        x, y = lerp(sx, ox, e), lerp(sy, oy, e)
        vel = (dx / n * 900 * 5 * (1 - k) ** 4 / FPS, dy / n * 900 * 5 * (1 - k) ** 4 / FPS) if k < 1 else (0, 0)
        s = 0.42 + 0.72 * z
        blur = abs(z - 0.55) * 26
        op = clamp(k * 3)
        # spotlight
        f = 0.0
        for j, ts in enumerate(self.spots):
            nxt = self.spots[j + 1] if j + 1 < len(self.spots) else 1e9
            if j == i:
                f = in_out_cubic((t - ts) / 0.5) * (1 - in_out_cubic((t - nxt) / 0.5))
        spot_on = t >= self.spots[0] - 0.2
        if spot_on and f < 1:
            blur += 9 * (1 - f)
            op *= 0.8 + 0.2 * f
        if f > 0:
            x, y = lerp(x, 540, f), lerp(y, 900, f)
            s = lerp(s, 1.38, f)
            blur = lerp(blur, 0, f)
            dfdt = (in_out_cubic((t + 1 / FPS - self.spots[i]) / 0.5) - in_out_cubic((t - self.spots[i]) / 0.5))
            vel = (vel[0] + (540 - x) * dfdt * 0.6, vel[1] + (900 - y) * dfdt * 0.6)
        return x, y, s, blur, op, vel, f

    def draw(self, fr, lt, t):
        st = []
        for i in range(6):
            r = self.tile_state(i, t)
            if r:
                st.append((r[6], r[2], i, r))
        st.sort(key=lambda q: (q[0], q[1]))                # spotlight on top, then by size (depth)
        for _, _, i, (x, y, s, blur, op, vel, f) in st:
            draw(fr, self.tiles[i], x, y, s=s, op=op, blur=blur, mb=vel)
        for _, _, i, (x, y, s, blur, op, vel, f) in st:
            if f > 0.05:
                self.idx[i].put(fr, 540, 900 - 230 - 24 * (1 - f), op=f, blur=8 * (1 - f))
                self.names[i].put(fr, 540, 900 + 250 + 20 * (1 - f), op=f * 0.0)


# ================================================================ G3  left much earlier -> my health
class Earlier(Scene):
    world = 'peach'

    def __init__(self, t0, t1, t_left, t_morph):
        super().__init__(t0, t1)
        self.tl, self.tm = t_left - t0, t_morph - t0
        img, anc = card_img(900, 380, 34)
        self.card = BS(img, anc, sig=(0, 6, 12, 20))
        self.lab = T('C A R E E R', F('inter:SemiBold', 32), GREY)
        self.start = T('START', F('inter:SemiBold', 30), GREY, tracking=2)
        self.burn = T('BURNOUT', F('inter:SemiBold', 30), RED, tracking=2)
        self.leave = T('Leave', F('dmsi', 40), (255, 255, 255))
        self.hl = T('H E A L T H', F('inter:SemiBold', 32), GREY)
        self.bpm = {}

    def draw(self, fr, lt, t):
        cx, cy = 540, 700
        k = lt / 0.6
        e = out_quint(k)
        cyy = cy + 160 * (1 - e)
        draw(fr, self.card, cx, cyy, op=in_out(k * 1.6), blur=14 * (1 - e), mb=(0, -160 * 5 * (1 - clamp(k)) ** 4 / FPS))
        if k < 0.35:
            return
        m = in_out_cubic((lt - self.tm) / 0.45)              # morph timeline -> health
        cop = in_out((lt - 0.35) / 0.3)
        if m < 1:
            self.draw_timeline(fr, lt, cyy, cop * (1 - m), -80 * m)
        if m > 0:
            self.draw_health(fr, lt - self.tm, cyy, cop * m, 80 * (1 - m))

    def draw_timeline(self, fr, lt, cy, op, dx):
        x0, x1, y = 160 + dx, 920 + dx, cy + 40
        self.lab.put(fr, x0, cy - 110, 'l', op=op)
        L = Layer((x0 - 40, y - 60, x1 + 40, y + 60))
        L.lines([[(x0, y), (x1, y)]], GREY_L, 8)
        for k in range(8):
            L.circle((x0 + (x1 - x0) * k / 7, y), 7, GREY_L)
        px = self.pin_x(lt, x0, x1)
        L.lines([[(x0, y), (px, y)]], ORANGE, 8)
        if px < x1 - 30:      # the part she should have skipped
            for xx in np.arange(px + 20, x1, 34):
                L.lines([[(xx, y), (min(xx + 16, x1), y)]], (200, 176, 166), 6)
        L.comp(fr, op)
        self.start.put(fr, x0, y + 70, 'l', op=op)
        self.burn.put(fr, x1, y + 70, 'r', op=op)
        # pin
        pk = out_back((lt - 0.45) / 0.35, 2)
        if pk > 0:
            vel = (self.pin_x(lt + 1 / FPS, x0, x1) - px) * 1.2
            P_ = Layer((px - 70, y - 160, px + 70, y + 40))
            P_.circle((px, y), 18 * pk, ORANGE)
            P_.circle((px, y), 7 * pk, (255, 255, 255))
            P_.lines([[(px, y - 18), (px, y - 62)]], ORANGE, 4)
            P_.comp(fr, op)
            sp = Layer((px - 90, y - 140, px + 90, y - 50))
            sp.rrect((px - 78, y - 132, px + 78, y - 62), 35, ORANGE)
            sp.comp(fr, op * clamp(pk))
            self.leave.put(fr, px, y - 82, s=clamp(pk), op=op * clamp(pk), mb=(vel, 0))

    def pin_x(self, lt, x0, x1):
        k = in_out_cubic((lt - self.tl) / 0.7)
        return lerp(x1 - 60, x0 + (x1 - x0) * 0.32, k)

    def draw_health(self, fr, lt, cy, op, dx):
        hx, hy = 260 + dx, cy + 10
        beat = 1 + 0.08 * max(0.0, math.sin(lt * 7.5)) ** 8
        L = Layer((hx - 120, hy - 120, hx + 120, hy + 120))
        tt = np.linspace(0, 2 * math.pi, 120)
        pts = [(hx + 4.6 * beat * 16 * math.sin(a) ** 3,
                hy - 4.6 * beat * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)))
               for a in tt]
        L.fill(pts, (255, 232, 220))
        L.lines([pts], ORANGE, 7, closed=True)
        L.comp(fr, op)
        self.hl.put(fr, 420 + dx, cy - 70, 'l', op=op)
        bpm = int(round(72 * out_cubic(lt / 0.8)))
        if bpm not in self.bpm:
            self.bpm[bpm] = T(f'{bpm} bpm', F('dms', 84), INK2, sig=(0, 4))
        self.bpm[bpm].put(fr, 420 + dx, cy + 10, 'l', op=op)
        # ECG line drawing on
        x0, x1, y = 420 + dx, 900 + dx, cy + 95
        pts = []
        for xx in np.linspace(0, 1, 220):
            ph = (xx * 3) % 1
            v = 0
            if 0.40 < ph < 0.46:
                v = -10 * math.sin((ph - 0.40) / 0.06 * math.pi)
            elif 0.50 < ph < 0.54:
                v = 46 * (ph - 0.50) / 0.04
            elif 0.54 < ph < 0.59:
                v = 46 - 80 * (ph - 0.54) / 0.05
            elif 0.59 < ph < 0.62:
                v = -34 + 34 * (ph - 0.59) / 0.03
            pts.append((x0 + (x1 - x0) * xx, y - v))
        n = int(len(pts) * out_cubic(lt / 1.1))
        if n > 1:
            E = Layer((x0 - 10, y - 70, x1 + 10, y + 60))
            E.lines([pts[:n]], ORANGE, 5)
            E.circle(pts[n - 1], 7, ORANGE)
            E.comp(fr, op)


# ================================================================ G4  pressure gauge (dark)
class Gauge(Scene):
    world = 'dark'

    def __init__(self, t0, t1):
        super().__init__(t0, t1)
        self.cx, self.cy, self.R = 540, 760, 330
        self.lab = T('P R E S S U R E', F('inter:SemiBold', 30), CREAM2, glow=[((255, 120, 40), 8, 0.5)])
        self.nums = {}

    def ang(self, v):
        return math.radians(210 - 240 * v)

    def pt(self, v, r):
        a = self.ang(v)
        return self.cx + r * math.cos(a), self.cy - r * math.sin(a)

    def value(self, lt):
        v = 0.06 + 0.88 * in_out_cubic((lt - 0.2) / 1.3)
        if lt > 1.3:
            v += 0.010 * math.sin(lt * 47) + 0.006 * math.sin(lt * 83)
        return v

    def draw(self, fr, lt, t):
        op, b, dy, s = blur_in(lt, 0.5, 18, 20)
        cx, cy, R = self.cx, self.cy + dy, self.R
        v = self.value(lt)
        box = (cx - R - 90, cy - R - 90, cx + R + 90, cy + R * 0.7 + 90)
        L = Layer(box)
        n = 160
        L.lines([[self.pt(k / n, R) for k in range(n + 1)]], (120, 56, 30), 4)
        L.comp(fr, op)
        hot = clamp((v - 0.7) / 0.22)
        A = Layer(box)
        m = max(int(n * clamp(v)), 1)
        A.lines([[self.pt(k / n, R) for k in range(m + 1)]], mix(ORANGE_L, RED, hot), 10)
        A.comp(fr, op, glow=((255, 100, 40), 28, 1.1 + 0.4 * hot))
        Tk = Layer(box)
        for k in range(41):
            r0 = R - 40 - (30 if k % 5 == 0 else 12)
            Tk.lines([[self.pt(k / 40, R - 40), self.pt(k / 40, r0)]], ORANGE_L, 4 if k % 5 == 0 else 2,
                     cov=255 if k % 5 == 0 else 150)
        Tk.comp(fr, 0.85 * op, glow=((255, 110, 40), 10, 0.5))
        a = self.ang(v)
        Nd = Layer(box)
        tip = (cx + (R - 70) * math.cos(a), cy - (R - 70) * math.sin(a))
        Nd.lines([[(cx - 40 * math.cos(a), cy + 40 * math.sin(a)), tip]], (255, 190, 130), 6)
        Nd.circle((cx, cy), 22, ORANGE_L, th=5)
        Nd.comp(fr, op, glow=((255, 110, 40), 18, 1.0))
        pct = int(round(clamp(v) * 100))
        if pct not in self.nums:
            self.nums[pct] = T(f'{pct}%', F('inter:SemiBold', 110), mix(ORANGE_L, RED, (pct - 70) / 22),
                               glow=GLOW_O, sig=(0, 4, 8, 14))
        self.lab.put(fr, cx, cy + 150, op=op, blur=b)
        self.nums[pct].put(fr, cx, cy + 270, op=op, blur=b)


# ================================================================ G5  racing clock (dark, ref 1 13.4 s)
class Clock(Scene):
    world = 'dark'
    DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']

    def __init__(self, t0, t1):
        super().__init__(t0, t1)
        self.cx, self.cy, self.R = 540, 760, 300
        self.days = [T(d, F('inter:SemiBold', 44), CREAM2, tracking=8, glow=[((255, 120, 40), 10, 0.6)], sig=(0, 6, 12))
                     for d in self.DAYS]

    def draw(self, fr, lt, t):
        op, b, dy, s = blur_in(lt, 0.45, 18, 0)
        cx, cy, R = self.cx, self.cy, self.R
        box = (cx - R - 80, cy - R - 80, cx + R + 80, cy + R + 80)
        Tk = Layer(box)
        for k in range(12):
            a = 2 * math.pi * k / 12
            r0, r1 = R - 54, R - 20
            Tk.lines([[(cx + r0 * math.sin(a), cy - r0 * math.cos(a)), (cx + r1 * math.sin(a), cy - r1 * math.cos(a))]],
                     ORANGE_L, 9)
        Tk.comp(fr, op, glow=((255, 100, 40), 18, 1.0))
        # white arc sweeping round (ref 1)
        sw = (lt * 1.6) % 1.0
        Ar = Layer(box)
        a0 = 2 * math.pi * sw
        Ar.lines([[(cx + (R + 34) * math.sin(a0 + u), cy - (R + 34) * math.cos(a0 + u))
                   for u in np.linspace(0, 2.2, 60)]], (255, 236, 220), 4)
        Ar.comp(fr, op * 0.9, glow=((255, 200, 160), 12, 0.6))
        tr = 0.9 * lt + 1.6 * lt * lt
        Hd = Layer(box)
        for j in range(7, -1, -1):
            a = 2 * math.pi * (tr - j * 0.012 * (1 + 3 * lt))
            Hd.lines([[(cx, cy), (cx + (R - 80) * math.sin(a), cy - (R - 80) * math.cos(a))]], ORANGE_L, 7,
                     cov=int(255 * (1 - j / 8) ** 2))
        a = 2 * math.pi * (tr / 12 + 0.3)
        Hd.lines([[(cx, cy), (cx + (R - 150) * math.sin(a), cy - (R - 150) * math.cos(a))]], ORANGE_L, 11)
        Hd.circle((cx, cy), 14, ORANGE_L)
        Hd.comp(fr, op, glow=((255, 100, 40), 20, 1.1))
        f = 1.8 * lt + 2.8 * lt * lt
        di, fr_ = int(f), f - int(f)
        k = out_cubic(fr_ / 0.45)
        py = cy - R - 120
        if di == 0 or k >= 1:
            self.days[di % 7].put(fr, cx, py, op=op, blur=b)
        else:
            self.days[(di - 1) % 7].put(fr, cx, py - 30 * k, op=op * (1 - k), blur=8 * k)
            self.days[di % 7].put(fr, cx, py + 30 * (1 - k), op=op * k, blur=8 * (1 - k))


# ================================================================ G6  great job (ref 2 profile card)
def star_pts(cx, cy, r, ri=0.45):
    return [(cx + (r if k % 2 == 0 else r * ri) * math.sin(math.pi * k / 5),
             cy - (r if k % 2 == 0 else r * ri) * math.cos(math.pi * k / 5)) for k in range(10)]


class GreatJob(Scene):
    world = 'peach'

    def __init__(self, t0, t1):
        super().__init__(t0, t1)

        def fn(d, img, ox, oy, S):
            d.ellipse((ox + 50 * S, oy + 46 * S, ox + 150 * S, oy + 146 * S), fill=ORANGE + (255,))
            ctext(d, (ox + 100 * S, oy + 98 * S), 'A', F('dms', 56 * S), (255, 255, 255))
            d.text((ox + 176 * S, oy + 92 * S), 'Anna', font=F('dms', 52 * S), fill=INK2 + (255,), anchor='ls')
            d.text((ox + 178 * S, oy + 130 * S), 'Performance review', font=F('inter:Regular', 26 * S),
                   fill=GREY + (255,), anchor='ls')
        img, anc = card_img(800, 460, 34, fn=fn)
        self.card = BS(img, anc, sig=(0, 6, 12, 20))
        self.pill = T('Great job', F('dmsi', 40), (255, 255, 255))

    def draw(self, fr, lt, t):
        cx, cy = 540, 700
        k = lt / 0.6
        e = out_quint(k)
        yy = cy + 150 * (1 - e)
        draw(fr, self.card, cx, yy, op=in_out(k * 1.6), blur=14 * (1 - e), s=0.94 + 0.06 * e)
        x0, y0 = cx - 400, yy - 230
        S_ = Layer((x0, y0 + 160, x0 + 800, y0 + 290))
        for i in range(5):
            pk = out_back((lt - 0.35 - 0.11 * i) / 0.3, 2.2)
            if pk > 0:
                S_.fill(star_pts(x0 + 110 + 118 * i, y0 + 222, 40 * pk), ORANGE)
        S_.comp(fr)
        # rising chart
        n = out_cubic((lt - 0.5) / 0.9)
        if n > 0:
            xs = np.linspace(x0 + 70, x0 + 730, 60)
            ys = [y0 + 420 - 90 * (u ** 1.6) - 10 * math.sin(u * 9) for u in np.linspace(0, 1, 60)]
            m = max(int(60 * n), 2)
            C = Layer((x0 + 40, y0 + 290, x0 + 760, y0 + 450))
            C.fill(list(zip(xs[:m], ys[:m])) + [(xs[m - 1], y0 + 430), (xs[0], y0 + 430)], (255, 228, 210))
            C.lines([list(zip(xs[:m], ys[:m]))], ORANGE, 5)
            C.circle((xs[m - 1], ys[m - 1]), 9, ORANGE)
            C.comp(fr)
        pk = out_back((lt - 0.95) / 0.35, 1.8)
        if pk > 0:
            P_ = Layer((x0 + 480, y0 + 50, x0 + 780, y0 + 150))
            P_.rrect((x0 + 520, y0 + 66, x0 + 520 + 230 * pk, y0 + 134), 34, ORANGE)
            P_.comp(fr)
            self.pill.put(fr, x0 + 635, y0 + 113, op=clamp(pk), s=clamp(pk))


# ================================================================ G7  holiday calendar (ref 2 card)
class Calendar(Scene):
    world = 'peach'

    def __init__(self, t0, t1, cue_break, cue_longer, cue_holiday):
        super().__init__(t0, t1)
        self.cb, self.cl, self.ch = cue_break - t0, cue_longer - t0, cue_holiday - t0
        self.box = (120, 340, 960, 1060)
        img, anc = card_img(840, 720, 36)
        self.card = BS(img, anc, sig=(0, 6, 12, 20))
        self.title = T('August', F('dms', 60), INK2, sig=(0,))
        self.wd = [T(c, F('inter:Medium', 26), GREY, sig=(0,)) for c in 'MTWTFSS']
        self.nc = [T(str(d), F('inter:Medium', 36), INK2, sig=(0,)) for d in range(1, 32)]
        self.nw = [T(str(d), F('inter:SemiBold', 36), (255, 255, 255), sig=(0,)) for d in range(1, 32)]
        self.pill = T('Out of office · 2 weeks', F('dmsi', 34), (255, 255, 255), sig=(0,))
        self.offset, self.hol = 5, (10, 23)
        self.cw, self.rh = 104, 86
        self.gx = 540 - 3.5 * self.cw

    def cell(self, d, dy):
        i = d - 1 + self.offset
        return self.gx + (i % 7 + 0.5) * self.cw, 590 + (i // 7) * self.rh + dy

    def draw(self, fr, lt, t):
        k = lt / 0.6
        e = out_quint(k)
        dy = 150 * (1 - e)
        op = in_out(k * 1.6)
        draw(fr, self.card, 540, 700 + dy, op=op, blur=14 * (1 - e))
        if k < 0.3:
            return
        op = in_out((lt - 0.18) / 0.3)
        self.title.put(fr, 180, 440 + dy, 'l', op=op)
        for i, tx in enumerate(self.wd):
            tx.put(fr, self.gx + (i + 0.5) * self.cw, 520 + dy, op=op)
        lit = 5 * out_cubic((lt - self.cb) / 0.7) + 9 * out_quint((lt - self.cl) / 0.55)
        d0, d1 = self.hol
        Hl = Layer((120, 340 + dy, 960, 1060 + dy))
        on = set()
        if lit > 0:
            end, d = d0 + lit, d0
            while d <= d1 and d < end:
                i = d - 1 + self.offset
                re = min(d1, d + (6 - i % 7))
                ft = min(re + 1, end)
                cx, cy = self.cell(d, dy)
                xa = cx - self.cw / 2 + 6
                xb = cx - self.cw / 2 + (ft - d) * self.cw - 6
                if xb > xa + 4:
                    Hl.rrect((xa, cy - 34, xb, cy + 34), 34, ORANGE)
                for q in range(d, re + 1):
                    if q + 0.6 <= end:
                        on.add(q)
                d = re + 1
        Hl.comp(fr, op)
        for d in range(1, 32):
            cx, cy = self.cell(d, dy)
            (self.nw if d in on else self.nc)[d - 1].put(fr, cx, cy + 13, op=op)
        pk = out_back((lt - self.ch) / 0.4, 1.6)
        if pk > 0:
            w = self.pill.w + 60
            cx, cy = 540, 1060 + dy + 10
            P_ = Layer((cx - w / 2 - 10, cy - 50, cx + w / 2 + 10, cy + 50))
            P_.rrect((cx - w / 2 * pk, cy - 38 * pk, cx + w / 2 * pk, cy + 38 * pk), 38, ORANGE)
            P_.comp(fr)
            self.pill.put(fr, cx, cy + 12, op=clamp(pk))


# ================================================================ G8  value is self-worth (calm frame)
class SelfWorth(Scene):
    world = 'peach'
    push = 0.06

    def __init__(self, t0, t1, hero_t):
        super().__init__(t0, t1)
        self.ht = hero_t - t0
        rng = np.random.default_rng(5)
        self.bok = [(rng.uniform(0, W), rng.uniform(200, 1700), rng.uniform(30, 90), rng.uniform(0, 6.28))
                    for _ in range(14)]

    def draw(self, fr, lt, t):
        B = Layer((0, 0, W, H))
        for x, y, r, ph in self.bok:
            B.circle((x + 20 * math.sin(lt * 0.6 + ph), y - 30 * lt), r, (255, 255, 255), cov=110)
        sm = B
        sm.m = cv2.GaussianBlur(sm.m, (0, 0), 14)
        sm.comp(fr, 0.6)
        k = out_cubic((lt - self.ht - 0.25) / 0.6)
        if k > 0:
            U = Layer((140, 1060, 940, 1110))
            U.lines([[(540 - 330 * k, 1082), (540 + 330 * k, 1082)]], ORANGE, 5)
            U.comp(fr)


# ================================================================ G9  health / mental / physical cards (ref 2 grid)
def icon_heart(d, cx, cy, r, S, col):
    pts = [(cx + r * 16 * math.sin(a) ** 3 / 16,
            cy - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
           for a in np.linspace(0, 2 * math.pi, 90)]
    d.line(pts + [pts[0]], fill=col + (255,), width=6 * S, joint='curve')


def icon_mind(d, cx, cy, r, S, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=6 * S)
    d.ellipse((cx - r * 0.42 - 6 * S, cy - r * 0.25 - 6 * S, cx - r * 0.42 + 6 * S, cy - r * 0.25 + 6 * S),
              fill=col + (255,))
    d.ellipse((cx + r * 0.42 - 6 * S, cy - r * 0.25 - 6 * S, cx + r * 0.42 + 6 * S, cy - r * 0.25 + 6 * S),
              fill=col + (255,))
    d.arc((cx - r * 0.5, cy - r * 0.35, cx + r * 0.5, cy + r * 0.55), 20, 160, fill=col + (255,), width=6 * S)


def icon_dumbbell(d, cx, cy, r, S, col):
    d.line([(cx - r * 0.6, cy), (cx + r * 0.6, cy)], fill=col + (255,), width=8 * S)
    for sx in (-1, 1):
        d.rounded_rectangle((cx + sx * r * 0.6 - 12 * S, cy - r * 0.55, cx + sx * r * 0.6 + 12 * S, cy + r * 0.55),
                            6 * S, fill=col + (255,))
        d.rounded_rectangle((cx + sx * r * 0.95 - 9 * S, cy - r * 0.35, cx + sx * r * 0.95 + 9 * S, cy + r * 0.35),
                            5 * S, fill=col + (255,))


class WellBeing(Scene):
    world = 'peach'
    LAB = [('Health', None, icon_heart), ('Mental', 'well-being', icon_mind), ('Physical', 'well-being', icon_dumbbell)]

    def __init__(self, t0, t1, cues):
        super().__init__(t0, t1)
        self.cues = cues
        self.cards = []
        for l1, l2, ic in self.LAB:
            def fn(d, img, ox, oy, S, l1=l1, l2=l2, ic=ic):
                ic(d, ox + 150 * S, oy + 130 * S, 62 * S, S, ORANGE)
                d.text((ox + 150 * S, oy + 270 * S), l1, font=F('dms', 46 * S), fill=INK2 + (255,), anchor='ms')
                if l2:
                    d.text((ox + 150 * S, oy + 316 * S), l2, font=F('dmsi', 38 * S), fill=ORANGE + (255,),
                           anchor='ms')
            img, anc = card_img(300, 370, 32, fn=fn)
            self.cards.append(BS(img, anc, sig=(0, 5, 10, 16)))

    def draw(self, fr, lt, t):
        pull = in_out_cubic((t - (self.cues[-1] + 0.75)) / 0.6)
        for i, c in enumerate(self.cards):
            k = (t - self.cues[i] + 0.12) / 0.55
            if k <= 0:
                continue
            e = out_quint(k)
            x = 190 + 350 * i
            y = 860 + 170 * (1 - e)
            s = (0.9 + 0.1 * e) * (1 - 0.08 * pull)
            x = 540 + (x - 540) * (1 - 0.08 * pull)
            vel = (0, -170 * 5 * (1 - clamp(k)) ** 4 / FPS)
            draw(fr, c, x, y, s=s, op=in_out(k * 1.8), blur=12 * (1 - e), mb=vel)


# ================================================================ G10 corporate / HIGH (ref 3 heavy type on white)
class Corporate(Scene):
    world = 'white'
    push = 0.04

    def __init__(self, t0, t1, words):
        super().__init__(t0, t1)
        self.words = words   # dict: name -> time
        self.small = {k: T(k, F('inter:Medium', 50), GREY) for k in ('who work in the', 'the pressure is')}
        self.corp = self.heavy('Corporate', 200, (96, 42, 18), (214, 92, 30))
        self.high = self.heavy('HIGH', 330, (214, 84, 24), (240, 120, 40))

    @staticmethod
    def heavy(txt, size, c0, c1):
        fnt = F('inter:Black', size)
        img, anc, tw = text_img(txt, fnt, (255, 255, 255))
        a = np.asarray(img).copy()
        h = a.shape[0]
        g = np.linspace(0, 1, h)[:, None]
        for ch in range(3):
            a[..., ch] = (c0[ch] * (1 - g) + c1[ch] * g).astype(np.uint8)
        t = T.__new__(T)
        t.w = tw
        t.bs = BS(Image.fromarray(a, 'RGBA'), anc, sig=(0, 6, 12))
        return t

    def slide(self, t, ta, frm):
        k = (t - ta) / 0.45
        e = out_quint(k)
        x = lerp(frm, 0, e)
        v = (0 - frm) * 5 * (1 - clamp(k)) ** 4 / FPS
        return k, x, v

    def draw(self, fr, lt, t):
        ta = self.words['who']
        op, b, dy, s = blur_in(t - ta + 0.1, 0.5, 14, 12)
        self.small['who work in the'].put(fr, 540, 620 + dy, op=op, blur=b)
        k, x, v = self.slide(t, self.words['corporate'] - 0.2, 1100)
        if k > 0:
            self.corp.put(fr, 540 + x, 840, op=clamp(k * 3), mb=(v, 0))
        op, b, dy, s = blur_in(t - self.words['pressure'] + 0.1, 0.5, 14, 12)
        self.small['the pressure is'].put(fr, 540, 1010 + dy, op=op, blur=b)
        k, x, v = self.slide(t, self.words['high'] - 0.15, -1100)
        if k > 0:
            self.high.put(fr, 540 + x, 1330, op=clamp(k * 3), mb=(v, 0))
            # thin arc lines (ref 3)
            n = out_cubic(k * 0.8)
            A = Layer((0, 1350, W, 1700))
            pts = [(xx, 1560 - 120 * math.sin(xx / W * math.pi) * 0.6 - 30 * (xx / W)) for xx in np.linspace(0, W, 80)]
            A.lines([pts[:max(int(80 * n), 2)]], (214, 92, 30), 3)
            A.comp(fr, 0.9)


# ================================================================ G11 phone: stop / switch off / disconnect
class Phone(Scene):
    world = 'peach'
    NOTES = [('Mail', 'Q3 numbers needed tonight', ORANGE, 'M'), ('Calendar', 'Board prep in 5 min', (189, 128, 98), 'C'),
             ('Messages', 'Quick call? Now?', (110, 150, 104), 'M'), ('Mail', 'Re: Re: Re: urgent', ORANGE, 'M')]

    def __init__(self, t0, t1, cue_stop, cue_off, cue_disc):
        super().__init__(t0, t1)
        self.cs, self.co, self.cd = cue_stop - t0, cue_off - t0, cue_disc - t0
        w, h = 500, 1010
        S = 2
        img = Image.new('RGBA', ((w + 200) * S, (h + 200) * S), (0, 0, 0, 0))
        m = Image.new('L', img.size)
        ImageDraw.Draw(m).rounded_rectangle((110 * S, 130 * S, (110 + w) * S, (130 + h) * S), 76 * S, fill=110)
        sl = Image.new('RGBA', img.size, WARM_SH + (0,))
        sl.putalpha(m.filter(ImageFilter.GaussianBlur(30 * S)))
        img.alpha_composite(sl)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((100 * S, 100 * S, (100 + w) * S, (100 + h) * S), 76 * S, fill=(22, 20, 22, 255),
                            outline=(120, 110, 104, 255), width=4 * S)
        scr = (116 * S, 116 * S, (84 + w) * S, (84 + h) * S)
        g = Image.new('RGBA', (scr[2] - scr[0], scr[3] - scr[1]))
        gy = np.linspace(0, 1, g.height)[:, None]
        arr = np.zeros((g.height, g.width, 4), np.uint8)
        top, bot = np.array([255, 226, 204]), np.array([255, 244, 236])
        arr[..., :3] = (top * (1 - gy) + bot * gy)[:, None, :].repeat(g.width, 1).reshape(g.height, g.width, 3)
        arr[..., 3] = 255
        g = Image.fromarray(arr, 'RGBA')
        mk = Image.new('L', g.size)
        ImageDraw.Draw(mk).rounded_rectangle((0, 0, g.width - 1, g.height - 1), 62 * S, fill=255)
        img.paste(g, scr[:2], mk)
        d.rounded_rectangle(((100 + w / 2 - 62) * S, 134 * S, (100 + w / 2 + 62) * S, 170 * S), 18 * S,
                            fill=(0, 0, 0, 255))
        img = img.resize((w + 200, h + 200), Image.LANCZOS)
        self.phone = BS(img, (100 + w / 2, 100 + h / 2), sig=(0, 8))
        self.ox, self.oy = 540 - w / 2, 640 - h / 2          # screen-space origin of phone body
        self.time = T('18:47', F('inter:SemiBold', 30), INK2, sig=(0,))
        self.dnd = T('Do Not Disturb', F('inter:SemiBold', 30), INK2, sig=(0,))
        self.notes = []
        for app, body, col, letter in self.NOTES:
            def fn(d, img, ox, oy, S, app=app, body=body, col=col, letter=letter):
                d.rounded_rectangle((ox + 18 * S, oy + 22 * S, ox + 76 * S, oy + 80 * S), 15 * S, fill=col + (255,))
                ctext(d, (ox + 47 * S, oy + 51 * S), letter, F('inter:Bold', 30 * S), (255, 255, 255))
                d.text((ox + 94 * S, oy + 46 * S), app, font=F('inter:SemiBold', 26 * S), fill=INK2 + (255,),
                       anchor='ls')
                d.text((ox + 412 * S, oy + 46 * S), 'now', font=F('inter:Regular', 22 * S), fill=GREY + (255,),
                       anchor='rs')
                d.text((ox + 94 * S, oy + 82 * S), body, font=F('inter:Regular', 25 * S), fill=(70, 56, 50, 255),
                       anchor='ls')
            img, anc = card_img(432, 104, 24, border=(240, 222, 210), shadow=(WARM_SH, 12, 0.2, 6), fn=fn)
            self.notes.append(BS(img, anc, sig=(0, 6)))
        self.sil = T('Notifications silenced', F('inter:Medium', 30), GREY, sig=(0, 6))
        self.disc = T('Disconnected', F('dmsi', 70), ORANGE, sig=(0, 6, 12))

    def draw(self, fr, lt, t):
        k = lt / 0.55
        e = out_quint(k)
        rot = -14 * (1 - e)
        yoff = 700 * (1 - e)
        vel = (0, -700 * 5 * (1 - clamp(k)) ** 4 / FPS)
        draw(fr, self.phone, 540, 640 + yoff, rot=rot, mb=vel)
        if k < 0.6:
            return
        on = out_cubic((lt - self.co) / 0.25)
        disc = out_cubic((lt - self.cd) / 0.3)
        ox, oy = self.ox, self.oy + yoff
        self.time.put(fr, ox + 70, oy + 72, 'l')
        # status bar: signal | wifi | battery, laid out with clear gaps (no overlap)
        ic = Layer((ox + 326, oy + 46, ox + 466, oy + 92))
        sc = mix(INK2, (190, 176, 168), disc)
        for q in range(4):                                     # signal bars  x 336..365
            hh = 7 + 5 * q
            ic.rrect((ox + 336 + 8 * q, oy + 79 - hh, ox + 341 + 8 * q, oy + 79), 1.5, sc)
        for r in (7, 13, 19):                                  # wifi         x 381..407
            ic.lines([[(ox + 394 + r * math.cos(a), oy + 79 - r * math.sin(a))
                       for a in np.linspace(math.radians(48), math.radians(132), 12)]], sc, 3)
        ic.circle((ox + 394, oy + 78), 2.5, sc)
        ic.rrect((ox + 418, oy + 61, ox + 452, oy + 79), 5, sc, th=2)   # battery x 418..456
        ic.rrect((ox + 421, oy + 64, ox + 444, oy + 76), 2, sc)
        ic.rrect((ox + 453, oy + 66, ox + 456, oy + 74), 1, sc)
        if disc > 0:
            ic.lines([[(ox + 330, oy + 86), (ox + 330 + 84 * disc, oy + 86 - 32 * disc)]], RED, 4)
        ic.comp(fr)
        py = oy + 160
        D = Layer((ox + 30, py - 48, ox + 470, py + 48))
        D.rrect((ox + 40, py - 40, ox + 460, py + 40), 40, (255, 255, 255), cov=235)
        D.circle((ox + 88, py), 17, mix((190, 176, 168), ORANGE, on))
        D.circle((ox + 98, py - 7), 15, (255, 255, 255))
        D.rrect((ox + 360, py - 22, ox + 444, py + 22), 22, mix((214, 204, 198), ORANGE, on))
        D.circle((ox + 382 + 40 * on, py), 18, (255, 255, 255))
        D.comp(fr)
        self.dnd.put(fr, ox + 124, py + 11, 'l')
        for i, n in enumerate(self.notes):
            ti = lt - (0.35 + 0.16 * i)
            if ti <= 0:
                continue
            pe = out_back(ti / 0.35, 1.2)
            out_k = out_cubic((lt - self.co - 0.05 * (len(self.notes) - 1 - i)) / 0.32)
            shake = 0.0
            if 0 < lt - self.cs < 0.5:
                shake = 6 * math.sin((lt - self.cs) * 70) * (1 - (lt - self.cs) / 0.5)
            nx = 540 + shake + out_k * 560
            ny = oy + 290 + 122 * i - (1 - pe) * 50
            nop = clamp(ti / 0.15) * (1 - out_k)
            draw(fr, n, nx, ny, op=nop, mb=(out_k * 60 * (1 - out_k) * 4, 0))
        if on > 0:
            mk = out_back((lt - self.co - 0.15) / 0.45, 1.4)
            if mk > 0:
                cy = oy + 560
                Mn = Layer((ox + 140, cy - 120, ox + 360, cy + 120))
                Mn.circle((540, cy), 76 * mk, ORANGE)
                Mn.circle((540 + 32 * mk, cy - 28 * mk), 68 * mk, (255, 236, 224))
                Mn.comp(fr, glow=((255, 140, 70), 26, 0.5))
                k2 = clamp((lt - self.co - 0.3) / 0.25) * (1 - disc)
                self.sil.put(fr, 540, cy + 170, op=k2)
                self.disc.put(fr, 540, cy + 190, op=disc, blur=10 * (1 - disc))


# ================================================================ face-shot overlays (ref 2 UI on the face)
class BatteryUI:
    def __init__(self, t0, t1, d0, d1):
        self.t0, self.t1, self.d0, self.d1 = t0, t1, d0, d1
        img, anc = card_img(420, 118, 59, shadow=(WARM_SH, 18, 0.25, 8))
        self.card = BS(img, anc, sig=(0, 8, 16))
        self.lab = T('Energy', F('inter:Medium', 26), GREY, sig=(0,))
        self.nums = {}

    def draw(self, fr, t):
        if not (self.t0 <= t < self.t1):
            return
        lt = t - self.t0
        op, b, dy, s = blur_in(lt, 0.45, 16, 16)
        op *= in_out((self.t1 - t) / 0.3)
        cx, cy = 290, 150 + dy
        draw(fr, self.card, cx, cy, op=op, blur=b)
        lv = 1 - 0.96 * in_out_cubic((t - self.d0) / (self.d1 - self.d0))
        col = mix(ORANGE, RED, (0.5 - lv) / 0.4)
        L = Layer((cx - 200, cy - 50, cx + 60, cy + 50))
        x0, y0 = cx - 170, cy - 28
        L.rrect((x0, y0, x0 + 150, y0 + 56), 12, INK2, th=4)
        L.rrect((x0 + 154, cy - 10, x0 + 164, cy + 10), 3, INK2)
        fw = 134 * lv
        blink = 1.0 if t < self.d1 else 0.55 + 0.45 * math.cos((t - self.d1) * 18)
        if fw > 2:
            L.rrect((x0 + 8, y0 + 8, x0 + 8 + fw, y0 + 48), 6, col, cov=int(255 * blink))
        L.comp(fr, op)
        pct = int(round(lv * 100))
        if pct not in self.nums:
            self.nums[pct] = T(f'{pct}%', F('inter:SemiBold', 46), mix(INK2, RED, (40 - pct) / 30), sig=(0,))
        self.lab.put(fr, cx + 30, cy - 8, 'l', op=op)
        self.nums[pct].put(fr, cx + 30, cy + 36, 'l', op=op)


class Brackets:
    """Camera-viewfinder corners that snap round the face (ref 2, 'yourself')."""

    def __init__(self, t0, t1, box):
        self.t0, self.t1, self.box = t0, t1, box

    def draw(self, fr, t):
        if not (self.t0 <= t < self.t1):
            return
        lt = t - self.t0
        e = out_back(lt / 0.35, 1.2)
        op = in_out(lt / 0.2) * in_out((self.t1 - t) / 0.25)
        x0, y0, x1, y1 = self.box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        s = 1.25 - 0.25 * e
        x0, x1 = cx + (x0 - cx) * s, cx + (x1 - cx) * s
        y0, y1 = cy + (y0 - cy) * s, cy + (y1 - cy) * s
        L = Layer((x0 - 10, y0 - 10, x1 + 10, y1 + 10))
        c = 64
        for (ax, ay, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            L.lines([[(ax, ay + sy * c), (ax, ay), (ax + sx * c, ay)]], (255, 255, 255), 5)
        L.comp(fr, op)


# ================================================================ transitions
def _zoom(img, z, cy=900):
    if abs(z - 1) < 1e-4:
        return img
    M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _blur(img, sigma):
    if sigma < 0.5:
        return img
    sm = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), sigma / 4)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)


def flash(img, k):
    """White flash / overexposure + push + defocus (refs 2 & 3)."""
    k2 = in_out(k) ** 1.5
    img = _zoom(img, 1 + 0.08 * k2)
    img = img * (1 - k2) + _blur(img, 16) * k2
    return img + (np.array([255, 246, 236], np.float32) - img) * (0.95 * k2)


def slide(img, k, direction, axis):
    """Push / whip: axis 0 = horizontal, 1 = vertical; direction -1 leaving, +1 arriving."""
    k2 = in_out(k) ** 1.6
    off = direction * (W if axis == 0 else H) * 0.45 * k2
    M = np.float32([[1, 0, off if axis == 0 else 0], [0, 1, off if axis == 1 else 0]])
    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ln = int(2 + 160 * k2)
    if ln > 2:
        img = cv2.blur(img, (ln, 1) if axis == 0 else (1, ln))
    return img


# ================================================================ G2b brand carousel (3D ring, one turn per name)
def draw_persp(frame, arr, dst, op):
    """Warp the whole premultiplied sprite arr onto the screen quad dst (TL, TR, BR, BL)."""
    if op <= 0.003:
        return
    h, w = arr.shape[:2]
    dst = np.asarray(dst, np.float32)
    x0, y0 = max(int(math.floor(dst[:, 0].min())) - 1, 0), max(int(math.floor(dst[:, 1].min())) - 1, 0)
    x1, y1 = min(int(math.ceil(dst[:, 0].max())) + 1, W), min(int(math.ceil(dst[:, 1].max())) + 1, H)
    if x1 <= x0 or y1 <= y0:
        return
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    Hm = cv2.getPerspectiveTransform(src, dst - np.float32([x0, y0]))
    out = cv2.warpPerspective(arr, Hm, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = out * op
    reg = frame[y0:y1, x0:x1]
    reg *= 1 - a[..., 3:4]
    reg += a[..., :3] * 255


class BrandCarousel(Scene):
    """Six brand blocks on a rotating 3D ring. Each block is a solid slab (front face, thick
    shaded sides, plain back) with a moving gloss and a floor reflection. The ring spins in,
    idles, then turns one step on every brand name so that brand lands at the front."""
    world = 'peach'
    push = 0.03
    CX, CY, R, D, TILT = 540, 800, 470, 1900.0, math.radians(12)
    K, REST, THICK, LAYERS, TH = 0.9, 0.93, 46.0, 12, 270

    def __init__(self, t0, t1, fly0, names):
        super().__init__(t0, t1)
        self.fly0, self.names = fly0, names
        self.face, self.back, self.refl, self.side, self.uv = [], [], [], [], []
        for n, c, st in BRANDS:
            img, anc = brand_tile(n, c, st, shadow=None, raw=True)
            self.face.append(BS(img, anc, sig=(0, 4, 8, 13, 20)))
            bimg, _ = brand_tile(n, c, 'back', shadow=None, raw=True)
            self.back.append(BS(bimg, anc, sig=(0, 4, 8, 13, 20)))
            f = img.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(2))
            a = np.asarray(f).copy()
            hh = a.shape[0]
            top = (hh - self.TH) / 2
            g = np.clip(1 - (np.arange(hh) - top) / (0.55 * self.TH), 0, 1) ** 1.6
            a[..., 3] = (a[..., 3] * g[:, None]).astype(np.uint8)
            self.refl.append(BS(Image.fromarray(a, 'RGBA'), anc, sig=(0,)))
            self.side.append(np.array(c, np.float32) / 255)
            hh, ww = self.face[-1].lv[0].shape[:2]
            v, u = np.mgrid[0:hh, 0:ww].astype(np.float32)
            self.uv.append(u / ww + 0.35 * v / hh)
        self.idx = [T(f'0{i + 1}  /  06', F('inter:ExtraBold', 66), ORANGE, tracking=4, sig=(0, 4, 8, 12))
                    for i in range(6)]
        sh = Image.new('L', (1300, 400))
        ImageDraw.Draw(sh).ellipse((150, 150, 1150, 250), fill=150)
        sl = Image.new('RGBA', sh.size, WARM_SH + (0,))
        sl.putalpha(sh.filter(ImageFilter.GaussianBlur(36)))
        self.shadow = BS(sl, (650, 200), sig=(0,))
        self.settle = fly0 + 1.2

    def rot(self, t):
        """Ring angle in degrees; brand i is at the front when rot == 60 i."""
        if t < self.settle:
            k = clamp((t - self.fly0) / (self.settle - self.fly0))
            return -40 - 470 * (1 - out_cubic(k))
        a = -40 + 10 * (t - self.settle)
        for i, tw in enumerate(self.names):
            ts = tw - 0.22
            if t < ts:
                return a
            k = in_out_cubic((t - ts) / 0.55)
            a = lerp(a, 60 * i, k)
            if k < 1:
                return a
            a = 60 * i + 6 * (t - ts - 0.55)
        return a

    def front(self, t):
        best, w = -1, 0.0
        for i, tw in enumerate(self.names):
            if t >= tw - 0.05:
                best = i
        if best >= 0:
            w = out_cubic((t - self.names[best] + 0.05) / 0.35)
        return best, w

    def project(self, th, lx, ly, n, ring_s, lift):
        """Local tile point (lx, ly) offset n along the tile normal -> screen (x, y, scale)."""
        th_r = math.radians(th)
        lx, ly, n, ring_s = lx * self.K, ly * self.K, n * self.K, ring_s * self.REST
        X = (self.R * math.sin(th_r) + lx * math.cos(th_r) + n * math.sin(th_r)) * ring_s
        Y = ly * ring_s
        Z = (self.R * math.cos(th_r) - lx * math.sin(th_r) + n * math.cos(th_r)) * ring_s
        Y2 = Y * math.cos(self.TILT) + Z * math.sin(self.TILT)
        Z2 = -Y * math.sin(self.TILT) + Z * math.cos(self.TILT)
        s = self.D / (self.D - Z2)
        return self.CX + X * s, self.CY + lift + Y2 * s, s

    def quad(self, arr, ax, ay, th, n, ring_s, lift, flip=None):
        h, w = arr.shape[:2]
        pts = []
        for u, v in ((0, 0), (w, 0), (w, h), (0, h)):
            ly = (v - ay) if flip is None else (v + flip)
            pts.append(self.project(th, u - ax, ly, n, ring_s, lift)[:2])
        return np.float32(pts)

    @staticmethod
    def _warp(arr, q, x0, y0, wR, hR):
        h, w = arr.shape[:2]
        Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q - np.float32([x0, y0]))
        return cv2.warpPerspective(arr, Hm, (wR, hR), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

    def draw(self, fr, lt, t):
        if t < self.fly0:
            return
        k = clamp((t - self.fly0) / 0.9)
        e = out_cubic(k)
        ring_s, lift, gop = 0.7 + 0.3 * e, 320 * (1 - e), in_out(k * 1.6)
        rot, rot1 = self.rot(t), self.rot(t + 0.5 / FPS)
        draw(fr, self.shadow, self.CX, self.CY + 250 + lift, s=ring_s, op=gop * 0.55)
        fi, fw = self.front(t)
        order = sorted((math.cos(math.radians(rot - 60 * i)), i) for i in range(6))
        hd = self.THICK / 2
        # floor reflections of the front half (drawn first, under everything)
        for z, i in order:
            if z <= 0.2:
                continue
            th = rot - 60 * i
            bs = self.refl[i]
            arr = bs.lv[0]
            h = arr.shape[0]
            q = self.quad(arr, bs.ax, bs.ay, th, hd, ring_s, lift, flip=self.TH - h / 2 + 2 * hd * 0)
            draw_persp(fr, arr, q, gop * 0.32 * (z - 0.2) / 0.8)
        for z, i in order:
            th = rot - 60 * i
            zn = (z + 1) / 2
            hl = 1.0 if i == fi else 0.0
            blur = (1 - zn) * 14 * (1 - 0.5 * hl * fw)
            # which face looks at the camera?
            sp = self.project(th, 0, 0, hd, ring_s, lift)[2]
            sm = self.project(th, 0, 0, -hd, ring_s, lift)[2]
            near = hd if sp >= sm else -hd
            bs = (self.face if near > 0 else self.back)[i]
            arr = bs.get(blur).copy()
            # light: darker when turned away, plus a gloss band that sweeps as the ring turns
            arr[..., :3] *= 0.70 + 0.30 * max(z, 0.0)
            if near > 0:
                u0 = 0.65 - 1.2 * math.sin(math.radians(th))
                band = np.exp(-((self.uv[i] - u0) ** 2) / 0.010) * (0.22 * max(z, 0.0))
                arr[..., :3] += band[..., None] * arr[..., 3:4]
            alpha = bs.get(blur)[..., 3]
            qn = self.quad(arr, bs.ax, bs.ay, th, near, ring_s, lift)
            qf = self.quad(arr, bs.ax, bs.ay, th, -near, ring_s, lift)
            # screen-space motion of the block
            x0s = self.project(th, 0, 0, 0, ring_s, lift)[0]
            vx = self.project(rot1 - 60 * i, 0, 0, 0, ring_s, lift)[0] - x0s
            m = int(abs(vx) / 2) + 6
            allq = np.vstack([qn, qf])
            x0 = max(int(allq[:, 0].min()) - m, 0)
            y0 = max(int(allq[:, 1].min()) - 4, 0)
            x1 = min(int(allq[:, 0].max()) + m, W)
            y1 = min(int(allq[:, 1].max()) + 4, H)
            if x1 <= x0 or y1 <= y0:
                continue
            wR, hR = x1 - x0, y1 - y0
            buf = np.zeros((hR, wR, 4), np.float32)
            col = self.side[i]
            for L in range(self.LAYERS):          # extruded sides, far face -> near face
                f = L / self.LAYERS
                q = qf + (qn - qf) * f
                a = self._warp(alpha, q, x0, y0, wR, hR)[..., None]
                c = col * (0.42 + 0.22 * f) * (0.75 + 0.25 * zn)
                buf[..., :3] = buf[..., :3] * (1 - a) + c * a
                buf[..., 3:] = buf[..., 3:] * (1 - a) + a
            fa = self._warp(arr, qn, x0, y0, wR, hR)
            buf *= 1 - fa[..., 3:4]
            buf += fa
            if abs(vx) > 2:
                buf, p = motion_blur(buf, vx, 0)
                if p:
                    buf = buf[p:-p, p:-p]
            op = gop * (0.55 + 0.45 * zn) if zn < 0.5 else gop
            reg = fr[y0:y1, x0:x1]
            a = buf[..., 3:4] * op
            reg *= 1 - a
            reg += buf[..., :3] * 255 * op
        if fi >= 0:
            for j in (fi - 1, fi):
                if j < 0:
                    continue
                w_ = fw if j == fi else 1 - fw
                if w_ > 0.01:
                    self.idx[j].put(fr, self.CX, self.CY - 340 - 26 * ((1 - w_) if j == fi else -(1 - w_)),
                                    op=w_, blur=8 * (1 - w_))


# ================================================================ v3.1 redesigns (bigger, bolder, numbers that move)
def heart_pts(cx, cy, r, n=120):
    return [(cx + r * 16 * math.sin(a) ** 3, cy - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a)
                                                      - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, n)]


def disc_card(r, shadow=0.30):
    """White disc with a thin peach border and a warm soft shadow (ref 2 card language)."""
    S, pad = 2, 70
    n = (2 * r + 2 * pad) * S
    img = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    m = Image.new('L', (n, n))
    ImageDraw.Draw(m).ellipse((pad * S + 10 * S, pad * S + 16 * S, (pad + 2 * r) * S - 10 * S, (pad + 2 * r) * S + 16 * S),
                              fill=int(255 * shadow))
    sl = Image.new('RGBA', (n, n), WARM_SH + (0,))
    sl.putalpha(m.filter(ImageFilter.GaussianBlur(26 * S)))
    img.alpha_composite(sl)
    ImageDraw.Draw(img).ellipse((pad * S, pad * S, (pad + 2 * r) * S, (pad + 2 * r) * S), fill=(255, 255, 255, 255),
                                outline=BORDER + (255,), width=2 * S)
    img = img.resize((n // S, n // S), Image.LANCZOS)
    return BS(img, (pad + r, pad + r), sig=(0, 8, 16))


class Rolling:
    """Number that rolls: cached sprites per value, vertical motion blur from its speed."""

    def __init__(self, fnt, col, fmt='{}', tracking=0, glow=None):
        self.fnt, self.col, self.fmt, self.tr, self.glow, self.c = fnt, col, fmt, tracking, glow, {}

    def put(self, fr, v, v_next, x, y, op=1.0, blur=0.0, col=None):
        n = int(round(v))
        key = (n, col)
        if key not in self.c:
            self.c[key] = T(self.fmt.format(n), self.fnt, col or self.col, tracking=self.tr, glow=self.glow,
                            sig=(0, 4, 8, 14))
        sp = (v_next - v)
        self.c[key].put(fr, x, y, op=op, blur=blur, mb=(0, max(min(sp * 60, 90), -90)))


# ---------------------------------------------------------------- G3: career rewind -> beating heart
class Career(Scene):
    world = 'peach'
    Y0, Y1, YL = 2001, 2019, 2012
    X0, X1, TY = 120, 960, 1040

    def __init__(self, t0, t1, t_left, t_much, t_morph):
        super().__init__(t0, t1)
        self.tl, self.tm, self.tmo = t_left, t_much, t_morph
        self.lab = T('C A R E E R', F('inter:SemiBold', 34), GREY, sig=(0, 6, 12))
        self.num = Rolling(F('inter:ExtraBold', 250), INK2)
        self.ticks = {y: T(f"'{y % 100:02d}", F('inter:SemiBold', 30), GREY, sig=(0,)) for y in (2001, 2005, 2010, 2015, 2019)}
        self.burn = T('BURNOUT', F('inter:Bold', 30), (255, 255, 255), tracking=3, sig=(0, 6))
        self.leave = T("I'd leave here", F('dmsi', 44), (255, 255, 255), sig=(0, 6))
        self.hlab = T('H E A L T H', F('inter:SemiBold', 34), GREY, sig=(0, 6, 12))
        self.bpm = Rolling(F('inter:ExtraBold', 92), INK2, fmt='{} bpm')

    def xof(self, y):
        return self.X0 + (self.X1 - self.X0) * (y - self.Y0) / (self.Y1 - self.Y0)

    def year(self, t):
        y = lerp(self.Y0, self.Y1, in_out_cubic((t - self.t0 - 0.15) / 1.05))
        k = in_out_cubic((t - self.tl + 0.05) / 0.8)
        return lerp(y, self.YL, k), k

    def draw(self, fr, lt, t):
        m = in_out_cubic((t - self.tmo) / 0.5)
        if m < 1:
            self.draw_career(fr, lt, t, 1 - m, m)
        if m > 0:
            self.draw_heart(fr, t - self.tmo, m)

    def draw_career(self, fr, lt, t, op, m):
        op0, b0, dy0, _ = blur_in(lt, 0.5, 16, 30)
        op *= op0
        b = b0 + 14 * m
        y, rk = self.year(t)
        y1, _ = self.year(t + 1 / FPS)
        self.lab.put(fr, 540, 600 + dy0, op=op, blur=b)
        hot = clamp((y - 2015) / 4) * (1 - rk)
        col = mix(INK2, RED, hot) if rk < 0.5 else ORANGE
        self.num.put(fr, y, y1, 540, 860 + dy0, op=op, blur=b, col=col)
        ty = self.TY + dy0
        L = Layer((self.X0 - 40, ty - 60, self.X1 + 40, ty + 60))
        L.lines([[(self.X0, ty), (self.X1, ty)]], (238, 220, 208), 14)
        for yy in range(self.Y0, self.Y1 + 1):
            x = self.xof(yy)
            L.lines([[(x, ty - 22), (x, ty - 12)]], (214, 192, 180), 3)
        xr = self.xof(max(y, self.Y0))
        if rk > 0.02:                       # the years she should have skipped: red, dashed
            xe = self.xof(self.Y1)
            for xx in np.arange(xr + 18, xe, 30):
                L.lines([[(xx, ty), (min(xx + 14, xe), ty)]], mix((238, 220, 208), RED, rk), 10)
        L.lines([[(self.X0, ty), (xr, ty)]], ORANGE, 14)
        L.comp(fr, op)
        K = Layer((xr - 50, ty - 50, xr + 50, ty + 50))
        K.circle((xr, ty), 24, ORANGE)
        K.circle((xr, ty), 11, (255, 255, 255))
        K.comp(fr, op, glow=((255, 140, 70), 22, 0.7))
        for yy, sp in self.ticks.items():
            sp.put(fr, self.xof(yy), ty + 62, op=op * 0.9)
        # BURNOUT tag at the end of the forward run, LEAVE pill after the rewind
        pk = out_back((t - (self.t0 + 1.15)) / 0.35, 1.8)
        bop = 1 - 0.45 * rk
        if pk > 0.01:
            xe = self.xof(self.Y1)
            bw = self.burn.w / 2 + 26
            P_ = Layer((xe - bw - 30, ty - 140, xe + bw + 30, ty - 40))
            P_.rrect((xe - bw * pk, ty - 122, xe + bw * pk, ty - 66), 28, RED)
            P_.lines([[(xe, ty - 66), (xe, ty - 34)]], RED, 3)
            P_.comp(fr, op * bop)
            self.burn.put(fr, xe, ty - 83, op=op * bop * clamp(pk), s=clamp(pk))
        lk = out_back((t - self.tl - 0.6) / 0.4, 1.8)
        if lk > 0.01:
            w = self.leave.w + 56
            P_ = Layer((xr - w / 2 - 20, ty - 150, xr + w / 2 + 20, ty - 30))
            P_.rrect((xr - w / 2 * lk, ty - 132, xr + w / 2 * lk, ty - 66), 33, ORANGE)
            P_.lines([[(xr, ty - 66), (xr, ty - 26)]], ORANGE, 3)
            P_.comp(fr, op)
            self.leave.put(fr, xr, ty - 85, op=op * clamp(lk), s=clamp(lk))

    def draw_heart(self, fr, lt, m):
        e = out_back(lt / 0.55, 1.5)
        beat = 1 + 0.07 * max(0.0, math.sin(lt * 7.4 - 0.6)) ** 10
        s = (0.6 + 0.4 * clamp(e)) * beat
        cx, cy = 540, 720
        self.hlab.put(fr, 540, 500, op=m, blur=10 * (1 - m))
        L = Layer((cx - 260, cy - 250, cx + 260, cy + 240))
        L.fill(heart_pts(cx, cy, 12.5 * s), ORANGE)
        L.fill(heart_pts(cx - 10 * s, cy - 14 * s, 10.2 * s), (246, 118, 52))
        L.comp(fr, m, glow=((255, 120, 50), 34, 0.55))
        v = 72 * out_cubic(lt / 0.9)
        self.bpm.put(fr, v, 72 * out_cubic((lt + 1 / FPS) / 0.9), 540, 1075, op=m, blur=10 * (1 - m))
        # ECG across the full width, drawing on with a glowing head
        x0, x1, y = 60, 1020, 1170
        pts = []
        for xx in np.linspace(0, 1, 300):
            ph = (xx * 3.2) % 1
            v = 0
            if 0.40 < ph < 0.46:
                v = -12 * math.sin((ph - 0.40) / 0.06 * math.pi)
            elif 0.50 < ph < 0.54:
                v = 60 * (ph - 0.50) / 0.04
            elif 0.54 < ph < 0.59:
                v = 60 - 104 * (ph - 0.54) / 0.05
            elif 0.59 < ph < 0.62:
                v = -44 + 44 * (ph - 0.59) / 0.03
            pts.append((x0 + (x1 - x0) * xx, y - v))
        n = int(len(pts) * out_cubic(lt / 1.2))
        if n > 1:
            E = Layer((x0 - 14, y - 80, x1 + 14, y + 70))
            E.lines([pts[:n]], ORANGE, 6)
            E.circle(pts[n - 1], 9, ORANGE)
            E.comp(fr, m, glow=((255, 130, 60), 14, 0.6))


# ---------------------------------------------------------------- G6: performance ring 98% + stars
class Performance(Scene):
    world = 'peach'
    push = 0.05

    def __init__(self, t0, t1):
        super().__init__(t0, t1)
        self.disc = disc_card(330)
        self.lab = T('P E R F O R M A N C E', F('inter:SemiBold', 28), GREY, sig=(0, 6))
        self.num = Rolling(F('inter:ExtraBold', 140), INK2, fmt='{}%')
        rng = np.random.default_rng(9)
        self.parts = [(rng.uniform(0, 2 * math.pi), rng.uniform(260, 560), rng.uniform(4, 9),
                       rng.choice([0, 1])) for _ in range(40)]

    def draw(self, fr, lt, t):
        cx, cy, R = 540, 760, 262
        k = lt / 0.55
        e = out_quint(k)
        dy = 120 * (1 - e)
        draw(fr, self.disc, cx, cy + dy, op=in_out(k * 1.6), blur=12 * (1 - e), s=0.9 + 0.1 * e)
        if k < 0.3:
            return
        op = in_out((lt - 0.15) / 0.3)
        p = 0.98 * out_cubic((lt - 0.25) / 1.0)
        L = Layer((cx - R - 40, cy + dy - R - 40, cx + R + 40, cy + dy + R + 40))
        L.lines([[(cx + R * math.sin(a), cy + dy - R * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 180)]],
                (250, 230, 218), 30)
        if p > 0.005:
            arc = [(cx + R * math.sin(a), cy + dy - R * math.cos(a)) for a in np.linspace(0, 2 * math.pi * p, 160)]
            L.lines([arc], ORANGE, 30)
            L.circle(arc[0], 15, ORANGE)
            L.circle(arc[-1], 15, ORANGE)
        L.comp(fr, op, glow=((255, 140, 70), 20, 0.35))
        self.lab.put(fr, cx, cy + dy - 90, op=op)
        self.num.put(fr, p * 100, 98 * out_cubic((lt + 1 / FPS - 0.25) / 1.0), cx, cy + dy + 62, op=op)
        S_ = Layer((40, 1020, 1040, 1220))
        for i in range(5):
            pk = out_back((lt - 0.45 - 0.11 * i) / 0.32, 2.4)
            if pk > 0:
                S_.fill(star_pts(300 + 120 * i, 1115, 52 * pk), ORANGE)
        S_.comp(fr, glow=((255, 150, 80), 16, 0.4))
        bk = (lt - 1.15) / 0.6                                   # sparkle burst when the ring completes
        if 0 < bk < 1:
            B = Layer((0, 300, W, 1250))
            for a, d, r, c in self.parts:
                rr = R + (d - R) * out_cubic(bk)
                B.circle((cx + rr * math.cos(a), cy + rr * math.sin(a)), r * (1 - bk),
                         ORANGE if c else (255, 200, 150))
            B.comp(fr, 1 - bk ** 2)


# ---------------------------------------------------------------- G7: holiday: plane + days-off counter
PLANE = dict(
    body=[(70, 0), (52, -9), (-46, -9), (-66, -4), (-66, 4), (-46, 9), (52, 9)],
    wing=[(14, -6), (-22, -66), (-40, -66), (-18, -6)],
    tail=[(-48, -6), (-62, -32), (-72, -32), (-62, -4)])


class Holiday(Scene):
    world = 'peach'

    def __init__(self, t0, t1, cue_break, cue_longer, cue_holiday):
        super().__init__(t0, t1)
        self.cb, self.cl, self.ch = cue_break, cue_longer, cue_holiday
        img, anc = card_img(860, 640, 40)
        self.card = BS(img, anc, sig=(0, 6, 12, 20))
        self.lab = T('D A Y S   O F F', F('inter:SemiBold', 32), GREY, sig=(0,))
        self.num = Rolling(F('inter:ExtraBold', 270), ORANGE)
        self.pill = T('Out of office', F('dmsi', 52), (255, 255, 255), sig=(0,))

    def days(self, t):
        return 5 * out_cubic((t - self.cb) / 0.6) + 9 * out_cubic((t - self.cl) / 0.6)

    def path(self, u):
        p0, p1, p2 = np.array([-120, 470]), np.array([540, 230]), np.array([1200, 400])
        pos = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2
        d = 2 * (1 - u) * (p1 - p0) + 2 * u * (p2 - p1)
        return pos, math.atan2(d[1], d[0])

    def draw(self, fr, lt, t):
        # plane along a dashed arc (motion keeps going the whole scene)
        u = 0.08 + 0.92 * in_out((t - self.t0 - 0.1) / 2.5)
        Dd = Layer((0, 180, W, 520))
        for a in np.arange(0.0, u - 0.04, 0.025):
            p, _ = self.path(a)
            q, _ = self.path(a + 0.012)
            Dd.lines([[tuple(p), tuple(q)]], (232, 170, 136), 4)
        Dd.comp(fr, 0.9)
        pos, ang = self.path(u)
        ca, sa = math.cos(ang), math.sin(ang)
        tr = lambda pts, sy=1: [(pos[0] + x * ca - y * sy * sa, pos[1] + x * sa + y * sy * ca) for x, y in pts]
        Pl = Layer((pos[0] - 110, pos[1] - 110, pos[0] + 110, pos[1] + 110))
        for sy in (1, -1):
            Pl.fill(tr(PLANE['wing'], sy), ORANGE_D)
            Pl.fill(tr(PLANE['tail'], sy), ORANGE_D)
        Pl.fill(tr(PLANE['body']), ORANGE)
        Pl.comp(fr)
        # the card with the counter and a two-week grid
        k = lt / 0.6
        e = out_quint(k)
        dy = 150 * (1 - e)
        cy = 870 + dy
        draw(fr, self.card, 540, cy, op=in_out(k * 1.6), blur=14 * (1 - e))
        if k < 0.3:
            return
        op = in_out((lt - 0.18) / 0.3)
        self.lab.put(fr, 540, cy - 230, op=op)
        d, d1 = self.days(t), self.days(t + 1 / FPS)
        self.num.put(fr, d, d1, 540, cy + 60, op=op)
        G = Layer((100, cy + 90, 980, cy + 300))
        for i in range(14):
            x, y = 540 + (i % 7 - 3) * 104, cy + 140 + (i // 7) * 96
            G.circle((x, y), 30, (246, 226, 214), th=3)
            f = clamp(d - i)
            if f > 0:
                G.circle((x, y), 30 * out_back(f, 2.0), ORANGE)
        G.comp(fr, op)
        pk = out_back((t - self.ch) / 0.42, 1.6)
        if pk > 0.01:
            w = self.pill.w + 140
            py = cy + 320
            P_ = Layer((540 - w / 2 - 20, py - 60, 540 + w / 2 + 20, py + 60))
            P_.rrect((540 - w / 2 * pk, py - 46 * pk, 540 + w / 2 * pk, py + 46 * pk), 46, ORANGE)
            sx = 540 - w / 2 * pk + 52 * pk
            P_.circle((sx, py), 13 * pk, (255, 255, 255))
            for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
                P_.lines([[(sx + 19 * pk * math.cos(a), py + 19 * pk * math.sin(a)),
                           (sx + 27 * pk * math.cos(a), py + 27 * pk * math.sin(a))]], (255, 255, 255), 3)
            P_.comp(fr, glow=((255, 140, 70), 18, 0.4))
            self.pill.put(fr, 540 + 26 * pk, py + 17, op=clamp(pk), s=clamp(pk))


# ---------------------------------------------------------------- G9: well-being checklist (big cards)
class WellBeingList(Scene):
    world = 'peach'
    LAB = [('Health', icon_heart), ('Mental well-being', icon_mind), ('Physical well-being', icon_dumbbell)]
    YS = (720, 980, 1240)

    def __init__(self, t0, t1, cues):
        super().__init__(t0, t1)
        self.cues = cues
        self.cards = []
        for lab, ic in self.LAB:
            def fn(d, img, ox, oy, S, lab=lab, ic=ic):
                cy = oy + 110 * S
                d.ellipse((ox + 40 * S, cy - 66 * S, ox + 172 * S, cy + 66 * S), fill=ORANGE + (255,))
                ic(d, ox + 106 * S, cy + (4 * S if ic is icon_heart else 0), 34 * S, S, (255, 255, 255))
                fit_text(d, (ox + 470 * S, cy - 4 * S), lab, lambda z: F('dms', z), 64 * S, INK2, 540 * S)
            img, anc = card_img(900, 220, 40, fn=fn)
            self.cards.append(BS(img, anc, sig=(0, 6, 12, 18)))

    def draw(self, fr, lt, t):
        pull = in_out_cubic((t - (self.cues[-1] + 0.6)) / 0.6)
        for i, c in enumerate(self.cards):
            k = (t - self.cues[i] + 0.15) / 0.5
            if k <= 0:
                continue
            e = out_quint(k)
            y = 980 + (self.YS[i] - 980) * (1 - 0.06 * pull)
            x = 540 + 700 * (1 - e)
            s = (1.06 - 0.06 * e) * (1 - 0.05 * pull)
            vel = (-700 * 5 * (1 - clamp(k)) ** 4 / FPS, 0)
            draw(fr, c, x, y, s=s, op=in_out(k * 2), blur=10 * (1 - e), mb=vel)
            nxt = self.cues[i + 1] if i + 1 < len(self.cues) else 1e9
            act = clamp(k * 2) * (1 - in_out((t - nxt + 0.15) / 0.3))
            if act > 0.01:                                   # active card: orange outline
                Lo = Layer((x - 470 * s, y - 130 * s, x + 470 * s, y + 130 * s))
                Lo.rrect((x - 450 * s, y - 110 * s, x + 450 * s, y + 110 * s), 40 * s, ORANGE, th=4)
                Lo.comp(fr, act)
            ck = out_back((t - self.cues[i] - 0.3) / 0.35, 2.0)
            cx_ = x + 360 * s
            C = Layer((cx_ - 50, y - 50, cx_ + 50, y + 50))
            C.circle((cx_, y), 34 * s, (238, 220, 208), th=4)
            if ck > 0:
                C.circle((cx_, y), 34 * s * ck, ORANGE)
                if ck > 0.5:
                    C.lines([[(cx_ - 14 * s, y + 1), (cx_ - 4 * s, y + 12 * s), (cx_ + 16 * s, y - 12 * s)]],
                            (255, 255, 255), 6)
            C.comp(fr, clamp(k * 2))
