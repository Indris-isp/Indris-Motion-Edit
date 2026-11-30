# "The pricing dead zone": 1-minute clip

## Premium v3 (current deliverable): `out/pricing_dead_zone_premium_v3_1920x1080.mp4`, 16:9, 62.5 s, −13.7 LUFS
Build steps:

1. Run `python3 edit.py --hardcuts`. This makes the raw cut without dissolves at 15.12, 36.46 and 53.29, where pack transitions play.
2. Run `python3 premium.py` to produce the graphics pass, `out/pass1_premium_v3.mp4`.
3. Run `python3 finish.py` to add the client's transitions, light leaks and SFX mix.

The assets aren't in git: `src/money_rain.mov` and `src/pack/{trans,sfx}` come from the client's Drive folders ("Transition", "SFX", "Money Rain").

v3 changes (client notes on v2):
- **Hook (0:00–0:03.4).** The dashboard panel is gone. A money counter rolls from $0 to **$24,401,888** in the middle of the frame over the A-roll, placed below her face (second note). A soft dark plate sits behind it, and the client's **money rain** plays under the words from 0.9 s. SFX: digital ticks, then a ka-ching as it lands.
- **Close (0:53).** **$25 MILLION** counts up from $0 as she says it, with ticks and a ka-ching.
- **Red only where it helps.** NOT, the dead-zone band, the "0 SOLD" stamp and the tag are clean white with no glow. The red stays on the SELLING strike-through and on the error pills at 0:29–0:33; the client asked for red there ("use red here").
- **Price cards count up** from $0 to each spoken price as the card lands (0.55 s), with soft digital ticks.
- **Caption animation: rise.** This is the house style from `edits/gambling` and `edits/dad-interest`. Every word starts low and blurred, then slides up 30 px (40 px for the green keyword) while fading in and sharpening over 6 frames. Keywords and counters rise as whole words. The other styles (`mask` was the client's previous pick, plus `cascade`, `punch`, `track` and `sweep`) remain selectable with `PDZ_CAP_STYLE`.
- Both passes now encode exactly 1,500 frames (62.5 s). `-shortest` had been dropping the last 3 frames.
- **0:36.5–0:53.3 is her own whiteboard explanation, untouched.** There's no panel, ruler or checkout over it.
- **Bottom shadow.** The caption shadow stays on through the whole A-roll instead of switching on and off with each caption.
- **Transitions from the client's pack** replace the blinds and dissolves at the section changes. Each one's full-cover or half-way frame lands exactly on the cut:

  | Time | Change | Pack clip | Notes |
  |---|---|---|---|
  | 6.34 | A-roll → price scene | `clip6` ink shapes | 2× speed, recoloured to the scene's deep green |
  | 15.12 | price scene → A-roll | `Wipe 07` paper tear | 1.5× |
  | 36.46 | "NOT sell" → her whiteboard | `Wipe 01` paper tear | 1.5× |
  | 53.29 | whiteboard → close | `Rip 08` circular rip | |

  Light leaks (`Glow 1`, screen blend) play on the hook cut and on the "NOT sell" shot change.
- **SFX from the client's library,** about 30 cues, each 1–2 dB under her voice:
  - whooshes on transitions and panels
  - pops for each price card
  - an underline stroke for the rail and the strike-through
  - UI blips for each error pill
  - a cinematic impact on "NOT"
  - paper peels on the tears
  - a shine on the final line

---

## Premium v2 (superseded, client-approved before the v3 notes): `out/pricing_dead_zone_premium_v2_1920x1080.mp4`, 16:9, 62.5 s
To build it, run `python3 premium.py` (after `python3 edit.py`). Run `python3 premium.py --frames` to regenerate the approval stills in `out/approval/`.

Client feedback on v1, and what changed:
- **Brand colour.** Keywords use her bright green **#6CFC0B** (sampled from her own on-screen prices) with a gradient fill, glow and shadow. Each keyword lands as a per-letter spring cascade.
- **Premium captions.** One fixed lower-centre position over a soft dark gradient. Only one phrase shows at a time; v1 let phrases overlap.
- **Her own edits are covered.** Each source overlay is covered by a dark-green gradient panel (or a full-frame gradient), and our animation plays inside it:
  - Dashboard: revenue counter and bars.
  - Green prices: price cards thrown in one per number.
  - Right whiteboard: dead-zone bar, then a product card with SELLING struck through.
  - "Your Product will NOT sell": WILL + red NOT + SELL.
  - Left whiteboard: price ruler, sweet spot, then the impulse checkout.
- **Panel timing.** Panels are solid before the source graphic appears and leave only after it's gone. At 36.2–36.7 the right panel sweeps across the full frame over the base dissolve and settles on the left.
- **No captions over her face** while a panel is on screen.
- **She stays visible in the full-screen price design.** A framed, face-tracked plain crop of her shows beside the cards, with a live speech meter. Her own green letters are removed from inside the window (overlay cleanup).
- **No roto anywhere,** as the client asked.

---

## Premium pass v1 (superseded): `out/pricing_dead_zone_premium_1920x1080.mp4`, 16:9, 62.5 s
This is the v2 raw cut below, finished in the style of the client's caption reference **R1** ("your content is failing"). The full analysis of that reference is in `docs/references/caption-animation-refs/README.md`.

To build it, run `python3 premium.py` (after `python3 edit.py`). Run `python3 premium.py --still 1.6,47.5` for check frames. It needs ffmpeg, numpy, Pillow and `rembg` (the person mask for one keyword; the masks are cached in `analysis/mask_close.npz`).

| Output time | Words | Treatment (and which reference it comes from) |
|---|---|---|
| 0:00–3.4 | "Now I've sold over **$24 MILLION** worth of digital products." | R1 two-tier caption. The lime keyword counts 0→24 as she says it. The source's own dashboard stays on the right as proof. |
| 3.6–6.3 | "I've tried literally every **PRICE POINT** known to man." | Caption |
| 6.4–15.1 | "$27, $57, $197, $1,000, $75,000 and literally anything **IN BETWEEN** that." | The footage blurs and darkens (R1 blur transition). Dark glass **price cards pop in, one per spoken number**, 3 frames early (R3 role cards). A lime rail draws under them on "anything in between". This also hides the source's busy green number overlay. |
| 15.12 | (section change) | **Blinds/slit glitch** + white wash (R1 4.3 s) |
| 15.2–20.4 | "…you need to **UNDERSTAND**… what I mean by the pricing **DEAD ZONE**" | Captions, placed right, under the source's whiteboard card |
| 20.46 | (join) | Blur-pop (R1 focus pull) |
| 20.5–25.4 | "the reasons why your very good **PRODUCTS**… aren't **SELLING**" | A **red strike-through** draws across SELLING (R1 "Content is failing") |
| 25.4–28.7 | "…chosen a **PRICE POINT**… in the pricing **DEAD ZONE**" | Captions |
| 28.7–33.3 | "no matter how much marketing / pitching / promotion you do" | **Red error pills stack**, one per sentence, typed word by word; the verb is in bold (R1 "what to say?" pills) |
| 33.4–36.4 | "your product will **NOT SELL** if it's in the dead zone" | The source's own serif text is softened and ours sits in its place |
| 36.46 | (join) | Blur-pop |
| 36.5–48.7 | "…anywhere from **$297**… right under **$1,000**. $197 and below is the pricing **SWEET SPOT**…" | A **price ruler** across a bottom scrim. A red DEAD ZONE band grows from $297 and completes on "$1,000". A lime SWEET SPOT band fills $1→$197. It bridges the 44.83 jump cut (blur-pop under it). |
| 48.8–53.2 | "the **REASON WHY**… leveraging an **IMPULSE** purchase" | A lime **BUY NOW · $27** button slides in, is tapped (ripple) on "impulse", and flips to ✓ PURCHASED on "purchase" (R3 tap CTA) |
| 53.29 | (section change) | Blinds glitch |
| 53.4–62.5 | "**$25 MILLION** later… a **BEGINNER**… **MILLIONS**… the **LOWER END**… **PRICING FOR VOLUME**" | Clean frame, no UI (R1 "off your plate" relief). "$25 MILLION" sits **behind her head** (rembg mask), echoing the hook. The video ends on the lime thesis. |

**Look:**
- Grade: saturation 0.84, contrast 1.07 and a vignette, for R1's moodier feel.
- Keywords: lime **#DCFB56** in Inter Display Black with a glow.
- Carrier words: white Inter Bold.
- Red **#E40025** only for negatives: the strike-through, the pills and the dead-zone band.
- No music, SFX or CTA, following the client's earlier notes.

---

## v2 raw cut: 16:9, `out/pricing_dead_zone_rawcut_v2_1920x1080.mp4`, 62.5 s
Client feedback on v1: "the cuts are like unfinished, suddenly it goes somewhere". v2 changes:
- **Complete sentences only, in the talk's own order.** v1 split the price list apart, dropped connectors and moved the closing line out of order; v2 has 7 sentence-level segments. Natural pauses inside each segment are kept, and every join sits in a measured silence (≤ −40 dB). The output audio was re-transcribed to confirm no word is clipped.
- **Hard cuts only where the speech is continuous.** Where the talk jumps to a new section (6 joins), there's a 6-frame (0.25 s) centred dissolve.
- **No mid-sentence punch-ins.** Framing is wide with a slow 3–4% push, anchored so that the source's own whiteboard, dashboard and number graphics stay whole (they sit on the side opposite the speaker). The final line pushes in from 1.10 to 1.18.
- Run `python3 edit.py` for 16:9 (default), or `python3 edit.py --vertical` for a 9:16 version of the same cut.

Script (output time): 0:00 hook "$24 million… every price point… $27, $57, $197, $1,000, $75,000 and literally anything in between that" → 0:15 "the most important thing… the pricing dead zone" → 0:20 "the reasons why your very good products… aren't selling…" → 0:28 "no matter how much marketing / pitching / promotion… will not sell" → 0:36 "anywhere from $297… right under $1,000" → 0:45 "$197 and below is the sweet spot… impulse purchase" → 0:53 close "$25 million later… you should start by pricing for volume."

---

## v1 (superseded): 9:16, `out/pricing_dead_zone_rawcut_1080x1920.mp4`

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
