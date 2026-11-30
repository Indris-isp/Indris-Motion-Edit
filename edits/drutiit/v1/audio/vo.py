"""Temp voiceover for the animatic (Kokoro, Apache-2.0), one clip per script line, placed at the storyboard times.
Usage: python3 audio/vo.py <model_dir> [voice] [speed]
Writes out/vo/<key>.wav (24 kHz mono), out/vo/lines.json (start, duration, slot) and out/vo/vo_track.wav (60 s).
"""
import sys, os, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = sys.argv[1]
VOICE = sys.argv[2] if len(sys.argv) > 2 else 'am_michael'
SPEED = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
DUR = 60.0
# key, start (s), slot end (s), text  (storyboard.md "Script")
LINES = [
    ('read',   0.10,  1.40, 'Can you read this?'),
    ('pharm',  1.55,  3.05, 'Neither can your pharmacist.'),
    ('dose',   3.12,  4.20, 'Misread doses.'),
    ('lost',   4.28,  5.10, 'Lost slips.'),
    ('notes',  5.22,  6.90, 'Notes rewritten. Again.'),
    ('queue',  7.00,  8.40, 'And the queue keeps growing.'),
    ('imag',   9.00, 10.90, 'Now imagine it... crystal clear.'),
    ('meet',  11.00, 12.70, 'Meet MediCare, by Druti I.T.'),
    ('clock', 12.80, 15.00, 'Under a minute. Watch the clock.'),
    ('s1',    15.20, 19.80, 'Step one: open your patient. History and allergies, already there.'),
    ('s2',    20.00, 24.60, 'Two: add symptoms and diagnosis. Just start typing.'),
    ('s3',    25.00, 31.60, 'Three: pick medicines from the built-in database, and set the dose in three taps.'),
    ('s4',    32.00, 36.50, 'Four: tests, advice, and a follow-up date.'),
    ('s5',    37.00, 41.50, 'Five: preview, and sign it digitally.'),
    ('s6',    42.00, 46.80, "Six: send. Straight to the pharmacy, and to your patient's phone."),
    ('proof', 47.20, 49.80, 'Readable. Signed. Synced.'),
    ('tele',  50.00, 52.30, 'Even inside a video consultation.'),
    ('cta',   53.00, 58.20, 'MediCare, by Druti I.T. Book your free consultation at druti I.T. dot com.'),
]

k = Kokoro(os.path.join(MODEL_DIR, 'kokoro-v1.0.onnx'), os.path.join(MODEL_DIR, 'voices-v1.0.bin'))
out = os.path.join(HERE, 'out', 'vo'); os.makedirs(out, exist_ok=True)
SR = 24000
track = np.zeros(int(DUR * SR), np.float32)
meta = []
for key, t0, t1, text in LINES:
    speed = SPEED
    for _ in range(4):                                   # speed up (max 1.25x) only if the line overruns its slot
        audio, sr = k.create(text, voice=VOICE, speed=speed, lang='en-us')
        a = np.asarray(audio, np.float32); thr = 0.01 * np.abs(a).max(); nz = np.where(np.abs(a) > thr)[0]
        a = a[max(0, nz[0] - int(.01 * sr)): nz[-1] + int(.06 * sr)]
        if len(a) / sr <= (t1 - t0) or speed >= 1.25: break
        speed = min(1.25, speed * (len(a) / sr) / (t1 - t0) * 1.02)
    sf.write(os.path.join(out, f'{key}.wav'), a, sr)
    i0 = int(t0 * SR); track[i0:i0 + len(a)] += a[:len(track) - i0]
    meta.append({'key': key, 'start': t0, 'dur': round(len(a) / sr, 3), 'slot': round(t1 - t0, 2), 'speed': round(speed, 3), 'text': text})
    print(f"{key:6s} {t0:6.2f}  {len(a)/sr:5.2f}s / slot {t1-t0:4.2f}  x{speed:.2f}  {text}")
sf.write(os.path.join(out, 'vo_track.wav'), track, SR)
json.dump(meta, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
