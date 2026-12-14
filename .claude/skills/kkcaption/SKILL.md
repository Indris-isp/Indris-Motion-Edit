---
name: kkcaption
description: Add captions to a video in the user's "KKCaption" style (Satoshi white word-by-word small+big lockups, max 5 words, placed off faces and above the Instagram UI, 1080 and 4K). Use whenever the user says KKCaption / KK caption / "caption this in KK style", or asks to caption a KK (Karthikaa Kannan) talk reel.
---

# KKCaption

1. Read `styles/kkcaption/STYLE.md` in full before doing anything. It holds the look, the placement rules the user approved, the workflow and the fix recipes.
2. Run `bash styles/kkcaption/scripts/kk.sh setup` once per session. It installs deps and downloads the fonts and models into `styles/kkcaption/.cache`.
3. For each video, follow the workflow in STYLE.md in order:
   1. `prep`
   2. Write `plan.txt` by hand (max 5 words per caption, never drop a word).
   3. `spec`
   4. `build`
   5. Look at the contact sheet and fix faces, the Instagram safe zone and readability.
   6. `render`
   7. `render4k` if the user asks for 4K or the source is 4K.
   8. Send the result and commit everything except the mp4s.
4. If the user asks for stills first, or sends several videos, show the first video's sheet or stills and wait for approval before rendering the rest.
5. Keep work files in the scratchpad. Never commit video files.
