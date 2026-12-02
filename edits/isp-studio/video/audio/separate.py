"""Splits a stereo mix into vocals and everything else (music + SFX) with the UVR MDX-Net model Kim_Vocal_2 (ONNX).
Model: https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/Kim_Vocal_2.onnx
Usage: python3 -I audio/separate.py <model.onnx> <in.wav (44.1 kHz stereo)> <out_dir>
Writes <out_dir>/vocals.wav and <out_dir>/no_vocals.wav (= mix - vocals).
"""
import sys, os
import numpy as np, soundfile as sf, onnxruntime as ort

N_FFT, HOP, DIM_F, DIM_T, COMP = 7680, 1024, 3072, 256, 1.009
CHUNK = HOP * (DIM_T - 1)
TRIM = N_FFT // 2
GEN = CHUNK - 2 * TRIM
WIN = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N_FFT) / N_FFT)).astype(np.float32)   # periodic Hann (torch.hann_window)


def stft(x):                       # x: [ch, n] -> [ch, n_fft/2+1, frames], centre=True with reflect padding (torch.stft)
    p = N_FFT // 2
    x = np.pad(x, ((0, 0), (p, p)), mode='reflect')
    n = 1 + (x.shape[1] - N_FFT) // HOP
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(n)[:, None]
    fr = x[:, idx] * WIN
    return np.fft.rfft(fr, axis=-1).transpose(0, 2, 1)


def istft(X, length):              # X: [ch, F, frames] -> [ch, length]
    fr = np.fft.irfft(X.transpose(0, 2, 1), n=N_FFT, axis=-1) * WIN
    n = fr.shape[1]; total = N_FFT + HOP * (n - 1)
    y = np.zeros((X.shape[0], total)); w = np.zeros(total)
    for i in range(n):
        y[:, i * HOP:i * HOP + N_FFT] += fr[:, i]; w[i * HOP:i * HOP + N_FFT] += WIN ** 2
    y /= np.maximum(w, 1e-8)
    p = N_FFT // 2
    return y[:, p:p + length]


def main():
    model, src, out = sys.argv[1:4]
    mix, sr = sf.read(src, dtype='float32', always_2d=True); mix = mix.T
    assert sr == 44100 and mix.shape[0] == 2, 'needs 44.1 kHz stereo'
    sess = ort.InferenceSession(model)
    n = mix.shape[1]; pad = GEN - n % GEN
    xp = np.concatenate([np.zeros((2, TRIM)), mix, np.zeros((2, pad)), np.zeros((2, TRIM))], 1)
    outs = []
    for i in range(0, xp.shape[1] - 2 * TRIM - 1, GEN):
        chunk = xp[:, i:i + CHUNK]
        if chunk.shape[1] < CHUNK: chunk = np.pad(chunk, ((0, 0), (0, CHUNK - chunk.shape[1])))
        X = stft(chunk)[:, :DIM_F, :DIM_T]                                   # [2, F, T] complex
        inp = np.stack([X[0].real, X[0].imag, X[1].real, X[1].imag])[None].astype(np.float32)
        Y = sess.run(None, {'input': inp})[0][0]                             # [4, F, T]
        Yc = np.zeros((2, N_FFT // 2 + 1, DIM_T), np.complex64)
        Yc[0, :DIM_F] = Y[0] + 1j * Y[1]; Yc[1, :DIM_F] = Y[2] + 1j * Y[3]
        y = istft(Yc, CHUNK)
        outs.append(y[:, TRIM:CHUNK - TRIM])
    voc = np.concatenate(outs, 1)[:, :n] * COMP
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, 'vocals.wav'), voc.T, sr, subtype='PCM_24')
    sf.write(os.path.join(out, 'no_vocals.wav'), (mix - voc).T, sr, subtype='PCM_24')
    print('separated', n / sr, 's')


main()
