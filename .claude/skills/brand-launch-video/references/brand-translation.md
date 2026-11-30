# Brand translation: from a website to a video brand kit

The website is the brand's own design system. The video must look like it came from the same team. Copy the system, not single screenshots.

## 1. Extract (run `scripts/extract_brand.cjs`, then LOOK at the screenshots)
The script ranks colours by visible area. Area alone lies (a big hero photo is not the brand colour), so confirm each role with your eyes:

| Token | Where to find it | Check |
|---|---|---|
| **Background** | `colours.background[0]`, the hero screenshot | Is the brand light, dark or both (a `[data-theme]` or `prefers-color-scheme` var)? |
| **Primary text** | `colours.text[0]` | Usually near-black or near-white, rarely pure #000/#fff |
| **Accent** | `colours.accent_candidates`, `colours.button_bg`, `css_variables` named `--primary`, `--brand`, `--accent` | The primary CTA button colour is almost always the true accent |
| **Secondary accents** | other saturated `css_variables`, gradients, illustration colours | Keep at most 2 |
| **Gradients** | `gradients` | Many SaaS brands have a signature gradient; it is gold for transitions (T8) |
| **Display font** | `fonts.display` (h1) | Family, weight, letter-spacing (tight negative tracking is common), case |
| **Body / caption font** | `fonts.body`, `fonts.caption` | Captions in the video use this, or the display font in a medium weight |
| **Corner radius** | `radii` | Reuse it for caption boxes, cards, masks and the colour-flood wipe |
| **Shadows / depth** | `shadows` | Flat brand → flat motion; soft shadows → floating, layered UI |
| **Logo** | `logo_*.svg` | Prefer SVG; note the wordmark vs the symbol |
| **Voice** | `copy.h1`, `copy.h2`, `copy.buttons`, `meta.description` | Short and punchy? Technical? Playful? The VO and on-screen text must match it |
| **Claims and features** | `copy.h2`, `copy.h3` | These are the brand's own names for the features. Use their words. |

If the site is blocked from this environment (proxy 403), say so and use one of these instead, in this order:
1. Ask the user for screenshots of the site (desktop + mobile) or their brand guidelines PDF.
2. Use the `web-fetch` agent to read the page text (copy, feature names). Colours and fonts usually cannot be read that way.
3. If the user wants the session to reach the site, read the `environment.network` documentation page and propose adding the host.

## 2. Translate into the video brand kit (write `brand_kit.md`)
```
Palette (60 / 30 / 10)
  60  base       #____   backgrounds, stage
  30  support    #____   cards, UI chrome, secondary text
  10  accent     #____   ONE job: keywords, the cursor, highlights, the reveal
  extra          #____   (optional) gradient / second accent: transitions only
Type
  Display   <family> <weight>, tracking <-x%>, case <…>     headlines, feature names
  Caption   <family> <weight>, size rule, line length ≤ 5 words
  Numbers   <family> tabular figures
Shape       radius <px>, stroke <px>, shadow <spec or none>
Motion      the personality in 3 words (e.g. "precise, calm, confident") → the easing + speed defaults
Logo        symbol / wordmark files, clear space, the end-card lock-up
Voice       3 example lines in the brand's tone, words to use, words to avoid
```

### Motion personality (derive it from the site)
| Site looks like | Motion should be |
|---|---|
| Lots of white space, thin type, muted colours | Slow, eased, few elements, long holds (~2.5–3.5 s shots) |
| Bold type, saturated colours, playful illustrations | Bouncy overshoot, faster cuts (~1–1.5 s), stickers and pops |
| Dark mode, gradients, glow, developer focus | Precise, snappy, UI zoom-throughs, light sweeps, monospace accents |
| Photography-led, human faces | Lifestyle B-roll, J/L cuts, warm grading, less kinetic type |
| Enterprise, trust, blue/neutral | Steady push-ins, data count-ups, logos as proof, restrained transitions |

## 3. Caption system (on-brand captions)
- Font: the site's display font for keyword captions, the body font for supporting lines. Never introduce a new font.
- Colour: the base text colour; ONLY the keyword gets the accent (or the accent as a highlight box in the site's radius).
- Case: follow the site's headlines (sentence case vs UPPERCASE vs lowercase).
- Size (1080 wide frame): headline 96–140 px, caption 56–72 px, label 32–40 px.
- Placement: 16:9 → lower third or centred on empty space; 9:16 → 55–75% of frame height, nothing important in the top 12% or bottom 18%.
- Animation: the masked rise or the word-by-word pop from `seamless-transitions.md`, easing from the motion personality.

## 4. UI in the video
- Rebuild key screens in HTML/CSS with the brand tokens (crisper than screen recordings, and every layer can animate). Use the site's screenshots as the source.
- Simplify: remove secondary UI, enlarge the one element the beat is about by 120–150%, and blur or dim the rest.
- A cursor in the accent colour (or the OS cursor, scaled ×2) guides the eye. It always moves in eased curves, never straight lines.

## 5. Do not
- Do not copy the reference video's colours, fonts, logo or footage into the new brand. Transfer the *ideas* (structure, timing, metaphors, transition logic), never the assets.
- Do not use more than one accent for highlights.
- Do not use a font the website does not use.
