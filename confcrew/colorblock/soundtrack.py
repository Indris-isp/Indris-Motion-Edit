"""Soundtrack for the Color Block cut, built only from the agency's Drive assets ("Editing Assests"):
music  = Premium bg song / "0517. Megacity - AShamaluevMusic"  (145 BPM)
SFX    = Audio FX (mixkit pack + UI sounds), each placed on its picture cue from out/timeline.json.

Music edit (all cuts on kicks):
  0.00–2.88   2-bar groove teaser (track 17.26)            shot 1
  2.88–7.00   drop-out to the track's atmospheric intro + its riser   shot 2 ("…but no one")
  7.00–26.88  the drop (track 13.92) and groove             shots 3–8
  26.88–30.0  the track's real final bars; it stops dead on the CTA tap (29.4)
Run:  python3 soundtrack.py  ->  out/audio_music.wav (music + SFX), out/audio_vo.wav (+ voiceover, music ducked)
"""
import os, json, wave, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 30.0
N = int(DUR * SR)
AUD = '../assets/audio'
TL = json.load(open('out/timeline.json'))
C, HEAD = TL['c'], TL['head']

def load(path):
    y = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(y, '<f4').reshape(-1, 2).astype(np.float64)

# ---------------------------------------------------------------- music edit
trk = load(f'{AUD}/music/ashamaluev-megacity.mp3')
S = lambda a, b: trk[int(round(a * SR)):int(round(b * SR))].copy()
k = lambda t: t - .012                          # cut just before the kick transient
def join(parts, xf=.008):
    out = parts[0]
    for p, x in parts[1:]:
        n = int(x * SR); r = np.linspace(0, 1, n)[:, None]
        out = np.concatenate([out[:-n], out[-n:] * (1 - r) + p[:n] * r, p[n:]])
    return out
A = S(k(17.26), k(20.135))                       # teaser: 7 beats, ends right before beat 8
lenA = len(A) / SR
B = S(k(13.92) - (k(7.0) - lenA), k(13.92))      # atmospheric intro + riser, drop kick lands on 7.0
Cg = S(k(13.92), k(33.815))                      # drop + groove
D = S(k(144.67), 153.8)                          # final bars, hard stop, tail
mus = join([A, (B, .03), (Cg, .008), (D, .008)])
mus = mus[:N] if len(mus) >= N else np.concatenate([mus, np.zeros((N - len(mus), 2))])
mus[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]
mus /= np.abs(mus).max()
print(f'music: teaser {lenA:.3f}s, drop at {lenA + len(B) / SR:.3f}s, ending splice at {(len(A) + len(B) + len(Cg)) / SR:.3f}s')

# ---------------------------------------------------------------- SFX
cache = {}
def smp(name):
    if name not in cache:
        f = [x for x in os.listdir(f'{AUD}/sfx') if os.path.splitext(x)[0] == name][0]
        y = load(f'{AUD}/sfx/{f}'); cache[name] = y / (np.abs(y).max() + 1e-9)
    return cache[name]
def env_info(y):
    m = np.abs(y).max(1); hop = SR // 200
    e = np.array([m[i:i + hop].max() for i in range(0, len(m), hop)])
    return np.argmax(e > .03) / 200, np.argmax(e) / 200      # onset, peak
sfx = np.zeros((N, 2))
log = []
def put(name, t, db=0, align='onset', dur=None, fade=.06):
    """place a sample so its onset (or loudness peak, for whooshes/risers) hits t"""
    y = smp(name).copy(); on, pk = env_info(y)
    if dur:                                   # trim long samples (typing beds) with a short fade
        n = int((on + dur) * SR); y = y[:n]; f = min(int(fade * SR), len(y)); y[-f:] *= np.linspace(1, 0, f)[:, None]
    at = t - (pk if align == 'peak' else on)
    i = int(round(at * SR))
    if i < 0: y, i = y[-i:], 0
    n = min(len(y), N - i)
    if n > 0: sfx[i:i + n] += y[:n] * 10 ** (db / 20)
    log.append((round(t, 2), name, db))

# headlines: line 1 slides up (soft swish), line 2 types on (digital text sound, trimmed to the typing time)
for key, (l1, l2, t1, t2, per) in HEAD.items():
    put('quick-swoosh-accent', t1, -15)
    put('text-digital-interface', t2, -11 if key != 'h9' else -14, dur=per * len(l2) + .05)

# 1 · ticket
put('quick-swoosh', C['ticket'] + .12, -8, 'peak')
put('electric-pop', C['ticket'] + .3, -12)
put('pop-up-notify-smooth', C['notif'] + .12, -7)
put('shine-1', C['sheen'][0], -4)
# 2 · empty chat  (music drops out on the cut)
put('whoosh-deep-light', 2.92, -7, 'peak')
put('undertone-bass-item', 3.0, -6)
for i, t in enumerate(np.cumsum([0] + [.04 + .012 * j for j in range(9)]) + C['roll'][0]):
    if t < C['roll'][1] - .02: put('click-sound', t, -19 + i * .4)
put('short-bass-hit', C['roll'][1], -7)
put('message-pop-alert', C['bubble'] + .1, -9)
# 3 · open ConfCrew  (track riser + drop on 7.0)
put('riser-metallic-transition', 6.98, -14, 'peak')
put('boom-swoosh-impact', 7.0, -9, 'peak')
put('ui-sound', C['icon3'] + .2, -11)
put('select-click', C['tapIcon'], -9)
put('quick-swoosh', C['phone3'][0] + .25, -14, 'peak')
put('ui-click-soft', C['tapCes'], -4)
put('riser-swoosh-transition', C['push'][1] - .1, -10, 'peak')
# 4 · who's attending
put('electric-pop', C['togCard'] + .12, -13)
put('light-switch-tap', C['toggle'], -9)
put('sparkle-hybrid-transition', C['faces'] + .05, -6)
# one tick per number 1..17, following the counter's ease-out
ts = [C['count'][0] + (C['count'][1] - C['count'][0]) * (1 - (1 - i / 17) ** (1 / 4)) for i in range(1, 18)]
for i, t in enumerate(ts):
    if i == 0 or t - ts[i - 1] > .03: put('click-sound', t, -20 + i * .3)
put('hard-pop-click', C['attCard'] + .1, -14)
put('short-bass-hit', C['count'][1], -10)
put('quick-air-woosh', 13.95, -8, 'peak')
# 5 · rooms
put('multi-pop-5', C['rooms'] + .1, -16)
put('quick-swoosh', C['lift'][0] + .2, -11, 'peak')
put('shine-1', C['lift'][0] + .15, -5)
put('short-wind-swoosh', 16.92, -8, 'peak')
# 6 · message
put('select-click', C['tapMsg'], -9)
put('quick-swoosh', C['chat6'][0] + .25, -12, 'peak')
msg, m0, mper = TL['extra']['msg']
put('hard-typing', m0, -13, dur=min(C['send'] - m0 - .05, mper * len(msg)), fade=.08)
put('ui-sound-2', C['send'] + .03, -9)
put('new-notification-010', C['reply'], -8)
put('cartoon-wink-sparkle', C['heart'] + .05, 0)
# 7 · meet IRL
put('WOOSH', 20.98, -8, 'peak')
put('quick-swoosh-accent', C['meetCard'], -12)
put('short-bass-hit', C['meetCard'] + .3, -9)
put('quick-swoosh', C['cardsIn'][0] + .2, -12, 'peak')
put('laptop-touchpad-click', C['line7'][0], -6)
put('level-up-05', C['burst'], -10, 'peak')
put('electric-pop', C['burst'], -13)
put('quick-air-woosh', 23.95, -8, 'peak')
# 8 · any conference
put('SWOOSH', C['fan'][0] + .3, -10, 'peak')
for i, t in enumerate(C['chips']):
    put(['hard-pop-click', 'electric-pop', 'explainer-pops-whoosh-light-pop'][i % 3], t + .08, -14)
put('whoosh-deep-light', 26.93, -8, 'peak')
# 9 · end card  (logo hit, CTA tap stops the music, sparkle tail)
put('drum-deep-impact', C['logo9'], -8)
put('shine-1', C['logo9'] + .15, -4)
put('quick-swoosh-accent', C['btn9'], -12)
put('select-click', C['tapCta'], -6)
put('sweeping-sparkle-intro', C['tapCta'] + .45, -9, 'peak')
sfx[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
print(f'{len(log)} SFX placed from {len(cache)} Drive samples')

# ---------------------------------------------------------------- voiceover + mix
vo = np.zeros(N)
for key, at in TL['vo']:
    x, sr = sf.read(f'../out/vo/{key}.wav', dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    xi = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    i = int(at * SR); n = min(len(xi), N - i); vo[i:i + n] += xi[:n]
vo = np.tanh(vo / (np.abs(vo).max() + 1e-9) * 1.6) / np.tanh(1.6)
gate = (np.abs(vo) > .02).astype(float)
env = np.clip(np.convolve(gate, np.ones(int(.25 * SR)) / int(.25 * SR), 'same') * 4, 0, 1)
duck = (1 - .5 * sosfilt(butter(1, 6, 'low', fs=SR, output='sos'), env))[:, None]

def write(x, name):
    x = np.tanh(x * 1.1) / np.tanh(1.1)           # gentle soft-clip so stacked hits never overshoot
    x = x / (np.abs(x).max() + 1e-9) * .93
    with wave.open(f'out/{name}', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print('wrote out/' + name)
write(mus * .62 + sfx * .75, 'audio_music.wav')
write(mus * .62 * duck * .8 + sfx * .6 + vo[:, None] * .9, 'audio_vo.wav')
json.dump(log, open('out/sfx_cues.json', 'w'), indent=0)
