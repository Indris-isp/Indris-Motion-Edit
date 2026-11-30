---
name: brand-launch-video
description: Plan a premium brand / product LAUNCH video from a reference video and the brand's website. Breaks the reference down frame by frame and word by word, explains the concept (why each animation, why it plays at that moment, why the B-roll, what problem the product solves and how the visuals make people feel it), extracts the brand's colours, fonts, captions and voice from its website, then writes a premium, dynamic storyboard with seamless, motion-matched cuts in that brand. Use whenever the user wants a launch video, product launch, feature announcement, promo or brand film "like this reference", asks to analyse or break down a launch/ad/promo video, or gives a reference video together with a brand website. For podcast / talking-head reels use premium-short-form instead.
---

# Brand Launch Video

## The core idea (one sentence)
**Take the *reasons* from the reference (structure, timing, metaphors, transition logic), never its look, and rebuild them in the brand's own design system as one continuous, seamless world where the product visibly solves one clear problem.**

Supporting files (read them at the step that names them):
- `references/concept-analysis.md`: the "why" question bank, story roles, animation-intent vocabulary, B-roll functions, launch archetypes.
- `references/seamless-transitions.md`: the transition library (T1–T15), momentum rules, premium easing.
- `references/brand-translation.md`: turning the website into a video brand kit, caption system, UI rebuild rules.
- `references/storyboard-template.md`: the exact output formats.
- `scripts/analyze_reference.py`: the frame-by-frame + word-by-word measurement.
- `scripts/extract_brand.cjs`: the website → colours, fonts, logo, copy, screenshots.

## Client standards (shared with premium-short-form; non-negotiable)
1. **Premium, clean and neat design.** Every frame looks finished: one clear subject, real depth and materials, generous margins, nothing cluttered, cropped, washed out or empty.
2. **Smooth animation.** Every move is eased, motion-blurred when fast and continuous. Nothing pops, jitters, snaps or stalls by accident.
3. **Stills before video.** Before any animatic or render (the first one *and* every revision), send stills of every designed beat for approval, then **stop and wait**.
4. **SFX only from the client's library** (Drive folder `1ogoXwqB9I2h5VPQdyBIO9XPVuKtQFC1J`, see `premium-short-form/references/sound-design.md`). In the storyboard, name SFX cues by their role ("soft whoosh, peak at the cut"). Never pick or synthesize sounds yourself.
5. **Reuse the reviewed production kit** for frame mocks, stills and animatics: the scene renderer, three.js worlds and compositor in `edits/income-first/v2/` (see the "Start here" table in `premium-short-form/SKILL.md`). Do not invent a new pipeline.

## Inputs (ask only for what is missing)
1. **Reference video(s)**: a file, a URL (yt-dlp) or a Google Drive link (`https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`).
2. **Brand website URL** (and extra pages such as /features or /pricing, if useful).
3. **The product / feature** being launched, if it is not obvious from the site. Any brief, claims or footage the user has.
4. **Format**: aspect (16:9, 9:16, 1:1), target length, platform. Defaults: same aspect and ±20% of the reference's length.

Work in `edits/<brand-slug>/` (repo convention): `analysis/`, `brand/`, `storyboard/`, `out/`. Large source media stays out of git unless the user wants it committed.

## Workflow (follow in order)

### 1. Measure the reference
```bash
pip install -q opencv-python-headless faster-whisper soundfile yt-dlp
```
```bash
python3 -I .claude/skills/brand-launch-video/scripts/analyze_reference.py <video_or_url> edits/<slug>/analysis/ref1 --fps 4 --model medium.en
```
(`medium.en` gives tighter word timing; use `--model medium` with `--lang <code>` for other languages, or `small` for a quick first pass.)
This gives you: `words.json` + `transcript.md` (word-level), `shots.json` (every cut, with the word and music hit it lands on), `frames.csv` (per-frame motion, luma, saturation, audio dB), `audio_beats.json`, `summary.json` (pace curve), `frames/shot_*` and `sheets/sheet_*` (contact sheets with timestamps and the spoken words burned in).
- For fast motion-graphics references, re-run with `--fps 8` (or extract a 12 fps window with ffmpeg around a complex transition) so you can read the transitions frame by frame.
- If whisper mishears a brand name, fix it in `words.json` before you go on.
- If the reference has no VO (music only), the rhythm source is the music: lean on `audio_beats.json`.

### 2. Watch it, frame by frame
Read **every** contact sheet and the in/mid/out frame of every shot with the Read tool. The numbers tell you WHEN something changes; only the images tell you WHAT changed. For each shot, write down: the subject, the framing, the text on screen, the motion (what moves, the direction, the speed, the easing), and how it enters and leaves. For each transition, look at the frames on both sides of the cut and name the link (a shape, a direction, a colour, an object, a sound), using the T1–T15 names.

### 3. Decode the concept (the "why")
Follow `references/concept-analysis.md`:
- The whole-video questions first: the one problem, the one promise, the core visual metaphor, the emotional curve, the pace curve, the rhythm source, the product-reveal moment, what they left out.
- Then the five questions for every shot: what we see/hear, its story role, why this animation, why at this moment (point to the word or the beat), and how it connects to the viewer.
- End each row with the **principle to reuse**.
Write `analysis/reference_breakdown.md` (template A). With several references, do steps 1–3 for each and add a short "what they have in common" section.

### 4. Extract the brand
```bash
node .claude/skills/brand-launch-video/scripts/extract_brand.cjs <url> edits/<slug>/brand --pages /features,/pricing
```
Then LOOK at `shot_desktop.png`, `shot_mobile.png` and the logos, and confirm each colour role with your eyes (`references/brand-translation.md §1`). If the host is blocked by the proxy (403), follow the fallback list in that section and tell the user what you could not read. Write `brand/brand_kit.md` (palette 60/30/10, type, shape, motion personality, caption system, logo, voice).

### 5. Map the reference onto the brand
Before you draw anything, write this mapping (it goes into the storyboard's Concept section):
- **The problem** this product solves, in the viewer's words, and the "that's me" situation that shows it.
- **The promise**: the "after" frame.
- **The core visual metaphor** for this brand. Climb the ladder in `concept-analysis.md §6`: aim for rung 5–6 (a metaphor that transforms into the product) for the reveal.
- **The one continuous world**: the rule that connects every scene (e.g. "everything happens on one infinite canvas, and the camera never cuts, it only travels").
- **Each feature → one visual proof.** One feature per beat. Use the brand's own feature names from the site.
- **Each reference principle → where it is used here.** Transfer the reason; change the look completely.

### 6. Write the script and the storyboard
- **Script:** the VO and the on-screen text in the brand's voice (copy from the site sets the tone). The hook lands in 0–2 s. Name the problem by ~15% of the runtime, reveal by ~30–35%, features through ~80%, proof, then the brand lock-up/CTA. Mirror the reference's proportions if they differ and the reason is good.
- **Beats:** one idea per beat. Shots are 0.6–2.5 s in fast sections and 2.5–4 s in the reveal/payoff. Vary the pace on purpose (fast, fast, hold).
- **Every cut gets a transition entry**: `T# · link · cut frame (word or music hit) · duration` (`references/seamless-transitions.md`). The problem → reveal cut is the hero transition; design it first.
- **Captions** follow the brand caption system: the site's fonts and case, only the keyword in the accent.
- **Motion** uses the brand's motion personality for easing and speed; every still has a slow push-in; nothing sits static except deliberate holds.
- **Sound:** music direction (BPM, where the drop or the riser goes: usually under the reveal), the SFX that sell transitions (whoosh on T3, a soft click on T11, a low hit on the logo), and J/L cuts at the scene changes.
Write `storyboard/storyboard.md` (template C).

### 7. Deliver
1. `analysis/reference_breakdown.md`: the frame-by-frame + word-by-word breakdown and the concept analysis.
2. `brand/brand_kit.md`.
3. `storyboard/storyboard.md`: the concept, the script, every frame, the transition map and the asset list.
4. **A visual storyboard page** (template D): load the `artifact-design` skill, build the frame mocks in HTML/CSS with the real brand tokens, and publish it with the Artifact tool, so the user has a link to share with the client. Tell the user it was published privately.
5. **Stills of every designed beat** rendered with the production kit and sent with SendUserFile. Then stop and wait for approval. Only after approval, and only when asked, build the animatic (template E).
Summarise in chat: the reference's concept in 2–3 lines, the new concept in 2–3 lines, the hero transition, and what still has to be produced (3D, footage, final VO, music licence).

## Quality bar (check before handing off)
- [ ] Every shot in the reference has a "why" tied to a word, a beat or the viewer. No row just describes.
- [ ] The transcript is word-timed, and every cut is placed against it.
- [ ] The problem is stated or shown within the first ~15% of the runtime; the viewer can say "that's me".
- [ ] The product reveal is a transformation from the problem (a morph or a match), not just a logo appearing.
- [ ] Every cut has a named link; at most 4 transition types; no stock glitch/cube/page-turn.
- [ ] Momentum matches across cuts (direction, speed, scale).
- [ ] Only the brand's colours and fonts appear; one accent for highlights; the captions match the site's type.
- [ ] One feature per beat, in the brand's own feature names.
- [ ] Nothing from the reference (footage, logo, music, exact layouts) is copied; only principles are transferred.
- [ ] It ends on the brand lock-up held 1.5–3 s, with the tagline and the CTA from the site.
