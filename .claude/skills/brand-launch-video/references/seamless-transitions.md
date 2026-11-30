# Seamless transitions: the premium cut library

A premium launch feels like **one continuous camera move through one world**. The viewer never notices a cut, because something always carries the eye across it: a shape, a motion, a colour, a sound.

Timings are at 30 fps (f = frames). Scale them for 24/60 fps.

## The three laws
1. **Carry something across every cut.** Before writing a transition, name the *link*: a shape, a direction, a colour, a sound, or an object. No link means a hard cut, and a hard cut is only allowed when it falls on a music hit.
2. **Match momentum.** If shot A ends moving right at speed X, shot B starts moving right at speed X. Velocity, direction and scale carry over: a push-in that ends at 108% hands over to a push-in that starts at 100% with the same easing slope.
3. **Hide the seam in motion blur or in a dominant element.** Cuts happen at the fastest point of a move (peak velocity), or when an object fills the frame.

## The library
| # | Transition | How it works | Link | Spec | Best for |
|---|---|---|---|---|---|
| T1 | **Match cut (shape)** | A circle in A (a coffee cup seen from above) cuts to a circle in B (the app's record button) at the same position and size | shape + position | Hard cut, the shape centred within ±2% between the two frames | Problem → product, metaphor → UI |
| T2 | **Match cut (motion)** | A hand swiping in A continues as a UI swipe in B | direction + speed | Cut at peak velocity, add 2–3 f of directional blur on each side | Real life → screen |
| T3 | **Whip pan** | Fast pan out of A with motion blur, landing in B from the same direction | direction | 6–8 f total, blur 60–120 px, cut at the middle frame. Ease: in-quint / out-quint | Feature to feature, energy beats |
| T4 | **Zoom-through (UI)** | Push into a UI element (a button, a card, a pixel) until it fills the frame, and it becomes the background of the next scene | scale + colour | 12–18 f, scale 100 → 800%+, ease in-expo, cut when the element's colour fills the frame | Diving into a feature |
| T5 | **Pull-out reveal** | B starts as a close-up that turns out to be inside a device, a window or a bigger layout | scale | 18–30 f, ease out-expo | "It works everywhere", context reveals |
| T6 | **Object wipe** | A foreground object (a phone, a person, a card) passes the lens and B is behind it | object | The object covers 100% of the frame for ≥ 2 f | Lifestyle ↔ product |
| T7 | **Morph** | An element in A changes shape into an element in B (a messy scribble becomes the logo; a stack of cards becomes one card) | the object itself | 10–20 f, shape tween + colour tween, slight overshoot | The reveal, before → after |
| T8 | **Colour flood / brand wipe** | A shape in the brand accent grows to fill the frame, then the next scene appears out of it | brand colour | 8–12 f in, 8–12 f out; circular or rounded-rect mask in the site's radius | Section changes, logo resolve |
| T9 | **Mask reveal through type** | Big type fills the frame; the next scene plays inside the letters, then the letters scale up until it is full frame | type | 20–30 f | Taglines, feature names |
| T10 | **Light sweep / flare** | A bright streak passes over A; B is revealed in its wake | light | 6–10 f, additive blend | Premium hardware, logo |
| T11 | **Cursor-led cut** | The cursor clicks, and the click is the cut into the result screen | the action | Cut on the click frame, add a 2 f scale bump on the button | Demos |
| T12 | **Speed ramp cut** | A speeds up (200–400%) into the cut, B lands at normal speed or in slow motion | time | Ramp over 6–10 f before the cut | Montages, product in motion |
| T13 | **Depth push (parallax layers)** | The camera pushes forward through foreground layers of A into B | depth | 15–24 f, layers at different speeds | Story chapters |
| T14 | **Type-as-bridge** | A word appears over the end of A and stays while B appears behind it | the word | The word holds; the background cuts on the stressed syllable | Feature lists, VO-led edits |
| T15 | **Sound-led cut (J/L cut)** | B's sound starts 6–12 f before its picture (J), or A's sound carries over B (L) | audio | Always on emotional or scene changes | Everywhere: it is the cheapest seamless trick |

## Choosing a transition
- **Problem → reveal:** T7 morph or T1 shape match (the problem object becomes the product). This is the most important cut in the video; spend the most design time here.
- **Between features:** T3, T4, T11 or T14. Keep one family per section, so the section feels like one move.
- **Real world ↔ screen:** T2 motion match or T6 object wipe.
- **Into the proof section:** T8 colour flood in the brand accent (this resets the eye).
- **Logo end:** T7 morph from the last product element, or T10 light sweep. Then hold 1.5–3 s.
- **Do not** use more than 4 different transition types in a 30–60 s video. Repetition is what makes it feel designed.
- **Do not** use stock "glitch", "page turn", "cube spin" or "star wipe" transitions in a premium launch unless the reference does and the brand is playful.

## Easing and motion feel (premium defaults)
- Default UI and type: `cubic-bezier(0.22, 1, 0.36, 1)` (ease-out-quint), 12–18 f.
- Big camera moves: `cubic-bezier(0.83, 0, 0.17, 1)` (ease-in-out-quint).
- Snaps and whips: ease-in-expo into the cut, ease-out-expo after it.
- Overshoot only on small pop elements (icons, chips): 0 → 104 → 100%.
- Add motion blur on anything that moves more than 40 px per frame (shutter 180°).
- Never linear, except for the slow, constant push-in on stills (100 → 106% over the shot).

## Writing transitions in the storyboard
For every cut, write: `T# name — link: <what carries the eye> — cut frame: <the word / beat it lands on> — duration`.
Example: `T7 morph — link: the 12 stacked task cards — cut frame: "one" (VO 14.20 s, kick drum) — 16 f`.
