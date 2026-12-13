"""Soundtrack for the ConfCrew launch video (Option D · Color Block): synthesized music bed + UI SFX + voiceover.
Everything is placed from out/timeline.json, so it follows the picture.
Run after timeline.py:  python3 audio.py
  -> out/audio_vo.wav     (music + SFX + voiceover, music ducked under the voice)
  -> out/audio_music.wav  (music + SFX only, like the reference)
"""
import json, os, wave
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

os.chdir(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open('out/timeline.json'))
SR, DUR = 48000, TL['DUR']
N = int(DUR * SR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(7)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def add(buf, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(buf) - i); buf[i:i + n] += g * x[:n]
def env_adsr(n, a, d, s, r_len):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r_len * SR)
    e[:na] = np.linspace(0, 1, na) if na else e[:na]
    e[na:na + nd] = np.linspace(1, s, len(e[na:na + nd]))
    if nr: e[-nr:] *= np.linspace(1, 0, len(e[-nr:]))
    return e
def seg(t0, t1, fade=.05):
    """0..1 gate for a time range, with soft edges"""
    g = ((t_all >= t0) & (t_all < t1)).astype(float)
    k = int(fade * SR)
    return np.convolve(g, np.ones(k) / k, 'same') if k > 1 else g
REV_IR = (rng.standard_normal(int(1.6 * SR)) * np.exp(-np.arange(int(1.6 * SR)) / SR * 3.2))
REV_IR = lp(REV_IR, 6000) / np.sqrt((REV_IR ** 2).sum())
def reverb(x, wet=.25): return x + wet * fftconvolve(x, REV_IR)[:len(x)]

# ---------------------------------------------------------------- music
BPM = 120; BEAT = 60 / BPM; T0 = 1.0          # bar downbeats at 1, 3, 5 ... (2 s bars)
CH = [(50, [66, 69, 73, 76]), (47, [62, 66, 69, 73]), (43, [59, 62, 66, 69]), (45, [61, 64, 66, 71])]  # Dmaj9 Bm9 Gmaj9 A6/9
def chord_at(t):
    if t >= 27.0: return CH[0]                     # end card resolves on D
    return CH[int(np.floor((t - T0) / 2)) % 4]

# pad: detuned saws, chord changes every bar, low-passed
pad = np.zeros(N)
bar_starts = np.arange(T0 - 2, DUR + 2, 2.0)
for b0 in bar_starts:
    root, notes = chord_at(max(b0, 0) + .01)
    b_end = b0 + 2.0
    if b0 < 27.0 <= b_end: b_end = 27.0            # cut so the end chord can ring from 27
    if b0 >= 27.0: continue
    s0, s1 = max(0, int(b0 * SR)), min(N, int((b_end + .25) * SR))
    tt = np.arange(s1 - s0) / SR + (s0 / SR - b0)
    x = np.zeros(s1 - s0)
    for m in notes:
        for det in (-.07, 0, .07):
            f = mtof(m + det); ph = rng.uniform(0, 1)
            x += 2 * ((tt * f + ph) % 1) - 1
    x *= env_adsr(len(x), .25, .3, .8, .3) / (len(notes) * 3)
    pad[s0:s1] += x
# end chord, 27 → 30
s0 = int(27.0 * SR); tt = np.arange(N - s0) / SR; x = np.zeros(N - s0)
for m in [62, 66, 69, 73, 76, 81]:
    for det in (-.06, 0, .06): x += 2 * ((tt * mtof(m + det) + rng.uniform()) % 1) - 1
pad[s0:] += x * env_adsr(len(x), .05, .6, .7, 1.2) / 18
pad = lp(pad, 1800, 2)
pad_dark = lp(pad, 380, 2)

# pluck arpeggio (8ths in the intro, 16ths in the groove)
pluck = np.zeros(N)
def pluck_note(m, dur=.35):
    n = int(dur * SR); tt = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt) + .12 * np.sin(6 * np.pi * f * tt)
    return x * np.exp(-tt * 11) * np.minimum(1, tt / .002)
step = 0
for k, tt in enumerate(np.arange(.5, DUR, BEAT / 4)):
    groove = 7.0 <= tt < 27.0
    intro = .5 <= tt < 2.9
    outro = 27.0 <= tt < 29.6
    sixteenth = round((tt - .5) / (BEAT / 4)) % 2 == 1
    if not (groove or intro or outro): continue
    if (intro or outro) and sixteenth: continue
    root, notes = chord_at(tt)
    seq = notes + [n + 12 for n in notes[:2]]
    m = seq[[0, 2, 1, 3, 4, 2, 5, 3][k % 8]] + 12
    g = .55 if groove else .45
    if outro: g *= max(0, 1 - (tt - 27) / 2.6)
    add(pluck, pluck_note(m), tt, g * (1 if k % 4 == 0 else .75))
d = int(.375 * SR); echo = np.zeros(N)                        # ping-pong-ish feedback delay
for i in range(1, 5): echo[d * i:] += pluck[:-d * i] * (.38 ** i)
pluck = hp(pluck + .5 * echo, 250)

# drums
kick = np.zeros(N); clap = np.zeros(N); hat = np.zeros(N); duck = np.ones(N)
def kick_hit(g=1.0, dur=.38):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 45 + 110 * np.exp(-tt * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return g * (np.sin(ph) * np.exp(-tt * 7) + .3 * np.exp(-tt * 400) * rng.standard_normal(n) * .3)
def clap_hit():
    n = int(.25 * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for o in (0, .011, .022): i = int(o * SR); x[i:] += np.exp(-np.arange(n - i) / SR * 38)
    return bp(rng.standard_normal(n) * x * np.exp(-tt * 9), 900, 4200)
def hat_hit(open_=False):
    n = int((.16 if open_ else .05) * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n) * np.exp(-tt * (22 if open_ else 90)), 7500)
for i, tt in enumerate(np.arange(T0, DUR, BEAT)):
    beat_in_bar = i % 4
    if 7.0 <= tt < 27.0:
        add(kick, kick_hit(), tt)
        e = 1 - .55 * np.exp(-np.arange(int(.3 * SR)) / SR * 9); s = int(tt * SR); duck[s:s + len(e)] = np.minimum(duck[s:s + len(e)], e[:len(duck[s:s + len(e)])])
        if beat_in_bar in (1, 3): add(clap, clap_hit(), tt, .55)
        add(hat, hat_hit(open_=True), tt + BEAT / 2, .28)
        add(hat, hat_hit(), tt + BEAT / 4, .12); add(hat, hat_hit(), tt + 3 * BEAT / 4, .12)
    elif 1.0 <= tt < 2.9:
        if beat_in_bar == 0: add(kick, kick_hit(.55), tt)
        add(hat, hat_hit(), tt + BEAT / 2, .12)
# bass: 8ths on the root in the groove
bass = np.zeros(N)
for tt in np.arange(7.0, 27.0, BEAT / 2):
    root, _ = chord_at(tt); n = int(BEAT / 2 * .9 * SR); ts = np.arange(n) / SR; f = mtof(root - 12)
    x = np.tanh(1.6 * (np.sin(2 * np.pi * f * ts) + .3 * np.sin(4 * np.pi * f * ts))) * env_adsr(n, .005, .08, .7, .03)
    add(bass, x, tt, .5)
bass = lp(bass, 900)

# sections
g_intro = seg(0, 3.0, .1)
g_dark = seg(2.95, 7.0, .08)
g_groove = seg(6.98, 27.0, .02)
g_out = seg(27.0, DUR + 1, .02) * np.clip((DUR - t_all) / .9, 0, 1)
fade_lp = np.clip((t_all - 2.9) / .2, 0, 1) * (t_all < 7.0)        # pad slides into its dark, low-passed version
pad_mix = pad * (1 - fade_lp) + pad_dark * fade_lp * 1.4
music = (pad_mix * (g_intro * .55 + g_dark * .7 + g_groove * .6 + g_out * .85) * duck
         + pluck * (g_intro + g_groove + g_out) * .55
         + bass * g_groove * duck * .9
         + kick * .9 + clap * .9 + hat * .9)
# dark section: sub drone
sub = np.sin(2 * np.pi * mtof(38) * t_all) + .4 * np.sin(2 * np.pi * mtof(50) * t_all)
music += sub * g_dark * .22
music = reverb(music, .18)

# ---------------------------------------------------------------- SFX
sfx = np.zeros(N)
def s_type():
    n = int(.03 * SR); tt = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 1800, 7000) * np.exp(-tt * 260) * rng.uniform(.6, 1)
            + .5 * np.sin(2 * np.pi * rng.uniform(180, 240) * tt) * np.exp(-tt * 120))
def s_pop(f0=650):
    n = int(.12 * SR); tt = np.arange(n) / SR
    f = f0 * (1 + .6 * np.exp(-tt * 40)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 32) * np.minimum(1, tt / .002)
def s_click():
    n = int(.04 * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n) * np.exp(-tt * 500), 2000) + .6 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt * 160)
def s_whoosh(dur=.5):
    n = int(dur * SR); tt = np.arange(n) / SR; w = rng.standard_normal(n)
    bands = [bp(w, 200, 700), bp(w, 700, 2200), bp(w, 2200, 7000)]
    c = tt / dur
    e1, e2, e3 = np.clip(1 - 3 * c, 0, 1), np.sin(np.pi * np.clip(c, 0, 1)), np.clip(3 * c - 1.2, 0, 1) * np.clip(3 - 3 * c, 0, 1)
    return (bands[0] * e1 + bands[1] * e2 + .6 * bands[2] * e3) * np.sin(np.pi * c) ** 1.5 * 1.3
def s_thud():
    n = int(.4 * SR); tt = np.arange(n) / SR; f = 60 + 90 * np.exp(-tt * 20)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) + .2 * lp(rng.standard_normal(n), 800) * np.exp(-tt * 25)
def s_riser(dur=1.9):
    n = int(dur * SR); tt = np.arange(n) / SR; c = tt / dur; w = rng.standard_normal(n)
    noise = bp(w, 300, 1200) * (1 - c) + bp(w, 1200, 5000) * c
    f = 180 + 900 * c ** 2; tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * (4 + 14 * c) * tt))
    return (noise * .8 + tone * .35) * c ** 2.2
def s_boom(dur=1.8, bright=.6):
    n = int(dur * SR); tt = np.arange(n) / SR; f = 32 + 80 * np.exp(-tt * 12)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.6) * 1.1
            + bright * lp(rng.standard_normal(n), 5000) * np.exp(-tt * 4) * .5)
def s_chime():
    n = int(1.2 * SR); tt = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in [(1175, .6, 4), (1760, .35, 5), (2349, .25, 7), (3520, .12, 9)])
def s_shimmer():
    out = np.zeros(int(1.2 * SR))
    for i, m in enumerate([86, 90, 93, 98, 102]):
        n = int(.6 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * mtof(m) * tt) * np.exp(-tt * 7); s = int(i * .06 * SR); out[s:s + n] += x[:len(out) - s]
    return out
def s_swish():
    n = int(.22 * SR); tt = np.arange(n) / SR; c = tt / .22
    return bp(rng.standard_normal(n), 2500, 9000) * np.sin(np.pi * c) ** 2 * .9
def s_roll():
    n = int(.05 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * rng.uniform(1300, 1500) * tt) * np.exp(-tt * 90) + .4 * hp(rng.standard_normal(n), 3000) * np.exp(-tt * 300)
G = {'swish': .3, 'roll': .22, 'type': .16, 'pop': .45, 'click': .4, 'whoosh': .5, 'thud': .7, 'riser': .5, 'boom': .9, 'impact': .7, 'chime': .35, 'shimmer': .25}
for kind, at in TL['sfx']:
    x = {'swish': s_swish, 'roll': s_roll, 'type': s_type, 'pop': lambda: s_pop(rng.uniform(560, 760)), 'click': s_click, 'whoosh': s_whoosh, 'thud': s_thud,
         'riser': s_riser, 'boom': s_boom, 'impact': lambda: s_boom(1.4, 1.0), 'chime': s_chime, 'shimmer': s_shimmer}[kind]()
    add(sfx, x, at - (.25 if kind == 'whoosh' else 0), G[kind])
sfx = reverb(sfx, .12)

# ---------------------------------------------------------------- voiceover
vo = np.zeros(N)
for key, at in TL['vo']:
    x, sr = sf.read(f'../out/vo/{key}.wav', dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    xi = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    fade = np.minimum(1, np.minimum(np.arange(len(xi)), np.arange(len(xi))[::-1]) / (.004 * SR))
    add(vo, xi * fade, at)
vo = np.tanh(vo / (np.abs(vo).max() + 1e-9) * 1.6) / np.tanh(1.6)
gate = (np.abs(vo) > .02).astype(float)
k = int(.25 * SR); env = np.convolve(gate, np.ones(k) / k, 'same'); env = np.clip(env * 4, 0, 1)
duck_vo = 1 - .55 * lp(env, 6, 1)

def master(x, name):
    x = x - np.mean(x)
    x = np.tanh(x / (np.abs(x).max() + 1e-9) * 1.4) / np.tanh(1.4)
    x *= .89 / np.abs(x).max()
    st = np.stack([x, x], 1)
    with wave.open(f'out/{name}', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
    print('wrote out/' + name)

mus_n = music / (np.abs(music).max() + 1e-9)
sfx_n = sfx / (np.abs(sfx).max() + 1e-9)
master(mus_n * .8 + sfx_n * .55, 'audio_music.wav')
master(mus_n * .8 * duck_vo * .75 + sfx_n * .45 + vo * 1.0, 'audio_vo.wav')
