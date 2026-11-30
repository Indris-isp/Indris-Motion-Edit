# Output templates

## A. `reference_breakdown.md`
```markdown
# Reference breakdown: <video name>
Source · length · aspect · fps · shots · avg/median shot · words · wpm · cuts on words / on music hits

## The concept in one paragraph
Problem · promise · core visual metaphor · archetype (concept-analysis §7) · who it speaks to

## Structure
| Act | Time | Role | What happens | Emotional level (1–5) |

## Emotional curve and pace curve
(a short text description + the pace per 5 s from summary.json)

## Shot by shot
| # | in–out | Words spoken (word-timed) | What we see | Role | Animation / motion (spec) | Why this visual | Why here (trigger) | Viewer connection | Transition out (T#, link) | **Principle to reuse** |

## Transcript, word by word
(transcript.md content, annotated: [CUT] markers where a cut lands, **bold** for stressed keywords, (music hit) marks)

## What they show vs what they leave out
## The 5–8 principles we will transfer
```

## B. `brand_kit.md`
Use the block from `brand-translation.md §2`. Add the screenshots you used and the files of the logo.

## C. `storyboard.md` (the main deliverable)
```markdown
# <Brand> launch: storyboard v1
Format · length · fps · music direction (BPM, genre, where the drop is) · VO voice direction

## Concept
- The problem (one line) · the promise (one line)
- The core visual metaphor and how it becomes the product
- The one continuous world: how all scenes connect (e.g. "the camera never stops pushing forward; every scene is found inside the last")
- What we take from the reference (principle → how we use it here)

## Script (VO + on-screen text)
| # | Time | VO (word-timed target) | On-screen text (keyword in CAPS) |

## Frames
### Beat 01 · 0.00–1.80 · HOOK
- **Frame:** what is on screen, composition, layers (front / mid / back)
- **Brand:** colours (token names), font, radius used
- **Motion:** in / hold / out with frames and easing
- **Camera:** move + values
- **Why:** the reason (from the reference principle or concept-analysis)
- **Transition out:** T# name · link · cut frame (word / beat) · duration
- **Sound:** music / SFX / VO
- **Asset:** what is needed (UI rebuild, 3D, stock B-roll search terms, AI image prompt per element)

(repeat for every beat)

## Transition map
A one-line chain of every cut: 01 →(T4 zoom-through, the search bar)→ 02 →(T14 type bridge "faster")→ 03 …

## Asset list
| Asset | Type | Source (rebuild / stock / AI / client) | Used in beats |

## Checklist
(the "Quality bar" checklist from SKILL.md, ticked)
```

## D. Storyboard page (HTML artifact)
A visual board the client can scroll and comment on:
- Header: brand name, concept line, palette swatches, type specimen, length and format.
- One card per beat in a grid (2 columns on desktop, 1 on mobile): a **frame mock** built in HTML/CSS with the real brand tokens at the target aspect ratio, the beat time, the VO line, motion notes, the "why", and the transition to the next card drawn as a connector chip (`T4 zoom-through · search bar`).
- Optional: the matching reference thumbnail beside each card ("inspired by ref 0:07") so the client sees the transferred principle.
- A row at the bottom with the transition map.
Build it with the `artifact-design` guidance; every colour and font in the frame mocks comes from `brand_kit.md`.

## E. Animatic (optional, when asked)
Only after the stills are approved. Render the frame mocks as an animatic with the reviewed kit in `edits/income-first/v2/` (the same idea as `video/`): every frame is a pure function of time (`renderAt(t)`), rendered headless with Playwright and encoded with ffmpeg. Use a temp VO (Kokoro, see `video/vo.py`) or the user's recording, and put the timings on the VO's word timestamps.
