"""Temp voiceover for the neuform animatic, with Kokoro TTS (Apache-2.0), one clip per script line.

    python3 vo.py <model_dir> [voice] [speed]

Each line is placed on its scripted start time (storyboard/storyboard.md, "Script"). If a clip would run into the
next line, it is regenerated a little faster (up to 1.3x) so the picture timing on the 117 BPM grid stays fixed.
Writes out/vo/<key>.wav (24 kHz mono) and out/vo/vo.json (start, duration, speed, text).
Beat 12's proof line is a placeholder ([N] people) and is left silent until real numbers are approved.
"""
import sys, os, json
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = sys.argv[1]
VOICE = sys.argv[2] if len(sys.argv) > 2 else 'am_michael'
SPEED = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
END = 45.13

# (key, start in seconds, text[, latest end]). Starts are the word-timed targets from the storyboard script.
LINES = [
    ('b01', 0.15, "You've saved forty-seven workouts."),
    ('b02', 2.12, 'The ones you do, are you doing them right?', 4.12),
    ('b03', 4.15, "Knees caving, back rounding, nobody's watching.", 6.55),
    ('b04', 7.45, 'Until now.'),
    ('b05', 9.25, 'Meet neuform.'),
    ('b06', 12.40, 'The coach that actually watches.'),
    ('b07', 14.60, 'It sees every rep, and fixes your form while you move.'),
    ('b08', 18.60, 'Counts every rep. Times every set. You just train.'),
    ('b09', 22.70, 'Then builds the plan around your goal, your time, your body.'),
    ('b10', 26.80, "So week three isn't where you quit. It's where you see it."),
    ('b11', 31.10, 'At home. At the gym. Anywhere. Train right.'),
    ('b13', 37.00, 'Your next rep starts... now.'),
    ('b14', 40.50, 'neuform.'),
]

k = Kokoro(os.path.join(MODEL_DIR, 'kokoro-v1.0.onnx'), os.path.join(MODEL_DIR, 'voices-v1.0.bin'))
LANG = 'en-gb' if VOICE.startswith('b') else 'en-us'
os.makedirs(os.path.join(HERE, 'out/vo'), exist_ok=True)


def say(text, speed):
    audio, sr = k.create(text, voice=VOICE, speed=speed, lang=LANG)
    a = np.asarray(audio, dtype=np.float32)
    thr = 0.01 * np.abs(a).max()
    nz = np.where(np.abs(a) > thr)[0]
    return a[max(0, nz[0] - int(.01 * sr)): nz[-1] + int(.06 * sr)], sr


meta = []
for i, (key, start, text, *lim) in enumerate(LINES):
    room = min((LINES[i + 1][1] if i + 1 < len(LINES) else END), *(lim or [END])) - start - 0.08
    speed = SPEED
    a, sr = say(text, speed)
    while len(a) / sr > room and speed < 1.3:
        speed = round(speed + 0.05, 2)
        a, sr = say(text, speed)
    sf.write(os.path.join(HERE, f'out/vo/{key}.wav'), a, sr)
    d = round(len(a) / sr, 3)
    meta.append({'key': key, 'start': start, 'dur': d, 'speed': speed, 'room': round(room, 2), 'text': text})
    flag = '  OVER' if d > room else ''
    print(f'{key} start {start:6.2f}  {d:4.2f}s / room {room:4.2f}s  speed {speed}{flag}  {text}')
json.dump(meta, open(os.path.join(HERE, 'out/vo/vo.json'), 'w'), indent=1)
