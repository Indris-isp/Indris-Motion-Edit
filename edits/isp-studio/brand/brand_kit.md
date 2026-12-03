# ISP Agency video brand kit

Source: the ISP tokens already used in this repo (`video/index.html` `--accent:#FF821C`; the ISP tile gradient in `edits/isp-meet/index.html`; the logo in `edits/isp-meet/logos/isp/`). No ISP website or guidelines PDF was supplied. Send them and this kit will be checked against them.

## How the reference look maps onto ISP
The layouts, motion and timing stay the same as the reference. Only the colours, type and logo change.

| Reference | ISP |
|---|---|
| Off-white stage `#F1EEEA` | Warm paper `#F7F2EC` |
| Blue + violet blurred blobs | Peach `#FFB862` + orange `#FF8A2A` + ember `#EC6410` blobs, with a white highlight |
| Violet cursor, violet keyword gradient | Orange cursor `#FF821C`; keyword gradient peach → orange → ember |
| NotebookLM tile | ISP tile: orange gradient rounded square, white ISP mark |
| Pastel studio cards (green, lilac, blue) | Warm tints: cream, apricot, sand; one solid orange card for the hero option (Reels) |
| Dark scenes `#1E1E1E` | Night `#0A0A0A`, bars in char `#1C1917` |
| Google Sans-style geometric sans | Inter (400/500/600) |

## Palette (60 / 30 / 10)
```
60  base     #F7F2EC  stage; #FFFFFF for UI cards; #F2EDE8 for prompt pills
30  support  #0A0A0A ink · #4A4541 secondary text · #8E867F labels · #EADFD4 hairlines · #FFF1E3 tinted panels
10  accent   #FF821C  ONE job: the keyword, the cursor, the selected dot, the reveal
extra        gradient #FFB862 → #FF821C → #EC6410 (keyword fill, ISP tile, button stroke, background blobs)
dark         #0A0A0A night · #1C1917 char (beats 14 and 17, the chat banner)
```

## Type
- **Display:** Inter 500, tracking −2% to −3.5%, sentence case. Kinetic headlines run 84–150 px on a 1920 frame. The marquee in beat 3 is 290 px.
- **UI copy:** Inter 400/500, 26–48 px.
- **Keyword:** the same font as its line, filled with the ISP gradient. Only one keyword per line.
- **Optional editorial accent:** Instrument Serif Italic. Use it only inside output thumbnails (for example "motion pack"), never in captions.

## Shape and depth
- Radius: 28% on app tiles, 24% on the ISP tile, 34 px on cards, 44 px on windows, pills fully round.
- Shadows are soft and warm: `0 10px 30px rgba(80,40,10,.10)`. Windows get `0 40px 90px rgba(120,60,10,.18)`.
- Tray and window outlines: 3 px `#FFD9B0`.

## Motion
The same as the reference: calm, eased and continuous. Use ease-in-out cubic for camera moves, ease-out back (small overshoot) for icon pops and card arrivals, and a 180° shutter (3 sub-frames) for motion blur, as in `edits/isp-meet`.

## Logo
- Symbol: `isp_logo_white.svg` on the orange tile; `isp_logo_black.svg` on light grounds without a tile.
- End-card lock-up: tile (130 px) plus "ISP Agency" in Inter 500 at 100 px, with a 36 px gap. Keep clear space of one tile width on every side.

## Voice
Short, calm, second person. For example: "Just write what you want." / "Just post the video." / "You built this."
- Words to use: footage, edit, reel, post.
- Words to avoid: synergy, leverage, solutions.
