"""Frame-by-frame + word-by-word breakdown of a reference launch video.

Usage:
    python3 -I analyze_reference.py <video_or_url> <out_dir> [--fps 4] [--model small] [--lang en]

Writes into <out_dir>:
    source.mp4              the reference (downloaded with yt-dlp when given a URL)
    audio16k.wav            16 kHz mono audio for transcription
    words.json              word-level transcript [{w, start, end, prob}]
    transcript.md           readable transcript, one line per segment, words time-stamped
    frames.csv              one row per analysed frame: t, cut score, motion, luma, saturation,
                            audio dB, is_cut (1 = hard cut, 2 = soft transition: dissolve/fade/morph)
    shots.json              shot list (in/out, duration, avg motion, dominant colours, words spoken)
    frames/shot_XXX_*.jpg   first / middle / last frame of every shot
    sheets/sheet_XXX.jpg    contact sheets: every sampled frame with its timestamp burned in
    audio_beats.json        onset peaks (music hits / SFX) to compare against cut points
    summary.json            fps, duration, cut count, average shot length, pace curve

Read the contact sheets and shot frames with the Read tool afterwards: the numbers say WHEN
things change, the images say WHAT changed. Both are needed for the "why" analysis.
"""
import argparse, csv, json, os, subprocess, sys, wave

import numpy as np
import cv2

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--fps', type=float, default=4.0, help='sampling rate for contact sheets')
ap.add_argument('--model', default='small', help='faster-whisper model size')
ap.add_argument('--lang', default=None)
ap.add_argument('--cut', type=float, default=0.35, help='histogram cut threshold (0..1)')
ap.add_argument('--no-transcribe', action='store_true')
a = ap.parse_args()

out = os.path.abspath(a.out)
os.makedirs(f'{out}/frames', exist_ok=True)
os.makedirs(f'{out}/sheets', exist_ok=True)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


# ---------------------------------------------------------------- 1. get the video
src = a.src
if src.startswith('http') and 'drive.google' not in src:
    run(['yt-dlp', '-f', 'bv*[height<=1080]+ba/b', '--merge-output-format', 'mp4', '-o', f'{out}/source.%(ext)s', src])
    src = f'{out}/source.mp4'
elif src.startswith('http'):
    run(['curl', '-L', '-o', f'{out}/source.mp4', src])
    src = f'{out}/source.mp4'

probe = json.loads(subprocess.run(
    ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
     'stream=width,height,r_frame_rate:format=duration', '-of', 'json', src],
    capture_output=True, text=True, check=True).stdout)
st = probe['streams'][0]
num, den = map(int, st['r_frame_rate'].split('/'))
fps = num / den
W, H = int(st['width']), int(st['height'])
duration = float(probe['format']['duration'])
print(f'{W}x{H} @ {fps:.3f} fps, {duration:.2f}s', flush=True)

# ---------------------------------------------------------------- 2. audio
has_audio = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index',
                            '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip() != ''
db = None
beats = []
if has_audio:
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', f'{out}/audio16k.wav'])
    with wave.open(f'{out}/audio16k.wav') as wf:
        audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    spf = 16000 / fps
    n = int(len(audio) / spf)
    db = np.array([20 * np.log10(np.sqrt(np.mean(audio[int(i * spf):int((i + 1) * spf)] ** 2)) + 1e-9) for i in range(n)])
    # onset strength: positive spectral flux on 1024-sample frames, hop 256
    hop, win = 256, 1024
    frames_ = np.lib.stride_tricks.sliding_window_view(audio, win)[::hop] * np.hanning(win)
    spec = np.abs(np.fft.rfft(frames_, axis=1))
    flux = np.maximum(0, np.diff(np.log1p(spec), axis=0)).sum(1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    k = int(0.12 * 16000 / hop)  # peaks at least 120 ms apart
    for i in range(1, len(flux) - 1):
        lo, hi = max(0, i - k), min(len(flux), i + k)
        if flux[i] > 2.0 and flux[i] == flux[lo:hi].max():
            beats.append({'t': round((i + 1) * hop / 16000, 3), 'strength': round(float(flux[i]), 2)})
    json.dump(beats, open(f'{out}/audio_beats.json', 'w'), indent=1)

# ---------------------------------------------------------------- 3. transcript (word level)
words = []
if has_audio and not a.no_transcribe:
    os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
    import soundfile as sf
    from faster_whisper import WhisperModel
    pcm, _ = sf.read(f'{out}/audio16k.wav', dtype='float32')
    model = WhisperModel(a.model, device='cpu', compute_type='int8')
    segs, info = model.transcribe(pcm, word_timestamps=True, language=a.lang, vad_filter=True)
    lines = [f'# Transcript (word level)\n\nLanguage: {info.language}. Times in seconds.\n']
    for s in segs:
        ws = [{'w': x.word.strip(), 'start': round(x.start, 3), 'end': round(x.end, 3),
               'prob': round(x.probability, 3)} for x in (s.words or [])]
        words += ws
        lines.append(f'**[{s.start:6.2f} – {s.end:6.2f}]** {s.text.strip()}  ')
        lines.append('  ' + ' '.join(f"`{x['start']:.2f}` {x['w']}" for x in ws) + '\n')
    json.dump(words, open(f'{out}/words.json', 'w'), indent=1)
    open(f'{out}/transcript.md', 'w').write('\n'.join(lines))
    print(f'{len(words)} words transcribed', flush=True)

# ---------------------------------------------------------------- 4. every frame: cut / motion / colour
AW = 320
AH = max(2, int(round(H * AW / W / 2) * 2))
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={AW}:{AH}', '-f', 'rawvideo',
                         '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
fsz = AW * AH * 3
rows, prev_g, prev_h = [], None, None
hists = []  # kept for dissolve detection (compare against the frame ~0.4 s back)
small = []  # (t, frame) samples for contact sheets
next_sample = 0.0
i = 0


def dominant(img, k=3):
    z = img.reshape(-1, 3).astype(np.float32)
    _, lab, cen = cv2.kmeans(z, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0), 2,
                             cv2.KMEANS_PP_CENTERS)
    order = np.argsort(-np.bincount(lab.ravel(), minlength=k))
    return ['#%02x%02x%02x' % tuple(int(c) for c in cen[j][::-1]) for j in order]


while True:
    buf = proc.stdout.read(fsz)
    if len(buf) < fsz:
        break
    f = np.frombuffer(buf, np.uint8).reshape(AH, AW, 3)
    t = i / fps
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1], None, [32, 32], [0, 180, 0, 256])
    cv2.normalize(h, h)
    r = {'frame': i, 't': round(t, 4), 'luma': round(float(g.mean()), 1),
         'sat': round(float(hsv[..., 1].mean()), 1),
         'audio_db': round(float(db[i]), 1) if db is not None and i < len(db) else ''}
    if prev_g is not None:
        r['motion'] = round(float(np.abs(g.astype(np.int16) - prev_g).mean()), 2)
        r['cut'] = round(1 - float(cv2.compareHist(prev_h, h, cv2.HISTCMP_CORREL)), 4)
    else:
        r['motion'], r['cut'] = 0.0, 1.0
    rows.append(r)
    hists.append(h)
    if t >= next_sample:
        small.append((t, f.copy()))
        next_sample += 1 / a.fps
    prev_g, prev_h = g.astype(np.int16), h
    i += 1
proc.wait()
print(f'{len(rows)} frames analysed', flush=True)

# cuts: histogram jump that is also a local peak (avoids flagging every frame of a fast pan)
cuts = [0]
for j in range(1, len(rows)):
    c = rows[j]['cut']
    nb = [rows[k]['cut'] for k in range(max(1, j - 3), min(len(rows), j + 4)) if k != j]
    if c > a.cut and c >= max(nb, default=0) and j - cuts[-1] >= 3:
        cuts.append(j)
# soft transitions (dissolves, fades, morphs): big change vs ~0.4 s back with no hard cut in that window
lag = max(4, int(round(fps * 0.4)))
soft = []
far = [0.0] * len(rows)
for j in range(lag, len(rows)):
    far[j] = 1 - float(cv2.compareHist(hists[j - lag], hists[j], cv2.HISTCMP_CORREL))
for j in range(lag, len(rows)):
    if far[j] < max(0.5, a.cut * 1.5) or far[j] < max(far[max(lag, j - lag):j + lag + 1]):
        continue
    mid_ = j - lag // 2
    if any(abs(c - mid_) <= lag for c in cuts) or any(abs(c - mid_) <= lag for c in soft):
        continue
    soft.append(mid_)
cuts = sorted(cuts + soft)
soft = set(soft)
for r in rows:
    r['is_cut'] = 2 if r['frame'] in soft else 1 if r['frame'] in set(cuts) else 0

cols = ['frame', 't', 'is_cut', 'cut', 'motion', 'luma', 'sat', 'audio_db']
with open(f'{out}/frames.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, cols, extrasaction='ignore')
    wr.writeheader()
    wr.writerows(rows)

# ---------------------------------------------------------------- 5. shots
bounds = cuts + [len(rows)]
shots = []


def grab(t, path):
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf',
         'scale=720:-2', '-q:v', '3', path])


for s in range(len(bounds) - 1):
    a0, b0 = bounds[s], bounds[s + 1] - 1
    t0, t1 = rows[a0]['t'], rows[b0]['t'] + 1 / fps
    seg = rows[a0:b0 + 1]
    mid = rows[(a0 + b0) // 2]['t']
    spoken = [w['w'] for w in words if w['start'] < t1 and w['end'] > t0]
    beat_hits = [b['t'] for b in beats if abs(b['t'] - t0) < 0.08]
    sid = f'{s + 1:03d}'
    paths = {}
    for tag, tt in (('in', t0 + 0.5 / fps), ('mid', mid), ('out', max(t0, t1 - 1.5 / fps))):
        p = f'frames/shot_{sid}_{tag}.jpg'
        grab(tt, f'{out}/{p}')
        paths[tag] = p
    img = cv2.imread(f'{out}/{paths["mid"]}')
    shots.append({
        'shot': s + 1, 'enters_by': 'soft (dissolve/fade/morph)' if a0 in soft else 'hard cut', 'in': round(t0, 3), 'out': round(t1, 3), 'dur': round(t1 - t0, 3),
        'avg_motion': round(float(np.mean([x['motion'] for x in seg])), 2),
        'luma': round(float(np.mean([x['luma'] for x in seg])), 1),
        'colors': dominant(cv2.resize(img, (96, int(96 * img.shape[0] / img.shape[1])))),
        'cut_on_audio_hit': bool(beat_hits),
        'cut_on_word': next((w['w'] for w in words if abs(w['start'] - t0) < 0.12), None),
        'words': ' '.join(spoken), 'frames': paths,
    })
json.dump(shots, open(f'{out}/shots.json', 'w'), indent=1)

# ---------------------------------------------------------------- 6. contact sheets (timestamp burned in)
cols_n, rows_n = 6, 5
tw = 240
th = int(tw * AH / AW)
per = cols_n * rows_n
for k in range(0, len(small), per):
    chunk = small[k:k + per]
    sheet = np.full((rows_n * (th + 22), cols_n * tw, 3), 18, np.uint8)
    for n_, (t, fr) in enumerate(chunk):
        y, x = (n_ // cols_n) * (th + 22), (n_ % cols_n) * tw
        sheet[y:y + th, x:x + tw] = cv2.resize(fr, (tw, th))
        hit = [c for c in cuts if t - 1 / a.fps < rows[c]['t'] <= t + 1e-6 and c > 0]  # cut since the previous sample
        is_cut = bool(hit)
        label = (' SOFT' if hit and hit[0] in soft else ' CUT') if hit else ''
        spoken = ' '.join(w['w'] for w in words if w['start'] <= t + 0.25 and w['end'] >= t - 0.25)[:28]
        cv2.putText(sheet, f'{t:6.2f}s' + label, (x + 4, y + th + 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (80, 200, 255) if is_cut else (230, 230, 230), 1, cv2.LINE_AA)
        if spoken:
            cv2.putText(sheet, spoken, (x + 4, y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
    sheet = sheet[:((len(chunk) - 1) // cols_n + 1) * (th + 22)]
    cv2.imwrite(f'{out}/sheets/sheet_{k // per + 1:03d}.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])

# ---------------------------------------------------------------- 7. summary
durs = [s['dur'] for s in shots]
pace = []  # cuts per 5 s window: where the edit speeds up / slows down
for w0 in np.arange(0, duration, 5):
    pace.append({'from': float(w0), 'cuts': sum(1 for s in shots if w0 <= s['in'] < w0 + 5)})
summary = {
    'file': src, 'width': W, 'height': H, 'aspect': round(W / H, 3), 'fps': round(fps, 3),
    'duration': round(duration, 2), 'shots': len(shots), 'soft_transitions': len(soft),
    'avg_shot': round(float(np.mean(durs)), 2) if durs else None,
    'median_shot': round(float(np.median(durs)), 2) if durs else None,
    'shortest': round(min(durs), 2) if durs else None, 'longest': round(max(durs), 2) if durs else None,
    'words': len(words), 'wpm': round(len(words) / duration * 60, 1) if words else None,
    'audio_hits': len(beats),
    'cuts_on_audio_hits': sum(1 for s in shots if s['cut_on_audio_hit']),
    'cuts_on_words': sum(1 for s in shots if s['cut_on_word']),
    'pace_per_5s': pace,
}
json.dump(summary, open(f'{out}/summary.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in summary.items() if k != 'pace_per_5s'}, indent=1))
