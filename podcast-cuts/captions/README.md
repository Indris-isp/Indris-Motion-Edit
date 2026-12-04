# Caption colour options for the CVO raw cut

Colours sampled from the studio footage itself, so the captions feel like part of the set:

| Swatch | Hex | Where it comes from |
|---|---|---|
| Neon Cream | `#FFFCDA` | the "on air" neon tube |
| Neon Peach | `#E4AB87` | inner glow around the neon |
| Copper | `#BD8062` | mic arms |
| Amber Halo | `#976040` | the neon's glow on the wall |
| Cognac | `#743C28` | leather chairs |
| Walnut | `#9F6F5D` | table top |
| Slat Sage | `#646969` | slatted acoustic wall |
| Studio Ink | `#0F151E` | host's black shirt / shadows |

**Why every option has a backing:** captions sit at chest height, and Anna and Vlad
wear white. On their tight shots 41–49% of the caption area is bright clothing, and
light text straight on a white shirt is only ~1.4:1 contrast. On the host it's the opposite:
73% dark shirt. So each option carries its own backing (shadow, scrim, box or outline).

| # | Name | Base words | Hero word | Backing | Contrast | Feel |
|---|---|---|---|---|---|---|
| 1 | **On Air Neon** | Neon Cream `#FFFCDA`, Inter SemiBold | Peach `#FFD3A8` + amber neon glow `#F08A3E`, DM Serif Display Italic | soft Studio Ink shadow | 17.6:1 base on its shadow | Ties straight to the "on air" sign; warm, glowing |
| 2 | **Cognac Editorial** | Cream `#F6EEDC`, Playfair Display | Copper `#E39A6E`, Playfair Italic | soft ink scrim band (70%) | 10.5:1 base, 5.3:1 hero | Most premium, magazine-like (like reference 2) |
| 3 | **Studio Slate Box** | Off-white `#F4F1EC`, Inter Medium | Neon Peach `#F2B48A`, Inter Black | Slat-Sage box `#262C2B` @84% with a thin peach outline | 12.6:1 base, 7.9:1 hero | Most legible on every shot; clean, corporate |
| 4 | **Cognac Highlight** | White Inter ExtraBold with a 6px ink outline | Cream `#FFFCDA` on a Cognac pill `#8A4A30`, tilted −2.5° | the outline + pill | 6.5:1 hero on pill | Loudest, most "social" energy |

Previews: `out/caption_options_sheet.jpg` (all four on Anna, the host and Vlad),
`out/optionN_full.jpg` (full 1080×1920), `out/palette.jpg`.

Rebuild:
`python3 caption_options.py ../out/CVO_Anna_burnout_rawcut_9x16.mp4 FONT_DIR out`
(FONT_DIR holds PlayfairDisplay.ttf, PlayfairDisplay-Italic.ttf and DMSerifDisplay-Italic.ttf
from Google Fonts, OFL licence.)
