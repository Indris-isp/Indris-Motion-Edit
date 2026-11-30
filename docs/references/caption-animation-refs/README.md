# Caption + animation references: frame-by-frame breakdown

**Source:** the client's Drive folder `1dT3XfSxJx6SeTJ090aXJMeA6LN-lZy1_` (subfolders `Caption/` and `Animation/`). All five videos are 720×1280 (9:16) with voice-over.

The file in `Caption/` is byte-identical to the "Journaling Prompts" file in `Animation/`. That one video, **R1**, is both the caption reference and an animation reference.

**Method:**
- Every video was transcribed word by word with faster-whisper `small.en` and word timestamps (see `transcripts-word-level.md`).
- Contact sheets were made at 3 fps, plus frame-by-frame strips (30 fps) across every transition.
- Accent colours were sampled from the frames.
- Times are in seconds. "f" means frames: 30 fps, so 1 f = 33 ms. R2 runs at 25 fps.
- Where Whisper misheard a word, the on-screen caption is treated as the truth. Example: R5 actually says "holding your **content back**", "crossed the **10K** followers mark" and "in its whole **$15,000** journey".

| # | Reference (Drive file) | Length | Format | Speech rate | Look |
|---|---|---|---|---|---|
| **R1** | "Journaling Prompts…" (**Caption** + Animation) | 16.9 s | Talking head, agency ad | 3.2 words/s | Dark office, desaturated. Neon-lime heavy grotesk keywords with glow. Red UI accents. |
| R2 | "Beautiful old money outfit…" | 9.1 s | Pure motion graphic, VO | 3.4 w/s | Monochrome grey blueprint HUD, top-down product shots, terminal typing |
| R3 | "Easy Dinner Recipes…" | 37.3 s | Talking head, agency ad with CTA | 3.9 w/s | Warm orange interior. Elegant serif captions, lime keywords. Peach/cream graphic scenes. |
| R4 | "91 Easy Crafts…" | 37.4 s | "Edit vs Raw" portfolio case study | 3.4 w/s | Teal glass world, 3D emoji tiles, flow diagrams, white flashes |
| R5 | "Green rainy day beauty…" | 34.9 s | Creator series announcement | 4.2 w/s | Dark cinematic room cut against white paper pages. Bold white plus red highlight bars, script accents. |

---

## The one idea all five share

**The picture changes only when the meaning changes, and the change lands on the word.**

The speaker carries emotion. A designed visual appears only when a sentence names something the viewer could *see*: a number, a list, a tool, a feeling, a brand. That visual is built to the rhythm of the words, one element per spoken noun. Everything else stays on the face, with captions doing the pointing.

Five rules show up in every reference:
1. **Two-tier captions.** Small "carrier" words sit on top and one big keyword sits underneath. The eye reads the keyword first, then the context. Each phrase gets exactly one keyword.
2. **Sync to the word, not the sentence.** Keyword pops land on the word's first frame (0–2 f early). Graphic elements build one per spoken item. Prices and labels arrive 0.3–0.8 s *before* the number is said (anticipation).
3. **Transitions only at section changes, and only in the pauses.** Examples: a white bloom or flash, a blur, a slit/blinds glitch, or a hard cut to a white page. Inside a section, every cut is hard and invisible.
4. **Literal-but-designed B-roll.** The visual is what the words *say*, rendered as a designed object (a UI card, a 3D icon, a HUD), not stock footage of people. It explains the idea before the viewer has finished hearing it.
5. **Colour = meaning.** One accent colour means "this matters" (lime, or red). A second colour is reserved for negatives: R1 uses red for the strike-through and the error pills.

---

## R1: "If prospects have to meet you… your content is failing" (THE caption reference)

**Concept:** an agency ad in a problem → agitation → relief shape. Three pains are named:
1. Prospects don't get your value.
2. The camera stresses you out.
3. You don't know what to say.

The edit turns each pain into a "something is wrong" visual: a strike-through, a stressed B-roll, error notifications. Then it removes all of them on the relief line, "we take it **off your plate**". The visual clutter disappears exactly when the problem is "taken off".

### Caption system (the spec to copy)
| Element | Spec |
|---|---|
| Carrier words | White, bold neo-grotesk (Helvetica Now / Inter Bold style). About 3.5% of frame height. Sit on the line above the keyword, left-aligned to it. A second carrier group can sit *below-right* ("meet you", "your value", "is failing"). |
| Keyword | **#DCFB56 neon lime**, heavy grotesk (Inter Display Black / Helvetica Now Display Black style), tight tracking, about 9–10% of frame height. Soft outer glow in the same lime at about 40%. One per phrase. |
| Build | Word by word. Each word fades in from 0 to 100% with a slight blur (about 2–3 f), timed to its spoken start (0–1 f early). The keyword *blur-pops*: frame 1 is soft and large, frame 2 is sharp (see 0.267→0.300 s). |
| Exit | The whole block cuts out on the next phrase, or blurs out with the shot transition. Nothing slides. |
| Position | Lower-middle (about 50–58% of height) on the wide talking head. It moves to the top third when the subject's head is used for depth ("co[head]tent", "being on Camera Stresses you out"). |
| Depth | On "You know **content** matters" the keyword sits **behind** her head (she's rotoscoped over it). That makes the word feel physically in the room. |
| Negative accent | Red **#E40025**. The strike-through line draws left→right across "Content" in about 8 f, landing just *before* "is failing" (3.47→3.73 s; "is failing" is spoken at 3.70). |

### Beat-by-beat
| Time | Words (spoken) | On screen | Animation, frame level | Why it's there |
|---|---|---|---|---|
| 0.00–0.27 | "If" | WS talking head; "If" then "the" fade in, small, white | Each word fades in over 2 f as it's spoken | Captions start on frame 1, so a muted viewer is hooked immediately |
| 0.27–1.70 | "prospects have to meet you" | **Prospects** (lime) under "If the". "have to" sits above-right, "meet you" below-right. | Keyword blur-pop (soft 1 f, then sharp); carriers fill in around it | "Prospects" is who the ad is about, so it's the word your eye hits |
| 1.70–2.80 | "to understand your value," | New block: "to" / **Understand** / "your value". A lime outline **paper-plane icon** flies up from the bottom-centre into "your value" (2.0→2.33). | Icon motion path with rotation, about 10 f, ease-out | The plane is "sending" your value to the prospect. It visualises a message travelling, which is what content does. |
| 2.85–3.25 | (pause) → "your" | **Full-frame defocus blur** for 4–5 f, then sharp, with a punch-in | Blur transition hides a jump cut inside the hook | A jump cut in the hook would look cheap; the blur reads as a "focus pull" onto the verdict |
| 3.25–4.20 | "your content is failing." | "your" / **Content** / "is failing". A red strike-through draws across Content. | Strike draws L→R in about 8 f, landing on "is" | The viewer *sees* the failure a beat before hearing it. Red is reserved for "wrong". |
| 4.20–4.70 | (pause) | **Vertical-slit "blinds" glitch**: the frame breaks into thin vertical bars and washes to white over 4–5 f | Transition at the end of the hook | Marks "hook over, problem section starts". A pattern interrupt that resets attention at about 4 s. |
| 4.70–6.20 | "You know content matters," | Different framing, MCU. **content** is huge lime at the top, behind her head; "You know" above, "matters" below-right. | Text-behind-subject (roto), blur-pop | Agreement line ("you know…"): big, warm, physical. Builds rapport before the pain. |
| 6.20–8.30 | "but being on camera stresses you out." | **B-roll cutaway**: same person, tight, grimacing at a camera, with a ring light, camera monitor and mic. A thin **white glowing ring** frames her face. A pink **chat-bubble** pill types "Please turn it off…". Caption at the top: "being on" / **Camera Stresses** / "you out". | Hard cut on "but" (6.22). The ring scales in about 6 f. The bubble types per word. Exit is a blur dissolve (8.1→8.35). | The cutaway acts out the feeling (stress) instead of describing it. The ring is a "spotlight", the pressure of being watched. The cut on "but" marks the turn from agreement to pain. |
| 8.30–9.40 | "And even if you record," | Back to WS. "even if" / **You record**, plus a small red record dot. **REC viewfinder UI** (corner brackets, a red ● REC) fades in at 8.9 s, on "record" (8.92). | UI fades in about 6 f, exactly on the word | Literal overlay: the frame *becomes* a camera. It costs nothing but makes the sentence visual. |
| 9.40–11.70 | "you're unsure of what to say" | Captions switch to **UI notification pills**: dark-red glass pill, ⚠ icon, "what to say?" typed word by word | The pill slides and fades in from the left (about 6 f), then the text types per spoken word | Doubt is shown as an *error message*, because that's how being stuck feels. Red pills continue the negative colour code. |
| 11.70–14.00 | "and how it actually turns into real revenue." | A second pill stacks underneath: ✖ "how it turn to revenue?" | Same pill build, stacked 1 line lower | Stacking pills = problems piling up (agitation) |
| 14.00–14.40 | (pause) "That's" | REC UI and pills disappear; clean frame | Hard off on the pause | Visual relief *before* the solution line: the clutter is gone |
| 14.40–16.90 | "That's why we take it off your plate." | "we take it off" (small) / **Your plate** (lime, big, lower-centre) | Word-by-word fade, then the keyword blur-pop on "your" (15.90) | Ends on the benefit keyword in the brand lime. There's no explicit CTA; the relief line is the close. |

---

## R2: "This is the iPhone" (product evolution, pure motion graphic)

**Concept:** a 9-second motivational VO ("it didn't start perfect, but it kept evolving… stay long enough to become it"), told through one object: an iPhone seen from above on a blueprint HUD. The phone *literally evolves* while the line is spoken. Then the visual language moves from "product" to "system/terminal" for the life-lesson half.

**Style:**
- Monochrome grey seamless surface, heavy vignette.
- Thin white HUD lines, a ruler with year ticks (2024/2025/2026), callout leaders pointing at the camera and logo, "DEVICE OVERVIEW / v16" panels.
- Words stack vertically next to the phone in a light grotesk. "perfect" is in a **handwritten script**.
- In the second half, a macOS-style terminal window types `>> no one starts off great` with a white block cursor.

| Time | Words | On screen | Animation | Why |
|---|---|---|---|---|
| 0.00–1.30 | "This / is / the / iPhone." | Top-down iPhone 16. **Colour swaps on every word**: white → green → blue → black. The words stack vertically to its right, one per line, typed in. | Hard colour swap on each word's first frame; slow push-in | Each word gets a visual change: a 4-word line becomes 4 cuts without leaving the object. The colours also preview "versions". |
| 1.30–1.70 | (pause) | Camera **rotates and tilts** about 15° and pulls back; HUD and words slide off frame | 3D camera move in about 10 f, motion blur | A move in the pause separates "what it is" from "how it began" |
| 1.74–2.90 | "It didn't start perfect," | The **original 2007 iPhone**, with callout leaders. "it / didn't / start" in grotesk, then **perfect** in handwritten script. | Words type in; the script word writes on | The first model *is* "didn't start perfect". The script font makes "perfect" feel human, imperfect and personal. |
| 2.96–4.70 | "but it kept evolving year after year." | The phone **spins and morphs through generations** (white → black → red XR → yellow 11 → iPhone 16) while the HUD ruler rotates | One model per beat; continuous rotation | "Year after year" is literally shown as a sequence of years: proof by object |
| 4.70–5.30 | (end of line) | "DEVICE OVERVIEW · v16" panel, final modern phone, centred | Panels slide in | Arrival: the evolved product is "now" |
| 5.15–5.60 | (pause) "No" | **Horizontal glitch bars** sweep across, and the frame darkens | Bar-wipe glitch about 8 f | Section change: from product story to life lesson |
| 5.38–8.90 | "No one starts off great. You just got to stay long enough to become it." | Dark; the phone is blurred behind a **terminal window** with "SYS·END" type in the background. The text **types in sync with speech** with a block cursor: ">> no one starts off great" → ">> you just gotta stay" → ">> long enough to become it." | Typewriter, word-synced; the cursor blinks in pauses | The terminal frames the advice as a "system rule" or "code", a cool and authoritative register. The phone stays behind it, so the lesson is still about the product. |

---

## R3: "An in-house content team…" (Content OS)

**Concept:** an agency ad that argues *against* hiring in-house on **cost** (money and time), then introduces the product as the fix and closes on a comment CTA.

The edit alternates between two worlds:
- **Warm orange talking head**, for trust and personality.
- **Cream/peach "paper" graphic scenes**, which make the numbers concrete: role cards with salaries, then a pocket watch with time tags.

**Caption system:**
- Elegant **high-contrast serif** (Editorial New / Canela style). The carrier line is small; the keyword is large serif, sometimes slightly italic.
- Keywords are white, or **lime (#E9F077)** when they're the product/benefit words: "content team", "how", "content", "the cost", "learn more".
- Words blur in one by one; whole blocks blur or fade out. Captions are always in the centre band.

| Time | Words | On screen | Animation | Why |
|---|---|---|---|---|
| 0.00–1.30 | "An in-house content team" | "An in-house" / **content team** (lime serif). A small white pill with **3 avatar faces + "content os team"** pops under it. | Word blur-in; the pill scales up with a slight overshoot | A team = people, so show faces. The pill quietly brands "Content OS" in the first second. |
| 1.30–3.50 | "is possibly the best way to grow your brand," | An **Instagram profile card** (avatar, posts/followers/following). The **followers count up 17k → 52k → 87k → 120k**. | Count-up over about 1.2 s; the card fades away at 3.3 | "Grow your brand" is shown as a growing number: social proof as motion |
| 3.52–4.40 | "if you know how." | "if you know" / **how** (lime, big) | Blur-pop on "how" | "How" is the hook (curiosity gap) |
| 4.72–7.60 | "And as an agency owner, it's probably not great for me to say that." | White serif keywords: **owner**, **great for me**. Then "to say that" small. | Word build; the block fades out | Self-aware honesty. White, not lime: personality, not product. |
| 7.60–7.80 | (pause) | **White/peach bloom flash** (about 3 f) | Over-exposed flash on the cut | Marks the switch from intro to "the math" argument |
| 7.98–9.90 | "But if you do the math, it's not cheap." | **the math**, then **cheap** (white serif, big) | Blur-pop on each keyword | Sets up the numbers section |
| 10.06–11.10 | "A good videographer" | "A good / videographer" | Word build | Names the first role |
| 11.15–17.10 | "…will cost you at least 80K a year, and then add in an editor, a strategist, a copywriter." | **Hard cut to a peach gradient page.** A white card with a 3D camera icon + "videographer" appears, then **$80,000** fills in at 11.6 (about 0.8 s *before* "80K" is spoken). It slides left as an **Editor** card joins; then **strategist**; then **copywriter**. The 2×2 grid builds one card per spoken role, each with $80,000. | Each card scales up from a thin bar (white line → card, about 6 f). The layout re-flows as cards are added. All cards blur out at 17.0. | "It adds up" is *shown* as cards multiplying on screen. Anticipating the price makes the viewer feel the cost before hearing it. |
| 17.18–18.40 | "And unless you're doing all these roles" | Back on her. **all these roles** (white serif). | Hard cut back | Return to the person who's making the argument |
| 18.30–19.10 | "yourself," | **Face-tracking corner brackets** frame her face | The brackets scale in around the face (about 5 f) | "Yourself" = *you*. The brackets point at the person. |
| 19.06–20.65 | "it's going to add up very quickly." | **very quickly** (white serif) | — | — |
| 20.65–20.95 | (pause) | **White bloom dissolve** (about 7 f) into a white page | Over-exposure dissolve | Section change: from money cost to time cost |
| 20.86–25.50 | "But it's also the time cost that comes with the hiring, the training and the managing of those people." | A photoreal **pocket watch** centred on peach, with small sans text under it typing per word. Then glass **tag pills** pop around the watch: "the hiring" (23.0), "the training" (23.7), "the managing of those people" (24.4). | Tags slide out from the watch, one per spoken item, on the word | Time = watch. Each tag is one more drain on time, the same "stack up" logic as the cards. |
| 25.56–27.30 | "And that's why we created the Content OS." | Back on her, new tighter angle. **we created** (white). The white **Content OS bird logo** appears at 26.97 on "Content OS", with a light-sweep/bokeh flicker behind. | Logo pops with a glint, about 8 f | Product reveal = logo on the brand name. The angle change marks the turn to the solution. |
| 27.36–33.50 | "It's so you can get a full content team, purposely built for making high quality content for a fraction of the cost." | Lime: **content team**, **content**, **the cost**. White: **for making**. | Blur-pops | Lime returns for benefit words, tying back to the opening "content team" |
| 33.80–34.90 | "So if you want to learn more," | **learn more** (lime) | — | CTA setup |
| 34.94–37.27 | "comment content below and we'll show you how it works." | A **comment input box** (white, rounded) slides in and **types "content"**. A send button (orange-red circle) gets a **tap ripple** at 36.3. Small serif under it: "and we'll show you how it works." | The box slides in (about 6 f), typing per letter, button press + ripple | The CTA is *demonstrated*: the viewer sees exactly what to type and where |

---

## R4: "Is this coaching business actually worth something?" (Edit vs Raw VSL case study)

**Concept:** a portfolio post. The headline "A **VSL** that people *actually watch*. New *case study*." sits on top. The **Edit** plays in the upper card and the **Raw** footage in the lower card, in sync, so the viewer judges the *value of the editing*.

The edit's language:
- Dark-teal glass "world", with gradient blobs and a dot-grid texture.
- 3D emoji/memoji-style icons on rounded teal tiles.
- Mind-map / flow-diagram lines.
- White over-exposure flashes as section transitions.
- Captions: small white bold sans, sentence case, with a **teal highlight pill (#618A8D)** behind one keyword per line.

| Time | Words | On screen (Edit card) | Animation | Why |
|---|---|---|---|---|
| 0.00–2.30 | "If you run a coaching business, you are probably doing well." | Talking head. Caption "If you run a **coaching** business" with a teal pill behind "coaching". | Word fade-in; the pill wipes in on the keyword | Qualifies the audience in 1 s ("coaching" highlighted = "this is for you") |
| 2.10–2.60 | "doing well" → "High" | The picture **slides up and out** under a teal glass panel; a "Coaching business" pill appears with a curved line drawing down | Slide/push with blur, about 8 f | Section 1 starts: the "good news" diagram |
| 2.78–5.20 | "High margins, strong cash flow, freedom." | A **mind map** builds: "Coaching business" → 3 tiles appear on each word: **gauge (High margins)** 2.8, **cash/chart (Cash flow)** 4.0, **Statue-of-Liberty (Freedom)** 4.7 | Each tile pops (scale 0→110→100) on its word; the connecting line draws first | A list of 3 nouns = 3 icons. The tree structure says "these all come from the coaching business". |
| 5.16–6.40 | "But there's the uncomfortable question" | Holds on the diagram, then a **white flash** (6.45–6.65) | Over-exposure, about 6 f | The flash lands on "question": the mood turns, and the "good news" picture is burned away |
| 6.60–10.60 | "almost no one asks, is this business actually worth something?" | **Side angle** (a second camera), moody. Caption "Is this business actually worth **something?**" with a teal pill on "something". | Hard angle change after the flash | A new angle for the "real question". The keyword is the doubt word. |
| 10.66–13.20 | "And in this video, I'll break down how buyers look at coaching businesses," | Front angle, no graphics | — | Breathing room before the next list |
| 13.20–20.60 | "why most are very hard to sell and how adding info products or using coaching as a lead machine can completely change the valuation." | White/pink flash, then 3D **cards fly in and stack**: "SaaS" (with 2 memoji people breaking through the letters), "info products" (a phone emoji), "lead machine" (a funnel with business people) | Each card flies in from below with 3D tilt and overshoot, on its noun (16.4, 18.3) | Each business model is a "card": a deck of options. The characters break out of the type, so the words come alive. |
| 20.60–20.90 | (pause) | **White flash** | — | Section change: into the M&A explanation |
| 20.92–24.00 | "From an M&A perspective, coaching businesses sit in a strange place." | Front/side talking head | — | — |
| 24.04–30.30 | "They often generate great income, but buyers don't buy income. They buy transferable, durable cash flow that survive the founder leaving." | **Dark flow diagram**: a chart icon + "They often generate great income" → a curved arrow → a card icon + "but buyers don't buy income." → an arrow → a coin-pile icon + "They buy transferable, sustainable cash flows that survive." The **camera follows the arrows down**. | Arrow draws, then the text types per word, then the camera pans to the next node | The argument is a chain of logic, so it's drawn as a flowchart the viewer travels along |
| 30.30–30.70 | "So basically" | **White flash** | — | Punchline coming |
| 30.72–33.00 | "the complete opposite of a coaching business." | Talking head (punch-in) | — | The verdict is said to camera, face only |
| 33.00–33.60 | (pause) | Warm **peach flash** | — | — |
| 33.60–37.30 | "And this is also exactly where most of the coaching businesses [fail]." | A teal card with a memoji **founder team**. At 34.6 it **shatters into particles** that drift away; it ends on black. | Particle disintegration over about 1.5 s | "Founder leaving / businesses failing" made literal: the business *dissolves* when the people go. It ends on a cliffhanger, black. |

---

## R5: "Rewrite Saturday" (creator series announcement)

**Concept:** a creator announces a weekly series at a milestone. The edit alternates between a **dark cinematic talking head**, for intimacy, and **white paper pages**, which are bright, graphic and hit like a "slide". Every white page is a *new piece of information*: milestone, audience, problem, promise.

**Caption system:**
- Thin white carrier line plus a **big bold white keyword** (Montserrat/Gilroy ExtraBold), with a **red highlight bar (≈#C62B33)** that wipes in *behind* the keyword (left→right, about 4 f).
- Accent words in **cursive script** ("one thing", "for you", "series", "journey", "rewrite"), with a red underline swoosh.
- On white pages the keyword becomes **3D extruded red text** with a long soft shadow.

| Time | Words | On screen | Animation | Why |
|---|---|---|---|---|
| 0.00–1.30 | "If scripting is the one thing" | **If scripting** (bold white, a red swoosh under it), then "is the" and *one thing* (script) | Blur-in; the swoosh draws | The problem keyword first ("scripting") is the qualifier |
| 1.30–2.90 | "that's holding your content back," | "that holding your" / **content back,** with a red bar wiping in behind | Red bar wipe L→R, then the text sharpens | The red bar = "this is what's wrong" |
| 2.96–4.40 | "then this video is for you." | "then this" / **video** / "is for" *you* (script) | — | Personal promise in script = warm, human |
| 4.40–4.45 | (pause) | **Hard cut to a white paper page** | Contrast cut, no transition (dark → white) | Section change. The brightness jump itself is the transition. |
| 4.34–6.90 | "So as we are growing and crossed the 10K followers mark," | "So as we are" (small black), **growing &** (3D red-on-white), then a **graph-paper grid** with a huge 3D red **10K** + "cross / followers mark" | 3D text drops in with shadow; the grid fades in under 10K; a slight shine sweep | A milestone number = the hero object. Graph paper = "growth chart". |
| 7.00–9.40 | "this is the right time to start the Rewrite Saturday series" | Back on her. **to start**, then **Rewrite Saturday** (bold white) + *series* (red script) | Blur-in | The series name is the brand, so it gets the biggest type |
| 9.48–11.20 | "in its whole $15,000 journey." | "in its whole" / **$15,000** with a red bar / *journey* (script) | The red bar wipes in about 4 f *before* the number sharpens (10.3) | Number + red bar = proof/stakes |
| 11.78–13.00 | "This series is for people" | **people** | — | — |
| 13.07–15.00 | "who are founders, content creators," | White page: "who are" / **founders,** → **content creators** (3D red on white). The second **slides in from the right** while "founders" slides out left. | Horizontal list slide, about 8 f | The audience list is a carousel: one identity per slide, so each viewer "finds" theirs |
| 15.07–16.20 | "who are in the same phase of" | Dark talking head: **same phase of** | — | — |
| 16.20–18.00 | "scripting I was stuck in before." | White page: a **3D magnifier over a document** icon + **scripting** (red 3D) + "I was stuck in before." typed small | The icon drops in; the subtitle types per word | Scripting = document under a magnifier (scrutiny/struggle) |
| 18.00–25.90 | "Even if you have the idea… doesn't actually land the way you want. So every Saturday, I will take one script," | Dark talking head, keywords: **the idea,** / **want to say,** / **into words,** / **doesn't actually** / **you want.** / **Saturday,** (red bar) / **one script,** | One keyword per phrase | The long empathy passage stays on the face. Emotion isn't illustrated. |
| 26.00–28.30 | "rewrite in a simple way that actually works." | White page: *rewrite* (script) / "in a" / **simple way** (3D red bar) / "that actually works." | The script writes on, then the red bar wipe, then the subtitle types | The promise is presented as a clean "title card" (simple = white page) |
| 28.33–34.87 | "If you are stuck on any scripts, I have added all the details in the caption below. Don't forget to follow and share this reel…" | Dark talking head: **any scripts,** / **caption below.** / **follow** (red bar) / **reel** (red bar) / "with your friends and founders." | Red bar on the CTA verbs | The CTA words get the "important" colour so the action is unmissable |

---

## What this means for the "pricing dead zone" clip

The R1 caption system and the R1/R3 animation logic map one to one onto our script. Times are approximate v2 output times.

| Our line (v2 time) | Keyword (lime) | Visual (borrowed from) |
|---|---|---|
| 0:00 "I've sold over **$24 million**…" | **$24 MILLION** | Count-up number on the Stripe-style dashboard. The source already shows one, so promote it to a card (R3 profile-card count-up). |
| 0:03 "every **price point** known to man" | **PRICE POINT** | — |
| 0:06 "$27, $57, $197, $1,000, $75,000" | each number | **Price-tag cards building one per spoken number** (R3 role cards), about 0.3 s ahead of each number |
| 0:15 "…what I mean by the **pricing dead zone**" | **DEAD ZONE** | A blinds/slit transition into the section (R1 4.3 s) |
| 0:20 "your very good products… **aren't selling**" | **AREN'T SELLING** | **Red strike-through** across "SELLING" (R1 "Content is failing") |
| 0:28 "no matter how much **marketing / pitching / promotion**" | each verb | **Red error pills stacking** (R1 "what to say?" pills): ✖ marketing, ✖ pitching, ✖ promotion |
| 0:36 "anywhere from **$297**… right under **$1,000**" | **$297 – $1,000** | Ruler/HUD scale with the dead-zone band highlighted red (R2 ruler + R5 graph paper) |
| 0:45 "$197 and below is the **sweet spot**" | **SWEET SPOT** | The band below $197 lights lime on the same ruler |
| 0:49 "…an **impulse purchase**" | **IMPULSE PURCHASE** | A one-tap checkout button with a tap ripple (R3 comment-box CTA) |
| 0:53 "**$25 million** later… start by **pricing for volume**" | **PRICING FOR VOLUME** | Clean frame, all UI off (R1 "off your plate" relief), lime keyword close |

These colours apply if the client keeps R1 as the caption reference:
- **Lime #DCFB56** for keywords.
- **Red #E40025** for negatives only.
- **White** for carrier words.

---

## Files
- `transcripts-word-level.md`: every word of all five references, with start/end times.
- `frames/R*_NN.jpg`: 3 fps timestamped contact sheets of each reference (R1 = 3 sheets … R4 = 7 sheets).
- `frames/R1_strips_*.jpg`, `frames/transitions_*.jpg`: frame-by-frame (30 fps) strips across the key animations and transitions.
