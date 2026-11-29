import sys, json, wave, numpy as np
wav, words = sys.argv[1], sys.argv[2]
w = wave.open(wav); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
W = json.load(open(words))
def band(x, lo, hi):
    n = 1 << int(np.ceil(np.log2(len(x)))); X = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / sr)
    return np.fft.irfft(X * ((f >= lo) & (f < hi)), n)[:len(x)]
sub = band(a, 25, 110); air = band(a, 5000, 10000)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
sp = np.zeros(len(a), bool)
for x in W: sp[int(x["s"] * sr):int(x["e"] * sr)] = True
dur = len(a) / sr
print(f"duration {dur:.1f}s  speech level {db(a[sp]):.1f} dBFS  sub-bass(<110Hz) {db(sub):.1f}  air(5-10k) {db(air):.1f}")
print(" t    full   sub   air  speech?")
for t in np.arange(0, dur - 0.5, 1.0):
    i0, i1 = int(t * sr), int((t + 1) * sr)
    print(f"{t:4.0f}  {db(a[i0:i1]):5.1f} {db(sub[i0:i1]):5.1f} {db(air[i0:i1]):5.1f}  {'#'*int(10*sp[i0:i1].mean())}")
# gaps: music alone
gaps = []; prev = 0
for x in W:
    if x["s"] - prev > 0.35: gaps.append((prev, x["s"]))
    prev = x["e"]
if dur - prev > 0.35: gaps.append((prev, dur))
print("music-only gaps:", ", ".join(f"{g0:.2f}-{g1:.2f}s {db(a[int(g0*sr):int(g1*sr)]):.0f}dB" for g0, g1 in gaps))
# hits: sudden sub-bass onsets
hop = sr // 100; e = np.array([np.sqrt(np.mean(sub[i:i + hop] ** 2)) for i in range(0, len(sub) - hop, hop)]); edb = 20 * np.log10(e + 1e-7)
jump = edb[10:] - np.array([edb[i - 10:i].mean() for i in range(10, len(edb))])
hits = [i + 10 for i in np.nonzero(jump > 9)[0]]; dedup = []
for h in hits:
    if not dedup or h - dedup[-1] > 40: dedup.append(h)
print("bass hits/impacts at:", [round(h / 100, 2) for h in dedup])
# tempo from sub-bass envelope
d = np.maximum(0, np.diff(edb)); d -= d.mean(); ac = np.correlate(d, d, "full")[len(d) - 1:]; lags = np.arange(len(ac)) / 100; m = (lags > 0.4) & (lags < 1.2)
print("pulse tempo ~", round(60 / lags[m][np.argmax(ac[m])]), "BPM, strength", round(float(ac[m].max() / ac[0]), 2))
