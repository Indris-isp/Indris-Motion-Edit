#!/usr/bin/env python3
"""Burn "On Air Neon" captions (option 1) onto the vertical raw cut.

Each caption = a small line of setup words + one big hero word, revealed word
by word exactly as spoken (word timings from speech-to-text).

usage: burn_captions.py RAWCUT.mp4 WORDS.json FONT_DIR OUT.mp4 [--still T OUT.png]
"""
import json, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAW, WORDS, FONTS, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 24
INTER_SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
HERO_FONT = f'{FONTS}/DMSerifDisplay-Italic.ttf'

BASE_SIZE, HERO_SIZE, HERO_MAX_W = 54, 150, 940
BASE_COL, HERO_COL = (255, 252, 218), (255, 211, 168)        # Neon Cream / Peach
GLOW_OUTER = ((240, 138, 62), 16, 0.85)                       # amber halo (was r28 x2.2)
GLOW_INNER = ((255, 178, 122), 5, 0.55)                       # tight core (was r8 x1.6)
SHADOW = ((15, 21, 30), 16, 0.80, 4)                          # Studio Ink
HERO_SHADOW = ((15, 21, 30), 22, 0.95, 5)                     # a touch denser behind hero words
if '--old-glow' in sys.argv:                                  # previous, stronger glow (for comparison)
    GLOW_OUTER, GLOW_INNER = ((240, 138, 62), 28, 2.2), ((255, 178, 122), 8, 1.6)

# y positions of the base line / hero word (text baseline)
POS_NORMAL = (1290, 1410)      # below chins, clear of the bottom UI zone; tight 120 px line gap
POS_SPLIT = (932, 1052)     # on the split-screen divider, above the guests' heads
SPLITS = [(12.625, 18.625), (49.25, 53.375)]

# caption chunks: "setup words|hero word" -- consumed in order against the transcript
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

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
tidy = lambda s: s.rstrip('.,')                    # drop trailing , . (keep ?)


def load_words():
    ws = []
    for w in json.load(open(WORDS)):
        if w['w'].startswith('-') and ws:           # "self" "-worth" -> "self-worth"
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
    assert i == len(words), f'{len(words) - i} words not captioned'
    for k, c in enumerate(chunks):
        allw = [w for p in c for w in p['words']]
        c_start = allw[0]['s'] - 0.06
        nxt = chunks[k + 1] if k + 1 < len(chunks) else None
        c_end = (nxt[0]['words'][0]['s'] - 0.06) if nxt else 1e9
        c_end = min(c_end, allw[-1]['e'] + 0.8)     # clear the screen in long pauses
        chunks[k] = dict(parts=c, start=c_start, end=c_end)
    return chunks


# ------------------------------------------------------------------ rendering
def patch(txt, fnt, col, glow):
    """RGBA patch (premultiplied float) of one word incl. shadow / glow."""
    pad = 70
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=fnt, anchor='ls')
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    mask = Image.new('L', (w, h)); ImageDraw.Draw(mask).text((pad - x0, pad - y0), txt, font=fnt, fill=255, anchor='ls')
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sc, sr, so, sdy = HERO_SHADOW if glow else SHADOW
    sa = mask.filter(ImageFilter.GaussianBlur(sr)).point(lambda v: int(v * so))
    sl = Image.new('RGBA', (w, h), sc + (0,)); sl.putalpha(sa)
    out.alpha_composite(sl, (0, sdy))
    if glow:
        for gc, gr, gs in (GLOW_OUTER, GLOW_INNER):
            ga = mask.filter(ImageFilter.GaussianBlur(gr)).point(lambda v: min(255, int(v * gs)))
            gl = Image.new('RGBA', (w, h), gc + (0,)); gl.putalpha(ga); out.alpha_composite(gl)
    tl = Image.new('RGBA', (w, h), col + (0,)); tl.putalpha(mask); out.alpha_composite(tl)
    a = np.asarray(out, np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    # anchor: baseline-left of the text inside the patch
    return a, (pad - x0, pad - y0), x1 - x0


def layout(chunk, split):
    yb, yh = POS_SPLIT if split else POS_NORMAL
    fb = ImageFont.truetype(INTER_SEMI, BASE_SIZE)
    items = []
    for p in chunk['parts']:
        if p['role'] == 'base':
            pats = [patch(tidy(w['w']) if j == len(p['words']) - 1 else w['w'], fb, BASE_COL, False)
                    for j, w in enumerate(p['words'])]
            space = fb.getlength(' ')
            total = sum(q[2] for q in pats) + space * (len(pats) - 1)
            x = W / 2 - total / 2
            for w, (arr, (ax, ay), tw) in zip(p['words'], pats):
                items.append(dict(arr=arr, x=x - ax, y=yb - ay, s=w['s'], hero=False))
                x += tw + space
        else:
            txt = tidy(' '.join(w['w'] for w in p['words']))
            size = HERO_SIZE
            while ImageFont.truetype(HERO_FONT, size).getlength(txt) > HERO_MAX_W:
                size -= 6
            arr, (ax, ay), tw = patch(txt, ImageFont.truetype(HERO_FONT, size), HERO_COL, True)
            items.append(dict(arr=arr, x=W / 2 - tw / 2 - ax, y=yh - ay, s=p['words'][0]['s'], hero=True))
    return items


ease = lambda p: 1 - (1 - min(max(p, 0), 1)) ** 3


def draw(frame, items, t, fade_out):
    for it in items:
        p = (t - (it['s'] - 0.03)) / (0.18 if it['hero'] else 0.12)
        if p <= 0:
            continue
        e = ease(p)
        op = e * fade_out
        arr, x, y = it['arr'], it['x'], it['y']
        if it['hero']:                                  # scale 0.9 -> 1.0 from its centre
            s = 0.9 + 0.1 * e
            if s < 0.999:
                h0, w0 = arr.shape[:2]
                im = Image.fromarray((arr * 255).astype(np.uint8), 'RGBA')
                nw, nh = max(1, int(w0 * s)), max(1, int(h0 * s))
                arr = np.asarray(im.resize((nw, nh), Image.BICUBIC), np.float32) / 255
                x, y = x + (w0 - nw) / 2, y + (h0 - nh) / 2
        else:
            y = y + (1 - e) * 14                        # small rise
        xi, yi = int(round(x)), int(round(y))
        h0, w0 = arr.shape[:2]
        fx0, fy0, fx1, fy1 = max(xi, 0), max(yi, 0), min(xi + w0, W), min(yi + h0, H)
        if fx1 <= fx0 or fy1 <= fy0:
            continue
        a = arr[fy0 - yi:fy1 - yi, fx0 - xi:fx1 - xi] * op
        region = frame[fy0:fy1, fx0:fx1]
        region[:] = a[..., :3] * 255 + region * (1 - a[..., 3:4])


def main():
    words = load_words()
    chunks = build_chunks(words)
    cache = {}
    still = '--still' in sys.argv
    if still:
        k = sys.argv.index('--still'); t_still, png = float(sys.argv[k + 1]), sys.argv[k + 2]
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', RAW, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = None if still else subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
         '-i', '-', '-i', RAW, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
         '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        t = n / FPS
        if still and abs(t - t_still) > 0.5 / FPS:
            n += 1; continue
        frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        split = any(a <= t < b for a, b in SPLITS)
        for k, c in enumerate(chunks):
            if c['start'] <= t < c['end'] + 2 / FPS:
                key = (k, split)
                if key not in cache:
                    cache[key] = layout(c, split)
                fade = 1.0 if t < c['end'] else 1 - (t - c['end']) / (2 / FPS)
                draw(frame, cache[key], t, fade)
        out = np.clip(frame, 0, 255).astype(np.uint8)
        if still:
            Image.fromarray(out).save(png); break
        enc.stdin.write(out.tobytes())
        n += 1
    dec.stdout.close(); dec.wait()
    if enc:
        enc.stdin.close(); enc.wait()
    print(f'{len(chunks)} captions, {n} frames')


if __name__ == '__main__':
    main()
