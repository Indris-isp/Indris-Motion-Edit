"""Final soundtrack for the ElevenLabs cut: the reference's own music + SFX bed (narrator removed by audio/separate.py)
with the matched ElevenLabs voice (audio/voice_el.py) on top. Writes out/mix_raw.wav (48 kHz stereo); encode.sh masters it.
"""
import os, numpy as np, soundfile as sf, subprocess
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; N = int(41.15 * SR) + SR // 5
def load(p):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    y = np.zeros((N, 2), np.float32); y[:min(N, len(x))] = x[:N]; return y
bed = load(os.path.join(H, 'audio', 'src', 'ref', 'no_vocals.wav'))
vo = load(os.path.join(H, 'out', 'vo_el.wav'))
mix = bed + vo * 10 ** (2.5 / 20)        # sit the voice at the reference narrator level
t = np.arange(N) / SR; mix *= np.clip((41.15 - t) / 0.08, 0, 1)[:, None]          # clean last frame
mix /= max(1, np.abs(mix).max() / .98)
sf.write(os.path.join(H, 'out', 'mix_raw.wav'), mix, SR, subtype='PCM_24')
print('mix written')
