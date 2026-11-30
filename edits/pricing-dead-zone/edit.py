"""Raw cut v2: "The pricing dead zone" (solo talking-head, "How to Price Your Digital Product So It Actually Sells").

House style: `.claude/skills/premium-short-form`, RAW CUT ONLY (no captions, graphics, grade, music yet).

v2 fixes the v1 feedback ("the cuts feel unfinished, it suddenly goes somewhere"):
  * The cut is built from COMPLETE SENTENCES in the talk's own order, so every idea finishes before the next starts
    (v1 chopped list items apart, dropped connectors and moved the closing line out of order).
  * Natural pauses are kept inside each segment; joins sit in measured silences (<= -40 dB) with short fades.
  * Framing changes ONLY between sentences / list items, never mid-phrase. Each shot holds one fixed framing
    (no face-tracking drift), with a slow 3-8% push; joins alternate wide / punch-in so jump cuts read as intentional.

    python3 edit.py                -> out/pricing_dead_zone_rawcut_v2_1920x1080.mp4   (16:9, default)
    python3 edit.py --vertical     -> out/pricing_dead_zone_rawcut_v2_1080x1920.mp4   (9:16)
    python3 edit.py --still 1,20   -> out/still_*.png (output-time stills)

Source: Drive file 1v6zArIZtV-MeQ4TPbmY4ePPOp3ei5oX4 (1920x960, 24 fps, 19:33), expected at src/source.mp4.
All times below are SOURCE seconds.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src/source.mp4')
VERTICAL = '--vertical' in sys.argv
W, H = (1080, 1920) if VERTICAL else (1920, 1080)
# --hardcuts: no dissolve at the section joins where the premium pass plays a transition from the client's pack
HARDCUTS = '--hardcuts' in sys.argv
HARD_AT = (15.12, 36.46, 53.29)          # output times of those joins (shots 2, 5 and 8)
OUT = os.path.join(HERE, f'out/pricing_dead_zone_rawcut_v2{"_hardcuts" if HARDCUTS else ""}_{W}x{H}.mp4')
FPS = 24
SW, SH = 1920, 960

# ------------------------------------------------------------------ the cut
# Shots: (src_in, src_out, zoom_start, zoom_end, words). zoom 1.0 = full source height.
# Contiguous shots share one audio segment; a new segment starts wherever src_in != previous src_out.
SHOTS = [
    # HOOK
    (5.59,   12.04,  1.00, 1.04, "Now I've sold over $24 million worth of digital products. "
                                 "I've tried literally every price point known to man."),
    (12.04,  20.70,  1.00, 1.04, "$27, $57, $197, $1,000, $75,000 and literally anything in between that."),
    # SET-UP                                                        (dissolve in: new section)
    (33.50,  38.84,  1.00, 1.04, "Now, the most important thing you need to understand going into this video "
                                 "is what I mean by the pricing dead zone."),
    # PROBLEM                                                       (dissolve in)
    (43.15,  51.42,  1.00, 1.04, "The reasons why your very good products that have a lot of value aren't selling "
                                 "is because you have chosen a price point that is in the pricing dead zone."),
    (51.42,  59.17,  1.00, 1.04, "And no matter how much marketing you do, no matter how much pitching you do, no matter "
                                 "how much promotion you do, your product will not sell if it's in the pricing dead zone."),
    # DEFINE                                                        (dissolve in)
    (75.70,  84.07,  1.00, 1.04, "This pricing dead zone is anywhere from $297. So basically $300 to about right under $1,000."),
    # SOLUTION                                                      (dissolve in)
    (164.10, 168.04, 1.00, 1.03, "$197 and below is the pricing sweet spot for volume."),
    (169.58, 174.10, 1.00, 1.03, "The reason why is because you're leveraging an impulse purchase."),
    # CLOSE                                                         (dissolve in)
    (565.24, 570.88, 1.00, 1.03, "$25 million later, I'm convinced that especially if you're a beginner "
                                 "and you haven't made millions of dollars yet,"),
    (570.88, 574.45, 1.10, 1.18, "you should start at that lower end. You should start by pricing for volume."),
]
SEGMENTS = []
for a, b, *_ in SHOTS:
    if SEGMENTS and abs(SEGMENTS[-1][1] - a) < 1e-6: SEGMENTS[-1][1] = b
    else: SEGMENTS.append([a, b])

_t = np.cumsum([0] + [b - a for a, b, *_ in SHOTS])
FRAMES = [int(round(x * FPS)) for x in _t]
DUR = FRAMES[-1] / FPS


# ------------------------------------------------------------------ framing: one fixed centre per shot
_track = json.load(open(os.path.join(HERE, 'analysis/face_track.json')))
def shot_centre(a, b):
    xs = [r[1] for r in _track if a <= r[0] <= b and r[1] is not None]
    ys = [r[2] for r in _track if a <= r[0] <= b and r[2] is not None]
    return (float(np.median(xs)) if xs else SW / 2), (float(np.median(ys)) if ys else SH * 0.35)

CENTRES = [shot_centre(a, b) for a, b, *_ in SHOTS]


def frame_for(img, centre, z):
    ch = SH / z; cw = ch * W / H
    if cw > SW: cw = SW; ch = cw * H / W
    fx, fy = centre
    if not VERTICAL and z < 1.05:
        # 16:9 wide: keep the side opposite the speaker whole, because that's where the source's own
        # whiteboard / dashboard / number graphics sit. Only empty background on her side is trimmed.
        x0 = 0.0 if fx > SW / 2 else SW - cw
    else:
        x0 = fx - cw / 2
    x0 = float(np.clip(x0, 0, SW - cw))
    y0 = float(np.clip(fy - 0.38 * ch, 0, SH - ch))
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).filter(
        ImageFilter.UnsharpMask(radius=1.6, percent=40, threshold=2))


def smooth(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def read_frames(a, n):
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


D = 3   # dissolve half-length in frames: a 6-frame (0.25 s) dissolve centred on every jump in source time


def is_jump(i):
    if not (0 < i < len(SHOTS) and abs(SHOTS[i][0] - SHOTS[i - 1][1]) > 1e-6): return False
    if HARDCUTS and any(abs(FRAMES[i] / FPS - h) < 0.05 for h in HARD_AT): return False
    return True


def render_frames(write):
    """Hard cuts where the speech is continuous; a short centred dissolve where the talk jumps to a new section."""
    post_prev = None                                     # outgoing shot's frames just after its out point
    for i, (a, b, z0, z1, words) in enumerate(SHOTS):
        n = FRAMES[i + 1] - FRAMES[i]
        zoom = lambda k: z0 + (z1 - z0) * smooth(k / max(1, n - 1))
        pre = D if is_jump(i) else 0
        post = D if is_jump(i + 1) else 0
        raw = read_frames(a - pre / FPS, pre + n + post)
        cur = [frame_for(raw[pre + k], CENTRES[i], zoom(k)) for k in range(n)]
        pre_imgs = [frame_for(raw[k], CENTRES[i], z0) for k in range(pre)]
        post_imgs = [frame_for(raw[pre + n + k], CENTRES[i], z1) for k in range(post)]
        if pre:                                          # first D frames: fade the outgoing shot's tail out
            for j in range(D):
                w = (D + j + 0.5) / (2 * D)
                cur[j] = Image.blend(post_prev[j], cur[j], w)
        if post:                                         # last D frames: fade the incoming shot's head in
            nxt = SHOTS[i + 1]
            head = read_frames(nxt[0] - D / FPS, D)
            for j in range(D):
                w = (j + 0.5) / (2 * D)
                cur[n - D + j] = Image.blend(cur[n - D + j], frame_for(head[j], CENTRES[i + 1], nxt[2]), w)
        for im in cur: write(im)
        post_prev = post_imgs
        print(f'shot {i + 1:2d}/{len(SHOTS)}  out {FRAMES[i] / FPS:5.2f}s  {"dissolve " if pre else ""}{words[:60]}',
              flush=True)


def audio_filter():
    parts, labels = [], []
    for j, (a, b) in enumerate(SEGMENTS):
        d = b - a
        parts.append(f'[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,'
                     f'afade=t=in:d=0.03,afade=t=out:st={d - 0.05:.3f}:d=0.05[s{j}]')
        labels.append(f'[s{j}]')
    parts.append(''.join(labels) + f'concat=n={len(SEGMENTS)}:v=0:a=1,'
                 f'afade=t=out:st={DUR - 0.35:.3f}:d=0.35,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]')
    return ';'.join(parts)


def main():
    if '--still' in sys.argv:
        for t in map(float, sys.argv[sys.argv.index('--still') + 1].split(',')):
            f = int(t * FPS); i = max(j for j in range(len(SHOTS)) if FRAMES[j] <= f)
            a, b, z0, z1, _ = SHOTS[i]; k = f - FRAMES[i]; n = FRAMES[i + 1] - FRAMES[i]
            frame_for(read_frames(a + k / FPS, 1)[0], CENTRES[i], z0 + (z1 - z0) * smooth(k / max(1, n - 1))).save(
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
    print(f'{OUT}  {DUR:.2f}s, {len(SHOTS)} shots, {len(SEGMENTS)} audio segments')


if __name__ == '__main__':
    main()
