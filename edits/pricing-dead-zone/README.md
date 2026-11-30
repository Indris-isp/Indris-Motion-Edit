# "The pricing dead zone": 1-minute raw cut

**Source:** "How to Price Your Digital Product So It Actually Sells (I've Made $25M)". Drive file `1v6zArIZtV-MeQ4TPbmY4ePPOp3ei5oX4`, 1920×960, 24 fps, 19:33. It is solo talking-head footage with two angles (wide desk and close-up), and the source edit already has whiteboard and screenshot overlays baked in.

**Output:** `out/pricing_dead_zone_rawcut_1080x1920.mp4`, 1080×1920, 24 fps, 60.2 s, about −15 LUFS. It has 33 shots and 21 audio segments. The longest hold is 3.1 s.

The source video isn't kept in the repo. To rebuild the cut, download the source to `src/source.mp4` and run:

```bash
python3 edit.py
```

`python3 edit.py --still 1.0,20.0` writes check frames.

## What this pass is
It's a **raw cut only**, cut the way the premium-short-form skill (mode B) does it:
- Hard cuts land on the words, and each cut point is snapped to a silence in the waveform. Whisper's word times drift by up to 0.4 s on the number list, so they weren't trusted for cuts.
- Punch-ins rotate between about 1.0× and 1.15–1.3× to hide every jump cut.
- Every shot has a slow 3–9% push.
- A 9:16 reframe follows the face, using `analysis/face_track.json` (OpenCV Haar at 4 fps, median-smoothed, and allowed to jump at source cuts).

There are no captions, graphics, grade, B-roll, music or CTA yet.

## Arc (source times)
| Part | Source | Lines |
|---|---|---|
| Hook | 0:05.6–0:18.4 | "Now I've sold over $24 million worth of digital products. I've tried literally every price point known to man. $27, $57, $197, $1,000, $75,000." |
| Problem | 0:43.2–0:59.2 | "The reasons why your very good products… aren't selling is because you have chosen a price point that is in the pricing dead zone. And no matter how much marketing / pitching / promotion you do, your product will not sell if it's in the pricing dead zone." |
| Define | 1:15.8–1:24.1 | "This pricing dead zone is anywhere from $297 to about right under $1,000." |
| Solution | 2:44.1–3:03.5, 6:58.8–7:03.3 | "$197 and below is the pricing sweet spot for volume. Because you're leveraging an impulse purchase. It's not such a big price point that there needs to be a lot of thought around it. Charge $27, even $97 is better. But $27, it will move." |
| Proof | 7:27.8–7:31.8 | "$1,000 a day from a $27 product is very plausible. It happens all the time." |
| Turn | 9:25.3–9:34.2 | "$25 million later, I'm convinced that especially if you're a beginner, you should start by pricing for volume." |
| Thesis | 7:49.9–7:51.7 | "You're actually making more money by charging less." |

The shot-by-shot EDL is the `BEATS` list in `edit.py`. Each entry gives the source in/out, the zoom from/to, and the words, with the caption keyword in CAPS.
