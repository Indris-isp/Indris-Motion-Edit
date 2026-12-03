# ISP Agency, "Just post the video": storyboard v1 (Level 2)

**Format:** 16:9, 1920×1080, 30 fps, 41.15 s. The timing matches the reference frame for frame.
**Script:** `../SCRIPT.md` (Level 1).
**Brand kit:** `../brand/brand_kit.md`.
**Stills:** `stills/s01–s20.png` (1920×1080), rendered from `frames.html` with `node render_stills.cjs`.
**Comparison boards:** `out/board_1.png` and `out/board_2.png` (reference | ISP), built with `python3 -I board.py`.
**Music:** the same tempo and structure as the reference (soft, airy electronic, with a lift at "Done." and a button at the end card). It must be a licensed track. The reference's audio is only a timing guide.
**VO:** calm, close-mic, slightly playful. "Done." is dry; "Yeah, you did." is a smile.

## Concept
- **Problem:** there are too many tools and too much editing; content never gets posted.
- **Promise:** drop your footage, say what you want, and post the finished video.
- **Metaphor:** ISP is the one app in the dock you pick. The reference's tool icons become social platforms and editing tools, and ISP is the selected one.
- **One continuous world:** a soft warm-paper canvas with orange light. The camera only travels, tilts and pushes. Hard cuts happen only where the reference cuts (6.43, 8.77, 30.37, 36.50, 37.57, 38.93 s).
- **Taken from the reference:** everything except the colours, type, logo and copy. This was your brief.

## Frames

Each beat lists the frame, its motion (copied from the reference), the transition out, and the assets it needs.

### Beat 1 · 0.00–2.20 · Hook · still S01
- **Frame:** "Content moves daily" in Inter 500 at 84 px, centred at y 330. Instagram, YouTube, TikTok and Facebook tiles (72 px) push in between "moves" and "daily". Thirteen lollipop stems (orange, fading) rise along the bottom third.
- **Motion:** the words type on one by one ("Content" 0.00, "moves" 0.34, "daily" 1.16). The icons pop with an overshoot and push "daily" right. The stems bob gently.
- **Transition out:** the icons lift off and become the orbit around the prompt bar in beat 2. This is a continuous object match, with no cut.
- **Assets:** platform glyphs (in `icons.js`).

### Beat 2 · 2.20–4.50 · Set-up · still S02
- **Frame:** white prompt pill (1180×104, centred), with "Let's talk about growing with video" typing in ember. On the right: "Reel ⌄" and a mic icon. Six platform circles orbit around the right end.
- **Motion:** typing at the VO's pace. The icons orbit clockwise and settle. The camera pushes in slowly.
- **Transition out:** the type scales up hard into the beat 3 marquee on "So".

### Beat 3 · 4.50–6.43 · Problem · still S03
- **Frame:** four rows of 290 px type scroll in opposite directions: "So many editing" / "tools everywhere". "everywhere" and "editing" carry the gradient. Premiere and DaVinci chips replace the "o" and the "a".
- **Motion:** the rows drift at different speeds. More letters pop into tool chips (After Effects, Canva, Photoshop) on each stressed word.
- **Transition out:** a duotone flash in orange (the reference's purple flash), then a hard cut at 6.43.
- **Assets:** tool glyphs (in `icons.js`).

### Beat 4 · 6.43–8.77 · Turn · still S04
- **Frame:** an AI hero image of a chrome-glass figure editing on a laptop, sitting on sunset clouds, graded warm. "But today" in white at 72 px, then a frosted search pill typing "we use ISP Agency" with a peach shimmer.
- **Motion:** the image pushes in slowly. The pill expands from the search square, then the text types and the shimmer sweeps left to right.
- **Transition out:** a hard cut at 8.77, on "From".
- **Assets:** an AI image. Prompt: "chrome iridescent glass sculpture of a young video editor sitting on a cloud bank, laptop on knees, warm sunset sky, peach and orange light, soft volumetric clouds, cinematic, 16:9, no text".

### Beat 5a · 8.77–9.80 · Feature: your footage · still S05
- **Frame:** "from" · a white card holding an orange folder with footage stills · "Footage", in 100 px Inter 600.
- **Motion:** the words slide in from both sides into the card.
- **Transition out:** the camera pulls back and the card becomes one of the floating folders in beat 5b.

### Beat 5b · 9.80–11.40 · Feature: just ask · still S06
- **Frame:** floating folders (RAW, B-ROLL, MUSIC and one with footage stills). A grey prompt pill with the ISP tile types "Edit a reel by using this footage". Below it, a dock: Instagram, YouTube, **ISP (selected, orange dot)**, TikTok, Facebook, LinkedIn.
- **Motion:** the folders bob. Typing follows the VO. The cursor taps the ISP tile.
- **Transition out:** the camera pans down and right to the chat box. The cursor drags the footage folder with it.

### Beats 6–7 · 11.40–17.30 · Brief · still S07
- **Frame:** a large white card with the chip "Help me grow my channel". A char banner reads "ISP Agency just got faster. Send your raw footage and get a finished edit." A cream input box reads "Here is my raw footage. [folder] Create a reel for me. Send it to ISP Agency." The dock is cropped along the bottom.
- **Motion:** the folder drops into the text. The rest types, landing on "Just write what you want" (15.55). The cursor clicks send.
- **Transition out:** a soft white bloom from the send button into the beat 8a gradient.

### Beat 8a · 17.30–19.00 · Reveal · still S08
- **Frame:** the ISP tile plus "ISP Agency" (92 px), centred on strong orange blobs.
- **Motion:** the tile scales in with an overshoot, then the wordmark slides out from behind it.
- **Transition out:** the project window flies in tilted from the lower right and fills the frame.

### Beat 8b · 19.00–20.60 · Product · still S09
- **Frame:** a tilted 3D window (rotateY −24°, rotateX 16°). "Untitled project". A Footage panel with Add footage, search, and 4 checked clips. "Let's start your edit" with chips for Make a reel, Cut a YouTube video and Design a thumbnail.
- **Motion:** the window glides while the clips tick on in sequence.
- **Transition out:** the camera travels across the window to the reply area.

### Beat 9 · 20.60–23.30 · Proof · still S10
- **Frame:** the reply "Finished thinking: I cut your talking head into a 30-second reel: hook in the first 2 seconds, bold captions, B-roll on every point, and a loop at the end." Three footage thumbnails. Notes reading "Reference video and style note here" and "Here is more footage".
- **Motion:** the reply text writes on. The thumbnails pop in one by one, timed to "Pick your style. Share your thoughts. Tell us…".
- **Transition out:** a blur dissolve into beat 10.
- **Assets:** 3 real stills from ISP client footage.

### Beat 10 · 23.30–25.70 · Options · still S11
- **Frame:** "Thinking ·· / Cutting ·· / Analysing ··" in the centre. Nine floating cards: Reels (solid orange, NEW), YouTube Edit, Motion Graphics, Thumbnails, Sound Design, Color Grade, Captions, Hooks and B-Roll.
- **Motion:** the cards drift on parallax layers. The status word swaps every 0.8 s. The cards then rush toward the camera.
- **Transition out:** a zoom into the card cluster.

### Beat 11 · 25.70–27.70 · Choose · still S12
- **Frame:** a close-up of the cards at 1.5×, with the Reels card on top and the cursor on it.
- **Motion:** the cursor glides in and clicks on "Generate" (26.29).
- **Transition out:** the Reels card shrinks and morphs into the outline button in beat 12.

### Beat 12 · 27.70–29.60 · Process · still S13
- **Frame:** a white button with a gradient stroke: "✧ Editing···".
- **Motion:** "Edit…" expands to "Editing···". The sparkle twinkles and the dots loop.
- **Transition out:** the button shrinks away as the finished window zooms in.

### Beat 13 · 29.60–30.37 · Result · still S14
- **Frame:** a tilted window. The left side reads "Your reel is ready. 0:30, 9:16, captions burned in". The right-hand Studio panel fills with finished outputs: a reel cover, a YouTube thumbnail and a motion pack.
- **Motion:** the outputs stack in from the top on "Done." (29.67).
- **Transition out:** a hard cut to black at 30.37.
- **Assets:** ISP portfolio thumbnails (3).

### Beat 14 · 30.37–32.00 · Payoff line · still S15
- **Frame:** a black stage. A huge "Ju|" types, then the line shrinks to "Just post the video" (150 px), with "the video" in the gradient.
- **Motion:** typing, then a scale-down to the final size.
- **Transition out:** the line collapses into a gradient send pill, which becomes the black circle in beat 15a.

### Beat 15a · 32.00–33.40 · Send · still S16
- **Frame:** a black circle (310 px) with an up arrow on strong orange blobs, and the orange cursor.
- **Motion:** the pill morphs into the circle, the cursor clicks, and the circle swells into a soft orange card.
- **Transition out:** the card opens and the outputs fan out of it.

### Beat 15b · 33.40–36.50 · Show the work · still S17
- **Frame:** four finished pieces fan out: Behind the Edit, a Hook → Story → CTA board, a 9:16 reel with captions, and a "I QUIT MY 9–5" YouTube thumbnail.
- **Motion:** the cards deal out one by one with small rotations (−2° to +3°). The camera pushes in.
- **Transition out:** a hard cut at 36.50.
- **Assets:** 4 ISP portfolio frames.

### Beat 16 · 36.50–37.57 · Credit · still S18
- **Frame:** white grid lines over the gradient. A cream bar with a char top edge types "You built this|".
- **Transition out:** a match on the bar shape at 37.57: the bar turns char and widens to full width.

### Beat 17 · 37.57–38.93 · Smile · still S19
- **Frame:** a full-width char bar with "Yeah. You did" in white, framed by a striped orange band. Pixel blocks snap around the text.
- **Transition out:** a hard cut at 38.93.

### Beat 18 · 38.93–41.15 · Lock-up · still S20
- **Frame:** the ISP tile plus "ISP Agency" (100 px) on warm paper.
- **Motion:** the tile appears, then the wordmark slides out. Hold, then fade to grey and to black by 41.15, as in the reference.

## Transition map
01 →(icons become the orbit)→ 02 →(type scale-up "So")→ 03 →(orange duotone flash, cut 6.43)→ 04 →(cut 8.77 on "From")→ 05a →(pull back, card becomes folder)→ 05b →(pan, folder drag)→ 06/07 →(white bloom from send)→ 08a →(3D window fly-in)→ 08b →(camera travel)→ 09 →(blur dissolve)→ 10 →(zoom into cards)→ 11 →(card morphs into button)→ 12 →(button shrinks, window zooms in)→ 13 →(cut to black 30.37)→ 14 →(line collapses into send pill)→ 15a →(circle opens, cards deal)→ 15b →(cut 36.50)→ 16 →(bar match, cut 37.57)→ 17 →(cut 38.93)→ 18

## Asset list
| Asset | Type | Source | Beats |
|---|---|---|---|
| ISP logo + tile | SVG | `edits/isp-meet/logos/isp/` | 5b, 6, 8a, 8b, 18 |
| Platform and tool glyphs | SVG | Simple Icons v13 (CC0), `icons.js` | 1, 2, 3, 5b, 6 |
| Glass editor on clouds | AI image | generate (prompt in beat 4) | 4 |
| Footage stills ×3 | client | ISP client footage | 9, 13 |
| Portfolio frames ×4 (reel cover, YT thumbnail, motion frame, structure board) | client | ISP portfolio | 13, 15b |
| VO | recording | ISP voice, or a Kokoro temp VO | all |
| Music | licensed | to choose; match the reference's tempo | all |
| SFX (clicks, whooshes, pops) | client library | Drive `1ogoXwqB9I2h5VPQdyBIO9XPVuKtQFC1J` | cuts and clicks |

The stills use placeholder people and thumbnails; swap in real ISP work at Level 3.
