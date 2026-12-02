"""Mixes the temp VO with the client's SFX library (no music) -> out/mix_raw.wav, then loudnorm in encode.sh.
Cue = (time s, file, gain dB vs VO speech RMS, align 'peak'|'start', [offset s, dur s]).
Levels follow premium-short-form/references/sound-design.md: whooshes -13..-18, pops/clicks -16..-20, hits -12..-15.
"""
import os, json, subprocess, numpy as np, soundfile as sf
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; DUR = 41.15; N = int(DUR * SR) + SR // 5
SRC = os.path.join(H, 'audio', 'src', 'sfx')
def load(path):
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    if sr != SR:
        tmp = path + f'.{SR}.wav'
        if not os.path.exists(tmp): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ar', str(SR), tmp], check=True)
        x, sr = sf.read(tmp, dtype='float32', always_2d=True)
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
def rms_active(x):
    m = np.abs(x).mean(1); thr = m.max() * 10 ** (-30 / 20); a = x[m > thr]; return np.sqrt((a ** 2).mean()) + 1e-9
# --- VO ---
vo = np.zeros((N, 2), np.float32)
for L in json.load(open(os.path.join(H, 'out', 'vo', 'lines.json'))):
    x = load(os.path.join(H, 'out', 'vo', L['key'] + '.wav')); i = int(L['start'] * SR); n = min(len(x), N - i)
    f = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (.004 * SR))[:, None]; vo[i:i + n] += x[:n] * f
vo *= 0.5 / np.abs(vo).max(); VO_RMS = rms_active(vo)
# --- SFX cues ---
W1, W2, WA, AIR, SPK, SPK2 = '1461_short-wind-swoosh', '1462_quick-swoosh', '1464_swoosh-accent', '2605_air-woosh', '3060_sparkle-hybrid', '2633_sweeping-sparkle'
POP, MPOP, HPOP, CLK, CHK = '3005_light-pop', '2354_message-pop', '2364_hard-pop-click', '1109_select-click', '1120_box-check'
TYPE = '1390_hard-typing'
CUES = [
 (0.02, POP, -20, 'peak'), (0.36, POP, -21, 'peak'), (1.18, POP, -20, 'peak'),
 *[(1.46 + i * .08, MPOP, -22, 'peak') for i in range(4)],
 (2.18, W1, -17, 'peak'), (2.3, POP, -21, 'peak'),
 (2.32, TYPE, -25, 'start', 0.4, 1.5),
 (4.5, W2, -14, 'peak'), (4.5, '2299_short-bass-hit', -15, 'start'),
 (4.7, HPOP, -19, 'start'), (5.32, HPOP, -19, 'start'), (5.74, HPOP, -19, 'start'), (5.87, HPOP, -20, 'start'),
 (6.43, SPK, -14, 'peak'), (6.43, '3144_undertone-bass', -15, 'start'),
 (7.0, CLK, -19, 'peak'), (7.3, TYPE, -25, 'start', 2.1, .95),
 (8.77, WA, -15, 'peak'), (8.86, MPOP, -20, 'peak'), (9.5, WA, -19, 'peak'),
 (9.86, W1, -16, 'peak'), (10.05, POP, -21, 'peak'), (10.2, TYPE, -25, 'start', 3.4, .9), (11.03, CLK, -18, 'peak'),
 (11.55, W1, -16, 'peak'), (12.2, AIR, -17, 'peak'),
 (12.3, TYPE, -25, 'start', 4.6, 1.0), (13.52, HPOP, -19, 'start'), (13.62, TYPE, -25, 'start', 5.7, 1.0), (14.8, TYPE, -25, 'start', 6.8, 1.2),
 (16.85, CHK, -17, 'peak'),
 (17.35, SPK2, -14, 'peak'), (17.35, '2896_movie-intro-impact', -15, 'peak', 2.4, 3.0),
 (19.05, AIR, -16, 'peak'), *[(19.37 + i * .2, CLK, -21, 'peak') for i in range(4)],
 (20.72, W1, -17, 'peak'), (20.97, MPOP, -20, 'peak'), (21.37, MPOP, -20, 'peak'), (22.57, MPOP, -20, 'peak'),
 (23.32, SPK, -15, 'peak'), (25.7, W2, -15, 'peak'), (26.3, CLK, -16, 'peak'),
 (27.72, WA, -16, 'peak'), (27.75, TYPE, -25, 'start', 8.0, .5), (29.62, W2, -16, 'peak'), (29.67, '2299_short-bass-hit', -14, 'start'),
 (30.37, '2301_bass-switch', -14, 'start'), (30.4, TYPE, -24, 'start', 1.0, .25), (30.95, TYPE, -24, 'start', 2.0, .85),
 (32.1, WA, -16, 'peak'), (32.95, CHK, -16, 'peak'), (33.35, SPK2, -15, 'peak'),
 *[(33.62 + i * .32, MPOP, -20, 'peak') for i in range(4)],
 (36.5, W2, -15, 'peak'), (36.55, TYPE, -25, 'start', 5.0, .65),
 (37.57, '563_drum-deep-impact', -13, 'start'), (38.12, '3066_arcade-glitch', -20, 'start', 0.3, 0.8),
 (38.95, SPK2, -14, 'peak'), (39.0, '3144_undertone-bass', -15, 'start'), (39.02, HPOP, -20, 'start'),
]
sfx = np.zeros((N, 2), np.float32); cache = {}; log = []
for c in CUES:
    t, name, g, al = c[:4]; off = c[4] if len(c) > 4 else 0; dur = c[5] if len(c) > 5 else None
    if name not in cache: cache[name] = load(os.path.join(SRC, name + '.wav'))
    x = cache[name]; pk = int(np.argmax(np.abs(x).mean(1)))
    x = x[int(off * SR):] if off else x; x = x[:int(dur * SR)] if dur else x
    x = x * (VO_RMS * 10 ** (g / 20) / rms_active(x))
    n = len(x); fade = np.ones(n, np.float32); k = min(n, int(.012 * SR)); fade[:k] = np.linspace(0, 1, k); fade[-k:] = np.minimum(fade[-k:], np.linspace(1, 0, k))
    if dur: kk = min(n, int(.08 * SR)); fade[-kk:] = np.minimum(fade[-kk:], np.linspace(1, 0, kk))
    i0 = int(t * SR) - (pk - int(off * SR) if al == 'peak' and pk >= int(off * SR) else 0)
    a, b = max(0, i0), min(N, i0 + n); sfx[a:b] += (x * fade[:, None])[a - i0:b - i0]; log.append((round(t, 2), name, g))
# duck SFX 4 dB under speech
env = np.convolve(np.abs(vo).mean(1), np.ones(int(.05 * SR)) / int(.05 * SR), 'same'); duck = 10 ** (-4 / 20 * np.clip(env / (env.max() * .15), 0, 1))
mix = vo + sfx * duck[:, None]; mix /= max(1, np.abs(mix).max() / .98)
sf.write(os.path.join(H, 'out', 'mix_raw.wav'), mix, SR, subtype='PCM_24'); json.dump(log, open(os.path.join(H, 'out', 'cues.json'), 'w'))
print('cues', len(log), 'VO rms', round(float(20 * np.log10(VO_RMS)), 1), 'dBFS')
