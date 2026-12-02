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
        if not os.path.exists(tmp) or os.path.getmtime(tmp) < os.path.getmtime(path): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ar', str(SR), tmp], check=True)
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
 # 1 · letters build, snap, icons, whip
 *[(t, POP, -23, 'peak') for t in (0.0, 0.12, 0.22, 0.31, 0.39, 0.49, 0.61)], (0.8, HPOP, -19, 'start'), (0.9, POP, -21, 'peak'),
 *[(1.68 + i * .06, MPOP, -22, 'peak') for i in range(5)], (2.87, W2, -15, 'peak'),
 # 2 · prompt bar, typing, orbit collapses into send
 (2.93, TYPE, -25, 'start', 0.4, 1.0), (4.8, WA, -17, 'peak'),
 # 3 · marquee slam, letters turn into chips, zoom out into the cut
 (4.83, '2299_short-bass-hit', -14, 'start'), (4.86, W2, -15, 'peak'),
 (5.7, HPOP, -19, 'start'), (5.88, HPOP, -19, 'start'), (6.0, HPOP, -20, 'start'), (6.12, HPOP, -20, 'start'),
 # 4 · colour-cycle punch into the clouds, search pill
 (6.43, SPK, -14, 'peak'), (6.43, '3144_undertone-bass', -15, 'start'), (6.8, CLK, -19, 'peak'), (7.38, TYPE, -25, 'start', 2.1, .62),
 # 5a · cut, bold pulses
 (8.77, WA, -15, 'peak'), (9.27, POP, -21, 'peak'), (9.38, POP, -21, 'peak'),
 # 5b · new canvas, dock, ISP tap, tile flies to the prompt, typing
 (10.0, W1, -16, 'peak'), (10.05, POP, -21, 'peak'), (10.2, CLK, -17, 'peak'), (10.55, AIR, -18, 'peak'), (10.75, MPOP, -20, 'peak'),
 (10.72, TYPE, -25, 'start', 3.4, 1.0), (13.4, CLK, -18, 'peak'),
 # whip pan to the chat, typing, folder drops in, send
 (15.25, AIR, -14, 'peak'), (15.3, W1, -17, 'peak'), (15.45, TYPE, -25, 'start', 4.6, 1.05), (16.72, HPOP, -19, 'start'),
 (16.85, TYPE, -25, 'start', 5.7, .65), (17.85, CHK, -16, 'peak'),
 # 8a · lockup reveal, window flies in, ticks
 (18.27, SPK2, -14, 'peak'), (18.27, '2896_movie-intro-impact', -15, 'peak', 2.4, 3.0),
 (18.85, AIR, -16, 'peak'), *[(19.6 + i * .1, CLK, -21, 'peak') for i in range(4)],
 # 9 · grey panel, cards spawn, thumbnails pop
 (20.1, W1, -17, 'peak'), (20.12, POP, -21, 'peak'), (20.2, POP, -21, 'peak'), (20.28, POP, -21, 'peak'), (20.42, MPOP, -20, 'peak'),
 (21.5, MPOP, -21, 'peak'), (21.6, MPOP, -21, 'peak'), (21.7, MPOP, -21, 'peak'), (22.0, MPOP, -20, 'peak'),
 # 10 · streaks into the card orbit, status words typing
 (22.93, SPK, -15, 'peak'), (23.0, W2, -18, 'peak'), (22.95, TYPE, -26, 'start', 0.2, .35), (23.9, TYPE, -26, 'start', 1.2, .3), (24.9, TYPE, -26, 'start', 2.2, .25),
 # 11 · cascade, click Reels, shuffle, flip into the button
 (25.87, W2, -15, 'peak'), (26.85, CLK, -16, 'peak'), (27.1, WA, -19, 'peak'), (27.52, WA, -17, 'peak'),
 # 12 · Editing… typing
 (27.68, TYPE, -25, 'start', 8.0, .3),
 # 13 · window flies in, push to the outputs, Done
 (28.75, AIR, -16, 'peak'), (29.45, W2, -16, 'peak'), (29.67, '2299_short-bass-hit', -14, 'start'),
 # 14 · cut to black, huge letters, snap, typing, pill arrives
 (30.37, '2301_bass-switch', -14, 'start'), *[(t, '2534_key-presses', -22, 'start', 0.2, .12) for t in (30.52, 30.62, 30.72, 30.82)],
 (31.03, HPOP, -19, 'start'), (31.08, TYPE, -24, 'start', 2.0, .55), (32.1, WA, -16, 'peak'),
 # 15a · circle wipe, click, swell
 (32.2, SPK2, -15, 'peak'), (32.94, CHK, -16, 'peak'), (33.05, '3144_undertone-bass', -15, 'start'), (33.2, SPK, -17, 'peak'),
 # 15b · slab flips up, cards deal out
 (33.85, W1, -16, 'peak'), *[(t, MPOP, -20, 'peak') for t in (34.6, 34.72, 35.0, 35.4)],
 # 16 · cut, typing, stretch
 (36.5, W2, -15, 'peak'), *[(t, '2534_key-presses', -22, 'start', 0.2, .12) for t in (36.55, 36.7, 36.82, 36.95, 37.05)], (37.45, WA, -18, 'peak'),
 # 17 · Yeah. (heavy beat), pixel blocks, bar shrinks
 (37.57, '563_drum-deep-impact', -13, 'start'), (38.1, '3066_arcade-glitch', -20, 'start', 0.3, 0.8), (38.5, WA, -18, 'peak'),
 # 18 · pixel logo resolves, wordmark, end
 (38.93, SPK2, -14, 'peak'), (38.95, '3144_undertone-bass', -15, 'start'), (39.0, '3066_arcade-glitch', -22, 'start', 0.3, 0.25), (39.47, POP, -20, 'peak'),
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
