# neuform: video brand kit (PROVISIONAL, waiting on brand inputs)

**Status: not extracted yet.** The only brand source given is the Instagram page `instagram.com/neuform_`. This session cannot open it: `www.instagram.com` is outside the session's network allowlist, and Instagram profiles also sit behind a login wall, so a scraper would not see the posts anyway. No website URL was given.

Everything below marked `TBC` is a **placeholder that keeps the storyboard buildable**. It is not neuform's real identity. Replace each value before any stills, frame mocks or the storyboard page are rendered (client standard: only the brand's own colours and fonts).

## What we need from you (any one of these unblocks it)
1. **Screenshots of the Instagram grid + 3–4 posts** (and the profile header with the bio), or
2. **The neuform website / App Store link**, so we can run `extract_brand.cjs` on it, or
3. **Brand guidelines / Figma / logo files** (SVG preferred).
Also: **the app's real feature names**, any real numbers (users, ratings, reps tracked) and the tagline.

## Kit (fill from the inputs above)
```
Palette (60 / 30 / 10)
  60  base       TBC  (placeholder #0B0C0E near-black stage: every reference uses a dark stage)
  30  support    TBC  (placeholder #1A1C20 cards / UI chrome, #8A8F98 secondary text)
  10  accent     TBC  (the ONE colour for: the form line, correct joints, the tap ring, keywords, CTA)
  extra          TBC  (one error colour, problem section ONLY: wrong joints / bad form)
Type
  Display   TBC  (the logo's / IG headline font). Headlines, feature names, the countdown
  Caption   TBC  (IG caption/body font). ≤ 5 words per line
  Numbers   TBC  with tabular figures (timer, rep counter, count-ups)
Shape       radius TBC (match the app's card radius), the form-line stroke 6 px @1080w, soft shadow on floating UI
Motion      "precise, athletic, calm" (provisional) → ease-out-quint for UI/type, in-out-quint for camera,
            hard moves only on bar lines (117 BPM), overshoot only on chips / joints / badges
Logo        TBC: symbol + wordmark, clear space = cap height, end card: mark above the wordmark, tagline, store badges
Voice       TBC from the IG captions. Provisional direction: short, direct, second person, coach-like
            ("You saved 47 workouts." "Train right.") Avoid: hype words, "revolutionary", emojis in VO
```

## Caption system (rule set; fonts and colours plug in from above)
- 9:16, captions at 55–75 % of the frame height; nothing important in the top 12 % or the bottom 18 % (IG UI).
- Keyword captions in the display font; supporting lines in the body font. Case follows the IG post headlines.
- Base text colour for everything; **only the keyword** gets the accent.
- Sizes @1080 w: headline 110–130 px, caption 60–68 px, label 34–38 px.
- Entry: masked rise (out-quint, 12 f) or blur-to-sharp (8 f). Keyword swaps happen on the beat.
