"""Soundtrack from the client's reference video (stan_launch.mp4, Drive) — no synthesized music or SFX.
The reference track (128 BPM, music + its SFX already mixed in) is beat-edited to the 30 s picture:
  ref 0.00–0.93 | ref 2.81–6.00          -> 0.00–4.12   intro (4 beats cut on kicks); downlifter lands on the cut to shot 2
  ref 6.00–7.78 stretched x1.61           -> 4.12–6.99   drone + riser build under the empty chat
  ref 7.78 drop … 22.78 outro hit (+3 bars repeated), x1.031 -> 6.99–30.0  drop on 7.0 (Open ConfCrew), outro hit on 27.0 (end card)
Run:  python3 soundtrack.py   ->  out/audio_music.wav, out/audio_vo.wav
"""
import os, subprocess, json, wave
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 30.0
SRC = '../assets/ref_soundtrack.m4a'
TMP = 'out/_st'; os.makedirs(TMP, exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SRC, '-ac', '2', '-ar', str(SR), f'{TMP}/ref.wav'], check=True)
ref, _ = sf.read(f'{TMP}/ref.wav', dtype='float64')
S = lambda a, b: ref[int(round(a * SR)):int(round(b * SR))].copy()
XF = int(.008 * SR)

def join(parts):
    out = parts[0]
    for p in parts[1:]:
        r = np.linspace(0, 1, XF)[:, None]
        out = np.concatenate([out[:-XF], out[-XF:] * (1 - r) + p[:XF] * r, p[XF:]])
    return out

def stretch(x, factor, name):            # factor > 1 = longer; pitch preserved (Rubber Band)
    sf.write(f'{TMP}/{name}_in.wav', x, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{TMP}/{name}_in.wav', '-af',
                    f'rubberband=tempo={1 / factor:.6f}:transients=crisp:detector=percussive:window=standard',
                    f'{TMP}/{name}_out.wav'], check=True)
    y, _ = sf.read(f'{TMP}/{name}_out.wav', dtype='float64')
    n = int(round(len(x) * factor))
    return y[:n] if len(y) >= n else np.concatenate([y, np.zeros((n - len(y), 2))])

k = lambda t: t - .015                 # splice just before a kick transient
intro = join([S(0, k(.93)), S(k(2.81), 6.0)])
build = stretch(S(6.0, k(7.79)), (k(7.0) - len(intro) / SR) / (k(7.79) - 6.0), 'build')
groove_src = join([S(k(7.79), k(20.915)), S(k(15.29), k(20.915)), S(k(20.915), 25.81)])
groove = stretch(groove_src, 1 / 1.03125, 'groove')
mus = join([intro, build, groove])
N = int(DUR * SR)
mus = mus[:N] if len(mus) >= N else np.concatenate([mus, np.zeros((N - len(mus), 2))])
fade = np.clip((DUR - np.arange(N) / SR) / .25, 0, 1)[:, None]
mus *= fade
print(f'intro {len(intro)/SR:.3f}s  build ends {(len(intro)+len(build))/SR:.3f}s  total {len(mus)/SR:.2f}s')

# ---- voiceover (placed from the timeline), music ducked under it
TL = json.load(open('out/timeline.json'))
vo = np.zeros(N)
for key, at in TL['vo']:
    x, sr = sf.read(f'../out/vo/{key}.wav', dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    xi = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    i = int(at * SR); n = min(len(xi), N - i); vo[i:i + n] += xi[:n]
vo = np.tanh(vo / (np.abs(vo).max() + 1e-9) * 1.6) / np.tanh(1.6)
gate = (np.abs(vo) > .02).astype(float)
env = np.clip(np.convolve(gate, np.ones(int(.25 * SR)) / int(.25 * SR), 'same') * 4, 0, 1)
env = sosfilt(butter(1, 6, 'low', fs=SR, output='sos'), env)
duck = (1 - .5 * env)[:, None]

def write(x, name):
    x = x / (np.abs(x).max() + 1e-9) * .93
    with wave.open(f'out/{name}', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print('wrote out/' + name)

write(mus, 'audio_music.wav')
write(mus * duck * .8 + vo[:, None] * .95, 'audio_vo.wav')
