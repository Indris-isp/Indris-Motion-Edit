# Client Relationship (Indris): combined caption style, vertical 9:16

Two approved looks merged into one system for vertical talking-head reels:

- **R&C** = the "Relationship and Contract" edit (`.claude/skills/reference-style-edit/SKILL.md`): warm grade, lens blur around the face, punch-in camera cycle, huge red Anton keyword behind the head, white-box flashes, the user's Film Burns after every punch-in.
- **Ref 2** = the "highest paying skill is English" reel ([`reference/BREAKDOWN.md`](reference/BREAKDOWN.md)): small captions centred under the chin on the chest, big display type in negative space, small-line + huge-word lockup, white cards with a 1-frame negative flash, UI notification pill, hard-cut word builds.

Coordinates are on a 1080×1920 frame (4K = ×2). Font family: **Inter Display** (closest to Ref 2's SF Pro Display), Anton for the red word.

## Look (every frame)

| Layer | Spec | From |
|---|---|---|
| Grade | `assets/grade.cube` warm/contrasty LUT | R&C |
| Lens blur | sharp oval round the face (rx 0.40 W, ry 0.30 H), Gaussian σ 5.5 at 540-wide outside, slight chromatic fringe; never off | R&C |
| Cameras | wide 1.0× and punch-in 1.3× (face a little above centre), cut on word starts, alternate every block | both |
| Film Burns | the user's "Flim Burn*.mp4" clips, screen blend, 2 frames after every wide → punch-in cut, their whoosh at 70% | R&C |

## Block types (one per spoken phrase, ~1.2–2.5 s each)

| Block | What appears | Placement | In / out | From |
|---|---|---|---|---|
| **chest** (default) | 1–3 words, Inter Display SemiBold 64, white, soft shadow | centred on the face x, cap tops 70 px under the chin (on the shirt) | each word cuts in 1 frame after it starts; whole chunk cuts out when the next chunk starts | Ref 2 |
| **red** | chest captions + the keyword in Anton, red #E2121B at 92%, spanning the frame | baseline 6% of the head height below the hair top, so most of the word shows above the head and its foot tucks **behind** the head (person matte) | cuts in on the keyword; holds to the end of the block | R&C (A1) + Ref 2 ("unfair" behind subject) |
| **stack** | small line (Inter Display Medium 62) + huge keyword (Inter Display Bold 150, shrinks to fit) right under it | on the chest under the chin, centred on the face, inside the safe margins | small words build; keyword enters box → text → box → text, one frame each | Ref 2 lockup + R&C (B stack / A2 flash) |
| **card** | white full frame, black Inter Display Medium 64, 1–2 lines | centred | 1 frame photo-negative, then the card; words build; hard cut back | Ref 2 |
| **broll (split)** | client footage (ConfCrew) | top half: the clip contained in a rounded panel over a blurred, dimmed copy of itself, **then the whole top half blurred (Gaussian σ 10 px at 1080, `top_blur`)**; bottom half: the speaker (lens blur on); lockup or caption on the seam | hard cut in and out; keyword box flash | user request + Ref 2 B-roll |
| **pill** | green notification pill with a ✓ dot | open wall area above the head | pops 0.55 → 0.85 → 1.08 → 1.0 over 3 frames, holds ~1.5 s | Ref 2 |

Cycle used: `stack (wide) → chest (punch-in) → card → red (wide) → stack (punch-in) → chest → red → …`, so a keyword lands every 3–4 s and the camera changes on every block.

## Hard rules (checked by `tools/gen_vedl.py`, must end `issues: 0`)

- No caption on the face, hair, beard or chin (only the red Anton word goes behind the head, by design).
- No two captions touching (except the designed small-line + huge-word lockup).
- Everything inside the Instagram safe area: x 60–1020, y 150–1560.
- A word never shows before it is spoken (timings from the audio).

## Tools (`tools/`)

- `transcribe_en.py`: word timings (English or auto language per chunk).
- `vfacetrack.py`: face + hair box at 6 fps on the vertical frame.
- `gen_vedl.py plan.json words.json face.json edl.json [--start --end]`: layout + checker.
- `vrender.py edl.json out.mp4 T0 DUR 1080|2160`: frame renderer (grade, blur, cameras, captions, cards, flashes, pill).
- Film Burns: `.claude/skills/reference-style-edit/scripts/burns.py` logic, adapted for 9:16 in `vburns.py`.

## Standing rules from review

- **Every split screen: blur the top video.** The whole top half (client clip, panel or board) is blurred, σ 10 px at 1080 (20 at 4K). It is set as `top_blur` in the plan and is on by default in `gen_vedl.py`. The blur reflects at the seam, so the speaker never bleeds into it.
- No notification pill over the A-roll ("video_concept_30s.mp4 attached" was removed).
- Use split screens sparingly: where the speaker's line is about a choice or a feeling ("he choose one design", "multiple options irukkalaam"), stay on the A-roll with a stack or red keyword instead.
- Keep lockups short: at most a 2-word small line, then 1 big word, then 1 word after.

