# Finishing pass (edit v2)

`finish.py` takes the vertical raw cut and adds captions, motion elements, film-burn transitions and SFX. Output: `../out/CVO_Anna_burnout_edit_v2_9x16.mp4`. v1 (no B-roll) is kept for comparison.

`broll.py` holds the B-roll scenes, the battery overlay and the transitions. Every graphic is drawn in code in the edit's palette, so no stock footage is used.

```bash
python3 finish.py ../out/CVO_Anna_burnout_rawcut_9x16.mp4 ../captions/words_rawcut.json FONT_DIR ASSET_DIR OUT.mp4
```

`ASSET_DIR` must contain `burn/fb188.mp4`, `burn/fb222.mp4`, `burn/fb300.mp4` (the "Flim Burn" clips from the Transition Drive folder) and `sfx/<name>.wav` (from the SFX Drive folder, renamed without the number prefix, e.g. `1461_short-wind-swoosh.wav` → `short-wind-swoosh.wav`). These assets aren't stored in the repo.

## What it adds, and why (from the reference breakdown)

| Time | Content | Element | Sound |
|---|---|---|---|
| 3.4 s | "you are in a **burnout**" (hook) | Snap punch-in (+8.5%, slightly darker) | Deep drum impact |
| 4.0 s | Hook → host's question | Film burn (fb188) | Short wind swoosh |
| 12.6 s | Into the brand list (split screen) | Film burn (fb222) | Quick air woosh |
| 13.2–18.1 s | KitKat, Rothmans, Dunhill, Vogue, Heineken, Nespresso | Numbered brand cards pop in beside the host as each is named; the newest is highlighted. Text only, no logos. | Light pop per card |
| 27.1–29.0 s | "working, working, working" | Each new "working" lands on the hero line and pushes the older ones up and back | Swoosh accent ×3 |
| 38.8 s | "**burnout**" (in context) | Punch-in, as in the hook | Short bass hit |
| 46.1–48.6 s | health / mental well-being / physical well-being | 3-card checklist stacks in | Check click ×3 |
| 49.25 s | Into "My advice…" (split screen) | Film burn (fb300) | Quick swoosh |
| 54.9–56.9 s | "**switch off** and really disconnect" | On/off toggle pops in ON and flips OFF on "off" | Light-switch tap |
| 60.7 s → end | "if you're not at **your best**" | Fade to black over the last 0.45 s | Undertone bass |

**Caption motion (smoother than the previous version)**
- **Setup words:** fade in over 0.2 s, rise 22 px with an ease-out quint, and go from soft blur to sharp.
- **Hero words:** settle from 90% to 100% over 0.4 s, with a short glow bloom that relaxes back to the normal glow.
- **Exit:** captions ease out over 0.16 s, drifting up slightly, instead of cutting off after 2 frames.
- **Sub-pixel positioning:** words are placed at fractional positions, so slow moves don't jitter.

**Levels:** SFX sit about 8–15 dB under the dialogue. The mix goes through a limiter at −2.5 dBFS (true peak −0.2 dBTP after AAC). Integrated loudness is −14.7 LUFS.

## v2: B-roll, overlays and transitions

About 13 s of the 61 s (21%) is now full-screen motion-graphics B-roll. That is near Reference 3's ~30%: concrete ideas get graphics, while personal or emotional lines stay on the face.

| Time | Line | B-roll / element | In → out |
|---|---|---|---|
| 10.4–12.6 s | "of having worked for global brands" | Wireframe globe turning; office pins pop in and arcs connect them from London | Flash-zoom in → film burn into the brand list |
| 24.5–27.1 s | "The pressure, sometimes you get into" | Pressure gauge: the needle sweeps into the red and trembles; the % readout counts up | Flash-zoom in → whip up |
| 27.1–29.0 s | "working, working, working" | Clock hands racing with a motion trail; the weekday pill flips faster and faster | Whip in → flash-zoom out |
| 38.2–39.9 s | "you are in a burnout" | Overlay on the face: an ENERGY battery drains from 100% to 4% and blinks red | Pops in and out |
| 40.2–42.6 s | "take a break, or take a longer holiday" | August calendar: two weeks fill in, then an "Out of office · 2 weeks" pill pops | Flash-zoom in and out |
| 53.4–56.9 s | "but stop, switch off and really disconnect" | Phone: notifications pile up and shake on "stop"; Do Not Disturb turns on at "off" and clears them; the signal drops and "Disconnected" appears on "disconnect" | Flash-zoom in and out |

**Transitions, as in the references**
- **Flash-zoom:** over-exposure plus a push-in and defocus, 7 frames in total (Reference 3).
- **Whip:** a vertical whip with motion blur between the two graphic scenes.
- **Film burns:** stay on the chapter changes. Hard cuts stay on face-to-face sentence boundaries.

**SFX added:** a swoosh on every flash-zoom, a sparkle when the globe pins appear, a low pulsing bass as the pressure builds, a pop for the out-of-office pill, a message pop for each notification, and an electric pop on "Disconnected". The phone replaces the earlier on/off toggle.

## v3: motion-graphic edit, built to the references (stills for approval)

`edit_v3.py` and `motion.py` rebuild the cut as a motion-graphic piece: **58.3% graphics** (35.9 s of 61.6 s) and 41.7% A-roll. `../reference-analysis/QA.md` explains every choice as a question and answer, word by word.

```bash
python3 edit_v3.py ../out/CVO_Anna_burnout_rawcut_9x16.mp4 ../captions/words_rawcut.json FONT_DIR ASSET_DIR OUT.mp4
python3 edit_v3.py ../out/CVO_Anna_burnout_rawcut_9x16.mp4 ../captions/words_rawcut.json FONT_DIR ASSET_DIR STILLS_DIR --stills 3.9,13.6,...
```

- **Captions:** one blur-in motion for every word.
  - Words go from 16 px blur to sharp over 0.55 s; hero words go from 22 px over 0.70 s, settling from 110%.
  - They exit over 0.32 s (fade, blur out, drift up).
  - On graphics, captions take the scene's typography (Playfair plus orange DM Serif italic), or are hidden when the graphic itself shows the word.
- **Worlds:**
  - **Peach** (cards; refs 1 and 2): brands, career/health, review, calendar, self-worth, well-being, phone.
  - **Dark** (glowing line art; ref 1): burnout battery, pressure gauge, racing clock.
  - **White** (heavy type; ref 3): "Corporate / HIGH".
- **Brands:** six identity tiles, using each brand's colour and lettering style, no logos. They fly in with motion blur and depth of field, and each is spotlit on its name.
- **Transitions:**
  - Flash on most graphic boundaries.
  - Whip between the dark scenes and into the phone.
  - Push between the calm peach scenes.
  - Film burns `fb188`, `fb332` and `fb300` on the chapter changes.

Approval stills are in `../out/v3_approval/`. The final video renders after approval.
