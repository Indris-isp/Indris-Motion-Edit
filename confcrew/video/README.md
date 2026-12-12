# ConfCrew — 30s launch video (9:16)

1080×1920, 30 fps, 30.0 s. The client's storyboard, in the look of the Stan reference (`stan_launch.mp4`).

| Output | What it is |
|---|---|
| `out/ConfCrew_launch_9x16_VO.mp4` | Music + SFX + voiceover (music ducks under the voice) |
| `out/ConfCrew_launch_9x16_music_only.mp4` | Music + SFX only, like the reference |

## Files

| File | What it does |
|---|---|
| `timeline.py` | Master timeline. Scene windows, cue times, typewriter lines, VO placement and the SFX list, all in one place. Writes `timeline.js` and `out/timeline.json`. |
| `index.html` + `style.css` | Stage and every scene's layout. Open `index.html` in a browser for a live preview with a scrubber. |
| `motion.js` | All animation. Every frame is a pure function of time (`window.renderAt(seconds)`). |
| `audio.py` | Synthesized music bed (120 BPM, D major), UI SFX and the VO mix. Writes `out/audio_vo.wav` and `out/audio_music.wav`. |
| `render.cjs` | Renders the frames in headless Chromium and encodes `out/video_silent.mp4`. |
| `../vo.py` | Generates the voiceover with Kokoro TTS (voice `af_bella`, speed 1.05) into `../out/vo/`. |

## Rebuild

```bash
cd confcrew/video
```

```bash
python3 timeline.py && python3 audio.py && node render.cjs
```

```bash
cd out && ffmpeg -y -i video_silent.mp4 -i audio_vo.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ConfCrew_launch_9x16_VO.mp4
```

```bash
cd out && ffmpeg -y -i video_silent.mp4 -i audio_music.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ConfCrew_launch_9x16_music_only.mp4
```

Quick stills: `node render.cjs --still 1.0,9.5,15.2` writes `out/still_*.png`.

## Editing

- **Timing:** change a cue in `timeline.py`, then re-run timeline → audio → render. The picture, typing ticks, pops and VO all move together.
- **Copy:** headline text lives in `index.html`, and the same text must be in `TYPE` in `timeline.py` (it drives the typing and its tick sounds).
- **Voice:** to use a real recording, replace the clips in `../out/vo/` (same names), then run timeline → audio.
