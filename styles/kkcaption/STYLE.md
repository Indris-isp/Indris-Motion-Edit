# KKCaption: caption style guide

KKCaption is the caption style used on Karthikaa Kannan's (KK) TEDx talk reels in `projects/drive-batch-dec/` (V1–V12). Use it whenever the user says **"KKCaption"**.

Reference stills:
- `reference/contact_sheet_V10.jpg`
- `reference/contact_sheet_V11.jpg`
- `reference/closeup_under_chin_and_above_head.jpg`

The style grew out of `styles/placed-lockup/`. KKCaption is that look plus the rules the user approved during review. Follow the rules here even where placed-lockup says something different.

## The look

| Property | Value |
|---|---|
| Font | **Satoshi**: Medium (500) for small lines, Bold (700) for big lines and caps |
| Colour | Pure white. Over very bright areas the text automatically turns into a difference blend, so it never disappears (see "dthr" below) |
| Lockup | Each caption is 1–3 stacked lines: a **small lead line** (Medium, letter-spacing −0.02em) and a **big line** (Bold, letter-spacing −0.045em). An optional ALL-CAPS line (Bold, −0.03em) is used for one punch phrase, for example "FIND / YOU?" or "MY PASSION." Lines in a caption share one left edge |
| Size | Set by layout: the big line is about 110–150 px tall at 1080×1920. The block is roughly 250–570 px wide |
| Reveal | **Word by word, in sync with the speech.** Each word fades in over 80 ms (small) or 160 ms (big) at its spoken time. Words not yet spoken are hidden. The whole caption cuts away when the next caption starts |
| Words per caption | **At most 5.** Never drop a word. Overflow goes to the next caption, and every spoken word appears exactly once |
| Casing | As spoken. Only a **sentence-initial** capital is lowercased ("so before I"). I/I'm/I've/I'll/I'd, names (Karthikaa Kannan), acronyms (TEDx, KK) and anything mid-sentence keep their capitals |
| Spelling | Match on-screen text: the speaker's name is **Karthikaa** (double a), as in her lower-third |
| Punctuation | Keep commas, full stops and question marks as spoken. Use "okay", not "OK" |
| Intro | Open-frame letterbox: for the first 800 ms the picture opens from a thin centre strip. Captions sit on top of it |
| Audio | The video's own voice, loudness-normalised to −16 LUFS (AAC 192k, 48 kHz). **No music** unless the user asks |
| Output | 1080×1920 at 50 fps (`<name>_captioned.mp4`). When asked, or for 4K sources, also produce 2160×3840 (`<name>_captioned_4K.mp4`) with the text **re-drawn at 4K, never upscaled** |

## Placement rules (the part the user cares most about)

1. **Never cover a face, especially in B-roll close-ups.** This includes faces in split-screens and in background crowds near the caption. Faces on a projected slide matter less, but avoid them if there is space.
2. **Instagram safe zone.** The bottom edge of every caption must be at **y ≤ 1400** (of 1920), so it stays above the username and description. The one exception is under-chin placement in close-ups, which may go down to **y ≤ 1480**. Keep the top at y ≥ 160.
3. **Close-up where the face fills the frame:** put the caption **under the chin**, with its bottom edge at 1478–1480 (`manual_y` value −1480). The user approved this.
4. **Don't put captions at the very top over the hair.** The user rejected this ("place like place don't place like this"). Only if the chin is too low for rule 3, put it **just above the eyebrows on dark hair or forehead**, or **on background wall above the head**, never at the frame's top edge over the face.
5. **Stage shots of the speaker:** the default centre/subject placement is fine. If the caption sits over the white or pink slide, use dthr 0.62 so the text turns dark there, or shift the block left so it ends before the white area.
6. **A caption that runs across a hard cut** into a close-up: split it at the cut. Keep the first part where it is and move the copy after the cut (`t_in` = cut time, words already revealed, `fade` 0) to the new position.
7. **Busy or patterned backgrounds** (striped shirt, bouquet, crowd): move the caption onto the nearest calm dark area, such as a desk, a jacket or the floor.
8. **Pale sky or grey backgrounds:** use dthr ≈ 0.3 so the text turns fully dark, not mid-grey.

### dthr (per element in `cap/elements.json`)

dthr is the luminance threshold where white text switches to a difference blend:
- **0.9**: default; plain white almost everywhere.
- **2.0**: always plain white. Use it for under-chin captions over skin.
- **0.62**: turns dark over the white or pink stage slide.
- **0.3**: turns dark over grey sky or pale walls.

## Workflow (scripts in `styles/kkcaption/scripts/`, driver `kk.sh`)

Work in the scratchpad (`W=<scratchpad>/kk/<name>`), never in git. Videos are git-ignored. The outputs, plan, spec, elements and sheet go to `projects/<project>/`.

1. **Get the video.**
   - Drive link: `curl -sSL -o src.mp4 "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
   - If that returns HTML or a 404, try the Google Drive connector. If that fails too, ask the user to set sharing to "Anyone with the link".
   - Uploaded files: use the attachment path.
   - `cmp` the file against earlier inputs to catch duplicate uploads.
2. `bash styles/kkcaption/scripts/kk.sh prep $W src.mp4`
   - Prep takes about 1 minute per 3 seconds of video.
   - It prints the transcript. Check names and spelling, and fix `words_ms.json` "word" fields if needed (for example Karthika → Karthikaa).
3. **Write `$W/plan.txt`**: one caption per line, lines separated by `|`, each line prefixed with a role.
   - Roles: `s:` small, `b:` big, `c:` caps, `r:` small right-aligned.
   - Example: `s:So before I|b:tell you`
   - Max 5 words per caption. Break at phrase boundaries, and put the key word or phrase on the `b:` line.
   - Use one-word punch captions only for emphasis.
4. `kk.sh spec $W`: checks the plan against the transcript word by word (it fails loudly on any mismatch) and builds the spec.
5. `kk.sh build $W <project>/<name>_captioned.mp4`: renders and writes `$W/cap/sheet.jpg`, a contact sheet with one frame per caption.
6. **Review — always look at the sheet.**
   - The sheet's "caption boxes touching a detected face" counts are only hints; they are inflated and noisy.
   - For doubtful shots, grab grid frames of the output: `ffmpeg -ss T -i out.mp4 -frames:v 1 -vf "scale=270:480,drawgrid=w=0:h=25:c=yellow@0.5"`. Each grid line is 100 px at full size.
   - The sheet samples near a caption's end, so a short caption may show the next one fading in. That is not a bug.
7. **Fix and repeat until clean:**
   - `cap/manual_y.json` sets a caption's position, e.g. `{"H12": 1180, "H13": -1480}`. A positive value is the top y; a negative value is the bottom y for under-chin placement. Then run `kk.sh fix $W` and `kk.sh render $W out.mp4`.
   - For dthr changes, text splits at cuts and x shifts, edit `cap/elements.json` directly (with a small Python snippet), then run `kk.sh render`.
   - For an explicit x/y/scale, use `python3 scripts/place.py $W/cap place.json` with `{"H20":{"x":30,"y":230,"scale":0.8}}`, then render.
8. **4K:** `kk.sh render4k $W src.mp4 <project>/<name>_captioned_4K.mp4`. It reuses the final 1080 layout exactly. Render 1080 first and approve it.
9. **Deliver.**
   - Send the video(s) with SendUserFile.
   - Copy `plan.txt`, `plan.json`, `words_ms.json`, `faces.json`, `cap/spec.json`, `cap/elements.json` and `cap/manual_y.json` to `projects/<project>/<name>/`, and the sheet to `projects/<project>/stills/`.
   - Commit and push. Never commit the mp4 files.

Timing: about 8–10 minutes per 30 s at 1080, plus about 7 minutes per 30 s for 4K. When the user asks "how long does it take?", give an estimate like this.

When the user sends several videos and asks for a still first, show the contact sheet or stills of the **first** video and wait for approval before rendering the others. Don't start prepping the others early.
