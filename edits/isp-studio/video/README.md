# ISP Agency, "Just post the video" (Level 4: the video)

1920×1080, 30 fps, 41.15 s, on the reference's timeline (`../reference/reference.mp4`). The design follows the approved storyboard (`../storyboard/`) in the ISP brand kit (`../brand/brand_kit.md`).

Every frame is a pure function of time: `window.renderAt(t)` in `video.html` draws the scene for any second. Playwright renders 3 sub-frames per frame across half a frame, and ffmpeg blends them into one. That gives a 180° shutter motion blur.

**v2 (matched to the reference's motion):** the choreography of every beat is rebuilt from the reference, frame by frame (`../analysis/sheets/`). Where the reference moves its camera (the push into the clouds, the whip pan to the chat, the window tilts and zooms, the card orbit, the slab zooms), the camera path is the reference's own, measured with optical flow (`../analysis/motion.py` → `motion.csv` → `../analysis/camera.py` → `cam.js`). Other moves are keyed to the reference frames with smooth splines (`KS()` in `video.html`). `video_v1.html` is the first version, kept for comparison.

| File | What it does |
|---|---|
| `cam.js` | Per-frame camera paths of the reference (scale, rotation, offset) for each segment. |
| `video.html` | All 18 beats. Each `scene(id, from, to, build, update)` block holds its copy, layout and motion. The times are the reference's own cut and word times. |
| `render.cjs` | `node render.cjs --sub 3` renders the film to `out/frames/`. `node render.cjs --times 1,2.5` renders check stills to `out/check/`. |
| `audio/vo.py` | Temp VO with Kokoro TTS (voice `af_heart`), one clip per line, placed on the reference VO's word times. Writes `out/vo/`. |
| `audio/get_sfx.sh` | Downloads the 18 library SFX the mix uses into `audio/src/sfx/` (not in git). |
| `audio/mix.py` | VO plus 103 cues from the client's SFX library (Drive folder `1ogoXwqB9I2h5VPQdyBIO9XPVuKtQFC1J`), with no music. Whoosh peaks sit on the cuts, and clicks and pops on the on-screen events. Writes `out/mix_raw.wav`. |
| `encode.sh` | Blends the sub-frames, masters to −14 LUFS / −1 dBTP, and writes `out/ISP_Agency_just_post_the_video_1920x1080.mp4`. |

## Rebuild
The Kokoro model files `kokoro-v1.0.onnx` and `voices-v1.0.bin` come from the kokoro-onnx GitHub releases (`model-files-v1.0`).
```bash
pip install kokoro-onnx soundfile
```
```bash
python3 audio/vo.py <model_dir> af_heart 1.0
```
```bash
audio/get_sfx.sh
```
```bash
python3 audio/mix.py
```
```bash
node render.cjs --sub 3
```
```bash
./encode.sh
```

## Still placeholder
- **VO:** a TTS temp voice. Swap in the real recording at the same start times (`LINES` in `audio/vo.py`).
- **Music:** there is none, because the library holds only SFX. Drop in a licensed track and add it to `mix.py`, about 15 dB under the voice.
- **People and thumbnails** (beats 9, 13 and 15b) are drawn mock-ups. Replace them with ISP client footage and portfolio frames.
- **Beat 4** uses a glass ISP tile over CSS sunset clouds, standing in for the AI hero image.

## ElevenLabs cut (current)
The current soundtrack is the client's ElevenLabs take (voice "Brielle", Eleven v3) over the reference's own music and SFX bed.
1. `audio/separate.py`: splits the reference audio into narrator and music/SFX with the UVR MDX-Net model `Kim_Vocal_2.onnx` (onnxruntime, no PyTorch). It writes `audio/src/ref/vocals.wav` and `no_vocals.wav`.
2. `audio/voice_el.py`: speeds the take up 7% (pitch kept), compresses it, and EQs it halfway toward the reference narrator's tone. It then cuts the 17 lines, places each on the reference VO's start time, and sets each line's level to the reference line at that spot. It writes `out/vo_el.wav` and `out/vo_el.json`.
3. `audio/mix_ref.py`: mixes the bed and the voice into `out/mix_raw.wav`.
4. `LUFS=-13.4 ./encode.sh`: masters the result to the reference's loudness.

```bash
python3 -I audio/separate.py Kim_Vocal_2.onnx audio/src/ref/ref.wav audio/src/ref
```
```bash
python3 -I audio/voice_el.py
```
```bash
python3 -I audio/mix_ref.py
```
```bash
LUFS=-13.4 ./encode.sh
```
**Licence:** the music and SFX bed is the reference video's own audio. Use it for review only, and swap in licensed music before publishing.
