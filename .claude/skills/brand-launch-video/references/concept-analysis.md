# Concept analysis: decoding WHY a launch video works

Describing what is on screen is not enough. For every shot, the breakdown must answer **why this, why here, why now, and why this way**. This file is the question bank and the vocabulary for that.

## 1. The five questions for every shot
Answer all five in the breakdown table. One short sentence each. Point to evidence: a timestamp, a word or a frame.

| # | Question | What you are looking for |
|---|---|---|
| 1 | **What does the viewer see and hear?** | Subject, framing, text on screen, the exact words, music/SFX at that moment |
| 2 | **What job does the shot do in the story?** | One role from §3 (hook, problem, agitation, reveal, demo, proof, payoff, CTA…) |
| 3 | **Why this visual / animation?** | What the motion *means* (§4). Ask "what idea would be lost if this were a static frame?" |
| 4 | **Why at this exact moment?** | What triggers it: a word, a music hit, the end of a sentence, a silence, the previous shot's motion. Use `shots.json` (`cut_on_word`, `cut_on_audio_hit`) and the waveform |
| 5 | **How does it connect to the person watching?** | The feeling or recognition it produces: "that's my messy inbox", relief, curiosity, status, trust |

## 2. The whole-video questions (answer once, at the top of the breakdown)
- **The one problem.** In one sentence, what pain does the product remove? Who has it? Quote the line where the video says it (or note that it is shown and never said).
- **The one promise.** What does life look like after the product? Find the "after" frame.
- **The core visual metaphor.** Most great launches pick one idea and repeat it (chaos → order, heavy → light, many tools → one, slow → instant, locked → open). Name it and list every shot that uses it.
- **The emotional curve.** Plot tension over time: where does it drop (problem), where is the lowest point, where does the reveal lift it, where does it peak? Mark these timestamps.
- **The pace curve.** From `summary.json → pace_per_5s`: where the edit speeds up and slows down, and why (speed = energy/excitement, slowness = weight/premium/emotion).
- **The rhythm source.** Is the edit cut to the VO, to the music, or both? Count from `summary.json`: `cuts_on_words` vs `cuts_on_audio_hits`.
- **The product-reveal moment.** The exact frame the product or logo first appears, what precedes it (usually a build-up and a breath of silence or a riser), and how long the reveal holds.
- **What they left out.** The features, prices or specs they did NOT show. Restraint is a decision too.

## 3. Story roles (the job of a shot)
| Role | What it does | Typical visual language |
|---|---|---|
| **Hook** | Stop the scroll in 0–2 s | A bold claim in type, an impossible image, a question, motion that starts mid-action |
| **Problem** | Name the pain so the viewer thinks "that's me" | Real-life B-roll of the struggle, cluttered UI, too many tabs, a red error state, a slow progress bar |
| **Agitation** | Make the pain feel bigger or more frequent | Rapid repetition montage, a stack that keeps growing, a clock ticking, numbers rising |
| **Turn / breath** | Reset attention before the answer | A cut to black, silence, a single word, a slow push into darkness, a music drop |
| **Reveal** | Introduce the product as the answer | Logo or device reveal, light sweep, a pull-back, the clutter collapsing into one clean object |
| **Demo / feature** | Show one feature solving one part of the problem | UI close-ups with cursor actions, macro product shots, before→after split, a feature name in type |
| **Proof** | Make it believable | Numbers count-up, customer logos, quotes, speed comparisons, real people using it |
| **Payoff / aspiration** | Show the "after" life | Calm, open framing, people smiling, wide shots, warmer colour, slower cuts |
| **Brand lock-up / CTA** | Leave the name and the next step | Logo resolve, tagline, URL / "available today", end-card hold 1.5–3 s |

## 4. Animation intent vocabulary (what a motion MEANS)
Use these phrases when you explain "why this animation". Every motion is a sentence in visual language.

| Motion | What it communicates | When launches use it |
|---|---|---|
| Elements **flying in and stacking** | Accumulation, overload, "it keeps piling up" | Problem/agitation (notifications, tabs, tasks) |
| Many things **collapsing / snapping into one** | Simplification, consolidation, "all in one" | The reveal right after a clutter montage |
| **Slow push-in** | Importance, intimacy, "pay attention to this" | Product hero, emotional lines |
| **Pull-back / reveal wide** | Context, scale, "this is bigger than you thought" | Ecosystem or "works everywhere" beats |
| **Snap zoom / punch-in** | Emphasis, surprise, the keyword | Feature names, numbers |
| **Speed ramp** (fast → slow) | Power, then admiration: "look at this moment" | Product in motion, a key interaction |
| **Masked type reveal** (rising from a line) | Precision, confidence, premium | Taglines, feature names |
| **Typewriter / cursor typing** | Human input, "you just ask it" | AI/chat/search products |
| **Count-up numbers** | Measurable proof, momentum | Stats, speed, savings |
| **Line drawing / path tracing** | Connection, flow, "it links everything" | Integrations, workflows, data |
| **Morph / shape-shift** | Transformation, "it becomes…" | Before→after, the product adapting |
| **Light sweep / glint** | Quality, newness, polish | Hardware, logo reveals |
| **Weightless float / slow rotation** | Lightness, effortless, calm | Payoff, premium product hero |
| **Shake / glitch / red flash** | Error, stress, something broken | The problem section only |
| **Smooth ease-in-out on UI** | Reliability, "it just works" | Demos |
| **Hard cut on the beat** | Energy, confidence, rhythm | Montages, feature lists |
| **Hold with no motion** | Weight, a statement, letting it land | The thesis line, the logo |

## 5. Why B-roll is there (B-roll functions)
Classify every B-roll shot with one of these and say which word or idea it serves.
- **Literal**: shows exactly what is said ("your inbox" → an inbox).
- **Relatable situation**: the viewer's own life (a late night at the laptop, a chaotic desk).
- **Metaphor**: an image that stands for the idea (a tangled cable = complexity, a runner = speed).
- **Texture / pacing**: keeps the eye fed while the VO finishes a thought. It is usually under 1 s and abstract.
- **Proof / reality**: real customers, a real office, real hands. It says "this exists and people use it".
- **Aspiration**: who you become after the product (calm, successful, free time).
- **Scale**: cities, crowds, globes. It says "this is big or global".

## 6. Problem → visual translation (the ladder)
For each problem or feature, the reference has climbed one of these rungs. Name the rung, then pick one for the new brand.
1. **Say it**: the words on screen only (weakest; it works only with strong type motion).
2. **Show the literal thing**: the UI or the product doing it.
3. **Show the person feeling it**: a face, hands, a sigh.
4. **Show a before → after**: the same frame, the problem state, then the solved state, with a seamless transition between them.
5. **Show a metaphor**: an object or physical world that makes the abstract tangible (data as light streams, tasks as falling blocks).
6. **Make the metaphor transform into the product**: the strongest launch move. The tangled lines straighten and become the product's logo; the pile of paper folds into the phone.

## 7. Launch video archetypes (spot which one the reference is)
| Archetype | Shape | Feel |
|---|---|---|
| **Problem → Solution** | pain 25% · reveal · 3–5 features · proof · CTA | Clear, persuasive; good for SaaS |
| **Manifesto** | belief statements over aspirational imagery, product late | Emotional, brand-first |
| **Product hero (hardware style)** | dark stage, macro details, light sweeps, specs in type | Premium, precise |
| **Demo-led / screen-first** | UI full screen, cursor-driven, zoom-throughs | Fast, practical; good for apps and AI tools |
| **Kinetic type** | the words are the visuals, cut to the music | Energetic, cheap to make, very on-brand |
| **Story / character** | one person's day before and after | Relatable, warm |
| **Hybrid** | most real launches: kinetic hook → UI demo → lifestyle payoff | — |

## 8. Writing the breakdown (tone)
- Be specific: "the 8 notification cards stack in 0.9 s with a 3-frame stagger, so the pile feels uncontrollable", not "nice animation".
- Always tie a choice to the viewer: "…so the viewer feels the overload before the product is named".
- Mark the **transferable principle** in bold at the end of each row. That is what we reuse for the new brand, not the look itself.
