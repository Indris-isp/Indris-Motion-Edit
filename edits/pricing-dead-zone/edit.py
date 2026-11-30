"""Raw cut: "The pricing dead zone" (solo talking-head, "How to Price Your Digital Product So It Actually Sells").

House style: `.claude/skills/premium-short-form`, mode B (visual storytelling) pacing, RAW CUT ONLY:
hard cuts on the word, punch-in rotation to hide jump cuts, slow push on every shot, face-tracked 9:16 reframe.
No captions, graphics, grade or B-roll yet; those are the next pass.

    python3 edit.py                   -> out/pricing_dead_zone_rawcut_1080x1920.mp4
    python3 edit.py --still 1.0,20.0  -> out/still_*.png (output-time stills)

Source: Drive file 1v6zArIZtV-MeQ4TPbmY4ePPOp3ei5oX4 (1920x960, 24 fps, 19:33), expected at src/source.mp4.
All times below are SOURCE seconds. Face positions come from analysis/face_track.json (Haar, 4 fps).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src/source.mp4')
OUT = os.path.join(HERE, 'out/pricing_dead_zone_rawcut_1080x1920.mp4')
W, H, FPS = 1080, 1920, 24
SW, SH = 1920, 960

# ------------------------------------------------------------------ the cut
# Each beat: (src_in, src_out, zoom_start, zoom_end, words). zoom 1.0 = full source height in a 9:16 window.
# Consecutive beats from the same source shot alternate ~1.0 / ~1.2+ so every jump cut reads as a punch-in.
BEATS = [
    # HOOK: the number
    (5.60,   6.64,   1.00, 1.03, "Now I've sold over"),
    (6.64,   8.82,   1.15, 1.20, "$24 MILLION worth of digital products."),
    (9.08,   11.98,  1.05, 1.12, "I've tried literally EVERY PRICE POINT known to man."),
    # the price list, one punch per number (gaps between numbers removed)
    (12.04,  13.10,  1.00, 1.02, "$27,"),
    (13.22,  14.14,  1.22, 1.24, "$57,"),
    (14.50,  15.84,  1.02, 1.04, "$197,"),
    (15.92,  17.10,  1.28, 1.30, "$1,000,"),
    (17.26,  18.38,  1.06, 1.12, "$75,000."),
    # PROBLEM
    (43.15,  45.00,  1.00, 1.04, "The reasons why your very good products"),
    (45.00,  47.72,  1.14, 1.18, "that have a lot of VALUE aren't SELLING"),
    (47.72,  50.60,  1.05, 1.10, "is because you have chosen a price point that is in the"),
    (50.60,  51.42,  1.20, 1.23, "PRICING DEAD ZONE."),
    (51.64,  53.30,  1.00, 1.03, "And no matter how much MARKETING you do,"),
    (53.30,  54.56,  1.10, 1.12, "no matter how much PITCHING you do,"),
    (54.56,  56.00,  1.20, 1.23, "no matter how much PROMOTION you do,"),
    (56.18,  59.17,  1.00, 1.08, "your product will NOT SELL if it's in the pricing dead zone."),
    # DEFINE
    (75.78,  77.46,  1.00, 1.03, "This pricing dead zone is"),
    (77.46,  79.29,  1.14, 1.17, "anywhere from $297"),
    (81.36,  84.07,  1.02, 1.08, "to about right under $1,000."),
    # SOLUTION
    (164.10, 165.80, 1.00, 1.03, "$197 and below is"),
    (165.80, 167.98, 1.14, 1.18, "the pricing SWEET SPOT for volume."),
    (170.96, 174.06, 1.00, 1.06, "Because you're leveraging an IMPULSE PURCHASE."),
    (179.02, 181.02, 1.14, 1.17, "It's not such a big price point that"),
    (181.02, 183.49, 1.02, 1.07, "there needs to be a lot of THOUGHT around it."),
    (418.83, 421.42, 1.00, 1.05, "Charge $27, even $97 is better."),
    (421.66, 423.34, 1.24, 1.28, "But $27, it WILL MOVE."),
    # PROOF
    (447.82, 449.10, 1.00, 1.03, "$1,000 A DAY"),
    (449.10, 450.99, 1.22, 1.26, "from a $27 product is very plausible."),
    (450.99, 451.80, 1.04, 1.07, "It happens all the time."),
    # TURN
    (565.28, 566.52, 1.30, 1.33, "$25 MILLION later,"),
    (566.52, 568.86, 1.00, 1.04, "I'm convinced that especially if you're a BEGINNER"),
    (572.70, 574.22, 1.20, 1.25, "you should start by PRICING FOR VOLUME."),
    # THESIS
    (469.90, 471.72, 1.00, 1.09, "You're actually making MORE MONEY by CHARGING LESS."),
]
# audio segments = runs of contiguous beats
SEGMENTS = []
for a, b, *_ in BEATS:
    if SEGMENTS and abs(SEGMENTS[-1][1] - a) < 1e-6: SEGMENTS[-1][1] = b
    else: SEGMENTS.append([a, b])

# output timeline (frame-exact): beat i occupies frames [F[i], F[i+1])
_t = np.cumsum([0] + [b - a for a, b, *_ in BEATS])
FRAMES = [int(round(x * FPS)) for x in _t]
DUR = FRAMES[-1] / FPS


# ------------------------------------------------------------------ face track (smoothed, cut-aware)
def load_track():
    raw = json.load(open(os.path.join(HERE, 'analysis/face_track.json')))
    t = np.array([r[0] for r in raw])
    cx = np.array([r[1] if r[1] is not None else np.nan for r in raw])
    cy = np.array([r[2] if r[2] is not None else np.nan for r in raw])
    for arr in (cx, cy):                                         # fill gaps
        ok = ~np.isnan(arr)
        arr[~ok] = np.interp(t[~ok], t[ok], arr[ok])
    # split into runs at jumps (source cuts / whips), smooth inside each run
    brk = np.where(np.abs(np.diff(cx)) > 140)[0] + 1
    out_x, out_y = cx.copy(), cy.copy()
    for s, e in zip(np.r_[0, brk], np.r_[brk, len(t)]):
        for src, dst in ((cx, out_x), (cy, out_y)):
            seg = src[s:e]
            k = min(5, len(seg))                                 # ~1.25 s window
            if k > 1:
                pad = np.pad(seg, (k // 2, k - 1 - k // 2), mode='edge')
                med = np.array([np.median(pad[i:i + k]) for i in range(len(seg))])
                dst[s:e] = np.convolve(np.pad(med, (k // 2, k - 1 - k // 2), mode='edge'), np.ones(k) / k, 'valid')
    return t, out_x, out_y

TT, TX, TY = load_track()
def face_at(ts):
    i = int(np.clip(round(ts * 4), 0, len(TT) - 1))           # nearest sample: never blends across a source cut
    return TX[i], TY[i]


def frame_for(img, ts, z):
    ch = SH / z; cw = ch * 9 / 16
    fx, fy = face_at(ts)
    x0 = float(np.clip(fx - cw / 2, 0, SW - cw))
    y0 = float(np.clip(fy - 0.36 * ch, 0, SH - ch))
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).filter(
        ImageFilter.UnsharpMask(radius=2.0, percent=55, threshold=2))


def smooth(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def read_beat(a, n):
    """n frames of the source starting at src time a (frame-accurate seek)."""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.4f}', '-i', SRC, '-frames:v', str(n + 2),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL)
    frames, last = [], None
    for _ in range(n):
        b = p.stdout.read(SW * SH * 3)
        if len(b) == SW * SH * 3: last = Image.fromarray(np.frombuffer(b, np.uint8).reshape(SH, SW, 3))
        frames.append(last)
    p.stdout.close(); p.wait()
    return frames


def render_frames(write):
    for i, (a, b, z0, z1, words) in enumerate(BEATS):
        n = FRAMES[i + 1] - FRAMES[i]
        for k, img in enumerate(read_beat(a, n)):
            u = k / max(1, n - 1)
            write(frame_for(img, a + k / FPS, z0 + (z1 - z0) * smooth(u)))
        print(f'beat {i + 1:2d}/{len(BEATS)}  out {FRAMES[i] / FPS:5.2f}s  {words}', flush=True)


def audio_filter():
    parts, labels = [], []
    for j, (a, b) in enumerate(SEGMENTS):
        d = b - a
        parts.append(f'[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,'
                     f'afade=t=in:d=0.012,afade=t=out:st={d - 0.012:.3f}:d=0.012[s{j}]')
        labels.append(f'[s{j}]')
    parts.append(''.join(labels) + f'concat=n={len(SEGMENTS)}:v=0:a=1,'
                 f'afade=t=out:st={DUR - 0.25:.3f}:d=0.25,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]')
    return ';'.join(parts)


def main():
    if '--still' in sys.argv:
        for t in map(float, sys.argv[sys.argv.index('--still') + 1].split(',')):
            f = int(t * FPS); i = max(j for j in range(len(BEATS)) if FRAMES[j] <= f)
            a, b, z0, z1, _ = BEATS[i]; k = f - FRAMES[i]; n = FRAMES[i + 1] - FRAMES[i]
            img = read_beat(a + k / FPS, 1)[0]
            frame_for(img, a + k / FPS, z0 + (z1 - z0) * smooth(k / max(1, n - 1))).save(
                os.path.join(HERE, f'out/still_{t:05.2f}.png'))
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', SRC, '-filter_complex', audio_filter(), '-map', '0:v', '-map', '[aout]',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT],
                           stdin=subprocess.PIPE)
    render_frames(lambda im: enc.stdin.write(im.tobytes()))
    enc.stdin.close(); enc.wait()
    print(f'{OUT}  {DUR:.2f}s, {len(BEATS)} shots, {len(SEGMENTS)} audio segments')


if __name__ == '__main__':
    main()
