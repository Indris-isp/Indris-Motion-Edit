# Audio sources (not committed)
All music and SFX come from the client's Drive folder "Editing Assests" (Premium bg song + Audio FX). Download them into `audio_src/` with these names before running `audio_mix.py`:
- v7 extra options (Bacround Audio): m_radiant = radiant-surge-237026, m_higher = Avanti - Higher (freetouse.com) from 2:31.45, m_confidence = high-energy-confidence-115792 from 1:15.9
- v5 options from Drive "Editing Assests/Bacround Audio": m_titanium = alisiabeats-titanium-170190, m_phonk = voldemarsf-olympic-sports-trailer-phonk-481520, m_supersonic = Burgundy - Supersonic (freetouse.com), m_hiphop = energetic-hip-hop-8303
- m_motiv.mp3 = the_mountain-motivational-intro-443546, m_happymoments.mp3 = 0589-Happy-Moments-AShamaluevMusic, m_violin.mp3 = wings_of_freedom-violin-background-music-dynamic-382358 (v4 music options; cb_mix.py MUSIC/DROP/ATEMPO env)
- m_uprising.mp3 = 0548. Uprising - AShamaluevMusic.mp3 (current Color Block bed, from 1:50.45, atempo 1.006)
- m_megacity.mp3 = 0517. Megacity - AShamaluevMusic.mp3 (Color Block cut bed, drop at 14.09 s placed at 0.3 s); m_winner / m_uprising = other AShamaluev tracks tried
- m_intro.mp3 = nastelbom-intro-444079.mp3 (music bed, high-energy, used from 0:07.65 so the drop hits the first cut); m_happy.mp3 = nastelbom-happy-490158.mp3 and m_lounge.mp3 = the_mountain-fashion-lounge-136919.mp3 (earlier beds)
- s_whoosh.mp3 = dragon-studio-simple-whoosh-02-433006.mp3, s_whoosh_deep.mp3 = ksjsbwuil-whoosh-deep-light-513930.mp3
- s_click.mp3 = UI CLICK SOFT.mp3, s_tap.mp3 = screen-tap-38717.mp3, s_pop.mp3 = floraphonic-multi-pop-5-188168.mp3
- s_notify.mp3 = pop-up-notify-smooth-modern-.mp3, s_notif2.mp3 = new-notification-010-352755.mp3
- s_typing.mp3 = clicky keyboard typing.mp3, s_riser.mp3 = riser-swoosh-transition-390289.mp3
- s_shine.mp3 = shine-1-268902.mp3, s_levelup.mp3 = universfield-level-up-05-326133.mp3

## v8 music options (2026-12-14, "more energetic")
MGAIN=0.5, DUCK=0.5, each track loudness-normalized, cut from its most energetic 23.6 s window (DROP = source time at first beat):
1 Phonk m_phonk 100.25 · 2 Epic Beat m_epicbeat 100.35 · 3 Energy & Fire m_fire 18.45 · 4 Supersonic m_supersonic 25.80 · 5 Hip-Hop m_hiphop 77.15 · 6 Radiant Surge m_radiant 59.30 · 7 Higher m_higher 122.50.
Titanium and Confidence dropped (least energetic). Compilation: out/ConfCrew_v8_ALL_music_options.mp4 (label card per option).
