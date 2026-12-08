# TEDx KK – raw cuts 07–14

v2 raw cuts (9:16, 1080x1920, 50fps) from "Nobody Finds Passion. Passion Finds You" (TEDxKPRCAS).
These avoid everything already used in cuts 01–06. Edits: pauses jump-cut out, speaker-tracked
vertical crop, punch-in zoom alternating on every jump cut. No captions, music, grading or effects.

| File | Length | Source (raw) | Opens with |
|---|---|---|---|
| 07_that_silence | 0:34 | 0:55–1:37 | "How many of you have found your passion?" |
| 08_who_is_telling_it | 0:54 | 2:46–3:45 | "Let me tell you who is telling it" / "I am a girl who…" |
| 09_passion_becomes_purpose | 0:58 | 4:36–5:50 | "Before identifying it, passion just looks like a hobby" |
| 10_im_living_it | 0:33 | 5:50–6:26 | "Who is this 18-year-old kid talking about the purpose of life?" |
| 11_my_passion_is_creating | 0:51 | 7:41–8:46 | "I think my passion is creating" |
| 12_searching_for_me | 0:49 | 10:47–11:49 | "Everything I was searching for was searching for me" |
| 13_parents_against_me | 0:57 | 12:15–13:21 | "Even my parents were against me creating content" |
| 14_passion_gave_me_identity | 0:33 | 14:40–15:17 | "National-level tennis player… I lost my identity" |

`clips.json` holds the exact raw spans; `render.py` rebuilds the cuts from them.

## v2 changes
- Speaker locked to frame center (pose tracking every frame, smoothed per camera shot) to remove shake.
- Cuts land only in real silences found in the audio waveform, so no words are cut off.
- Edits requested: 07 removed "Okay"/"Great"; 09 silences tightened, ends at "…purpose of your life" (0:45);
  11 starts at "My passion"; 12 ends at "…how much it loves me" (0:28).

## v3 changes
- Zoom punch-ins removed. One fixed framing per source camera shot (zoom only where needed to keep her
  centered in a wide shot), steady vertical position; framing changes only at the original camera cuts.
