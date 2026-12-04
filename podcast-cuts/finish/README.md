# Finishing pass (edit v1)

`finish.py` takes the vertical raw cut and adds captions, motion elements, film-burn transitions and SFX. Output: `../out/CVO_Anna_burnout_edit_v1_9x16.mp4`.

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

**Levels:** SFX sit about 8–15 dB under the dialogue. The mix goes through a limiter at −1 dBFS. Integrated loudness stays at −14.6 LUFS.
