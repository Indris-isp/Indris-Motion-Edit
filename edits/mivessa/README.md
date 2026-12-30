# MIVÉSSA: 25s UGC ad (9:16, 1080×1920, 30 fps)

Built in code from the six reference stills in `refs/`. `PROMPTS.md` has the Gemini prompts for a fully generated version.

| Time | Shot | Line |
|---|---|---|
| 0–3 | Mall selfie, eyes go to the shelf, whip-pan right | Wait… how have I not seen this before? |
| 3–6 | Push in on the bust form and sign | This is the mih-VESS-ah shaping bodysuit. |
| 6–10 | Bedroom, bodysuit held up, then into the lens | I had to take it home and try it on. |
| 10–14 | Fabric drops away, turn, smooths side seam | Look how smoothly it fits underneath my jeans! |
| 14–18 | Waistband eased forward and released | And it's so easy to style with my everyday outfits. |
| 18–23 | Thumbs-up, laugh, lean in, big smile | Okay, I'm officially obsessed. You need to try this! |
| 23–25 | Logo card | none |

## How it works
1. `prep.py`, `fill.py`, `masks.py`, `mask6.py`, `geo.py`: depth, cut-outs, filled backgrounds and separate garment / hand layers. Each still becomes 3D geometry.
2. `align.py`: finds when each sound of the script is spoken. `faces.py`: mouth shapes, blinks, glances and nods (LivePortrait).
3. `comp.py`: moves the original pixels with the generated motion, so freckles and hair stay sharp. Generated pixels are used only inside the mouth and on the eyelids.
4. `web/main.js` (three.js): handheld camera, volumetric window / shelf light, planar reflections (shelf and logo table), instanced dust and knit stitches (~30k), colour grade.
5. `audio.py`: voice, mall murmur, room tone, original 120 bpm instrumental, fabric foley. -15 LUFS, -2 dB peak.

## Swap in the final voice
Name the recordings `line1` to `line6` (wav or mp3), then `sh code/revoice.sh <folder>`.

Scripts expect a work folder with `code/`, `web/`, `work/`, `models/` and `third/lp` (LivePortrait source); set the absolute paths at the top of the shell scripts and `audio.py`. Models: LivePortrait, Depth Anything V2 Small, BiRefNet portrait, LaMa, wav2vec2-base-960h, Kokoro (scratch voice).
