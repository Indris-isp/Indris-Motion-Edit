"""Builds the final voice track from the ElevenLabs take, matched to the reference narrator.
1. Speeds the take up slightly (atempo, pitch kept) and compresses it like the reference voice.
2. Cuts it into the 17 script lines (word times measured with whisper, edges refined by energy).
3. Tone match: EQ toward the reference narrator's long-term spectrum (half strength, max +/-5 dB).
4. Places each line on the reference VO's start time and sets each line's level to the reference line at that spot.
Usage: python3 -I audio/voice_el.py  ->  out/vo_el.wav (44.1 kHz mono) + out/vo_el.json
"""
import os, json, subprocess
import numpy as np, soundfile as sf

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, SPEED = 44100, 1.07
SRC = os.path.join(H, 'audio', 'src', 'el', 'brielle_v3.mp3')
REFV = os.path.join(H, 'audio', 'src', 'ref', 'vocals.wav')
# line: (start, end) in the ElevenLabs take (whisper word times), target start in the video (reference VO word times)
LINES = [
    ('Content moves daily.', 0.00, 1.00, 0.05),
    ("Let's talk about growing with video.", 2.16, 3.50, 2.24),
    ('So many editing agencies everywhere.', 4.60, 7.24, 4.30),
    ('But today,', 8.58, 9.10, 7.12),
    ("you're with ISP Agency.", 9.82, 11.16, 7.95),
    ('From your footage, start creating.', 12.24, 13.96, 9.42),
    ('Just write what you want.', 15.36, 16.20, 15.55),
    ('ISP Agency.', 17.56, 18.68, 17.31),
    ('Pick your style.', 19.82, 20.48, 19.17),
    ('Share your thoughts.', 21.70, 22.38, 20.57),
    ('Tell us what you want to create.', 23.58, 25.10, 22.13),
    ('Then, wait for the result.', 26.66, 27.82, 25.75),
    ('Start editing.', 28.54, 29.36, 27.75),
    ('Done.', 30.32, 30.58, 29.67),
    ('Just post the video.', 31.46, 32.28, 31.15),
    ('We built your style.', 33.60, 34.46, 36.54),
    ('Yeah, we did.', 35.12, 35.84, 37.78),
    ('ISP Agency.', 36.78, 38.36, 39.00),
]
DUR = 41.15


def ff(path, af):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32).copy()


def env(x, w=0.01):
    n = int(w * SR); k = np.ones(n) / n
    return np.sqrt(np.convolve(x ** 2, k, 'same'))


def bands_db(x):
    """1/3-octave long-term spectrum (dB) over the speech frames of x."""
    n = 4096; fr = x[:len(x) // n * n].reshape(-1, n)
    e = np.sqrt((fr ** 2).mean(1)); fr = fr[e > e.max() * 10 ** (-30 / 20)]
    P = (np.abs(np.fft.rfft(fr * np.hanning(n), axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(n, 1 / SR)
    cents = 50 * 2 ** (np.arange(0, 26) / 3)          # 50 Hz .. ~16 kHz
    out = []
    for c in cents:
        m = (f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6)); out.append(10 * np.log10(P[m].mean() + 1e-20))
    return cents, np.array(out)


def fir_from_curve(cents, gain_db, taps=4097):
    f = np.fft.rfftfreq(taps * 2, 1 / SR)
    g = np.interp(np.log(np.maximum(f, 1)), np.log(cents), gain_db, left=gain_db[0], right=gain_db[-1])
    h = np.fft.irfft(10 ** (g / 20))
    h = np.roll(h, taps // 2)[:taps] * np.hanning(taps)
    return h / h.sum() * (10 ** (np.interp(np.log(1000), np.log(cents), gain_db) / 20))


def main():
    # 1. speed + gentle cleanup + compression (the reference voice is dense and even)
    v = ff(SRC, f'apad=pad_dur=0.8,atempo={SPEED},highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=6:release=110:makeup=1.5')
    ref = sf.read(REFV, dtype='float32', always_2d=True)[0].mean(1)
    # 2. tone match (half strength)
    c, rb = bands_db(ref); _, vb = bands_db(v)
    d = (rb - rb[(c > 800) & (c < 1300)].mean()) - (vb - vb[(c > 800) & (c < 1300)].mean())
    d = np.clip(0.5 * d, -5, 5); d = np.where(c < 150, np.minimum(d, 2.0), d); d = np.convolve(np.pad(d, 1, mode='edge'), np.ones(3) / 3, 'valid')
    h = fir_from_curve(c, d)
    v = np.convolve(v, h, 'same').astype(np.float32)
    e = env(v, .02); quiet = e < e.max() * 10 ** (-40 / 20)
    # cut points: the middle of the longest quiet run between the end of line i and the start of line i+1
    cuts = [0]
    for i in range(len(LINES) - 1):
        b, a = LINES[i][2] / SPEED, LINES[i + 1][1] / SPEED
        lo, hi = int((b - .15) * SR), int((a + .05) * SR)
        best, run, bs = (None, 0), 0, lo
        for k in range(lo, hi, 64):
            if quiet[k]:
                if run == 0: bs = k
                run += 64
                if run > best[1]: best = (bs, run)
            else: run = 0
        cuts.append(best[0] + best[1] // 2 if best[0] is not None else int((b + a) / 2 * SR))
    cuts.append(len(v))
    out = np.zeros(int(DUR * SR) + SR, np.float32); meta = []
    loud = e > e.max() * 10 ** (-40 / 20)
    for i, (txt, s0, s1, at) in enumerate(LINES):
        c0, c1 = cuts[i], cuts[i + 1]
        idx = np.where(loud[c0:c1])[0]
        on, off = c0 + idx[0], c0 + idx[-1]                       # speech onset / offset inside the segment
        a0, a1 = max(c0, on - int(.12 * SR)), min(c1, off + int(.25 * SR))   # keep breath-in and the full tail
        seg = v[a0:a1].copy()
        fi, fo = int(.01 * SR), int(.06 * SR); seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
        lead = (on - a0) / SR
        pk_ = np.abs(seg).max(); edge = lambda x: round(float(20 * np.log10(np.sqrt((x ** 2).mean()) / pk_ + 1e-9)), 1)
        rs = ref[int(at * SR):int((at + (off - on) / SR) * SR)]
        meta.append(dict(text=txt, at=at, lead=round(lead, 3), dur=round(len(seg) / SR, 3), speech=round((off - on) / SR, 3), edge_in=edge(seg[int(.01 * SR):int(.02 * SR)]), edge_out=edge(seg[-int(.07 * SR):-int(.06 * SR)]),
                         seg_rms=float(np.sqrt((seg[np.abs(seg) > 1e-4] ** 2).mean())), ref_rms=float(np.sqrt((rs[np.abs(rs) > 1e-3] ** 2).mean())) if len(rs) else 0, seg=seg))
    # keep lines from talking over each other: push a line later if the previous one is still speaking
    for p_, n_ in zip(meta, meta[1:]):
        end = p_['at'] + p_['speech'] + .06
        if n_['at'] < end: n_['at'] = round(end, 3)
    gains = [20 * np.log10(m['ref_rms'] / m['seg_rms']) if m['ref_rms'] > 1e-4 else None for m in meta]
    avg = np.median([g for g in gains if g is not None])
    for m, g in zip(meta, gains):
        g = avg if g is None else float(np.clip(g, avg - 4, avg + 4)); m['gain_db'] = round(g, 2)
        seg = m.pop('seg') * 10 ** (g / 20); i = int((m['at'] - m['lead']) * SR)
        if i < 0: seg = seg[-i:]; i = 0
        out[i:i + len(seg)] += seg[:len(out) - i]
        m['end'] = round(m['at'] + m['speech'], 2)
    sf.write(os.path.join(H, 'out', 'vo_el.wav'), out, SR, subtype='PCM_24')
    json.dump(dict(speed=SPEED, eq_db=dict(zip([round(x) for x in c], [round(float(x), 2) for x in d])), lines=meta), open(os.path.join(H, 'out', 'vo_el.json'), 'w'), indent=1)
    for m in meta: print(f"{m['at']:6.2f}-{m['end']:6.2f}  {m['gain_db']:+5.1f} dB  {m['text']}")
    over = [(a['text'], b['text']) for a, b in zip(meta, meta[1:]) if a['end'] > b['at']]
    print('overlaps:', over or 'none')


main()
