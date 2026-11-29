# Music elevation (v2)

## What the references do
- **"Billionaire's brain"**: a huge sub-bass impact on the hook (louder than the voice), a dark bed about 20 dB under the voice for the setup, a 10 dB build from 10 to 15 s, then a beat drop (a hit every 0.75 s) with the music level with the voice under the payoff, plus a 1.7 s music-only tail.
- **Owen Cooper**: a steady heartbeat pulse under the voice, an almost total music cut-out right before "Anything can be impossible", the music slamming back on the payoff, and about a 1.4 s tail.
- Neither reference's track is in the Drive folder; fingerprinting against 19 candidates found no match.

## What v2 does
Hans Zimmer, "Flight" (Man of Steel), one continuous pass from 1:25.8, so its own build runs under the story and its 1:51.97 downbeat lands on "The first step…".

| Time | Event | Music vs voice |
|---|---|---|
| 0 s | sub-bass impact with the open-frame reveal | impact +2 dB |
| 0–12.4 s | quiet dark bed | about 23 dB under |
| 12.4–25.5 s | build ("Trust me… never moved") | 18, then 14 dB under |
| 25.55–26.19 s | silence drop | — |
| 26.19 s | impact + Flight downbeat on "The first step" | about 8 dB under (about 4 between words) |
| 30.1–31.7 s | music tail; picture holds the quote and fades to black | — |

Voice ducking: 3 dB while she speaks. Music EQ: −4 dB at 2.5 kHz, +3 dB low shelf. Master: −14.6 LUFS, peak −1.0 dBFS.
Rebuild with `elevate.py` (the parameters are in this file's history in the session notes).
