"""Finishing pass (v3): the client's own transition pack + light leaks + SFX, on top of the graphics pass.

    python3 finish.py           -> out/pricing_dead_zone_premium_v3_1920x1080.mp4
    python3 finish.py --still 15.1,36.4

Input: out/pass1_premium_v3.mp4 (premium.py on the --hardcuts base). Assets live in src/pack/ (not in git), downloaded
from the client's Drive folders "Transition" and "SFX" (see README).

Transition types in the pack:
- paper tears (Wipe/Rip, ProRes 4K): one key colour shows the outgoing shot, the other the incoming shot, white paper
  between. Which colour is "outgoing" differs per clip, so it's read from the clip's first frame.
- ink shapes (clipN, PNG-in-MOV with alpha): shapes cover the frame, hold, then clear; recoloured to the brand's deep
  green so they read as part of the design.
- light leaks (Film Burn / Glow, on black): screen-blended.
Each transition is placed so its "fully covered" (ink) or "half-way" (paper) moment lands exactly on the cut.
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'out/pass1_premium_v3.mp4')
OUT = os.path.join(HERE, 'out/pricing_dead_zone_premium_v3_1920x1080.mp4')
PACK = os.path.join(HERE, 'src/pack')
W, H, FPS = 1920, 1080, 24

# cut = output time of the hard cut in pass 1; mid = clip time (s, after speed-up) that should land on the cut
TRANSITIONS = [
    dict(cut=6.34, clip='trans/clip6.bin', kind='ink', speed=2.0, mid=0.42, ink=(9, 22, 12)),   # A-roll -> price scene
    dict(cut=15.12, clip='trans/Wipe07.bin', kind='paper', speed=1.5, mid=None),               # price scene -> A-roll
    dict(cut=36.46, clip='trans/Wipe01.bin', kind='paper', speed=1.5, mid=None),               # "NOT sell" -> her whiteboard
    dict(cut=53.29, clip='trans/Rip08.bin', kind='paper', speed=1.0, mid=None),                # whiteboard -> close
]
LEAKS = [  # (peak time, clip, strength)
    (0.82, 'trans/Glow1.bin', 0.40),         # hook: soft warm-white glow on the cut to her close shot
    (33.34, 'trans/Glow1.bin', 0.45),        # "NOT sell" panel lands on the shot change
]
# (time, file, gain dB, max length s)
SFX = [
    (0.80, 'air_woosh', -20, 1.2),
    (0.94, 'text_interface', -14, 1.1), (0.96, 'swoosh07', -16, 1.0), (1.96, 'kaching', -9, 1.1),
    (6.10, 'swoosh015', -11, 1.0),
    (6.45, 'multi_pop', -11, 0.4), (7.63, 'multi_pop', -11, 0.4), (8.92, 'multi_pop', -11, 0.4),
    (10.27, 'multi_pop', -11, 0.4), (11.63, 'multi_pop', -10, 0.4),
    # digital ticks while each price counts up
    (6.46, 'text_interface', -19, 0.5), (7.64, 'text_interface', -19, 0.5), (8.93, 'text_interface', -19, 0.5),
    (10.28, 'text_interface', -19, 0.5), (11.64, 'text_interface', -19, 0.5),
    (13.58, 'underline_stroke', -13, 1.0), (14.27, 'ui_click_soft', -15, 0.8),
    (17.84, 'swoosh07', -13, 1.0), (19.74, 'impact6291', -18, 1.4),
    (21.30, 'multi_pop', -15, 0.4), (23.35, 'ui_sound2', -15, 0.8),
    (24.80, 'underline_stroke', -11, 0.6), (24.86, 'punch', -14, 0.9), (25.26, 'air_woosh', -19, 1.0),
    (29.00, 'ui_sound', -13, 1.0), (30.68, 'ui_sound', -13, 1.0), (31.94, 'ui_sound', -13, 1.0),
    (33.30, 'whoosh_deep_light', -15, 1.2), (34.36, 'cinematic_impact', -13, 1.6),
    (53.44, 'text_interface', -14, 0.6), (53.94, 'kaching', -9, 1.1),
    (61.42, 'shine', -14, 1.8),
]
# paper tears get a paper sound that starts as the tear begins (filled in from the clip timing below)
PAPER_SFX = ('paper_peel', -8, 1.0)


def probe_frames(path, vf, pix='rgb24', ch=3):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', pix, '-'],
                         stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * ch)
        if len(b) < W * H * ch: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, ch))
    p.wait()
    return out


def load_transition(tr):
    path = os.path.join(PACK, tr['clip'])
    vf = f"setpts=PTS/{tr['speed']},fps={FPS},scale={W}:{H}"
    if tr['kind'] == 'ink':
        fr = probe_frames(path, vf, 'rgba', 4)
        tr['frames'] = [f[..., 3] for f in fr]                 # alpha only; colour comes from tr['ink']
        if tr['mid'] is None:
            cov = [(a > 128).mean() for a in tr['frames']]
            full = [i for i, c in enumerate(cov) if c > 0.995]
            tr['mid'] = (full[0] + full[-1]) / 2 / FPS
    else:
        fr = probe_frames(path, vf)
        f0 = fr[0].astype(np.int16)
        g0 = (f0[..., 1] - np.maximum(f0[..., 0], f0[..., 2])).mean()
        b0 = (f0[..., 2] - np.maximum(f0[..., 0], f0[..., 1])).mean()
        tr['a_is_green'] = g0 > b0                            # the colour filling frame 0 shows the outgoing shot
        tr['frames'] = fr
        if tr['mid'] is None:
            fa = []
            for f in fr:
                x = f.astype(np.int16)[::8, ::8]
                g = (x[..., 1] - np.maximum(x[..., 0], x[..., 2]) > 60).mean()
                b = (x[..., 2] - np.maximum(x[..., 0], x[..., 1]) > 60).mean()
                fa.append(g if tr['a_is_green'] else b)
            i = next(i for i, v in enumerate(fa) if v <= 0.5)
            tr['mid'] = i / FPS
        # paper sound starts as the tear starts (first frame with < 97% outgoing)
    tr['t0'] = tr['cut'] - tr['mid']
    tr['t1'] = tr['t0'] + len(tr['frames']) / FPS
    return tr


def key_masks(f, a_is_green):
    x = f.astype(np.float32)
    g = x[..., 1] - np.maximum(x[..., 0], x[..., 2])
    b = x[..., 2] - np.maximum(x[..., 0], x[..., 1])
    mg = np.clip((g - 25) / 60, 0, 1); mb = np.clip((b - 25) / 60, 0, 1)
    return (mg, mb) if a_is_green else (mb, mg)


def apply(t, f, cur, getf):
    """cur: pass-1 frame f (uint8 HxWx3). getf(k): pass-1 frame k (for the frozen side of a paper tear)."""
    out = cur.astype(np.float32)
    for tr in TRANSITIONS:
        if not (tr['t0'] <= t < tr['t1']): continue
        k = int((t - tr['t0']) * FPS)
        if k >= len(tr['frames']): continue
        J = int(round(tr['cut'] * FPS))
        if tr['kind'] == 'ink':
            a = (tr['frames'][k].astype(np.float32) / 255)[..., None]
            out = out * (1 - a) + np.array(tr['ink'], np.float32) * a
        else:
            A = cur if f < J else getf(J - 1)                 # outgoing side freezes on its last frame after the cut
            B = cur if f >= J else getf(J)                    # incoming side holds its first frame before the cut
            clip = tr['frames'][k].astype(np.float32)
            ma, mb = key_masks(tr['frames'][k], tr['a_is_green'])
            paper = np.clip(1 - ma - mb, 0, 1)
            # paper: neutralise the green/blue spill on its torn edge
            pg = clip.copy(); m = pg.max(axis=2, keepdims=True); pg = pg * 0.25 + m * 0.75
            out = A.astype(np.float32) * ma[..., None] + B.astype(np.float32) * mb[..., None] + pg * paper[..., None]
    for peak, clip, s in LEAKS:
        lk = LEAK_FRAMES[clip]
        k = int((t - peak) * FPS) + lk['peak']
        if 0 <= k < len(lk['frames']):
            lf = lk['frames'][k].astype(np.float32) * s
            out = 255 - (255 - out) * (255 - lf) / 255        # screen blend
    return np.clip(out, 0, 255).astype(np.uint8)


LEAK_FRAMES = {}
def load_leaks():
    for _, clip, _ in LEAKS:
        if clip in LEAK_FRAMES: continue
        fr = probe_frames(os.path.join(PACK, clip), f"fps={FPS},scale={W}:{H}")
        lum = [f.mean() for f in fr]
        LEAK_FRAMES[clip] = dict(frames=fr, peak=int(np.argmax(lum)))


def read_frames(path, f0=0, n=None):
    args = ['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', path]
    if n: args += ['-frames:v', str(n)]
    p = subprocess.Popen(args + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    k = f0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield k, np.frombuffer(b, np.uint8).reshape(H, W, 3); k += 1
    p.wait()


_single = {}
def getf(k):
    if k not in _single:
        _single[k] = next(read_frames(IN, k, 1))[1]
    return _single[k]


def sfx_list():
    lst = list(SFX)
    for tr in TRANSITIONS:
        if tr['kind'] == 'paper':
            lst.append((max(0, tr['cut'] - min(tr['mid'], 0.45)), *PAPER_SFX))
    return sorted(lst)


def mix_audio(video_out):
    lst = sfx_list()
    ins = ['-i', IN]
    parts = ['[0:a]aresample=48000,aformat=channel_layouts=stereo[v0]']
    for i, (t, name, db, mx) in enumerate(lst):
        ins += ['-i', os.path.join(PACK, 'sfx', name + '.bin')]
        ms = int(t * 1000)
        parts.append(f'[{i + 1}:a]atrim=0:{mx},afade=t=out:st={max(0, mx - 0.25):.2f}:d=0.25,aresample=48000,'
                     f'aformat=channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[s{i}]')
    mixin = '[v0]' + ''.join(f'[s{i}]' for i in range(len(lst)))
    parts.append(f'{mixin}amix=inputs={len(lst) + 1}:normalize=0:duration=first,alimiter=limit=0.89[aout]')
    tmp = video_out + '.audio.m4a'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(parts), '-map', '[aout]',
                    '-c:a', 'aac', '-b:a', '192k', tmp], check=True)
    return tmp


def main():
    for tr in TRANSITIONS: load_transition(tr)
    load_leaks()
    for tr in TRANSITIONS:
        print(f"{tr['clip']:<22} cut {tr['cut']:6.2f}  plays {tr['t0']:6.2f}-{tr['t1']:6.2f}", flush=True)
    if '--still' in sys.argv:
        for t in map(float, sys.argv[sys.argv.index('--still') + 1].split(',')):
            f = int(round(t * FPS))
            Image.fromarray(apply(t, f, getf(f), getf)).save(os.path.join(HERE, f'out/fstill_{t:05.2f}.png'))
        return
    for tr in TRANSITIONS:
        if tr['kind'] == 'paper':
            J = int(round(tr['cut'] * FPS)); getf(J - 1); getf(J)
    audio = mix_audio(OUT)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                            '-movflags', '+faststart', '-t', '62.5', OUT], stdin=subprocess.PIPE)
    for f, cur in read_frames(IN):
        enc.stdin.write(apply(f / FPS, f, cur, getf).tobytes())
    enc.stdin.close(); enc.wait()
    os.remove(audio)
    print(OUT)


if __name__ == '__main__':
    main()
