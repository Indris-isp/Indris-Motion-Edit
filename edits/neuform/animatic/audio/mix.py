"""Animatic sound for neuform: temp Kokoro VO + SFX from the client's library only. There's no music, because
there's no licensed track for this brand yet. Cues sit on the 117 BPM picture grid (storyboard/storyboard.md).

    python3 -I audio/mix.py            -> out/mix.wav (-14 LUFS, true peak -1 dB)

Inputs (not in git): out/vo/*.wav + out/vo/vo.json (vo.py), audio/src/sfx/<id>_*.wav (client SFX library).
"""
import os, glob, json, subprocess, numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR, DUR, BEAT = 48000, 45.13, 60 / 117
W, S = 'peak', 'start'
b = lambda n: round(n * BEAT, 3)

CUES = [
    # 01 hook: impact on frame 1, saved tiles flick in, the stack swipes away on the bar
    (0.00, '2900', S, -14), (0.30, '2605', W, -18), *[(0.45 + i * 0.12, '1109', S, -24) for i in range(5)], (2.05, '1462', W, -15),
    # 02 problem: the bad squat lands, error pill pops; 03 agitation: bass hit + swooshes on the labels
    (2.40, '3005', S, -20), (2.50, '2364', S, -18), (4.10, '1464', W, -15), (4.10, '2299', S, -14), (4.25, '1461', W, -17),
    (6.15, '2605', W, -14),
    # 04 turn -> 05 reveal: the riser peaks on the drop, then the skeleton's joints click in, the mark lands, the ring sweeps
    (8.21, '2295', W, -14), (8.21, '2919', W, -11), *[(8.21 + d, '1120', S, -20) for d in (.12, .37, .62, .87)],
    (9.71, '2896', S, -13), (10.81, '3060', W, -15), (10.81, '3144', S, -16),
    # 06 thesis: the keyword pops; 07 F1 [Live Form Check]: tap, correction pill, check
    (13.34, '2364', S, -17), (14.36, '1464', W, -18), (15.91, '2354', S, -17), (17.16, '1120', S, -16), (18.01, '1109', S, -15),
    # 08 F2 rep counter: a light tick on every beat
    *[(18.46 + b(k), '3005', S, -24) for k in range(8)], (22.56, '1462', W, -15),
    # 09 F3 plan: cards slide in, two swaps, the plan locks
    *[(22.56 + b(k), '1464', W, -21) for k in (1, 2, 3)], (23.59, '2364', S, -19), (24.61, '2364', S, -19), (25.11, '2354', S, -20),
    # 10 F4 progress: chart sparkle, bass on the climb, the milestone pops, the note types out
    (26.77, '2633', S, -18), (28.00, '2299', S, -17), (29.22, '2365', S, -16), (29.27, '2534', S, -24),
    # 11 real world: the location cards whoosh past, the silhouette lands
    *[(30.77 + b(k), '2605', W, -19) for k in (0, 2, 4)], (33.02, '1461', W, -16), (33.60, '3060', W, -17), (33.92, '2364', S, -17),
    # 12 proof (placeholder chips)
    (34.87, '3144', S, -17), *[(34.87 + b(k), '2354', S, -20) for k in (1, 2, 3)],
    # 13 climax: 3, 2, 1, deep hit
    *[(36.92 + b(k), '2299', S, -16) for k in range(3)], (38.46, '563', S, -12), (38.85, '1462', W, -15),
    # 14 lockup: logo strokes draw, the wordmark types on, impact, tagline pop, store badges
    (38.97, '2365', S, -18), *[(38.97 + b(k), '3005', S, -20) for k in (1, 2)], (40.50, '1464', W, -19),
    (40.55, '1390', S, -24), (41.32, '2896', S, -13), (41.97, '2364', S, -17), *[(42.50 + b(k), '2354', S, -20) for k in (0, 1)],
]
TRIM = {'1390': 0.7}             # seconds kept (with a short fade out)


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def env(x, win):
    m = x.mean(1); w = int(win * SR)
    return np.sqrt(np.convolve(m * m, np.ones(w) / w, 'same'))


n = int(DUR * SR)
vo = np.zeros((n, 2), np.float32)
for m in json.load(open(os.path.join(ROOT, 'out/vo/vo.json'))):
    x = load(os.path.join(ROOT, f"out/vo/{m['key']}.wav")); i = int(m['start'] * SR)
    vo[i:i + len(x)] += x[:n - i]
e = env(vo, 0.03); speech_rms = float(np.sqrt((vo.mean(1)[e > e.max() * 0.1] ** 2).mean()))
ref = lambda db: speech_rms * 10 ** (db / 20)

mix = vo.copy(); cache = {}
for t, sid, align, db in CUES:
    if sid not in cache:
        x = load(glob.glob(os.path.join(HERE, f'src/sfx/{sid}_*.wav'))[0])
        if sid in TRIM:
            L = int(TRIM[sid] * SR); x = x[:L] * np.clip((L - np.arange(len(x[:L]))) / (0.12 * SR), 0, 1)[:, None]
        ex = env(x, 0.03)
        cache[sid] = (x / (np.sqrt((x.mean(1)[ex > ex.max() * 0.25] ** 2).mean()) + 1e-9), int(env(x, 0.04).argmax()))
    x, pk = cache[sid]
    i0 = int(t * SR) - (pk if align == W else 0)
    j0, j1 = max(0, i0), min(n, i0 + len(x))
    if j1 > j0: mix[j0:j1] += x[j0 - i0:j1 - i0] * ref(db)

mix = np.tanh(mix / 0.9) * 0.9
out = os.path.join(ROOT, 'out/mix.wav'); tmp = out + '.raw.wav'
sf.write(tmp, mix, SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', str(SR), out], check=True)
os.remove(tmp); print('mixed', out, len(CUES), 'cues')
