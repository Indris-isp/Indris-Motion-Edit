---
name: reference-style-edit
description: Edit a talking-head video (Tamil/Tanglish speaker) in the user's approved "reference style" - word-by-word Tanglish captions with small white words around the head, a big red Anton keyword behind the head, a red keyword flashing in front, 1.32x punch-in close-ups with stacked mixed-weight text, wide shots with one bold word on the chest, warm grade, lens background blur throughout, and the user's Film Burn transitions (with their sound) right after every wide-to-close-up cut. Use when the user asks to edit / caption a video "in my style", "like the reference", "like the Relationship and Contract video", or names this skill.
---

# Reference-style edit

This is the style the user designed in their own 9-second reference edit and approved on the
"Relationship and Contract" video. Reproduce it exactly; do not invent new looks.

## Approval gates (the user insists on these)

1. **10-second 1080p preview first** (the first 10 s of the video). Never start with 4K.
2. After the user approves the preview -> **full video in 1080p** for approval.
3. After the user approves the full video -> **4K**.
4. Send every deliverable with SendUserFile as soon as it is done and checked. The user often asks
   "how long does it take?" - answer with a real estimate from chunk progress, not a guess.
5. Never commit or push the user's videos or any media. Their footage is private.

## Setup (fresh container)

```bash
bash .claude/skills/reference-style-edit/scripts/setup.sh
```
Installs mediapipe / faster-whisper if missing, downloads the person-segmentation model into
`assets/`, and makes sure the Inter fonts exist. Anton and the colour-grade LUT ship in `assets/`.
Work in the session scratchpad, never inside the repo.

Drive downloads: `curl -sL -o out.mp4 "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"`
(find file ids with the Google Drive search tool, `parentId = '<folder id>'`). Put downloads in their own empty folder.

## English speakers and vertical footage

- **English talk** ("English client relationship style"): same style, captions are the spoken English
  words. Transcribe with `--lang en` (`transcribe.py src.mp4 raw.txt "terms" --lang en`); write
  `phrases.txt` in plain English with punctuation, then `align.py` as usual. Flag unclear words to the user.
- **Vertical (portrait) source**: `gen_edl.py` detects it and lays out a **9:16 1080x1920** edit
  (EDL carries `"frame":[1080,1920]`); render with width **1080** (preview/full) and **2160** (4K),
  burns with `--width 1080|2160` (clips cover-scaled and centre-cropped). The head fills most of
  the width, so: A1 red Anton word sits behind the **top of the hair** (cap ~270 px, mostly above
  the head, bottom tucked behind it), small words in rows of 3 on the chest under the chin;
  A2 row under the chin + red word flashing in front below it; B 1.32x punch-in with the stack
  under the chin (left 110); C one bold word on the chest. Everything stays above y 1520
  (Instagram caption/UI zone); the checker flags anything lower as off-frame.
  First used on the English "72 corrections / US client" video.

## Pipeline

All scripts take paths as arguments. `K=.claude/skills/reference-style-edit/scripts`.

1. **Transcribe word by word**: `python3 $K/transcribe.py source.mp4 words_raw.txt "optional prompt with names/terms"`
   (chunked large-v3, Tamil, anti-loop settings; ~real time x2 on CPU - run it in the background).
2. **Write `words.json` yourself** from the raw words: `[{"w":"Neega","s":0.06,"e":0.20}, ...]`
   - Spell in the user's casual Tanglish the way they wrote it in the reference:
     `Neega, Epotha, Startpani, Irukinga, illana, epo tha, kullaye, Vanthuirukinga, Apdina, First, Start, Panum, bothu, Ungaluku, Vara, Ella, Enquiry-um, Opportunitya, Therium`.
     English words stay English ("agency", "video editing", "client", "contract").
   - Keep punctuation at phrase ends ("panneenga,", "theriyum.") - it drives phrase grouping.
   - Remove whisper hallucinations/loops; every spoken word once, timings from the raw file.
   - Show the user the transcript (a .md file) if they asked for it, and flag uncertain words.
   - **Timing must come from the audio, never spread evenly across a phrase** (captions would show
     before the word is spoken). Easiest: write `phrases.txt` (`start end | Tanglish phrase` per line)
     and run `python3 $K/align.py phrases.txt words_raw.txt words.json source.mp4` - it places each
     Tanglish word on the recognizer's word times and snaps it to the voice onset (max 0.15 s).
     `gen_edl.py` then shows every caption 0.02 s after its word starts.
3. **Pick keywords** -> `keys.txt`, one per line, lower-case as spelled in words.json, optional
   display name after a TAB (`contract-padi<TAB>CONTRACT`). Two-word keys allowed (`video editing`).
   Choose the topic words of the talk: the nouns a viewer should remember (agency, client,
   contract, agreement, loss, pressure, money, quality, relationship, business, mistake, payment...).
   About one per phrase at most; the generator uses the first key in each A-phrase.
4. **Face track**: `python3 $K/facetrack.py source.mp4 face.json` (5 fps, hair+face+beard box).
5. **Edit list + checker**: `python3 $K/gen_edl.py source.mp4 words.json face.json keys.txt edl.json`
   It prints the block plan and then **must end with `issues: 0`** (exit code 0). Any
   `caption on face`, `overlap` or `off-frame` line is a bug to fix before rendering - the user
   rejected a version for exactly these (chin covered, words on top of each other).
   `--start/--end` limit the range (e.g. `--end 10.5` for the preview).
   Options the user has asked for on some videos (only use when asked or clearly needed):
   - `--black-text`: black captions (red keywords stay red) with a soft light glow. In side-on shots the
     captions that normally sit under the chin move into the bright open side next to the head,
     because black is unreadable on dark car doors/shirts. Approved on the driving video.
   - `--strong-shadow`: darker shadow under white captions on bright backgrounds (sky, windows).
   Side-on shots (head near one edge of the frame) are handled automatically: small words only
   on the open side, the big red word placed on the open side with its end tucked behind the head.
6. **Render** (1080p preview: width 1920; 4K: width 3840):
   `python3 $K/render.py edl.json out.mp4 T0 DUR WIDTH`
   - Split long renders into chunks (durations multiples of 0.02 s), run them with
     `setsid nohup ... & disown`, mark finished chunks with `.ok` files so a container restart can
     resume, join with the concat demuxer and mux the source audio.
   - Parallel: up to 4 chunks at 1080p, **max 2 at 4K** (3 runs out of memory).
   - Speed (4 CPUs): 1080p ~ 2 min of CPU per 10 s of video; 4K ~ 4x that.
7. **Film burns**: `python3 $K/burns.py rendered.mp4 edl.json <burn_clips_dir> final.mp4 [--width 3840 --bitrate 19M]`
   - Use ONLY the user's "Flim Burn*.mp4" clips (from their assets Drive folder
     https://drive.google.com/drive/folders/1m_yNtcgZUjJdl0WP-TsN56F1wjf5r2Pg - not the wipes,
     rips, glows, glitch or texture clips unless asked).
   - Burns go right AFTER each wide -> close-up cut (light starts 2 frames after the cut), screen
     blend, their own whoosh at 70 % under the voice, limiter on the mix. Not on other cuts.
   - For 4K use `--bitrate 19M` so 2-3 min stays under the 400 MiB SendUserFile limit.
8. **Check before sending**: ffprobe (size, fps 50, audio present, duration) and a contact sheet of
   frames across the video (face clear, no overlaps, blur present, burns after punch-ins).

## The style (measured from the user's reference, 1920x1080 coordinates)

- **Grade**: warm/contrasty LUT `assets/grade.cube` on every frame.
- **Lens blur, whole video**: sharp oval around the face (rx 0.16 W, ry 0.40 H; 0.22/0.45 in
  close-ups), outside it Gaussian blur sigma 5.5 at 960-wide, slight chromatic fringing at the edges.
  The user complained when it was missing in some shots - it is never off.
- **Cameras** (zoom inside the source's 16:9 area, placed from the face track):
  wide 1.12x (A and C blocks), close-up 1.32x with the face at 1/3 width (B blocks). Cuts on word starts.
- **Block cycle** A1 -> A2 -> B -> C (~4.3 s) -> repeat; short phrases are merged (each block >= ~1.2 s).
  - **A1**: small words (Inter Medium 62, warm white, fade 0.16 s, soft shadow) appear on their
    word, left/right of the head at eye level (y 566). The keyword appears as **huge red Anton
    (#E2121B, 90 % opacity) BEHIND the head** (person mask cuts it), baseline y 727, ~1500 px wide;
    short words get letter spacing so they still span the head. The eye-level words clear when it
    appears; later words go to the top row (y 150).
  - **A2**: a row of up to 4 small words spread across the frame **below the chin**, then the
    keyword in **red Anton in front**, under the row, entering with two white-box flashes
    (box, text, box, text at 0.02 s steps), dark drop shadow.
  - **B**: punch-in; stack beside the face: `Bold 95 + Regular 66` / `SemiBold 92` / `Regular 72`
    (lines 470 / 570 / 662), words build in one by one.
  - **C**: one word at a time, Inter Bold 92 pure white, centred under the face (follows it),
    baseline >= chin + 95 (else beside the face).
- **Hard rules**: no caption ever on the face, hair, beard or chin (only the red A1 word goes
  behind the head, by design); no two captions touching; nothing off-frame.

## Files

- `scripts/transcribe.py` raw word timings  - `scripts/facetrack.py` face boxes
- `scripts/align.py` Tanglish phrases -> word timings on the spoken words
- `scripts/gen_edl.py` layout + checker     - `scripts/render.py` frame renderer (grade, blur, cameras, captions)
- `scripts/burns.py` film burns + sound     - `scripts/setup.sh` dependencies
- `assets/grade.cube`, `assets/Anton-Regular.ttf` (OFL); `assets/multiclass.tflite` is downloaded by setup.
