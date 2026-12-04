"""Motion-graphics B-roll scenes, overlays and transitions for finish.py.

Every scene is drawn procedurally in the edit's palette (Studio Ink background
with the studio's slat texture, Neon Cream / Peach / Amber accents) so the
B-roll looks like part of the same video, like the graphics in the references.
The caption zone (y ~1180-1460) is kept clear: graphics live above it.
"""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 24
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
CREAM, PEACH, AMBER, INK = (255, 252, 218), (255, 211, 168), (240, 138, 62), (15, 21, 30)
COPPER, RED, SAGE = (189, 128, 98), (232, 84, 58), (100, 105, 105)
GRAPHITE = (34, 40, 50)

clamp = lambda p: min(max(p, 0.0), 1.0)
out_cubic = lambda p: 1 - (1 - clamp(p)) ** 3
out_quint = lambda p: 1 - (1 - clamp(p)) ** 5
in_out = lambda p: (lambda q: 3 * q * q - 2 * q * q * q)(clamp(p))
lerp = lambda a, b, k: a + (b - a) * k


def out_back(p, s=1.3):
    p = clamp(p) - 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


def mix(c1, c2, k):
    return tuple(int(round(lerp(a, b, clamp(k)))) for a, b in zip(c1, c2))


def P(pts):
    """float points -> int32 fixed point (shift=4) for cv2 sub-pixel AA drawing."""
    return np.round(np.asarray(pts, np.float64) * 16).astype(np.int32)


# ---------------------------------------------------------------- text sprites
_font_cache = {}


def font(name, size):
    k = (name, size)
    if k not in _font_cache:
        path = name if name.endswith(('.ttf', '.otf')) else INTER.format(name)
        _font_cache[k] = ImageFont.truetype(path, size)
    return _font_cache[k]


def text_arr(txt, fnt, col, tracking=0, shadow=True):
    """Premultiplied RGBA float array of text; anchor = left baseline. Returns (arr, ax, ay, width)."""
    pad = 30
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    if tracking:
        widths = [fnt.getlength(c) + tracking for c in txt]
        tw = sum(widths) - tracking
    else:
        tw = fnt.getlength(txt)
    asc, desc = fnt.getmetrics()
    w, h = int(tw) + 2 * pad, asc + desc + 2 * pad
    mask = Image.new('L', (w, h))
    md = ImageDraw.Draw(mask)
    if tracking:
        x = pad
        for c, cw in zip(txt, widths):
            md.text((x, pad + asc), c, font=fnt, fill=255, anchor='ls')
            x += cw
    else:
        md.text((pad, pad + asc), txt, font=fnt, fill=255, anchor='ls')
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sl = Image.new('RGBA', (w, h), INK + (0,))
        sl.putalpha(mask.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.6)))
        img.alpha_composite(sl, (0, 2))
    tl = Image.new('RGBA', (w, h), tuple(col) + (0,))
    tl.putalpha(mask)
    img.alpha_composite(tl)
    a = np.asarray(img, np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return a, pad, pad + asc, tw


class Text:
    def __init__(self, txt, fnt, col, tracking=0, shadow=True):
        self.a, self.ax, self.ay, self.w = text_arr(txt, fnt, col, tracking, shadow)


def blit(frame, arr, x, y, s=1.0, op=1.0):
    if op <= 0.003:
        return
    h0, w0 = arr.shape[:2]
    ix, iy = int(math.floor(x)), int(math.floor(y))
    exact = s == 1.0 and x == ix and y == iy
    ow, oh = (w0, h0) if exact else (int(math.ceil(w0 * s)) + 2, int(math.ceil(h0 * s)) + 2)
    fx0, fy0, fx1, fy1 = max(ix, 0), max(iy, 0), min(ix + ow, W), min(iy + oh, H)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    src = arr if exact else cv2.warpAffine(arr, np.float32([[s, 0, x - ix], [0, s, y - iy]]), (ow, oh),
                                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = src[fy0 - iy:fy1 - iy, fx0 - ix:fx1 - ix] * op
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= 1 - a[..., 3:4]
    reg += a[..., :3] * 255


def put_text(frame, t, x, y, op=1.0, s=1.0, align='l'):
    """Draw Text t with its baseline-left (or centre / right) at (x, y)."""
    if align == 'c':
        x -= t.w * s / 2
    elif align == 'r':
        x -= t.w * s
    blit(frame, t.a, x - t.ax * s, y - t.ay * s, s, op)


def rgba_sprite(img):
    a = np.asarray(img, np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return a


# ---------------------------------------------------------------- vector layer
class Layer:
    """Colour + coverage buffers over a bounding box; draw with cv2 AA, composite once."""

    def __init__(self, box):
        self.x0, self.y0, self.x1, self.y1 = [int(v) for v in box]
        h, w = self.y1 - self.y0, self.x1 - self.x0
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.m = np.zeros((h, w), np.uint8)

    def _o(self, pts):
        return P(np.asarray(pts, np.float64) - [self.x0, self.y0])

    def lines(self, polys, col, thick, cov=255):
        ps = [self._o(p).reshape(-1, 1, 2) for p in polys if len(p) > 1]
        if not ps:
            return
        cv2.polylines(self.rgb, ps, False, col, int(thick), cv2.LINE_AA, 4)
        cv2.polylines(self.m, ps, False, int(cov), int(thick), cv2.LINE_AA, 4)

    def fill(self, poly, col, cov=255):
        p = self._o(poly).reshape(-1, 1, 2)
        cv2.fillPoly(self.rgb, [p], col, cv2.LINE_AA, 4)
        cv2.fillPoly(self.m, [p], int(cov), cv2.LINE_AA, 4)

    def circle(self, c, r, col, thick=-1, cov=255):
        cc = tuple(int(v) for v in self._o([c])[0])
        rr = int(round(r * 16))
        cv2.circle(self.rgb, cc, rr, col, int(thick), cv2.LINE_AA, 4)
        cv2.circle(self.m, cc, rr, int(cov), int(thick), cv2.LINE_AA, 4)

    def rrect(self, box, r, col, cov=255, thick=-1):
        self.fill(rrect_pts(box, r), col, cov) if thick < 0 else self.lines([rrect_pts(box, r, closed=True)], col,
                                                                              thick, cov)

    def comp(self, frame, op=1.0, glow=None):
        """Composite onto frame; glow=(colour, radius, strength) adds an additive halo."""
        reg = frame[self.y0:self.y1, self.x0:self.x1]
        if glow is not None:
            gc, gr, gs = glow
            small = cv2.resize(self.m, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA).astype(np.float32)
            small = cv2.GaussianBlur(small, (0, 0), gr / 4)
            g = cv2.resize(small, (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_LINEAR) / 255 * gs * op
            reg += g[..., None] * (np.array(gc, np.float32) - reg * 0.35)
            np.clip(reg, 0, 255, out=reg)
        a = self.m.astype(np.float32)[..., None] * (op / 255)
        reg *= 1 - a
        reg += self.rgb.astype(np.float32) * a


def rrect_pts(box, r, closed=False, n=10):
    x0, y0, x1, y1 = box
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if closed:
        pts.append(pts[0])
    return pts


def soft_box(frame, box, r, col=INK, op=0.85, shadow=0.55, blur=26, dy=10):
    """Glassy rounded panel with a soft drop shadow (cached per box)."""
    key = (tuple(int(v) for v in box), r, col, blur, dy)
    if key not in _panel_cache:
        x0, y0, x1, y1 = key[0]
        pad = blur * 2
        w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad + dy
        sh = Image.new('L', (w, h))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + dy, pad + x1 - x0, pad + y1 - y0 + dy), r, fill=255)
        s_img = Image.new('RGBA', (w, h), INK + (0,))
        s_img.putalpha(sh.filter(ImageFilter.GaussianBlur(blur)))
        S = 2
        body = Image.new('RGBA', ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0))
        ImageDraw.Draw(body).rounded_rectangle((0, 0, (x1 - x0) * S - 1, (y1 - y0) * S - 1), r * S,
                                               fill=tuple(col) + (255,))
        body = body.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        _panel_cache[key] = (rgba_sprite(s_img), rgba_sprite(body), x0 - pad, y0 - pad)
    s_arr, b_arr, sx, sy = _panel_cache[key]
    blit(frame, s_arr, sx, sy, op=shadow)
    blit(frame, b_arr, key[0][0], key[0][1], op=op)


_panel_cache = {}


# ---------------------------------------------------------------- background
def make_background():
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top, bot = np.array([22, 28, 34], np.float32), np.array([10, 13, 18], np.float32)
    bg = top * (1 - y) + bot * y + np.zeros((H, W, 3), np.float32)
    # the studio's vertical slats, very faint
    xs = np.arange(W)
    slat = (0.5 + 0.5 * np.cos(2 * np.pi * xs / 46.0)) ** 6
    slat = cv2.GaussianBlur(slat.astype(np.float32)[None, :], (0, 0), 2)[0]
    bg += (slat[None, :, None] * np.array([8, 12, 10], np.float32)) * (1 - 0.6 * y)
    # warm key light behind the graphics
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 760) / 680) ** 2)
    bg += np.exp(-d ** 2 * 1.6)[..., None] * np.array([46, 24, 10], np.float32)
    # vignette
    v = np.sqrt(((xx - 540) / 760) ** 2 + ((yy - 900) / 1180) ** 2)
    bg *= (1 - 0.55 * np.clip(v - 0.45, 0, 1))[..., None]
    return bg


class Grain:
    def __init__(self, n=8, amp=5.0):
        rng = np.random.default_rng(7)
        self.f = [cv2.resize(rng.normal(0, amp, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
                  for _ in range(n)]

    def __call__(self, frame, t):
        frame += self.f[int(t * FPS) % len(self.f)]


# ---------------------------------------------------------------- scenes
class Scene:
    t0 = t1 = 0.0

    def __init__(self, bg, grain):
        self.bg, self.grain = bg, grain

    def render(self, t):
        lt = t - self.t0
        fr = self.bg.copy()
        self.draw(fr, lt)
        # slow camera push on the whole graphic
        z = 1 + 0.035 * clamp(lt / max(self.t1 - self.t0, 0.1))
        if z > 1.0005:
            M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 760]])
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        self.grain(fr, t)
        return fr


class Globe(Scene):
    """Wireframe globe turning; office pins pop in and arcs connect them."""
    PINS = [(51.5, -0.1), (40.7, -74.0), (25.2, 55.3), (1.35, 103.8), (-33.9, 151.2), (-23.5, -46.6),
            (35.7, 139.7), (48.9, 2.35)]

    def __init__(self, bg, grain, t0, t1, cue):
        super().__init__(bg, grain)
        self.t0, self.t1, self.cue = t0, t1, cue      # cue: local time the pins start
        self.cx, self.cy, self.R = 540, 720, 330
        S = 4
        img = Image.new('L', (W // S, H // S))
        ImageDraw.Draw(img).ellipse(((self.cx - self.R - 6) / S, (self.cy - self.R - 6) / S,
                                     (self.cx + self.R + 6) / S, (self.cy + self.R + 6) / S), outline=255, width=3)
        rim = np.asarray(img.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        self.rim = cv2.resize(rim, (W, H))[..., None] * np.array(AMBER, np.float32) * 0.9
        self.label = Text('W O R L D W I D E', font('SemiBold', 28), PEACH, shadow=False)

    def proj(self, lat, lon, rot, lift=1.0, s=1.0):
        la, lo = np.radians(lat), np.radians(lon) + rot
        x, y, z = np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)
        tl = math.radians(16)
        y2, z2 = y * math.cos(tl) - z * math.sin(tl), y * math.sin(tl) + z * math.cos(tl)
        R = self.R * s * lift
        return self.cx + R * x, self.cy - R * y2, z2

    def draw(self, fr, lt):
        e = out_quint(lt / 0.5)
        s = 0.86 + 0.14 * e
        op = out_cubic(lt / 0.3)
        rot = math.radians(28) - 0.32 * lt
        R = self.R * s
        box = (self.cx - R - 90, self.cy - R - 90, self.cx + R + 90, self.cy + R + 90)
        # sphere body
        body = Layer(box)
        body.circle((self.cx, self.cy), R, (24, 30, 38))
        body.comp(fr, 0.92 * op)
        fr += self.rim * op * e
        front, back = Layer(box), Layer(box)
        lons = np.arange(0, 361, 3)
        lats = np.arange(-90, 91, 3)
        polys_f, polys_b = [], []
        for lat in range(-60, 61, 20):
            x, y, z = self.proj(np.full_like(lons, lat, dtype=float), lons, rot, s=s)
            self._split(x, y, z, polys_f, polys_b)
        for lon in range(0, 360, 20):
            x, y, z = self.proj(lats, np.full_like(lats, lon, dtype=float), rot, s=s)
            self._split(x, y, z, polys_f, polys_b)
        back.lines(polys_b, CREAM, 2)
        back.comp(fr, 0.07 * op)
        front.lines(polys_f, CREAM, 2)
        front.circle((self.cx, self.cy), R, CREAM, thick=3)
        front.comp(fr, 0.32 * op)
        # arcs from London to each office, drawn on
        arcs = Layer(box)
        pins = Layer(box)
        rings = Layer(box)
        for i, (la, lo) in enumerate(self.PINS):
            ti = lt - (self.cue + 0.11 * i)
            if ti <= 0:
                continue
            x, y, z = self.proj(la, lo, rot, s=s)
            vis = clamp(z * 6)
            if vis > 0:
                pe = out_back(ti / 0.3, 2.0)
                pins.circle((x, y), 7 * pe + 0.01, PEACH, cov=int(255 * vis))
                q = (ti % 1.1) / 1.1
                rings.circle((x, y), 8 + 34 * out_cubic(q), AMBER, thick=2, cov=int(255 * vis * (1 - q)))
            if i > 0:
                k = out_cubic((ti - 0.05) / 0.55)
                if k > 0:
                    a = self._xyz(*self.PINS[0])
                    b = self._xyz(la, lo)
                    ss = np.linspace(0, k, 40)
                    om = math.acos(clamp(float(np.dot(a, b))))
                    pts = [(math.sin((1 - u) * om) * a + math.sin(u * om) * b) / math.sin(om) for u in ss]
                    xs, ys, zs = [], [], []
                    for u, p in zip(ss, pts):
                        lat_ = math.degrees(math.asin(p[1]))
                        lon_ = math.degrees(math.atan2(p[0], p[2]))
                        X, Y, Z = self.proj(lat_, lon_, rot, lift=1 + 0.05 * math.sin(math.pi * u), s=s)
                        xs.append(X); ys.append(Y); zs.append(Z)
                    f_, b_ = [], []
                    self._split(np.array(xs), np.array(ys), np.array(zs) + 0.12, f_, b_)
                    arcs.lines(f_, AMBER, 3)
        arcs.comp(fr, 0.95 * op, glow=(AMBER, 16, 0.8))
        rings.comp(fr, 0.8 * op)
        pins.comp(fr, op, glow=(AMBER, 14, 1.2))
        put_text(fr, self.label, 540, 300, op=op * out_cubic((lt - 0.2) / 0.4), align='c')

    @staticmethod
    def _xyz(lat, lon):
        la, lo = math.radians(lat), math.radians(lon)
        return np.array([math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)])

    @staticmethod
    def _split(x, y, z, front, back):
        cur, cur_f = [], None
        for X, Y, Z in zip(x, y, z):
            f = Z > 0
            if cur_f is None or f == cur_f:
                cur.append((X, Y))
            else:
                (front if cur_f else back).append(cur)
                cur = [cur[-1], (X, Y)]
            cur_f = f
        if cur:
            (front if cur_f else back).append(cur)


class Gauge(Scene):
    """Pressure gauge: needle sweeps into the red and trembles there."""

    def __init__(self, bg, grain, t0, t1, cue):
        super().__init__(bg, grain)
        self.t0, self.t1, self.cue = t0, t1, cue
        self.cx, self.cy, self.R = 540, 800, 350
        self.label = Text('P R E S S U R E', font('SemiBold', 30), PEACH, shadow=False)
        self.nums = {}

    def ang(self, v):                      # 0 -> 210 deg, 1 -> -30 deg (screen maths, y down)
        return math.radians(210 - 240 * v)

    def pt(self, v, r):
        a = self.ang(v)
        return self.cx + r * math.cos(a), self.cy - r * math.sin(a)

    def value(self, lt):
        v = 0.08 + 0.86 * out_cubic((lt - 0.15) / 1.25)
        if lt > 0.9:
            v += 0.012 * math.sin(lt * 47) * math.exp(-0.4 * (lt - 0.9)) + 0.006 * math.sin(lt * 83)
        return v

    def draw(self, fr, lt):
        e = out_quint(lt / 0.45)
        op = out_cubic(lt / 0.3)
        cx, cy, R = self.cx, self.cy, self.R
        box = (cx - R - 80, cy - R - 80, cx + R + 80, cy + R * 0.7 + 80)
        v = self.value(lt)
        draw_k = out_cubic(lt / 0.5)              # band draws on
        band = Layer(box)
        n = 120
        seg = [self.pt(k / n * draw_k, R) for k in range(n + 1)]
        band.lines([seg], (52, 58, 66), 30)
        band.comp(fr, 0.95 * op)
        # live band up to the needle, colour by position
        live = Layer(box)
        m = max(int(n * clamp(v)), 1)
        for k in range(m):
            p0, p1 = self.pt(k / n, R), self.pt((k + 1) / n, R)
            c = mix(PEACH, AMBER, k / n / 0.6) if k / n < 0.6 else mix(AMBER, RED, (k / n - 0.6) / 0.3)
            live.lines([[p0, p1]], c, 30)
        hot = clamp((v - 0.72) / 0.2)
        live.comp(fr, op, glow=(RED if hot > 0.5 else AMBER, 22, 0.55 + 0.6 * hot * (0.75 + 0.25 * math.sin(lt * 12))))
        # ticks
        ticks = Layer(box)
        major, minor = [], []
        for k in range(41):
            if k / 40 > draw_k:
                break
            r0 = R - 34 - (26 if k % 5 == 0 else 12)
            (major if k % 5 == 0 else minor).append([self.pt(k / 40, R - 34), self.pt(k / 40, r0)])
        ticks.lines(major, CREAM, 4)
        ticks.lines(minor, CREAM, 2, cov=150)
        ticks.comp(fr, 0.75 * op)
        # needle
        nd = Layer(box)
        a = self.ang(v)
        tip = (cx + (R - 64) * math.cos(a), cy - (R - 64) * math.sin(a))
        nx, ny = -math.sin(a), -math.cos(a)
        base = [(cx + 13 * nx, cy + 13 * ny), (cx - 13 * nx, cy - 13 * ny)]
        tail = (cx - 46 * math.cos(a), cy + 46 * math.sin(a))
        sh = Layer(box)
        sh.fill([(p[0] + 6, p[1] + 10) for p in [base[0], tip, base[1], tail]], INK)
        sh.comp(fr, 0.5 * op)
        nd.fill([base[0], tip, base[1], tail], CREAM)
        nd.circle((cx, cy), 30, CREAM)
        nd.circle((cx, cy), 13, AMBER)
        nd.comp(fr, op)
        # readout
        pct = int(round(clamp(v) * 100))
        if pct not in self.nums:
            self.nums[pct] = Text(f'{pct}%', font('SemiBold', 92), mix(CREAM, RED, 0) if pct < 75 else
                                  mix(PEACH, RED, (pct - 75) / 20))
        put_text(fr, self.label, cx, cy + 150, op=op, align='c')
        put_text(fr, self.nums[pct], cx, cy + 262, op=op * e, align='c')


class Clock(Scene):
    """Clock hands racing while the weekday flips faster and faster."""
    DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']

    def __init__(self, bg, grain, t0, t1):
        super().__init__(bg, grain)
        self.t0, self.t1 = t0, t1
        self.cx, self.cy, self.R = 540, 780, 300
        self.day_txt = [Text(d, font('SemiBold', 46), INK, tracking=6, shadow=False) for d in self.DAYS]

    def turns(self, lt):
        return 0.9 * lt + 1.3 * lt * lt

    def draw(self, fr, lt):
        cx, cy, R = self.cx, self.cy, self.R
        op = out_cubic(lt / 0.2)
        box = (cx - R - 60, cy - R - 60, cx + R + 60, cy + R + 60)
        face = Layer(box)
        face.circle((cx, cy), R, (26, 32, 40))
        face.comp(fr, 0.95 * op)
        ring = Layer(box)
        ring.circle((cx, cy), R, PEACH, thick=6)
        ring.comp(fr, op, glow=(AMBER, 18, 0.5))
        ticks = Layer(box)
        maj, mnr = [], []
        for k in range(60):
            a = 2 * math.pi * k / 60
            r1 = R - 26
            r0 = r1 - (34 if k % 5 == 0 else 12)
            seg = [(cx + r0 * math.sin(a), cy - r0 * math.cos(a)), (cx + r1 * math.sin(a), cy - r1 * math.cos(a))]
            (maj if k % 5 == 0 else mnr).append(seg)
        ticks.lines(maj, CREAM, 6)
        ticks.lines(mnr, CREAM, 2, cov=140)
        ticks.comp(fr, 0.8 * op)
        hands = Layer(box)
        tr = self.turns(lt)
        speed = 0.9 + 2.6 * lt
        for j in range(7, -1, -1):                  # motion trail on the minute hand
            a = 2 * math.pi * (tr - j * 0.012 * speed)
            hands.lines([[(cx, cy), (cx + (R - 60) * math.sin(a), cy - (R - 60) * math.cos(a))]], CREAM, 8,
                        cov=int(255 * (1 - j / 8) ** 2))
        a = 2 * math.pi * (tr / 12 + 0.3)
        hands.lines([[(cx, cy), (cx + (R - 130) * math.sin(a), cy - (R - 130) * math.cos(a))]], PEACH, 14)
        hands.circle((cx, cy), 20, PEACH)
        hands.circle((cx, cy), 8, AMBER)
        hands.comp(fr, op)
        # weekday pill
        f = 1.8 * lt + 2.6 * lt * lt
        di, fr_ = int(f), f - int(f)
        k = out_cubic(fr_ / 0.45)
        px, py = cx, cy - R - 150
        soft_box(fr, (px - 150, py - 52, px + 150, py + 52), 52, PEACH, op=op, shadow=0.6)
        cur = self.day_txt[di % 7]
        if di == 0 or k >= 1:
            put_text(fr, cur, px, py + 17, op=op, align='c')
        else:
            put_text(fr, self.day_txt[(di - 1) % 7], px, py + 17 - 40 * k, op=op * (1 - k), align='c')
            put_text(fr, cur, px, py + 17 + 40 * (1 - k), op=op * k, align='c')


class Calendar(Scene):
    """Month card; a two-week holiday fills in, then an Out-of-office pill pops."""

    def __init__(self, bg, grain, t0, t1, cue_break, cue_longer, cue_holiday):
        super().__init__(bg, grain)
        self.t0, self.t1 = t0, t1
        self.cb, self.cl, self.ch = cue_break - t0, cue_longer - t0, cue_holiday - t0
        self.box = (120, 330, 960, 1100)
        self.title = Text('AUGUST', font('SemiBold', 44), CREAM, tracking=8, shadow=False)
        self.wd = [Text(c, font('Medium', 28), (150, 150, 140), shadow=False) for c in 'MTWTFSS']
        self.num_c = [Text(str(d), font('Medium', 38), CREAM, shadow=False) for d in range(1, 32)]
        self.num_i = [Text(str(d), font('SemiBold', 38), INK, shadow=False) for d in range(1, 32)]
        self.pill = Text('OUT OF OFFICE  ·  2 WEEKS', font('SemiBold', 26), INK, tracking=2, shadow=False)
        self.offset = 5                                   # 1 Aug falls on a Saturday
        self.hol = (10, 23)                               # Mon 10 - Sun 23
        self.col_w, self.row_h = 106, 90
        self.gx = 540 - 3.5 * self.col_w

    def cell(self, d):
        i = d - 1 + self.offset
        return self.gx + (i % 7 + 0.5) * self.col_w, 590 + (i // 7) * self.row_h

    def days_lit(self, lt):
        a = 5 * out_cubic((lt - self.cb) / 0.7)
        b = 9 * out_quint((lt - self.cl) / 0.55)
        return a + b

    def draw(self, fr, lt):
        e = out_quint(lt / 0.45)
        op = out_cubic(lt / 0.25)
        dy = (1 - e) * 60
        x0, y0, x1, y1 = self.box
        soft_box(fr, (x0, y0 + dy, x1, y1 + dy), 36, (22, 27, 35), op=0.96 * op)
        edge = Layer((x0 - 4, y0 - 4 + dy, x1 + 4, y1 + 4 + dy))
        edge.rrect((x0, y0 + dy, x1, y1 + dy), 36, PEACH, thick=2, cov=110)
        edge.comp(fr, op)
        put_text(fr, self.title, x0 + 54, y0 + 92 + dy, op=op)
        for i, t in enumerate(self.wd):
            put_text(fr, t, self.gx + (i + 0.5) * self.col_w, 515 + dy, op=op, align='c')
        # holiday highlight, row by row
        lit = self.days_lit(lt)
        d0, d1 = self.hol
        hl = Layer((x0, y0 + dy, x1, y1 + dy))
        lit_days = set()
        if lit > 0:
            end = d0 + lit                   # fractional
            d = d0
            while d <= d1 and d < end:
                row_start = d
                i = d - 1 + self.offset
                row_end = min(d1, d + (6 - i % 7))
                fill_to = min(row_end + 1, end)          # exclusive, fractional
                xa = self.cell(row_start)[0] - self.col_w / 2 + 6
                xb = self.cell(row_start)[0] - self.col_w / 2 + (fill_to - row_start) * self.col_w - 6
                yc = self.cell(row_start)[1] + dy
                if xb > xa + 4:
                    hl.rrect((xa, yc - 36, xb, yc + 36), 36, PEACH)
                for k in range(row_start, row_end + 1):
                    if k + 0.6 <= end:
                        lit_days.add(k)
                d = row_end + 1
        hl.comp(fr, op, glow=(AMBER, 18, 0.35))
        for d in range(1, 32):
            cx, cy = self.cell(d)
            t = self.num_i[d - 1] if d in lit_days else self.num_c[d - 1]
            put_text(fr, t, cx, cy + 13 + dy, op=op * (1.0 if d in lit_days or not (d0 <= d <= d1) else 0.95),
                     align='c')
        # out-of-office pill
        pk = lt - self.ch
        if pk > 0:
            pe = out_back(pk / 0.35, 1.6)
            w = self.pill.w + 56
            cx, cy = x1 - 40 - w / 2, y0 + dy + 78
            soft_box(fr, (cx - w / 2 * pe, cy - 30 * pe, cx + w / 2 * pe, cy + 30 * pe), 30, AMBER,
                     op=out_cubic(pk / 0.15), shadow=0.5, blur=14)
            put_text(fr, self.pill, cx, cy + 9, op=out_cubic((pk - 0.08) / 0.15) * clamp(pe), s=1, align='c')


class Phone(Scene):
    """Notifications pile up; "switch off" turns on Do Not Disturb and clears them;
    "disconnect" drops the signal."""
    NOTES = [('Mail', 'Q3 numbers needed tonight', AMBER, 'M'),
             ('Calendar', 'Board prep in 5 min', COPPER, 'C'),
             ('Messages', 'Quick call? Now?', (120, 150, 110), 'M'),
             ('Mail', 'Re: Re: Re: urgent', AMBER, 'M')]

    def __init__(self, bg, grain, t0, t1, cue_stop, cue_off, cue_disc):
        super().__init__(bg, grain)
        self.t0, self.t1 = t0, t1
        self.cs, self.co, self.cd = cue_stop - t0, cue_off - t0, cue_disc - t0
        self.pb = (290, 120, 790, 1150)                           # phone body
        self.sb = (306, 136, 774, 1134)                           # screen
        x0, y0, x1, y1 = self.pb
        S = 2
        img = Image.new('RGBA', ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, (x1 - x0) * S - 1, (y1 - y0) * S - 1), 74 * S, fill=(8, 10, 14, 255),
                            outline=(78, 82, 90, 255), width=5 * S)
        sx0, sy0, sx1, sy1 = [v - o for v, o in zip(self.sb, (x0, y0, x0, y0))]
        scr = Image.new('RGBA', ((sx1 - sx0) * S, (sy1 - sy0) * S))
        g = np.linspace(0, 1, scr.height)[:, None]
        grad = (np.array([44, 36, 32]) * (1 - g) + np.array([16, 18, 24]) * g)
        arr = np.dstack([np.repeat(grad[..., i:i + 1], scr.width, 1) for i in range(3)] +
                        [np.full((scr.height, scr.width), 255)]).astype(np.uint8)
        scr = Image.fromarray(arr, 'RGBA')
        msk = Image.new('L', scr.size)
        ImageDraw.Draw(msk).rounded_rectangle((0, 0, scr.width - 1, scr.height - 1), 58 * S, fill=255)
        img.paste(scr, (sx0 * S, sy0 * S), msk)
        ImageDraw.Draw(img).rounded_rectangle(((540 - x0 - 60) * S, (sy0 + 16) * S, (540 - x0 + 60) * S,
                                               (sy0 + 50) * S), 17 * S, fill=(0, 0, 0, 255))   # camera island
        self.body = rgba_sprite(img.resize((x1 - x0, y1 - y0), Image.LANCZOS))
        sh = Image.new('L', (x1 - x0 + 160, y1 - y0 + 180))
        ImageDraw.Draw(sh).rounded_rectangle((80, 100, 80 + x1 - x0, 100 + y1 - y0), 74, fill=255)
        s_img = Image.new('RGBA', sh.size, INK + (0,))
        s_img.putalpha(sh.filter(ImageFilter.GaussianBlur(34)))
        self.shadow = rgba_sprite(s_img)
        self.time = Text('18:47', font('SemiBold', 30), CREAM, shadow=False)
        self.dnd = Text('Do Not Disturb', font('SemiBold', 30), CREAM, shadow=False)
        self.notes = []
        for app, body, col, letter in self.NOTES:
            self.notes.append(dict(app=Text(app, font('SemiBold', 26), CREAM, shadow=False),
                                   now=Text('now', font('Regular', 22), (170, 170, 160), shadow=False),
                                   body=Text(body, font('Regular', 25), (225, 222, 205), shadow=False),
                                   col=col, letter=Text(letter, font('Bold', 30), INK, shadow=False)))
        self.silenced = Text('Notifications silenced', font('Medium', 30), (210, 205, 190), shadow=False)
        self.disc = Text('Disconnected', font(f'{FONT_DIR}/DMSerifDisplay-Italic.ttf', 64), PEACH, shadow=False)

    def draw(self, fr, lt):
        e = out_quint(lt / 0.5)
        op = out_cubic(lt / 0.25)
        dy = (1 - e) * 90
        x0, y0, x1, y1 = self.pb
        blit(fr, self.shadow, x0 - 80, y0 - 100 + 40 + dy, op=0.7 * op)
        blit(fr, self.body, x0, y0 + dy, op=op)
        on = out_cubic((lt - self.co) / 0.22)                    # DND
        disc = out_cubic((lt - self.cd) / 0.3)
        # dim the screen when silenced
        if on > 0:
            dim = Layer((self.sb[0], self.sb[1] + dy, self.sb[2], self.sb[3] + dy))
            dim.rrect((self.sb[0], self.sb[1] + dy, self.sb[2], self.sb[3] + dy), 58, (6, 8, 12))
            dim.comp(fr, 0.45 * on * op)
        # status bar
        put_text(fr, self.time, 352, 196 + dy, op=op)
        ic = Layer((600, 160 + dy, 760, 215 + dy))
        sig_col = mix(CREAM, (110, 110, 110), disc)
        for k in range(3):                                       # wifi arcs
            r = 8 + 9 * k
            pts = [(672 + r * math.cos(a), 202 + dy - r * math.sin(a)) for a in np.linspace(math.radians(45),
                                                                                        math.radians(135), 12)]
            ic.lines([pts], sig_col, 4)
        ic.circle((672, 200 + dy), 3.5, sig_col)
        for k in range(4):                                       # signal bars
            hh = 8 + 5 * k
            ic.rrect((626 + 9 * k, 204 + dy - hh, 632 + 9 * k, 204 + dy), 2, sig_col)
        ic.rrect((700, 186 + dy, 742, 206 + dy), 5, sig_col, thick=2)
        ic.rrect((704, 190 + dy, 730, 202 + dy), 2, sig_col)
        if disc > 0:
            ic.lines([[(616, 214 + dy), (616 + 76 * disc, 214 + dy - 44 * disc)]], CREAM, 4)
        ic.comp(fr, op)
        # DND pill + toggle
        py = 286 + dy
        soft_box(fr, (330, py - 40, 750, py + 40), 40, (40, 44, 52), op=0.95 * op, shadow=0.3, blur=10, dy=4)
        moon = Layer((340, py - 30, 420, py + 30))
        moon.circle((378, py), 17, mix((150, 150, 150), PEACH, on))
        moon.circle((388, py - 7), 15, (40, 44, 52))
        moon.comp(fr, op)
        put_text(fr, self.dnd, 414, py + 11, op=op)
        tg = Layer((640, py - 30, 745, py + 30))
        tg.rrect((650, py - 22, 734, py + 22), 22, mix((80, 84, 92), PEACH, on))
        tg.circle((672 + 40 * on, py), 18, CREAM)
        tg.comp(fr, op)
        # notifications
        for i, n in enumerate(self.notes):
            ti = lt - (0.06 + 0.17 * i)
            if ti <= 0:
                continue
            pe = out_back(ti / 0.32, 1.2)
            out_k = out_cubic((lt - self.co - 0.05 * (len(self.notes) - 1 - i)) / 0.3)
            shake = 0.0
            if 0 < lt - self.cs < 0.5:
                shake = 5 * math.sin((lt - self.cs) * 70) * (1 - (lt - self.cs) / 0.5)
            ny = 360 + 118 * i + dy - (1 - pe) * 40
            nx = 324 + shake + out_k * 520
            nop = op * clamp(ti / 0.15) * (1 - out_k)
            if nop <= 0.01:
                continue
            soft_box(fr, (nx, ny, nx + 432, ny + 104), 24, (238, 234, 222), op=0.93 * nop, shadow=0.35 * nop,
                     blur=12, dy=5)
            ico = Layer((nx + 14, ny + 18, nx + 86, ny + 90))
            ico.rrect((nx + 18, ny + 24, nx + 74, ny + 80), 14, n['col'])
            ico.comp(fr, nop)
            put_text(fr, n['letter'], nx + 46, ny + 62, op=nop, align='c')
            blit_dark(fr, n['app'], nx + 92, ny + 44, nop)
            blit_dark(fr, n['now'], nx + 412 - n['now'].w, ny + 44, nop * 0.7)
            body = n['body']
            blit_dark(fr, body, nx + 92, ny + 82, nop)
        # silenced state
        if on > 0:
            mk = out_back((lt - self.co - 0.15) / 0.4, 1.4)
            if mk > 0:
                cy = 660 + dy
                big = Layer((440, cy - 110, 640, cy + 110))
                big.circle((540, cy), 72 * mk, PEACH)
                big.circle((540 + 30 * mk, cy - 26 * mk), 64 * mk, (20, 22, 28))
                big.comp(fr, op, glow=(AMBER, 26, 0.7))
                k2 = clamp((lt - self.co - 0.3) / 0.25) * (1 - disc)
                put_text(fr, self.silenced, 540, cy + 150, op=op * k2, align='c')
                put_text(fr, self.disc, 540, cy + 170, op=op * disc, s=0.9 + 0.1 * out_cubic((lt - self.cd) / 0.4),
                         align='c')


def blit_dark(fr, t, x, y, op):
    """Body text on the light notification card: draw it dark."""
    key = id(t)
    if key not in _dark_cache:
        a = t.a.copy()
        alpha = a[..., 3:4]
        a[..., :3] = alpha * (np.array([40, 44, 52], np.float32) / 255)
        _dark_cache[key] = a
    blit(fr, _dark_cache[key], x - t.ax, y - t.ay, op=op)


_dark_cache = {}
FONT_DIR = '.'


# ---------------------------------------------------------------- overlay on the face shot
class Battery:
    """Energy battery draining to empty on "burnout"."""

    def __init__(self, t0, t1, drain0, drain1):
        self.t0, self.t1, self.d0, self.d1 = t0, t1, drain0, drain1
        self.nums = {}
        self.label = Text('E N E R G Y', font('SemiBold', 22), PEACH, shadow=False)

    def draw(self, fr, t):
        if not (self.t0 <= t < self.t1):
            return
        lt = t - self.t0
        pe = out_back(lt / 0.3, 1.5)
        op = out_cubic(lt / 0.18) * in_out((self.t1 - t) / 0.2)
        lvl = 1 - 0.96 * in_out((t - self.d0) / (self.d1 - self.d0))
        cx, cy = 270, 128
        w, h = 430 * (0.8 + 0.2 * pe), 128 * (0.8 + 0.2 * pe)
        soft_box(fr, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 30, (18, 22, 30), op=0.82 * op,
                 shadow=0.5 * op, blur=16)
        L = Layer((cx - 220, cy - 70, cx + 220, cy + 70))
        bx0, by0, bx1, by1 = cx - 175, cy - 30, cx + 15, cy + 34
        L.rrect((bx0, by0, bx1, by1), 12, CREAM, thick=4)
        L.rrect((bx1 + 4, cy - 10, bx1 + 14, cy + 14), 4, CREAM)
        col = mix(PEACH, AMBER, (1 - lvl) / 0.5) if lvl > 0.5 else mix(AMBER, RED, (0.5 - lvl) / 0.3)
        blink = 1.0
        if t > self.d1:
            blink = 0.55 + 0.45 * math.cos((t - self.d1) * 2 * math.pi * 3)
        fw = (bx1 - bx0 - 16) * lvl
        if fw > 2:
            L.rrect((bx0 + 8, by0 + 8, bx0 + 8 + fw, by1 - 8), 6, col)
        L.comp(fr, op * blink if t > self.d1 else op, glow=(col, 14, 0.5 if lvl < 0.3 else 0.2))
        pct = int(round(lvl * 100))
        if pct not in self.nums:
            self.nums[pct] = Text(f'{pct}%', font('SemiBold', 52), CREAM if pct > 30 else mix(AMBER, RED, (30 - pct) / 25))
        put_text(fr, self.label, cx + 48, cy - 16, op=op)
        put_text(fr, self.nums[pct], cx + 46, cy + 36, op=op)


# ---------------------------------------------------------------- transitions
def _zoom(img, z, cy=900):
    if abs(z - 1) < 1e-4:
        return img
    M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _blur(img, sigma):
    if sigma < 0.5:
        return img
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma / 4)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) * 0.6 + cv2.GaussianBlur(
        img, (0, 0), min(sigma, 3)) * 0.4


def flash_zoom(img, k):
    """k: 0 = untouched, 1 = peak of the transition. Over-exposure + push + defocus (reference 3)."""
    k2 = k * k
    img = _zoom(img, 1 + 0.10 * k2)
    img = _blur(img, 14 * k2)
    w = np.array([255, 238, 214], np.float32)
    return img + (w - img) * (0.92 * k2)


def whip(img, k, direction):
    """Vertical whip: direction -1 = leaving upwards, +1 = arriving from below."""
    off = direction * H * 0.42 * k * k
    M = np.float32([[1, 0, 0], [0, 1, off]])
    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ln = int(2 + 150 * k)
    if ln > 2:
        img = cv2.blur(img, (1, ln))
    return img + (np.array([255, 238, 214], np.float32) - img) * (0.25 * k * k)
