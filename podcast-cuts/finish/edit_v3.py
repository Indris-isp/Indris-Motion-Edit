#!/usr/bin/env python3
"""Edit v3: a motion-graphic piece built to the references (see ../reference-analysis/QA.md).

About 58% of the running time is full-screen graphics in the references' three looks
(peach cards, dark glowing line art, white heavy type); the rest is the A-roll with
UI overlays. Captions use one blur-in motion everywhere: slower, softer, and with a
smooth exit.

usage: edit_v3.py RAWCUT.mp4 WORDS.json FONT_DIR ASSET_DIR OUT.mp4
       edit_v3.py ... OUT_DIR --stills T1,T2,...      (PNG stills for approval)
"""
import json, math, os, re, subprocess, sys, tempfile
import numpy as np
import cv2
from PIL import Image
import motion as M
from motion import T, F, clamp, out_cubic, in_out, lerp

W, H, FPS = 1080, 1920, 24

# ---------------------------------------------------------------- script (| = hero)
SPEC = """I should have|stopped
and say, Anna,
you are in a|burnout.
Is there one thing
that you would have done|differently?
This is quite|personal
for me because it's
my own|experience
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
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
tidy = lambda s: s.rstrip('.,')


def load_words(path):
    ws = []
    for w in json.load(open(path)):
        if w['w'].startswith('-') and ws:
            ws[-1] = dict(ws[-1], w=ws[-1]['w'] + w['w'], e=w['e'])
        else:
            ws.append(dict(w))
    return ws


def build_chunks(words):
    chunks, i = [], 0
    for line in SPEC.splitlines():
        b, _, h = line.partition('|')
        parts = []
        for role, txt in (('base', b), ('hero', h)):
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
        end = nxt[0]['words'][0]['s'] - 0.04 if nxt else 1e9
        out.append(dict(parts=c, start=allw[0]['s'] - 0.12, end=min(end, allw[-1]['e'] + 0.9),
                        text=' '.join(w['w'] for w in allw)))
    return out


def find(chunks, txt):
    return next(k for k, c in enumerate(chunks) if c['text'].startswith(txt))


def word_t(words, w, after=0.0):
    return next(x['s'] for x in words if norm(x['w']) == norm(w) and x['s'] >= after)


# ---------------------------------------------------------------- caption looks
INK = (15, 21, 30)
STYLES = {
    'face': dict(base=('inter:SemiBold', 54, (255, 252, 218)), hero=('dmsi', 150, (255, 211, 168)),
                 base_shadow=(INK, 16, 0.8, 4), hero_shadow=(INK, 22, 0.95, 5),
                 hero_glow=[((240, 138, 62), 16, 0.85), ((255, 178, 122), 5, 0.55)]),
    'peach': dict(base=('play:Medium', 60, (50, 30, 22)), hero=('dmsi', 150, (232, 100, 31)),
                  base_shadow=None, hero_shadow=None, hero_glow=None),
    'dark': dict(base=('play:Medium', 60, (244, 230, 214)), hero=('dmsi', 150, (255, 140, 66)),
                 base_shadow=None, hero_shadow=None,
                 hero_glow=[((255, 110, 40), 16, 0.8), ((255, 170, 110), 5, 0.5)]),
}
SIG = (0, 2, 4, 7, 11, 16, 22)
FACE_POS, SPLIT_POS = (1290, 1410), (932, 1052)
SPLITS = [(12.625, 18.625), (49.25, 53.375)]
IN_BASE, IN_HERO, OUT_DUR = 0.55, 0.70, 0.32


class Captions:
    """Every word: blur 16 -> 0, rise 12 px, scale 1.04 -> 1 over 0.55 s (hero: 22 px blur,
    scale 1.10 -> 1 over 0.70 s). Exit over 0.32 s: fade, blur out, drift up."""

    def __init__(self, chunks, plan):
        self.chunks, self.plan = chunks, plan     # plan[k] = dict(style, yb, yh, hs, hide_hero, t0, t1) or None
        self.cache = {}

    def items(self, k, split):
        key = (k, split)
        if key in self.cache:
            return self.cache[key]
        p = self.plan[k]
        st = STYLES[p['style']]
        yb, yh = (p['yb'], p['yh'])
        if p['style'] == 'face':
            yb, yh = SPLIT_POS if split else FACE_POS
        out = []
        for part in self.chunks[k]['parts']:
            if part['role'] == 'base':
                fn, size, col = st['base']
                fnt = F(fn, p.get('bs', size))
                ws = [tidy(w['w']) if j == len(part['words']) - 1 else w['w'] for j, w in enumerate(part['words'])]
                sps = [T(w, fnt, col, shadow=st['base_shadow'], sig=SIG) for w in ws]
                sp = fnt.getlength(' ')
                x = W / 2 - (sum(s.w for s in sps) + sp * (len(sps) - 1)) / 2
                for w, s in zip(part['words'], sps):
                    out.append(dict(sp=s, x=x, y=yb, t=w['s'], hero=False))
                    x += s.w + sp
            elif not p.get('hide_hero'):
                fn, size, col = st['hero']
                txt = tidy(' '.join(w['w'] for w in part['words']))
                size = p.get('hs', size)
                while F(fn, size).getlength(txt) > 940:
                    size -= 6
                s = T(txt, F(fn, size), col, glow=st['hero_glow'], shadow=st['hero_shadow'], sig=SIG)
                out.append(dict(sp=s, x=W / 2 - s.w / 2, y=yh, t=part['words'][0]['s'], hero=True))
        self.cache[key] = out
        return out

    def draw(self, fr, t, split):
        for k, c in enumerate(self.chunks):
            p = self.plan[k]
            if p is None or not (p['t0'] <= t < p['t1']):
                continue
            x = clamp((p['t1'] - t) / OUT_DUR)
            xo = in_out(x)
            for it in self.items(k, split):
                dt = t - max(it['t'] - 0.12, p['t0'])
                if dt <= 0:
                    continue
                dur = IN_HERO if it['hero'] else IN_BASE
                e = out_cubic(dt / dur)
                op = in_out(dt / (dur * 0.7)) * xo
                blur = (22 if it['hero'] else 16) * (1 - e) + 12 * (1 - xo)
                dy = (14 if it['hero'] else 12) * (1 - e) - 10 * (1 - x)
                s = (1.10 - 0.10 * e) if it['hero'] else (1.04 - 0.04 * e)
                yo = 0
                if 'stack' in p:                       # "working, working, working"
                    age = sum(out_cubic((t - ts + 0.12) / 0.4) for ts in p['stack'] if ts > it['t'])
                    s *= 1 - 0.12 * min(age, 2.5)
                    yo = -125 * age
                    op *= 1 - 0.32 * age
                it['sp'].put(fr, it['x'], it['y'] + dy + yo, 'l', s=s, op=op, blur=blur)


# ---------------------------------------------------------------- film burns / audio
BURNS = [(4.042, 'fb188', 17), (24.54, 'fb332', 20), (49.25, 'fb300', 24)]


class Burns:
    def __init__(self, assets):
        self.clips = []
        for tc, name, peak in BURNS:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{assets}/burn/{name}.mp4', '-vf',
                                'scale=-2:1920,crop=1080:1920', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               capture_output=True, check=True).stdout
            fr = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
            lum = fr[:, ::16, ::16].mean(axis=(1, 2, 3))
            act = np.nonzero(lum > 1.5)[0]
            self.clips.append(dict(t0=tc - (peak - act[0]) / FPS, frames=fr[act[0]:act[-1] + 1]))

    def apply(self, fr, n):
        t = n / FPS
        for c in self.clips:
            k = int(round((t - c['t0']) * FPS))
            if 0 <= k < len(c['frames']):
                b = c['frames'][k].astype(np.float32)
                fr[:] = 255 - (255 - fr) * (255 - b) / 255


def mix_audio(raw, assets, sfx, path_out, dur, fade):
    sr = 48000
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', raw, '-vn', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    mix = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    for t, name, peak_db, maxlen in sfx:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{assets}/sfx/{name}.wav', '-ac', '2', '-ar', str(sr),
                            '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        s = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
        env = np.convolve(np.abs(s).mean(1), np.ones(480) / 480, 'same')
        pk = int(env.argmax())
        s = s[:pk + int(maxlen * sr)]
        fl = min(len(s), int(0.25 * sr))
        s[-fl:] *= np.linspace(1, 0, fl)[:, None]
        s *= 10 ** (peak_db / 20) / max(np.abs(s).max(), 1e-6)
        st = int(round(t * sr)) - pk
        a0, b0 = max(st, 0), min(st + len(s), len(mix))
        if b0 > a0:
            mix[a0:b0] += s[a0 - st:b0 - st]
    tmp = path_out + '.f32'
    mix.astype(np.float32).tofile(tmp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', tmp, '-af',
                    f'alimiter=limit=0.75:attack=1:release=40:level=false,afade=t=out:st={dur - fade:.3f}:d={fade}',
                    '-c:a', 'pcm_s16le', path_out], check=True)
    os.remove(tmp)


# ---------------------------------------------------------------- the edit
class Edit:
    FADE = 0.45
    TR = 3.5 / FPS

    def __init__(self, words_path, font_dir, assets):
        M.FONT_DIR = font_dir
        self.words = ws = load_words(words_path)
        self.chunks = ch = build_chunks(ws)
        wt = lambda w, a=0.0: word_t(ws, w, a)
        brands = [wt(b) for b in ('KitKat', 'Rothmans', 'Dunhill', 'Vogue', 'Heineken', 'Nespresso')]
        self.brands = brands
        self.scenes = [
            (M.Burnout(2.84, 4.042, hit=wt('burnout')), ('dark', 1180, 1330)),
            (M.BrandCarousel(9.06, 18.625, fly0=10.45, names=brands), ('peach', 905, 1045)),
            (M.Career(20.52, 24.54, wt('left'), wt('much'), 23.10), ('peach', 1330, 1470)),
            (M.Gauge(24.54, 27.10), ('dark', 1230, 1370)),
            (M.Clock(27.10, 29.042), ('dark', 1190, 1410)),
            (M.Performance(32.42, 34.18), ('peach', 1330, 1470)),
            (M.Holiday(39.92, 42.583, wt('break', 39), wt('longer'), wt('holiday')), ('peach', 1400, 1530)),
            (M.SelfWorth(42.583, 45.44, hero_t=wt('self-worth')), ('peach', 870, 1040)),
            (M.WellBeingList(45.44, 49.25, [wt('health', 45), wt('mental'), wt('physical')]), ('peach', 520, 0)),
            (M.Corporate(51.38, 53.375, dict(who=wt('who'), corporate=wt('corporate'), pressure=wt('pressure', 51),
                                             high=wt('high'))), None),
            (M.Phone(53.375, 56.90, wt('stop', 53), wt('off', 54), wt('disconnect')), ('peach', 1290, 1420)),
        ]
        # (time, kind): flash | whip | push | cut  (film burns handled separately)
        self.trans = [(2.84, 'flash'), (9.06, 'flash'), (18.625, 'flash'), (27.10, 'whip'), (29.042, 'flash'),
                      (32.42, 'flash'), (34.18, 'flash'), (39.92, 'flash'), (42.583, 'push'), (45.44, 'push'),
                      (53.375, 'whip'), (56.90, 'flash')]
        self.battery = M.BatteryUI(38.24, 39.92, 38.40, 39.00)
        self.brackets = M.Brackets(wt('look') - 0.05, 58.30, (380, 500, 740, 940))
        self.punches = [(38.78, 39.292, 760)]
        self.caps = Captions(ch, self.plan())
        self.burns = Burns(assets)
        self.sfx = self.sound(wt, brands)

    # segment for each chunk: the one holding the middle of its span; clamp to it
    def segments(self):
        segs, t = [], 0.0
        for sc, cap in self.scenes:
            if sc.t0 > t:
                segs.append((t, sc.t0, None, None))
            segs.append((sc.t0, sc.t1, sc, cap))
            t = sc.t1
        segs.append((t, 1e9, None, None))
        return segs

    def plan(self):
        segs, ch = self.segments(), self.chunks
        plan = []
        for k, c in enumerate(ch):
            mid = (c['start'] + c['end']) / 2
            a, b, sc, cap = next(s for s in segs if s[0] <= mid < s[1])
            p = dict(t0=max(c['start'], a), t1=min(c['end'], b))
            if sc is None:
                p.update(style='face', yb=0, yh=0)
            elif cap is None:
                p = None
            else:
                p.update(style=cap[0], yb=cap[1], yh=cap[2])
            plan.append(p)
        hide = lambda txt: plan.__setitem__(find(ch, txt), None)
        for b in ('like KitKat', 'like Rothmans', 'Dunhill', 'Vogue', 'Heineken', 'Nespresso',
                  'mental well-being', 'physical well-being'):
            hide(b)
        plan[find(ch, "It's your")].update(hide_hero=True, bs=70)
        plan[find(ch, 'because value is')].update(hs=200, bs=64)
        plan[find(ch, 'my own')].update(hs=180, bs=66, yb=880, yh=1060)
        plan[find(ch, 'of having worked')].update(hs=160, bs=60, yb=1360, yh=1510)
        wk = [k for k, c in enumerate(ch) if c['text'] == 'working,']
        for k in wk:
            plan[k].update(t1=plan[wk[-1]]['t1'], stack=[ch[j]['parts'][0]['words'][0]['s'] for j in wk])
        return plan

    def sound(self, wt, brands):
        sw = lambda t, lv=-10: (t, 'quick-swoosh-accent', lv, 0.6)
        return [
            sw(2.84), (wt('burnout') + 0.0, 'drum-deep-impact', -8, 1.6),
            (4.042, 'short-wind-swoosh', -9, 1.0),
            sw(9.06), (10.62, 'quick-air-woosh', -13, 1.0), (10.9, 'sweeping-sparkle', -17, 1.2),
            *[(b - 0.18, 'quick-swoosh-accent', -15, 0.5) for b in brands],
            *[(b + 0.12, 'pops-whoosh-light-pop', -12, 0.3) for b in brands],
            sw(18.625), (20.56, 'quick-swoosh', -13, 0.8), (wt('left'), 'quick-swoosh', -13, 0.8), (wt('left') + 0.65, 'pops-whoosh-light-pop', -12, 0.3),
            (23.12, 'quick-air-woosh', -15, 0.8),
            (24.54, 'quick-swoosh', -11, 1.0), (25.0, 'pulsating-bass-transition', -18, 2.0),
            sw(27.10), *[sw(ts, -13) for ts in (27.16, 27.72, 28.20)],
            sw(29.042), sw(32.42), (33.6, 'sweeping-sparkle', -15, 1.2), *[(32.42 + 0.55 + 0.11 * i, 'hard-pop-click', -17, 0.2) for i in range(5)], sw(34.18),
            (38.84, 'short-bass-hit', -14, 1.0),
            sw(39.92), (40.3, 'quick-air-woosh', -17, 1.0), (42.04, 'pops-whoosh-light-pop', -11, 0.3),
            (42.583, 'quick-air-woosh', -11, 0.8), (wt('self-worth') + 0.1, 'sparkle-transition', -17, 1.2),
            (45.44, 'quick-air-woosh', -11, 0.8),
            *[(t + 0.35, 'click-box-check', -7, 0.3) for t in (wt('health', 45), wt('mental'), wt('physical'))],
            *[(t - 0.1, 'quick-swoosh-accent', -16, 0.5) for t in (wt('health', 45), wt('mental'), wt('physical'))],
            (49.25, 'quick-swoosh', -11, 1.0),
            (wt('corporate') - 0.05, 'quick-swoosh', -11, 0.8), (wt('high') + 0.05, 'short-bass-hit', -12, 1.0),
            sw(53.375), *[(53.375 + 0.35 + 0.16 * i + 0.1, 'message-pop', -8, 0.4) for i in range(4)],
            (wt('off', 54), 'light-switch-tap', -2, 0.6), (wt('disconnect'), 'electric-pop', -9, 0.5),
            sw(56.90), (wt('look') + 0.15, 'select-click', -10, 0.3),
            (60.70, 'undertone-bass', -5, 1.8),
        ]

    def scene_at(self, t):
        return next((sc for sc, _ in self.scenes if sc.t0 <= t < sc.t1), None)

    def frame(self, raw, n, dur):
        t = n / FPS
        sc = self.scene_at(t)
        if sc is not None:
            fr = sc.render(t)
        else:
            fr = raw
            for a, b, cy in self.punches:
                if a <= t < b:
                    e = out_cubic((t - a) / 0.14)
                    z = 1 + 0.085 * e
                    Mx = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * cy]])
                    fr = cv2.warpAffine(fr, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                    fr *= 1 - 0.07 * e
            self.battery.draw(fr, t)
            self.brackets.draw(fr, t)
        split = sc is None and any(a <= t < b for a, b in SPLITS)
        self.caps.draw(fr, t, split)
        for Tt, kind in self.trans:
            if Tt - self.TR <= t < Tt + self.TR:
                k = clamp((t - (Tt - self.TR)) / self.TR if t < Tt else (Tt + self.TR - t) / self.TR)
                side = -1 if t < Tt else 1
                if kind == 'flash':
                    fr = M.flash(fr, k)
                elif kind == 'whip':
                    fr = M.slide(fr, k, side, 1)
                elif kind == 'push':
                    fr = M.slide(fr, k, side, 0)
        self.burns.apply(fr, n)
        if t > dur - self.FADE:
            fr *= in_out((dur - t) / self.FADE)
        return np.clip(fr + 0.5, 0, 255).astype(np.uint8)

    def graphics_share(self, dur):
        return sum(sc.t1 - sc.t0 for sc, _ in self.scenes) / dur


def main():
    raw, words, fonts, assets, out = sys.argv[1:6]
    stills, rng = None, None
    if '--range' in sys.argv:
        k = sys.argv.index('--range')
        rng = (float(sys.argv[k + 1]), float(sys.argv[k + 2]))
    if '--stills' in sys.argv:
        stills = sorted({int(round(float(v) * FPS)) for v in sys.argv[sys.argv.index('--stills') + 1].split(',')})
    ed = Edit(words, fonts, assets)
    nframes = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries',
                                  'stream=nb_read_packets', '-of', 'csv=p=0', raw],
                                 capture_output=True, text=True).stdout.strip())
    dur = nframes / FPS
    print(f'graphics: {ed.graphics_share(dur) * 100:.1f}% of {dur:.2f} s')
    enc = wav = None
    if stills is None:
        wav = tempfile.mktemp(suffix='.wav')
        mix_audio(raw, assets, ed.sfx, wav, dur, ed.FADE)
        enc = subprocess.Popen(
            ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
             '-i', '-', *(['-ss', f'{math.ceil(rng[0] * FPS - 1e-9) / FPS:.4f}'] if rng else []), '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
             '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
            stdin=subprocess.PIPE)
    else:
        os.makedirs(out, exist_ok=True)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', raw, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if rng and not (rng[0] * FPS <= n < rng[1] * FPS):
            n += 1
            if n >= rng[1] * FPS:
                break
            continue
        if stills is not None and n not in stills:
            n += 1
            if n > stills[-1]:
                break
            continue
        img = ed.frame(np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32), n, dur)
        if stills is not None:
            Image.fromarray(img).save(f'{out}/f{n:05d}.png')
        else:
            enc.stdin.write(img.tobytes())
            if n % 120 == 0:
                print(f'{n}/{nframes}', flush=True)
        n += 1
    dec.stdout.close()
    dec.wait()
    if enc:
        enc.stdin.close()
        enc.wait()
        os.remove(wav)


if __name__ == '__main__':
    main()
