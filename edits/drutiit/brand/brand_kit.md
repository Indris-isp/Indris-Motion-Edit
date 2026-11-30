# Druti IT: video brand kit
Source: https://drutiit.com (home, /portfolio, /services, /llms.txt, `app-9379557c.css`), extracted 2026-11-30.
Screenshots: `shot_desktop.png`, `shot_desktop_full.png`, `shot_mobile.png`, `page_portfolio.png`, `page_services.png`. Logo: `logo_square.png` (100×100 PNG; ask the client for an SVG / high-res version).

**Product this video is for:** *MediCare Telehealth & Electronic Health Records (EHR)*, a Druti IT portfolio product: "HIPAA-compliant telemedicine suite featuring real-time WebRTC encrypted video consultations, digital prescription signing, and pharmacy dispensary sync." (Laravel · WebRTC · React). The site has no public demo of it and does not describe the prescription screens, so the UI flow in the storyboard is a proposal to **confirm with the client**.

## Palette (60 / 30 / 10)
```
60  base       #F8FAFC  (--light-bg)       stage / blueprint-grid background
               #FFFFFF                     cards, UI panels
30  support    #0F172A  (--dark-text)      headlines, ink, the problem world
               #475569  (--muted-text)     supporting lines
               #E2E8F0  (--border-light)   card borders, field outlines
               #020617                     the darkest band (used on the site): the hook's paper-world shadows only
10  accent     #007BFF  (--electric-blue)  ONE job: the keyword, the cursor, the active field, the reveal line
extra          linear-gradient(90deg, #007BFF → #00BFFF)   the hero-headline gradient: transitions, the reveal stroke, the logo glow
glow           rgba(0,123,255,.2) (--blue-glow)            the shadow under primary buttons
grid           1px #007BFF lines at ~8% opacity, 100 px cells   (the hero background on the site)
```
The site has no red, green or amber. The problem section stays in **ink (#0F172A) on paper**, and only the solution gets blue. Colour itself tells the story.

## Type
The site uses the system UI stack (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto…`). It renders as **SF Pro** on Apple devices and as **Inter** here. For the video use **Inter** (the open equivalent; it matches the screenshots).
```
Display   Inter 700–800, tracking −2.5% (site: −1.8px @ 72px), sentence/Title Case   headlines, step names
          keyword in the #007BFF→#00BFFF gradient (as in "Engineering *High Velocity*")
Caption   Inter 600, 56–72 px @1080 wide, ≤ 5 words per line
Label     Inter 600, 12–14 px on site → 32–40 px in video, UPPERCASE, tracking +8% ("PROJECTS DELIVERED")
Numbers   Inter 700, tabular figures (the stopwatch, counters)
```

## Shape
- Radius: **12 px** cards (most common), 16 px panels, 24 px large cards, **9999 px pills** (the "Bangladesh's Leading Tech Agency" badge, the filter chips).
- Stroke: 1 px #E2E8F0 on white cards; the active field gets a 2 px #007BFF ring + `--blue-glow`.
- Shadow: soft and floating (`0 10px 30px rgba(15,23,42,.08)`); primary buttons get a blue glow.

## Motion personality: "fast, precise, confident"
The brand's own word is **High Velocity** ("blazing-fast", "propel your business forward").
- UI and type: ease-out-quint `cubic-bezier(0.22,1,0.36,1)`, 10–14 f; the camera: ease-in-out-quint.
- Snappy UI zoom-throughs, cursor-led cuts and whip pans; the light sweep only on the logo.
- Overshoot only on pills and chips (0 → 104 → 100%).
- Holds: the reveal (1.5 s) and the end card (2.5 s).

## Caption system
- Inter 700, #0F172A on the light grid; ONE keyword per line in #007BFF (or the gradient on the hero word).
- Keyword chips: a white pill (radius 9999) with a 1 px #E2E8F0 border and blue text, like the site's badges.
- 16:9: lower third or the empty half of the frame; the step label top-left ("STEP 3 / 6").
- Animation: masked rise per word, 10 f, ease-out-quint.

## Logo
- The symbol: a dark round orb with a blue/orange circuit "D" and a lightning bolt (`logo_square.png`). The wordmark: "Druti IT" in Inter 800, #007BFF→#00BFFF.
- End-card lock-up: the symbol + wordmark, centred on the grid, with the "MediCare Telehealth & EHR" pill above and the **Free Consultation** button below (the site's main CTA). Clear space = the symbol's height.

## Voice
Confident, speed-first, enterprise-clean. Short declaratives.
- Site lines: "Engineering High Velocity Digital Solutions" · "We build blazing-fast web applications…" · "Have an ambitious project in mind? Let's build it." · CTA "Free Consultation", "Start Your Project".
- Use: fast, clear, instantly, signed, synced, built for you.
- Avoid: hype superlatives without proof, medical claims that are not on the site (no "zero errors", no "AI diagnosis").
