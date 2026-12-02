"""Temp voiceover (Kokoro, Apache-2.0): one clip per line, placed on the reference's word times.
Usage: python3 audio/vo.py <model_dir> [voice] [speed]  ->  out/vo/<key>.wav + out/vo/lines.json
"""
import sys, os, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = sys.argv[1]; VOICE = sys.argv[2] if len(sys.argv) > 2 else 'af_heart'; SPEED = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
# key, start (s), latest end (s), text: starts are the reference VO's own word times (SCRIPT.md)
LINES = [
    ('l01', 0.05, 2.10, 'Content moves daily.'),
    ('l02', 2.24, 4.30, "Let's talk about growing with video."),
    ('l03', 4.55, 6.58, 'So many editing agencies everywhere.'),
    ('l04', 6.62, 8.72, "But today, you're with I.S.P. Agency."),
    ('l05', 9.42, 11.40, 'From your footage, start creating.'),
    ('l06', 15.55, 16.95, 'Just write what you want.'),
    ('l07', 17.31, 18.70, 'I.S.P. Agency.'),
    ('l08', 19.17, 20.45, 'Pick your style.'),
    ('l09', 20.57, 21.95, 'Share your thoughts.'),
    ('l10', 22.13, 23.70, 'Tell us what you want to create.'),
    ('l11', 25.75, 27.60, 'Then, wait for the result.'),
    ('l12', 27.75, 29.00, 'Start editing.'),
    ('l13', 29.67, 30.30, 'Done.'),
    ('l14', 31.15, 32.40, 'Just post the video.'),
    ('l15', 36.54, 37.55, 'We built your style.'),
    ('l16', 37.78, 38.90, 'Yeah, we did.'),
    ('l17', 39.00, 40.60, 'I.S.P. Agency.'),
]
k = Kokoro(os.path.join(MODEL_DIR, 'kokoro-v1.0.onnx'), os.path.join(MODEL_DIR, 'voices-v1.0.bin'))
out = os.path.join(HERE, 'out', 'vo'); os.makedirs(out, exist_ok=True)
meta = []
for key, t0, t1, text in LINES:
    speed = SPEED
    for _ in range(4):                       # speed up (max 1.3x) only if a line overruns its slot
        a, sr = k.create(text, voice=VOICE, speed=speed, lang='en-us')
        a = np.asarray(a, np.float32); thr = 0.01 * np.abs(a).max(); nz = np.where(np.abs(a) > thr)[0]
        a = a[max(0, nz[0] - int(.01 * sr)): nz[-1] + int(.08 * sr)]
        if len(a) / sr <= (t1 - t0) or speed >= 1.3: break
        speed = min(1.3, speed * (len(a) / sr) / (t1 - t0) * 1.02)
    sf.write(os.path.join(out, f'{key}.wav'), a, sr)
    meta.append(dict(key=key, start=t0, dur=round(len(a) / sr, 3), slot=round(t1 - t0, 3), speed=round(speed, 3), text=text))
    print(f'{key} {t0:6.2f} {len(a)/sr:5.2f}s/{t1-t0:4.2f} x{speed:.2f}  {text}')
json.dump(meta, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
