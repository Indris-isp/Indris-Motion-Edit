# Word-by-word transcription (Tamil / Tanglish) that does not loop.
# args: source.mp4 words_raw.txt [prompt] [--lang en]   (default Tamil; --lang en for English speakers)
# Cuts the audio into 8-12 s chunks at the quietest point, runs faster-whisper large-v3 per chunk
# (temperature fallback, repetition penalty, compression check). Output lines: "start end prob word".
# The raw words come out in Tamil script / mixed; Claude then writes the final Tanglish spelling
# per phrase into words.json (see SKILL.md) using these timings.
import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
A=sys.argv[1:]; LANG="ta"
if "--lang" in A: i=A.index("--lang"); LANG=A[i+1]; del A[i:i+2]
SRC,OUT=A[0],A[1]; PROMPT=A[2] if len(A)>2 else None
raw=subprocess.run(["ffmpeg","-v","error","-i",SRC,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.float32); sr=16000; D=len(a)/sr
rms=np.sqrt(np.convolve(a**2,np.ones(1600)/1600,"same"))
cuts=[0.0]
while D-cuts[-1]>12:
    lo,hi=int((cuts[-1]+8)*sr),int(min(cuts[-1]+12,D)*sr)
    cuts.append((lo+int(np.argmin(rms[lo:hi])))/sr)
cuts.append(D)
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=4)
with open(OUT,"w") as f:
    for s,e in zip(cuts,cuts[1:]):
        s0=max(0,s-0.15); e0=min(D,e+0.15)
        segs,_=m.transcribe(a[int(s0*sr):int(e0*sr)],language=LANG,beam_size=5,temperature=[0,0.2,0.4],repetition_penalty=1.1,
                            compression_ratio_threshold=2.0,condition_on_previous_text=False,word_timestamps=True,initial_prompt=PROMPT)
        for sg in segs:
            for w in sg.words:
                if s<=w.start+s0<e: f.write(f"{w.start+s0:.2f} {w.end+s0:.2f} {w.probability:.2f} {w.word.strip()}\n")
        f.flush(); print(f"{e:.1f}/{D:.1f}s",flush=True)
