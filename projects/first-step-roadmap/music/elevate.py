# Elevation mix: hook impact, quiet bed, build, silence drop, payoff hit, tail. All levels relative to speech RMS.
import sys, json, wave, numpy as np, subprocess
voice_wav, music_wav, words_json, out_wav = sys.argv[1:5]
P = json.loads(sys.argv[5])
SR = 48000
def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return a.reshape(-1, w.getnchannels()), w.getframerate()
v, sv = rd(voice_wav); m, sm = rd(music_wav); assert sv == SR and sm == SR
TAIL = P["tail"]; n = len(v) + int(TAIL * SR); v = np.pad(v, ((0, n - len(v)), (0, 0)))
off = int(P["music_offset"] * SR); m = m[off:off + n]; m = np.pad(m, ((0, n - len(m)), (0, 0)))
t = np.arange(n) / SR; db = lambda x: 20 * np.log10(x + 1e-9)
W = json.load(open(words_json)); speech = np.zeros(n, bool)
for w in W: speech[int(w["cut_start_ms"] * SR / 1000):int(w["cut_end_ms"] * SR / 1000)] = True
sp_rms = np.sqrt(np.mean((v[speech] ** 2)))
# music short-term loudness (1.5 s) so the target curve controls the *heard* level, keeping +-3 dB of the track's own dynamics
k = int(1.5 * SR); ml = np.sqrt(np.convolve((m ** 2).mean(1), np.ones(k) / k, "same")) + 1e-6
ml_s = db(ml); native = ml_s - np.convolve(ml_s, np.ones(int(4 * SR)) / int(4 * SR), "same")
pts = np.array(P["curve"])                                   # [time, dB relative to speech]
target = np.interp(t, pts[:, 0], pts[:, 1]) + np.clip(native, -3, 3)
gain_db = target + db(sp_rms) - ml_s
# ducking while she speaks (smoothed)
act = speech.astype(np.float32); g = np.zeros(n, np.float32); s = 0.0; au = 1 - np.exp(-48 / (0.05 * SR)); ad = 1 - np.exp(-48 / (0.35 * SR))
for i in range(0, n, 48): x = act[i]; s += (au if x > s else ad) * (x - s); g[i:i + 48] = s
gain_db -= P["duck"] * g
# silence drop
d0, d1 = P["drop"]; dm = np.ones(n, np.float32)
fo = (t >= d0 - 0.12) & (t < d0); dm[fo] = 1 - (t[fo] - (d0 - 0.12)) / 0.12; dm[(t >= d0) & (t < d1)] = 0
gain = 10 ** (gain_db / 20) * dm
end_fade = np.clip((n / SR - t) / P["end_fade"], 0, 1); gain *= end_fade
fi = np.clip(t / 0.05, 0, 1); gain *= fi
mus = m * gain[:, None]
# impacts: sub boom (sine sweep 58 -> 30 Hz, 1.4 s decay) + short noise crack
def boom(level_db, length=1.6):
    tt = np.arange(int(length * SR)) / SR; f = 30 + 28 * np.exp(-tt * 4); ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt * 2.2); noise = np.random.default_rng(7).standard_normal(len(tt))
    n2 = np.fft.irfft(np.fft.rfft(noise) * (np.fft.rfftfreq(len(tt), 1 / SR) < 3000), len(tt)) * np.exp(-tt * 28) * 0.35
    x = body + n2; x /= np.sqrt(np.mean(x[: int(0.4 * SR)] ** 2)); return x * 10 ** ((level_db + db(sp_rms)) / 20)
fx = np.zeros(n, np.float32)
for at, lvl in P["impacts"]:
    b = boom(lvl); i = int(at * SR); fx[i:i + len(b)] += b[: n - i]
mix = v + mus + fx[:, None]
w = wave.open(out_wav, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
peak = np.max(np.abs(mix)); mix = mix / max(1, peak / 0.98)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def rel(a_, b_): s_ = slice(int(a_ * SR), int(b_ * SR)); return round(float(db(np.sqrt(np.mean(mus[s_] ** 2))) - db(sp_rms)), 1)
print(json.dumps({"music_vs_speech_dB": {"0-12": rel(0.5, 12), "12-17": rel(12.4, 17.6), "18-25": rel(18, 25.4), "drop": rel(d0 + 0.05, d1 - 0.05), "payoff": rel(d1, n / SR - TAIL), "tail": rel(n / SR - TAIL, n / SR - 0.4)}}))
