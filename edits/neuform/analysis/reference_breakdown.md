# Reference breakdown: 5 app-launch videos (for the neuform launch)

Measured with `analyze_reference.py` (4 fps contact sheets, faster-whisper word timing, onset detection), then watched sheet by sheet; key transitions re-extracted at 12–30 fps (`analysis/zoom/`).

| Ref | What it is | Length · aspect · fps | Shots (detected) | Avg / median shot | VO | Rhythm source |
|---|---|---|---|---|---|---|
| **R1** | "Fitness AI" app showcase (agency portfolio piece) | 48.3 s · 9:16 · 30 | 8 hard cuts, but ~22 UI state changes inside one continuous phone shot | 6.0 / 4.3 s | none | Music: hits every **0.51 s (~117 BPM)**; UI changes land on hits |
| **R2** | "DeshiChain" fitness-mining app launch | 82.9 s · 16:9 · 30 | 21 (7 soft: morphs/dissolves) | 4.0 / 2.5 s | none (on-screen type carries the script) | Music; strong hits at 9.8, 17.4, 19.9, 30.0, 37.6, 40.1, 49.8, 57.8, 60.3, 70.0, 80.5 s |
| **R3** | "Abegg" help-request app explainer (shown inside an editor timeline: Hook · Intro · Use case + feature demo · Payoff · CTA) | 37.0 s · 16:10 · 30 | 2 hard cuts; the rest is continuous motion | — | 91 words, 147 wpm | VO first, music second |
| **R4** | "GenPage" short promo | 8.9 s · 16:9 · 30 | 2 | 4.5 s | none | Type rhythm |
| **R5** | "Teester" UGC-video SaaS explainer | 85.2 s · 16:9 · 25 | 8 (2 soft) | 10.7 / 7.4 s | 194 words, 137 wpm | VO; cuts land on words 8 out of 8 times |

**Why so few "cuts" for so many scenes?** All five are motion-graphics pieces where the camera *travels* instead of cutting: the phone tilts, a ring scales up into a screen, a card slides over another card. The cut detector only fires on real hard cuts, and the low counts are themselves the finding: **these videos feel premium because they almost never cut.** Each scene is found inside the last one.

---

## The concept in one paragraph (what all five do)
Every reference is a **Problem → Solution / Demo-led hybrid** (concept-analysis §7). R3 even shows the skeleton in its timeline: *Hook → Intro → Use case + Feature demo → Payoff → CTA*. **The problem** is named in the first 10–15 % (R3: "what if getting help was as seamless as talking", R5: "customers trust other customers"), or it is implied by the category (R1 and R2 jump straight to the product and let the UI make the promise). **The promise** is always the same feeling: *it's effortless, and it's yours*. **The core visual metaphor** is one object that keeps transforming: R2's coin → ring → app ring → runner icon → progress ring; R1's single phone that never leaves the frame; R5's dots-and-lines that become a play button and later a chart line. **Who it speaks to:** someone who already wants the outcome (fitness, sales, help) and is tired of friction.

## Structure (R2 is the closest fitness-app match; R1 is the best UI-motion match)

### R2 (DeshiChain, 82.9 s)
| Act | Time | Role | What happens | Emotion (1–5) |
|---|---|---|---|---|
| 1 | 0.0–7.1 | Hook / brand intro | "Welcome to DeshiChain" → phone spins in → logo coin flips in 3D → coin dissolves into a dot → the dot draws the logo | 3 |
| 2 | 7.1–10.4 | Reveal | The logo ring zooms out and becomes the app's home-screen ring (T4 reversed) | 4 |
| 3 | 10.4–16.0 | Thesis | "Introducing world's First / Fitness mining / Turn every step into Crypto" (kinetic type) | 4 |
| 4 | 16.0–25.2 | Real-world bridge | A hand holds the phone → framed photo cards stack → a full-bleed runner → match to a green silhouette "Every step counts / earns" → the silhouette sits in a ring that fills like liquid while steps and km count up | 5 |
| 5 | 25.2–79.0 | Features (8) | Wallet → teams/leaderboard → create team → QR send → group mining → chat → daily streak → spin wheel → KYC → congratulations. Every feature = type card + one phone move | 4 → 3 (long; the energy sags after ~60 s) |
| 6 | 79.0–82.9 | CTA | White flash "Download now!" → "Start mining anytime, anywhere" → store icons pop in | 4 |

### R1 (Fitness AI, 48.3 s)
| Act | Time | Role | What happens | Emotion |
|---|---|---|---|---|
| 1 | 0.0–0.8 | Hook | A tilted wall of ~12 phone screens (the whole app at once) whips past: the "scale" shot | 4 |
| 2 | 0.8–4.9 | Home | One phone settles; "DON'T GIVE UP" header types on; the "Just like your last workout" card fills in; tap ripple on the nav | 3 |
| 3 | 4.9–14.2 | Navigation tour | Leaderboard (podium avatars pop) → Training (hero card wipes in) → scroll → workout detail → "Lets Go" tap | 3→4 |
| 4 | 14.2–36.1 | The workout itself | Exercise video + a big countdown 00:20 → 00:00; a purple fill rises behind the timer as time runs out; exercise swaps at 00:00 with a squash-and-stretch on the timer panel | 4 (steady, hypnotic) |
| 5 | 36.1–39.6 | Climax | "Round 2 · Ready to go.." → 3 · 2 · 1 roll like a slot machine → "Go!" → the phone tilts away and falls out of frame | 5 |
| 6 | 39.6–48.3 | Lock-up | Black → a 1-px white square grows → it becomes a frame → the logo is built from triangles (yellow fill flickers green/yellow on the beat) → the wordmark types on → a cursor bracket → the URL is typed | 3 |

### R3 (Abegg, 37.0 s): the clearest VO structure
0.0–3.2 Hook question ("What if getting help was as seamless as talking") → 3.2–6.3 Intro (logo + a marquee of "problem" chips: "all your problems" → a "Solution" pill with a pointing hand) → 6.3–25.7 two real use-case stories, each with the phone UI overlaid on footage → 25.7–31.7 Payoff (3-2-1 countdown ring "within seconds", a "granted" notification, privacy chips, a grid of happy faces "free for everyone") → 31.7–37.0 CTA (the logo assembles from pieces → a full green flood).

### R4 (GenPage, 8.9 s): the minimum viable promo
App icon pops → people cards fan out behind it (social proof) → hard cut to a dark gradient → "Make it **personal**" → the keyword swaps to "**work**" → a line icon draws the logo → "Try it free today". Two scenes, one word swap, one CTA.

### R5 (Teester, 85.2 s): VO-led explainer
Podium of products → a phone rises from below the frame (T5 pull-out) → floating review chips → "Honest recommendations are **everything**" → a dotted line flies in and becomes a play button → orbiting avatars → laptop UI → "Why?" → typed search → a product page → "+68 % in conversion" line chart → TRANSPARENCY / CONFIDENCE / ENGAGEMENT (huge type, with the product passing behind the letters) → orbit → editing pipeline → auto-broadcast → analytics dashboard → a video-wall mosaic "at scale" → the logo writes on → URL.

## Emotional curve and pace curve
- **R2:** pace per 5 s = `2 4 0 2 2 2 0 2 2 0 0 0 0 1 1 2 1`. Fast in the first 10 s (brand + reveal), steady through the real-world bridge (peak emotion 16–25 s: the only human footage), then it slows to almost no hard cuts from 50 to 70 s, carried only by phone moves. **Lesson:** the energy dips where eight features get equal weight. Keep the feature run short.
- **R1:** pace = `3 1 1 0 0 0 0 3 0 0`: two bursts (the opening whip and the Round 2 → logo ending) around a 22-second hypnotic hold on the countdown. The hold works because something changes on *every* beat (the number ticks, the fill rises).
- **R3:** a calm VO pace, with tension peaking at the "3-2-1" countdown (25.9–27.0 s) and releasing on "granted" (28.9 s).
- **R5:** cuts on words 8/8, so the VO is king; the visual tempo rises from 70 s into the video-wall mosaic ("at scale").

## Rhythm source
R1 and R2 are cut **to the music** (R1: UI state changes land on hits 0.51 s apart; R2: 7 of 21 cuts sit on audio hits, and every big transition sits on a strong hit: 9.8 s ring → app, 17.4 s cards, 19.9 s runner, 30.0 s, 37.6 s ribbon, 40.1 s sparkle, 80.5 s CTA). R3 and R5 are cut **to the VO** (R5: 8/8 cuts start on a word). **For neuform we do both:** the VO sets the beats, and the hard moves land on bar lines.

## The product-reveal moment
- R2 @ 7.1 s: the 3D coin dissolves into a dot (5.3 s) → the dot draws the "D" (6.3–7.0 s) → a ring flashes in over-scaled (7.27 s) and settles → **the ring becomes the app's mining ring** (8.0–8.5 s). The logo IS the UI's hero element. That is a rung-6 move.
- R1 @ 39.6 s: the product has been shown the whole time; the *brand* reveal is a black frame + a growing white square, i.e. a breath of nothing before the mark.
- R3 @ 3.0 s: the logo is drawn by a green arc that has been orbiting the problem faces.
- R4 @ 6.0 s: a rounded-square outline (= the app icon from scene 1) multiplies into the logo mark.

## What they leave out
No pricing anywhere. No settings screens (R2 shows the profile menu for 2 s only, to reach KYC). No onboarding forms. R1 shows **zero** text claims and lets the UI sell. R2 never explains *how* steps become crypto, only that they do. **Restraint = one promise per beat.**

---

## Shot by shot

### R1: "Fitness AI" (9:16, music only)
| # | in–out | Sound | What we see | Role | Animation / motion (spec) | Why this visual | Why here (trigger) | Viewer connection | Transition out | **Principle to reuse** |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.00–0.57 | music downbeat | A tilted grid of ~12 phones showing every screen of the app | Hook / scale | The whole grid slides diagonally up-left ~60 px/f with motion blur, then a second layer slides faster (parallax) | Says "this is a complete product" before any detail | Frame 1: no build-up, it starts mid-motion | Instant "this is polished and big" | T3 whip (diagonal) into black, cut at peak blur (0.77 s) | **Open mid-motion on the whole system, then zoom into one screen.** |
| 2 | 0.57–4.93 | 1st hit 0.83 s | One phone falls in from top-right, rotating ~25° → 0°; the screen is black, then "DON'T / GIVE" fades in, "UP" pops, a search bar and a challenge card wipe up | Home / thesis | Device: ease-out-expo over ~18 f, a slight overshoot on settle. Text: staggered per line, 3–4 f apart | The motivational header is the brand's promise, written *in the UI*, not as a caption | Lands on the first music hit | "This app is talking to me" | T11 tap: a green ring pulses on the 2nd nav icon (2.77 s), and the screen content swaps | **The promise lives inside the UI header: no separate title card needed.** |
| 3 | 3.00–4.93 | — | Leaderboard: the purple header card scales up from a small floating card; podium avatars pop 1-2-3; list rows slide up from below with a stagger | Feature: competition | The card scales 40 % → 100 % (out-quint); the list rows are staggered at ~2 f per row | Shows community/competition with zero words | Follows the tap | Status, "I could be on that podium" | T11 tap on the "Training" icon (4.50 s) | **Every tab change is triggered by a visible tap (cause → effect).** |
| 4 | 4.93–9.90 | hit 4.9 | Training tab: "TRAINING" types in; the hero card's colour block wipes in diagonally, then the athlete photo lands on it; the camera slowly re-tilts | Feature: workouts | The colour wipe comes BEFORE the photo (2 layers, 6 f apart); the whole phone drifts and rotates ±8° continuously | The diagonal wipe echoes the brand's diagonal shapes (the logo is diagonal) | On the beat after the tap | Energy, "strong and big chest" aspiration | Scroll: the content slides up 1 screen, then a tap on Play (9.77 s) and a black flash (10.0 s) | **Build colour before content: the accent block wipes first, the photo lands second.** |
| 5 | 9.90–14.20 | — | Workout detail: rounds list; it scrolls down 3 rounds, then back up; a tap on "Lets Go" | Demo | A smooth scroll with eased deceleration (no linear scroll); the bright-lime CTA stays fixed | Shows depth (4 rounds, many moves) without explaining | — | "It's planned for me" | T11 tap on "Lets Go" → black flash (14.27 s) | **Scroll fast past detail, but keep the single CTA fixed and bright.** |
| 6 | 14.20–36.13 | steady hits every 0.51 s from 18.1 s | Exercise player: a looping model video + a giant timer 00:20 → 00:00; a purple fill rises from the bottom of the timer panel as time runs out; at 00:00 the video fades, the panel squashes (trapezoid) and the next exercise loads at 00:30 / 00:40 | Demo: the core loop | The numbers tick once per second (on every 2nd music hit); the fill height = elapsed time; the panel distorts with a squash-and-stretch on the swap; the phone keeps a slow, constant drift | The *time* visual makes the viewer feel the workout's intensity: you count down with it | It is the longest hold of the video because it is the core experience | "I'm doing it with her": participation | Exercise → exercise via fade + panel squash (×2) | **Make the core loop tick on the beat; let a fill/progress shape show time passing.** |
| 7 | 36.13–39.27 | hit 36.4 | Full-screen purple card "Round 2 · Ready to go.." → the dark panel below rolls 3 → 2 → 1 → "Go!" (slot-machine vertical roll) → the phone pulls back | Climax | Each number rolls up with motion blur in ~6 f, one per ~0.5 s (on the beat); the phone scales 115 % → 90 % | The countdown = anticipation, the peak before the end | Right after the loop: the energy needs a lift before the logo | Adrenaline, "let's go" | **The phone tilts and falls off frame bottom-left (39.3–39.5 s)** → black | **Count down on the beat into the climax; exit by moving the device off frame, not by fading.** |
| 8 | 39.63–48.30 | hits 40.0, 41.5, 43.5 | Black → a 1-px square grows to ~90 px → it becomes a hollow frame → it vanishes → two white diagonal bars → a yellow triangle flies in and lands → the logo flickers yellow/green twice → the logo shrinks, "muse" (yellow) "mind" (white) types on → a cursor bracket wipes it away → "www.musemind.agency" is typed | Brand lock-up | Square: scale 0 → 1 with out-expo; pieces: each lands on a beat; flicker: 2 colour swaps on 2 beats; type: per-letter write-on, 1 letter per frame | A logo built from primitives = "we construct things precisely" | After the "Go!" climax: a quiet breath | Trust, craft | — (end, URL held 1.3 s) | **Build the mark from simple shapes on the beat, then write the URL like a cursor.** |

### R2: "DeshiChain" (16:9, music only)
| # | in–out | What we see | Role | Animation / motion (spec) | Why this visual | Why here | Viewer connection | Transition out | **Principle to reuse** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.00–1.83 | Dark stage, a lime glow blob breathing at the bottom; "Welcome to **DeshiChain**" rises word by word (brand name in lime) | Hook / brand | Words rise ~20 px + fade, ~6 f stagger; the glow drifts constantly | A living background says "energy" without footage | Opening | Curiosity | Hard cut to a phone edge-on (2.0 s) | **A slowly drifting accent glow keeps a dark stage alive between scenes.** |
| 2 | 1.83–5.10 | The phone spins from edge-on to face-on (login screen); then the camera tilts up into the logo coin, which flips in 3D with sparkle particles | Product intro | Y-rotation 90° → 0° (out-quint, ~12 f); the camera tilts up (T13-like); the coin flips twice with particles bursting on each flip | The coin = "crypto", the phone = "app": two ideas in 3 s | Right after the welcome | "It's real and it's money" | **Soft:** the coin shrinks to a glowing dot (5.27 s) | **Shrink the hero object to a single point, then rebuild from that point.** |
| 3 | 5.10–7.10 | The dot drifts, then draws the "D" stroke by stroke (white) | Logo build | Path tracing (stroke-dashoffset) ~20 f | The dot → letter makes the logo feel *born*, not placed | Between the coin and the app | Precision | **T7 morph:** a lime ring flashes in oversized (7.27 s) around the D and shrinks to fit | **Draw the mark from a single dot (line tracing).** |
| 4 | 7.10–9.27 | The ring + D shrink and **become the mining ring on the app home screen**; the phone appears around it and pulls back | REVEAL (rung 6) | Ring: scale 300 % → 100 % (out-expo); the phone UI fades in around it at ~8.0 s; a pull-back to a full phone (T5) | The logo is literally the UI's centre: brand = product | Music hit 9.8 s lands as the phone settles | "Oh, that's what it does" | Soft dissolve, the phone tilts 3D | **The logo shape should become the app's hero UI element (T7 → T5).** |
| 5 | 10.4–15.9 | "Introducing **world's First** / **Fitness** mining / Turn every step into **Crypto**" | Thesis | Blur-to-sharp (20 px → 0 blur, 8 f); the last line sits in a dark glass pill with a lime under-glow that slides in; the text then scrolls left out of frame | Type-only beats let the viewer *read the claim* without competing UI | After the reveal: name what we just saw | Ambition | The text slides left (T3-ish) → hard cut to a hand holding the phone (16.0 s) | **After the reveal, one clean type beat that states the category claim.** |
| 6 | 16.0–19.8 | A real hand holds the phone (warm park light); the shot shrinks into a rounded card; a second card (a man checking his phone) slides over it; a third (him running) slides over that | Real-world bridge | Card stack: each card enters from the right, 15 f, with soft shadows; the cards overlap like a deck | Moving from UI to real life *inside cards* keeps the clean motion-graphics world | Music hit 17.4 s on card 2 | "That's me, on my morning run" | **Soft:** the last card scales to full-bleed (19.8–20.0 s) | **Real footage enters as framed cards, and only one goes full-bleed.** |
| 7 | 19.8–21.0 | Full-bleed slow-motion runner at sunrise | Aspiration | A slow tracking shot | The one emotional, human beat of the video | Strong hit 19.9 s | Desire | **T1/T2 match:** the runner's pose is matched by a white silhouette in the same position and stride (21.0 s) | **Match the real runner to a graphic silhouette in the same pose.** |
| 8 | 21.0–25.1 | Silhouette turns lime; "Every step **counts**" → "Every step **earns**"; it sits inside a ring that fills with liquid while "Steps 0 → 40" and "Distance 0 → 7 km" count up | Proof of mechanism | Word swap (counts → earns) on the beat; liquid fill rising; count-up numbers; the ring wipes in as a sweeping arc | Turns an abstract mechanism (steps → value) into a visible fill | Right after the human shot | "My running fills this up" | Hard cut: the phone spins in edge-on (25.3 s) | **Show the mechanism as a container filling while numbers count up.** |
| 9 | 25.1–28.7 | A phone spins to face-on; "Your Crypto mining **wallet**" / "In" / "**One clean app**" | Feature 1 (title) | Spin in; the text shrinks and one word ("In") holds alone for 0.5 s | The single-word hold creates suspense before "One clean app" | — | Simplicity | Hard cut on a hit, the phone rises from the bottom | **Hold one tiny word for 1 beat to create suspense before the key phrase.** |
| 10 | 28.7–35.8 | Wallet screen scrolls; 3D coins float behind the phone (depth); then the team badges (MiniMaster, CryptoKing, Astronaut) pop out *of* the screen and fly back in | Features 2–3 | Coins at 3 depths moving at different speeds (parallax); badges scale out of the UI, 3-pop stagger | UI elements break the screen plane: premium 3D depth | Hit 30.0 s | Gamified pride | Phone scrolls → **white flash + lime swoosh ribbon** (35.8–36.8 s) | **Lift the key UI element out of the screen, then put it back.** |
| 11 | 35.8–40.5 | On white: a lime ribbon wraps around a 3D phone (Create Team) → back to the dark stage, a tap on Next → QR screen, the camera dollies with a shallow depth of field | Feature 4 | Ribbon = a 3D swoosh path; DOF blur on the near edge | A colour flash resets the eye mid-video (T8) | Hit 37.6 s | Freshness | **Soft:** the phone → a lime 4-point sparkle star (40.5 s) that spins and shrinks to a line | **Use one accent "flash" moment mid-video to reset attention (T8).** |
| 12 | 40.5–42.9 | Sparkle → "Join group **mining and earn** together" | Feature title | The star spins on its Y axis and its glow stays behind the text | — | Hit 40.1 s | Belonging | The text slides left, a hard cut to a close-up of the member list | — |
| 13 | 42.9–48.2 | Close-up → pull-back to 3 phones side by side (team / leaderboard / chat) → the middle phone pushes in (chat) | Features 5–6 | T5 pull-out, then T4 push-in | 3 phones = "a whole system" | — | Social | Hard cut to type | **Close-up → 3-up pull-out = scale; push back into one = focus.** |
| 14 | 48.2–50.7 | "Your **luck** / is just one **spin** away!" | Feature title | Sparkle particles around "Your luck"; the word scale pops | — | Hit 49.8 s | Excitement | The camera tilts down onto a phone lying flat (51 s) | — |
| 15 | 50.7–64.0 | Phone in extreme perspective (lying flat, a low-angle camera rising up to it) → daily streak → games → spin wheel lifts out of the screen and spins → back into the phone | Features 7–8 | A big camera move (low → frontal over 2 s, in-out-quint); the wheel scales out | The perspective move = the "reveal" of a new world | Hit 57.8 s on the wheel | Play | Hard cut to type | — |
| 16 | 64.0–67.0 | "Complete your **KYC**- Secured & verified" → a lime light-arc sweeps across → "Your crypto **mining journey**" | Feature title | T10 light sweep (an arc of light crossing the frame) | — | — | Trust | Hard cut: extreme close-up of the Leaderboard header (67.0 s), pull-back to 3 phones | **A light arc sweeping across = a premium wipe that needs no cut.** |
| 17 | 67.0–79.0 | 3-up → a profile phone rises from the bottom → a tap on KYC → 2 phones floating in 3D (verify email / face scan) → "Congratulations" with a rack focus | Features 9–10 + payoff | Rack focus (DOF) on the success screen | Success state = payoff | Hit 70.0 s | Relief | White flash → "Download now!" (79.0 s) | **End the features on a success state ("Congratulations") before the CTA.** |
| 18 | 79.0–82.9 | White "Download now!" → dark "Start **mining** anytime, anywhere" → white with store icons popping in 1-2-3 | CTA | Icons pop with overshoot, ~4 f apart | Store icons = the next step, made obvious | Strong hit 80.5 s | Action | end | **CTA = one verb + store badges popping on the beat.** |

### R3: "Abegg" (VO-led; whisper heard "a bag")
| # | in–out | Words | What we see | Role | Motion | Why / trigger | **Principle** |
|---|---|---|---|---|---|---|---|
| 1 | 0.00–1.20 | "what if getting help" | Black-on-white type "What if" types on; a phone rises from the bottom with a green under-glow | Hook | Type-on per letter; the phone pushes up (T5) | A question hooks without a claim; the phone appears on "help" | **Open on a question; the product rises in on the keyword.** |
| 2 | 1.20–2.70 | "was as seamless as talking" | A cluster of ~16 face bubbles orbit around the "seamless as [chat icon]" type | Problem / promise | Faces scale in with a stagger and orbit slowly; the cluster rotates | Faces = "people like you" (relatable) | **A crowd of real faces = "this is for everyone like you".** |
| 3 | 2.70–3.70 | "meet Abegg" | A green arc sweeps (comet tail) → the logo dot → the wordmark types on | Reveal | Arc tracing, then a write-on | Logo on "meet" | **The brand name lands exactly on "meet".** |
| 4 | 3.70–5.20 | "where all your problems" | 3 rows of dark "problem" pills (Tuition, Rent, Wedding gown…) scroll in a marquee in alternating directions | Problem montage | Marquee rows at different speeds; it enters with motion blur | The *quantity* of problems = overload | **Show "all your problems" as a marquee of pills: overload with no footage.** |
| 5 | 5.20–6.30 | "get solved" | The pills collapse into one line → a "Solution" pill; a hand points at it; letterbox bars close in | Turn | Collapse (many → one), letterbox = a cinematic "moment" | The collapse IS the solution | **Many → one collapse on the word "solved".** |
| 6 | 6.30–13.0 | user story 1 | A woman on a sofa (footage in a rounded card) with the app UI overlaid bottom-left; the request is typed | Use case | The UI card overlaps the footage edge (depth) | Real story = proof | **UI overlaid on real-life footage, the UI overlapping the frame edge.** |
| 7 | 13.0–25.7 | user story 2 | Colour-blur swipe → a woman stranded on the street | Use case 2 | A whip-blur colour transition (T3) | Second story = it works for anyone | — |
| 8 | 25.7–27.2 | "and within seconds" | A white countdown ring 3 → 2 → 1, then the 1 turns red with a pulse | Payoff | The ring arc depletes, a red pulse on "seconds" | Time made visible | **Count down on "within seconds".** |
| 9 | 27.2–29.2 | "your request is granted" | Split: both women smiling, with "granted" notification chips | Payoff | Chips slide in | Before → after of the same people | **Show the same person after: smiling.** |
| 10 | 29.2–30.7 | "highly confidential" | Anonymous "User*****" chips with coloured status dots float in | Trust | Drift + parallax | Privacy shown, not told | — |
| 11 | 30.7–31.7 | "free for everyone" | A grid; one cell holds a photo, which grows | Payoff | Grid cell scale | — | — |
| 12 | 31.7–37.0 | "Abegg" | Logo pieces assemble (bag + smile) → a green flood fills the frame (T8), logo held 2.7 s | CTA | Morph + colour flood | — | **End on the logo in a full-frame brand-colour flood.** |

### R4: "GenPage" (8.9 s)
| # | in–out | What | Motion | Why | **Principle** |
|---|---|---|---|---|---|
| 1 | 0.00–3.30 | App icon rises with a bounce; 4 profile cards fan out from behind it; floating handshake emoji tiles (blurred = depth) | Icon: 0 → 104 → 100 %; the cards fan with a rotation stagger | Icon = product, people = who it's for | **Fan people out from behind the product icon.** |
| 2 | 3.30–8.93 | Dark gradient: "Make it **personal**" → "personal" letters scatter and "**work**" assembles → the icon outline multiplies into the logo → "Try it free today" | Per-letter scatter/assemble ~10 f | Word swap = 2 benefits in 1 sentence | **Word-swap the keyword on the beat (same sentence, new benefit).** |

### R5: "Teester" (VO-led)
| # | in–out | Words | What we see | Motion | **Principle** |
|---|---|---|---|---|---|
| 1 | 0.0–3.2 | "At Teaster, we know video is key…" | Product podium (headphones, shoe, bottle) | Slow push-in | Open on the *customer's* world |
| 2 | 3.2–5.6 | "…customers trust" | A phone rises from the bottom until the podium is *inside* its screen | T5 pull-out | **The previous scene ends up inside the device.** |
| 3 | 5.6–10.8 | "trust other customers" | The phone tilts 3D; review chips with stars fly out around it | Chips stagger in ~4 f apart, a gentle float | **Social proof as chips orbiting the device.** |
| 4 | 10.8–13.5 | "Honest recommendations are **everything**" | The chips fly off; type rises; "everything" bold | Masked rise | **Bold only the last keyword.** |
| 5 | 13.5–17.5 | "we built a platform…" | A dotted curve line with nodes flies in, then becomes a play button with orbiting nodes | T7 line → icon | **A line that travels becomes the product's icon.** |
| 6 | 17.5–22.5 | "trusted, authentic, engaging videos" | A face fills the play button → a laptop UI | Circle mask → device | Mask the human into the product shape |
| 7 | 22.5–25.7 | "Why?" | "Why?" alone; a search bar types "Headphones" | Typewriter | **A one-word question card = a pacing breath.** |
| 8 | 25.7–30.4 | "shops that feature…" | Store page → a UGC video appears on the product page | UI demo | — |
| 9 | 30.4–35.0 | "68 percent in conversion" | A blue gradient with a rising line chart "+68 % in conversion" | A line draws left → right | **Proof = one number + one line drawing.** |
| 10 | 35.0–40.5 | "transparency, confidence, engagement" | Huge words, each with the product passing behind/through the letters | T9 type mask | **Value words as giant type with the product inside.** |
| 11 | 40.5–51.2 | "find the right customers… step-by-step" | Orbit of avatars around the product → a wavy line → an isometric phone with steps | Orbit + line | — |
| 12 | 51.2–66.0 | "drop in raw videos… auto-broadcast" | Phone recording → editing timeline → laptop → "It's that simple." → channel UI | T4/T5 between devices | **"It's that simple." as a quiet type beat after a busy demo.** |
| 13 | 66.0–71.5 | "track ROI with full analytics" | Dashboard, charts animate | Line draw | — |
| 14 | 71.5–76.3 | "at scale" | A video-wall mosaic of dozens of tiles scrolling | Mosaic = scale | **End the features on a mosaic = "at scale".** |
| 15 | 76.3–85.2 | "That's Teester… teester.com" | A laptop shows the logo writing on; zoom into the screen → logo + URL on white, held ~6 s | T4 zoom into the screen | **The final zoom goes *into* the device's screen to reach the end card.** |

---

## Transcripts, word by word (annotated)

**R3** (`ref3/words.json`; "a bag" = Abegg). **[CUT]** = a scene change, **bold** = stressed keyword, (hit) = music hit
`0.00` What `0.30` if `0.50` getting `0.72` **help** [phone rises] `1.14` was `1.36` as `1.54` **seamless** [face cluster] `1.92` as `2.26` **talking** — `2.64` **meet** [logo arc] `3.22` Abegg — `3.84` where [marquee] `4.14` **all** `4.46` your `4.66` **problems** `5.20` get `5.50` **solved** [collapse → Solution pill] — `6.14` please [CUT story 1] … `13.18` hi [CUT story 2] … `25.74` and `26.26` within [3-2-1 ring] `26.56` **seconds** (red pulse) `27.12` your [CUT split] `27.62` request `28.18` is `28.44` **granted** — `28.88` highly [CUT chips] `29.50` **confidential** — `30.34` **free** [CUT grid] `30.92` for `31.16` **everyone** — `31.68` Abegg [logo build] (hit) [CUT 34.17 green flood]

**R5** (`ref5/words.json`, "Teaster" = Teester): every cut starts on a word. Key ones: "marketing." `3.04` → phone rises · "honest **recommendations** are **everything**" `10.42–12.16` (type beat) · "**Why?**" `22.90` (type beat) · "**68** percent" `30.34` (chart) · "**transparency**" `35.42` [CUT T9] · "It's that **simple**" `60.24` (type beat) · "at **scale**" `75.62` (mosaic) · "That's Teester" `76.80` (logo).

R1, R2 and R4 have no VO: the script is on screen (listed in the shot tables above).

---

## What they show vs what they leave out
| Shown | Left out |
|---|---|
| The core loop in real time (R1 countdown, R2 steps → ring) | How the tech works (AI, blockchain) |
| Status/community (leaderboards, teams, badges) | Pricing, plans, subscriptions |
| One real human moment (R2 runner, R3 stories) | Long testimonials |
| Success state (Congratulations / "granted") | Settings, onboarding forms, permissions |
| Store badges / URL | Feature lists in bullet form |

## The 8 principles we will transfer to neuform
1. **One device is the protagonist and never really leaves.** The camera tilts, drifts and pushes; the UI changes *inside* it (R1, R2). Cuts happen only on music hits.
2. **The logo is born from a primitive and becomes the app's hero UI element** (R2 dot → D → ring → mining ring; R1 square → mark). This is our hero transition.
3. **The core loop ticks on the beat**: a countdown or counter that changes every beat, plus a fill that rises with elapsed time (R1 timer fill, R2 liquid ring).
4. **Many → one collapse on the word "solved"** (R3 pills → Solution; R5 chips → line). This is how the problem becomes the product.
5. **Real life enters inside framed cards, and only one goes full-bleed; then the human is matched to a graphic silhouette in the same pose** (R2 16–22 s).
6. **Type-only breath beats between UI beats**: one sentence, the keyword in the accent, blur-to-sharp or word-swap (R2, R4 "Make it personal → work", R5 "Why?", "It's that simple.").
7. **Lift one UI element out of the screen plane, then put it back** (R2 badges, wheel; R5 review chips) = premium depth without real 3D footage.
8. **Climax countdown 3-2-1-Go on the beat → the device exits physically → black breath → mark built on the beat → URL typed** (R1 ending), then hold the end card 2–3 s (R3, R5).

## What the references have in common
- Dark, near-black stage + **one** saturated accent (R1 lime + purple, R2 lime, R3 green, R4 blue-violet, R5 blue). Light scenes appear only as a reset flash (R2 white flash, R5 white product scenes).
- Device-first, people-second: humans appear in at most 10 % of the runtime, always as the emotional peak.
- Every scene change has a link: a tap (R1), a ring (R2), a line (R5), an arc (R3), a word (R4).
- Easing everywhere is out-expo / out-quint on entry, with tiny overshoots only on small pop elements (icons, avatars, badges).
