# Edit v3: the reference breakdown as questions and answers

The brief for v3: *"It is a motion graphic deal, not a normal podcast video… Analyze that frame by frame and word by word… Ask the question by yourself one by one."*

This file asks the questions an editor would ask before rebuilding the cut to the references. Each answer cites the reference evidence (timings from `README.md` and `frames/`) and says what it means for Anna's 61.6 s cut.

---

## Part 1: What the references are made of

**Q1. Are the references podcast clips with captions, or motion-graphic pieces?**
They are motion-graphic pieces that use the speaker as connective tissue.
- **Ref 1** is about 61% full-screen graphics, and **Ref 3** builds all of its energy from graphics in front of a blank wall.
- Even **Ref 2**'s face shots carry interface overlays (team pill, profile card, viewfinder brackets, comment box).

**→ For us:** move graphics from about 21% (v2) to **about 58%** (35.9 s of 61.6 s). The A-roll becomes the 40% that holds the personal, emotional lines.

**Q2. Which visual "worlds" do they use, and when does each appear?**

| World | Where it's used | What it looks like | When it's chosen |
|---|---|---|---|
| **Peach** | Ref 1 tips, all of Ref 2's graphics | Cream-peach moving gradient (`#FEEADF`/`#FFE7D8`), white rounded cards with a thin peach border and a warm soft shadow, orange serif type | The practical or factual beats |
| **Dark** | Ref 1 sound design (11.5–15.1 s) | Warm brown-black (`#4A1D13`), thin glowing orange line art (orb, clock with spinning hands, white arc sweep) | When the *mood* changes |
| **White** | Ref 3 "Social Media" (2.53 s) | Huge heavy sans sliding in from opposite sides with motion blur | The single biggest statement |

**→ For us:**
- **Peach** for facts: brands, career, review, calendar, well-being, phone.
- **Dark** for stress: burnout battery, pressure gauge, racing clock.
- **White** for the one big statement: "corporate… the pressure is HIGH".

**Q3. What colour ties it together?**
One accent, used only on hero words and graphics: orange `#EA5914` (Ref 1).

**→ For us:** orange `(234, 98, 30)` on peach and white, and glowing orange `(255, 140, 66)` on dark. On the face shots we keep the approved **On Air Neon** captions (cream plus peach glow), which sit in the same warm family.

**Q4. When does a line become a graphic, and when does it stay on the face?**
The rule from the README, §1, is:
- **Concrete noun, list or number** → graphic.
- **Opinion, personal aside or chapter start** → face.

So these stay on the face:
- "I should have stopped and say, Anna" (the hook)
- the host's question
- "This is quite personal"
- "What I would have done differently"
- "enjoying what you do"
- "But I would have stopped…"
- "My advice to the people"
- "look after yourself… your best"

**Q5. How fast does something new have to happen?**
Every 1–2 s; the longest static stretch in the refs is about 2 s.

**→ For us:** every graphic scene has an event on a spoken word:
- a battery draining, tiles flying in, a spotlight per brand
- a pin moving, a morph, a needle, clock hands
- stars, calendar days, cards, type slides, notifications

**Q6. How do the transitions work, and what does each one mean?**

| Transition | Where in the refs | What it means |
|---|---|---|
| Hard cut with motion already moving on the cut frame | Ref 1, 3.00 s | A new point |
| White flash or overexposure | Ref 2: 4.57, 7.80, 20.83 s; Ref 3: 5.30, 8.47 s | Into or out of a graphic, or a change of tone |
| Whip | Ref 3, 13.78 s | High energy |

Each transition lands on a whoosh or hit. Your brief adds **film burns only** from the transition Drive.

**→ For us:**
- **Flash:** into and out of most graphics.
- **Whip:** between the two dark scenes, and into the phone.
- **Horizontal push:** between the three calm peach scenes (calendar → self-worth → well-being).
- **Film burn:** on the three chapter changes (hook → host question, into "the pressure", into "My advice").

---

## Part 2: How the captions should move

**Q7. How do the references reveal words?**
- **Ref 2:** "each word blurs into focus" (0.00 s).
- **Ref 3:** the hero word "blurs in with the glow" (0.20 s).

Neither pops or snaps. The motion is a soft defocus-to-sharp with a small settle.

**Q8. Why did v2's captions feel fast?**
- Words reached full opacity in 0.20 s and were sharp by 0.24 s.
- Captions left in 0.16 s.

At 24 fps that is 4–5 frames, which reads as a pop.

**Q9. What timing are we using now?** (`edit_v3.py`, `Captions`)

| Phase | Setup words | Hero word |
|---|---|---|
| Lead before the spoken word | 0.12 s | 0.12 s |
| Blur → sharp | 16 px → 0 over **0.55 s** (ease-out cubic) | 22 px → 0 over **0.70 s** |
| Opacity | Smoothstep over 0.39 s | Smoothstep over 0.49 s |
| Rise and scale | 12 px, 104% → 100% | 14 px, 110% → 100% |
| Exit | **0.32 s**: fade, +12 px blur, 10 px drift up | Same |

`caption_motion_strip.jpg` in `../out/v3_approval/` shows "I would have left **much earlier**" frame by frame, from the first blur to the exit.

**Q10. Where do the captions go when a graphic is on screen?**
In the refs the text *becomes* the graphic's headline:
- Ref 1, "keyboard shortcuts" in the centre.
- Ref 2's watch labels shrink to small grey UI text.

**→ For us:**
- On the graphics, captions switch to the graphic's own typography: a Playfair setup line plus a DM Serif italic orange hero word. They're placed under the card or centred as a headline.
- When the graphic already *is* the word, the caption is hidden: the brand names, "mental / physical well-being", and "Corporate / HIGH".

---

## Part 3: Word by word, what each line needs

**Q11. "you are in a burnout" (2.84–4.04 s, hook): what makes burnout visible?**
- An energy battery is the clearest metaphor for "burnt out".
- In the dark world it's drawn as glowing orange line art (Ref 1's clock style).
- It drains 100% → 3% and turns red exactly on "burnout" (3.46 s), with embers rising.
- Sound: a deep drum impact on the word (Ref 3 puts booms on big moments).

**Q12. "my own experience of having worked for global brands" (9.06–12.6 s): what's the noun?**
"Global brands." Ref 2 shows its brand by *identity*, not by text (the logo builds in at 26.75 s).
- First a calm peach headline frame for "my own experience". This is Ref 1's empty peach frame at 16.02 s, used for the core statement.
- Then six brand tiles fly in with motion blur to floating 3D positions with depth of field. That's Ref 1's shortcut cards at 3.00 s.

**Q13. "like KitKat, like Rothmans, Dunhill, Vogue, Heineken, Nespresso" (12.6–18.6 s): how do we show each brand's identity?**
Each tile carries the brand's signature colour and lettering style:

| Brand | Tile |
|---|---|
| KitKat | Red with heavy white type |
| Rothmans | Royal blue with gold rules and serif caps |
| Dunhill | Burgundy with gold lowercase serif |
| Vogue | Black with Didone-style caps |
| Heineken | Green with heavy white type |
| Nespresso | Near-black with light, tracked caps and a gold rule |

- On each name, that tile flies to the centre, scales up and sharpens, with a "0N / 06" counter. The others blur and dim (Ref 2's grid; Ref 1's depth-of-field cards).
- A light pop plays on each name.
- **We don't reproduce the trademarked logos.** The tiles evoke each brand with colour and type, so nothing is a copy of a real mark.

**Q14. "I would have left much earlier, without compromising my health" (20.5–24.5 s): how do we picture a time decision?**
- A white career-timeline card: START → BURNOUT.
- On "left", a "Leave" pin slides back from near BURNOUT to a third of the way along, and the rest turns into a dashed "path not needed".
- On "my health", the card morphs into a health card: a beating heart, "72 bpm" counting up, and an ECG line drawing on.

This is Ref 2's line → pill → card growth and its morphing profile card (1.30 s).

**Q15. "The pressure, sometimes you get into" (24.5–27.1 s): is it a number?**
Yes, pressure is a level, and Ref rule 4 says numbers move. So it gets a glowing dark-world gauge:
- The needle sweeps into the red and trembles.
- The % counts up.
- A low pulsing bass builds underneath.
- We enter on a film burn (a new chapter: the cause).

**Q16. "working, working, working" (27.1–29.0 s): how do we show repetition?**
- Ref 1's glowing clock: the hands spin faster and faster with a motion trail, the white arc sweeps, and the weekday label flips MON → TUE → … faster.
- Each "working" lands at the bottom and pushes the earlier ones up and back.
- A whip transition carries the energy in.

**Q17. "and I was doing great job" (32.4–34.2 s): what's the proof?**
A Ref 2-style profile card:
- "Anna · Performance review".
- Five stars pop in sequence, a line chart rises, and a "Great job" pill appears.
- A sparkle sweep plays under it.

**Q18. "you are in a burnout" (38.2–39.9 s, second time): graphic or face?**
Face. It's her emotional turn, so it stays on her (rule Q4). Ref 2's UI-on-face idea is used instead:
- A white "Energy" pill drains to 4% beside her.
- A punch-in plays on "burnout", with a short bass hit.

**Q19. "take a break or take a longer holiday" (39.9–42.6 s)**
A white calendar card (August):
- 5 days fill in orange on "break", then extend to two weeks on "longer".
- On "holiday", an "Out of office · 2 weeks" pill pops.

**Q20. "because value is self-worth" (42.6–45.4 s): what does the core message get?**
Ref 1 gives its core message the calmest, emptiest frame (16.02 s). So this is:
- A peach frame with soft drifting bokeh.
- A big "self-worth" in orange italic.
- An underline drawing on.
- A soft sparkle.

**Q21. "It's your health, mental well-being, physical well-being" (45.4–49.3 s): a list, so how?**
Ref 2's cost cards:
- Three white cards (heart / smiley head / dumbbell) pop in, each **on its word**, with a check click.
- The grid pulls back at the end ("it adds up").
- We enter with a horizontal push.

**Q22. "who work in the corporate, the pressure is high" (51.4–53.4 s): the biggest statement?**
Yes. This uses Ref 3's "Social / Media" treatment on white:
- "Corporate" in heavy black type slides in from the right with motion blur.
- "HIGH" slides in from the left, in orange.
- A thin arc line draws on.
- Sound: a swoosh, then a bass hit on "high".

**Q23. "but stop, switch off and really disconnect" (53.4–56.9 s)**
The phone swings up from the bottom with rotation and motion blur (Ref 3, 2.97 s). Then:
- Notifications pile up and shake on "stop".
- Do Not Disturb flips on at "off" (a light-switch tap) and clears them.
- The signal is struck out and "Disconnected" appears on "disconnect" (an electric pop).

**Q24. "and look after yourself" (57.3 s)**
Ref 2's camera-viewfinder corner brackets snap round her face on "yourself" (18.43 s in Ref 2), with a soft click.

**Q25. How does it end?**
- On her face with "your best".
- An undertone bass, and a fade to black.

Ref 3 ends cleanly at its peak. Ours ends on the person, as Ref 1 does.

---

## Part 4: Checks

**Q26. Is it about 60/40?**
- Graphics total 35.9 s of 61.6 s = **58.3%** (the script prints this on every run).
- A-roll 41.7%.

**Q27. Are the face and subjects still clear on the A-roll?**
- The face captions keep the approved lower positions (1290/1410; 932/1052 on splits).
- The energy pill sits top-left, clear of the hair.
- The brackets frame the face without covering it.

**Q28. Which assets are external?**
- Film burns `fb188`, `fb332` and `fb300`, from the transition Drive.
- Sound effects from the SFX Drive.

Everything else is drawn in code (`finish/motion.py`). No stock footage and no real logos are used.
