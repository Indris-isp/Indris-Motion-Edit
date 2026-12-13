# ConfCrew — 30 s launch video · Option D · Color Block (9:16)

Built from the client-approved **Option D · Color Block** storyboard (9 shots, pink / black / blue panels,
uppercase two-line headlines, hard offset shadows), animated in the motion language of the reference
(panel wipes, iris and push-in transitions with motion blur, slide-up + typed headlines, counters, pops, taps).
The app screens are rebuilt from the real ConfCrew UI screenshots.

| # | Time | Panel | Headline | Motion |
|---|------|-------|----------|--------|
| 1 | 0–3 s | pink | GOT YOUR / CES TICKET? | ticket drifts in 3D, sheen, "Ticket confirmed" drops in |
| 2 | 3–7 s | black | …BUT NO ONE / TO GO WITH? | slanted wipe; giant "0" rolls and settles, bubble "Seen by no one", empty group chat |
| 3 | 7–10 s | blue | OPEN / CONFCREW | iris from the bubble; app icon draws, tap, Discover rises, tap CES 2027, push in |
| 4 | 10–14 s | black | SEE WHO'S GOING. / AND WHO'S SOLO. | tilted event page, faces light up, "Going solo" toggle flips, count to 17, attendee card breaks out |
| 5 | 14–17 s | pink | JUMP INTO ROOMS / WITH YOUR PEOPLE. | real room list on a drifting 3D plane; "Solo Dolo & First Timer Club" lifts to camera |
| 6 | 17–21 s | blue | MESSAGE. / MAKE A PLAN. | tap Message on John's profile, push into chat, message types, sends, reply + reaction |
| 7 | 21–24 s | pink | THEN MEET UP / IN REAL LIFE. | iris from the reply; meet-up card lands, profile cards slide together, dotted links |
| 8 | 24–27 s | black | WORKS FOR / ANY CONFERENCE. | Inbox / Discover / Profile fan out, conference chips pop |
| 9 | 27–30 s | pink | ConfCrew · Never go solo again. | logo draws, avatars orbit, tagline types, "Join the waitlist →" press |

## Outputs
- `out/ConfCrew_OptionD_9x16_VO.mp4` — music + SFX + voiceover
- `out/ConfCrew_OptionD_9x16_music_only.mp4` — music + SFX only

## Rebuild
```bash
python3 timeline.py      # cue sheet -> timeline.js + out/timeline.json
python3 audio.py         # needs ../out/vo/*.wav (python3 ../vo.py)
node render.cjs          # 900 frames -> out/video_silent.mp4
```
Preview in a browser: open `index.html` (scrubber at the bottom). `node render.cjs --still 4.5,12.6` writes single stills.
