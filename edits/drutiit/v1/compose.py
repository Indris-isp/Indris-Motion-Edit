"""Animatic compositor: rendered scene frames -> transitions -> 60 s video, plus the VO + SFX mix.

    python3 compose.py          -> out/druti_medicare_animatic_v1_1920x1080.mp4
    python3 compose.py --audio  -> only rebuild out/mix.wav

Transitions follow storyboard.md (T3 whip, T4 zoom-through, T7 morph, T11 cursor-led hard cut).
SFX come only from the client's library (audio/src/sfx, Drive folder 1ogoXwqB9I2h5VPQdyBIO9XPVuKtQFC1J); no music yet.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
TL = json.load(open(os.path.join(OUT, 'timeline.json')))
FPS, W, H = TL['fps'], 1920, 1080
BLUE = (0, 123, 255)


def ease_in(u): return max(0.0, min(1.0, u)) ** 3
def ease_out(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


# ---------------------------------------------------------------- picture
def frames():
    seq = []
    for s in TL['scenes']:
        d = os.path.join(OUT, 'frames', s['name'])
        seq += [(s['name'], os.path.join(d, f'f{i:05d}.png'), i, s['frames']) for i in range(s['frames'])]
    return seq


def motion_blur(im, dx, dy, taps=10):
    """directional blur: average of shifted copies along (dx, dy) pixels."""
    a = np.asarray(im, np.float32); acc = np.zeros_like(a)
    for k in range(taps):
        f = (k / (taps - 1) - 0.5)
        acc += np.roll(np.roll(a, int(round(dx * f)), axis=1), int(round(dy * f)), axis=0)
    return Image.fromarray((acc / taps).astype(np.uint8))


def shift(im, dx, dy):
    out = Image.new('RGB', im.size, (248, 250, 252)); out.paste(im, (int(dx), int(dy))); return out


def zoom(im, k, cx=W / 2, cy=H / 2, blur=0.0):
    w, h = W / k, H / k
    box = (cx - w * cx / W, cy - h * cy / H, cx - w * cx / W + w, cy - h * cy / H + h)
    z = im.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.BICUBIC)
    return z.filter(ImageFilter.GaussianBlur(blur)) if blur > 0.3 else z


def tint(im, col, a): return Image.blend(im, Image.new('RGB', im.size, col), max(0.0, min(1.0, a)))


# transitions at scene boundaries: (out-scene, in-scene) -> function(img, side, k, n)
#   side 'out' = the last n frames of the outgoing scene (k = 1..n, n = the cut frame), 'in' = the first n frames of the incoming one (k = 0..n-1)
def whip(dx, dy):
    def f(im, side, k, n):
        u = k / n if side == 'out' else 1 - k / n
        e = ease_in(u)
        sx, sy = -dx * e * 0.35, -dy * e * 0.35
        if side == 'in': sx, sy = dx * e * 0.35, dy * e * 0.35
        return motion_blur(shift(im, sx, sy), dx * e, dy * e, max(14, int(max(abs(dx), abs(dy)) * e / 4)))
    return f


def zoom_through(cx, cy, flood=None):
    def f(im, side, k, n):
        if side == 'out':
            u = ease_in(k / n); z = zoom(im, 1 + 1.6 * u, cx, cy, 6 * u)
            return tint(z, flood, u * 0.85) if flood else z
        u = 1 - ease_out(k / n)
        z = zoom(im, 1 + 0.25 * u, W / 2, H / 2, 4 * u)
        return tint(z, flood, u * 0.85) if flood else z
    return f


def crossfade(n_frames):
    return ('xfade', n_frames)


TRANS = {
    ('hook_pen', 'pharm'): (whip(260, 0), 4),            # T3 whip -> (the pen's direction)
    ('pharm', 'desk'): (whip(0, 260), 4),                # T3 whip down (the dropped slip)
    ('desk', 'stroke'): (zoom_through(860, 520), 6),     # T4 into one ink stroke
    ('morph', 'reveal'): crossfade(4),                   # continuous: card -> screen
    ('reveal', 'promise'): crossfade(6),                 # continuous reframe
    ('promise', 's1_patient'): crossfade(5),             # the dive lands in the app
    ('s2_diag', 's3_dose'): (zoom_through(960, 540, BLUE), 6),   # T4 colour flood into "Add medicine"
    ('s6_send', 'proof'): (zoom_through(1800, 92), 6),   # T4 into the stopped clock
    ('proof', 'tele'): (zoom_through(990, 700), 6),      # T4 into "Synced"
    ('tele', 'lockup'): crossfade(8),                    # T7 signature -> wordmark underline
}


def build_video(audio_path, out_path):
    seq = frames()
    names = [s['name'] for s in TL['scenes']]
    starts = {}
    for i, (n, *_r) in enumerate(seq): starts.setdefault(n, i)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', audio_path, '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                           '-c:a', 'aac', '-b:a', '256k', '-shortest', out_path], stdin=subprocess.PIPE)
    for gi, (name, path, i, n) in enumerate(seq):
        im = Image.open(path).convert('RGB')
        si = names.index(name)
        nxt = names[si + 1] if si + 1 < len(names) else None
        prv = names[si - 1] if si > 0 else None
        tr_out = TRANS.get((name, nxt)); tr_in = TRANS.get((prv, name))
        if tr_out and tr_out[0] != 'xfade' and i >= n - tr_out[1]:
            im = tr_out[0](im, 'out', i - (n - tr_out[1]) + 1, tr_out[1])
        elif tr_in and tr_in[0] != 'xfade' and i < tr_in[1]:
            im = tr_in[0](im, 'in', i, tr_in[1])
        elif tr_out and tr_out[0] == 'xfade' and i >= n - tr_out[1]:
            # blend into the incoming scene's first frames
            j = i - (n - tr_out[1]); other = seq[starts[nxt] + j][1]
            im = Image.blend(im, Image.open(other).convert('RGB'), (j + 1) / (tr_out[1] + 1))
        ff.stdin.write(im.tobytes())
        if gi % 150 == 0: print(f'frame {gi}/{len(seq)}', flush=True)
    ff.stdin.close(); ff.wait()


# ---------------------------------------------------------------- sound: VO + client SFX (no music yet)
SR = 48000
SFX = os.path.join(HERE, 'audio', 'src', 'sfx')
# t (s), file, gain dB relative to the VO speech RMS, align ('peak' = loudest point on t, 'start'), max length (s)
CUES = [
    (0.00, '2900_movie-logo-intro-impact.wav', -15, 'start', 1.4),   # opening slam
    (1.50, '1462_quick-swoosh.wav', -15, 'peak', None),               # T3 whip ->
    (2.50, '3005_explainer-video-pops-whoosh-light-pop.wav', -18, 'start', None),   # "?"
    (3.00, '1461_short-wind-swoosh.wav', -15, 'peak', None),          # T3 whip down
    (3.25, '2299_short-bass-hit.wav', -19, 'start', None),            # pill 1 lands
    (4.25, '2299_short-bass-hit.wav', -19, 'start', None),            # pill 2
    (5.25, '2299_short-bass-hit.wav', -19, 'start', None),            # pill 3
    (7.05, '2605_quick-air-woosh.wav', -19, 'start', None),           # slips fly in
    (7.55, '2605_quick-air-woosh.wav', -18, 'start', None),
    (8.40, '1464_quick-swoosh-accent.wav', -15, 'peak', None),        # zoom into the stroke, then silence
    (9.00, '2295_pulsating-bass-transition.wav', -16, 'start', 2.0),  # riser under the morph
    *[(9.92 + 0.18 * i, '1109_select-click.wav', -22, 'start', 0.3) for i in range(6)],   # rows snap
    (11.00, '2896_movie-intro-impact.wav', -13, 'start', 2.2),        # the reveal hit
    (11.00, '2633_sweeping-sparkle-presentation-intro.wav', -20, 'start', 1.6),   # light sweep
    (11.50, '2354_message-pop-alert.wav', -20, 'start', None),        # product pill
    (13.80, '2364_hard-pop-click.wav', -19, 'start', None),           # stopwatch drops
    (15.00, '3060_sparkle-hybrid-transition.wav', -16, 'peak', None), # dive into the screen
    (15.30, '1109_select-click.wav', -20, 'start', 0.3), (15.35, '2534_keyboard-key-presses.wav', -21, 'start', 0.6),
    (16.80, '1109_select-click.wav', -20, 'start', 0.3), (17.00, '3005_explainer-video-pops-whoosh-light-pop.wav', -19, 'start', None),
    (18.00, '2354_message-pop-alert.wav', -20, 'start', None),        # allergy chip
    (19.98, '1109_select-click.wav', -18, 'start', 0.3),              # T11 click = cut
    (21.00, '2364_hard-pop-click.wav', -20, 'start', None), (22.00, '2364_hard-pop-click.wav', -20, 'start', None),
    (22.60, '2534_keyboard-key-presses.wav', -21, 'start', 0.5), (23.40, '1109_select-click.wav', -20, 'start', 0.3), (23.50, '2364_hard-pop-click.wav', -20, 'start', None),
    (25.00, '1462_quick-swoosh.wav', -15, 'peak', None),              # T4 flood into Add medicine
    (25.20, '2534_keyboard-key-presses.wav', -21, 'start', 0.5), (26.30, '1109_select-click.wav', -20, 'start', 0.3),
    (26.50, '3005_explainer-video-pops-whoosh-light-pop.wav', -19, 'start', None),
    (28.00, '1120_modern-click-box-check.wav', -16, 'start', None), (28.50, '1120_modern-click-box-check.wav', -16, 'start', None),
    (29.00, '1120_modern-click-box-check.wav', -16, 'start', None),   # the three taps, on the beat
    (29.25, '2354_message-pop-alert.wav', -20, 'start', None), (29.40, '3005_explainer-video-pops-whoosh-light-pop.wav', -20, 'start', None),
    (30.40, '1464_quick-swoosh-accent.wav', -20, 'start', None), (31.10, '3005_explainer-video-pops-whoosh-light-pop.wav', -21, 'start', None),
    (31.98, '1109_select-click.wav', -18, 'start', 0.3),              # T11 click
    (32.50, '2605_quick-air-woosh.wav', -22, 'start', None), (33.00, '2605_quick-air-woosh.wav', -22, 'start', None), (33.50, '2605_quick-air-woosh.wav', -22, 'start', None),
    (34.40, '1109_select-click.wav', -20, 'start', 0.3),              # date flips
    (36.98, '1109_select-click.wav', -18, 'start', 0.3),              # T11 click
    (37.00, '2605_quick-air-woosh.wav', -20, 'start', None),          # page slides up
    (40.00, '1120_modern-click-box-check.wav', -17, 'start', None),   # digitally signed
    (40.40, '3005_explainer-video-pops-whoosh-light-pop.wav', -20, 'start', None), (41.40, '1109_select-click.wav', -18, 'start', 0.3),
    (42.00, '2299_short-bass-hit.wav', -17, 'start', None),           # send: token lands
    (42.55, '1461_short-wind-swoosh.wav', -21, 'start', None), (42.70, '1461_short-wind-swoosh.wav', -22, 'start', None),
    (43.05, '2354_message-pop-alert.wav', -20, 'start', None), (43.20, '2354_message-pop-alert.wav', -20, 'start', None),
    (46.50, '1120_modern-click-box-check.wav', -14, 'start', None),   # the clock stops
    (46.50, '3144_undertone-bass-item.wav', -18, 'start', 1.5),
    (47.00, '1462_quick-swoosh.wav', -16, 'peak', None),              # T4 into the clock
    (47.50, '2364_hard-pop-click.wav', -19, 'start', None), (48.00, '2364_hard-pop-click.wav', -19, 'start', None), (48.50, '2364_hard-pop-click.wav', -19, 'start', None),
    (50.00, '1461_short-wind-swoosh.wav', -16, 'peak', None),         # T4 into "Synced"
    (50.90, '2354_message-pop-alert.wav', -20, 'start', None), (51.40, '2354_message-pop-alert.wav', -20, 'start', None),
    (52.50, '3060_sparkle-hybrid-transition.wav', -16, 'peak', None), # T7 morph into the logo
    (52.92, '563_drum-deep-impact.wav', -14, 'start', 2.5),           # logo hit
    (56.00, '1109_select-click.wav', -16, 'start', 0.3), (56.00, '2364_hard-pop-click.wav', -20, 'start', None),   # CTA click
]


def load(path):
    a, sr = sf.read(path, dtype='float32', always_2d=True); a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) / SR, np.arange(len(a)) / sr, a).astype(np.float32)
    return a


def build_audio(path):
    total = int(60.0 * SR)
    vo = load(os.path.join(OUT, 'vo', 'vo_track.wav'))[:total]; vo = np.pad(vo, (0, total - len(vo)))
    act = np.abs(vo) > 0.02 * np.abs(vo).max(); ref = np.sqrt(np.mean(vo[act] ** 2))
    fx = np.zeros(total, np.float32)
    for t, f, gdb, align, maxlen in CUES:
        a = load(os.path.join(SFX, f))
        if maxlen: n = int(maxlen * SR); a = a[:n].copy(); fade = min(int(0.25 * SR), len(a)); a[-fade:] *= np.linspace(1, 0, fade)
        rms = np.sqrt(np.mean(a[np.abs(a) > 0.02 * np.abs(a).max()] ** 2)) + 1e-9
        a = a / rms * ref * 10 ** (gdb / 20)
        i0 = int(t * SR) - (int(np.argmax(np.abs(a))) if align == 'peak' else 0)
        s0, s1 = max(0, i0), min(total, i0 + len(a)); fx[s0:s1] += a[s0 - i0:s1 - i0]
    # duck the SFX 4 dB under words
    env = np.convolve(np.abs(vo), np.ones(2400) / 2400, mode='same'); duck = np.where(env > 0.02 * env.max(), 10 ** (-4 / 20), 1.0).astype(np.float32)
    duck = np.convolve(duck, np.ones(1200) / 1200, mode='same')
    mix = vo + fx * duck
    tmp = path.replace('.wav', '_raw.wav'); sf.write(tmp, np.stack([mix, mix], 1), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', str(SR), path], check=True)
    os.remove(tmp); print('mix ->', path)


if __name__ == '__main__':
    mixp = os.path.join(OUT, 'mix.wav')
    build_audio(mixp)
    if '--audio' not in sys.argv:
        out = os.path.join(OUT, 'druti_medicare_animatic_v1_1920x1080.mp4')
        build_video(mixp, out); print('video ->', out)
