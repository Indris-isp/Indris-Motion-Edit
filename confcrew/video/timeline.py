"""Master timeline for the ConfCrew 30 s launch video (9:16).
Every cue that the picture, the SFX and the voiceover share lives here, so they stay in sync.
Run:  python3 timeline.py   ->  timeline.js (for the page) + out/timeline.json (for audio.py / render.cjs)
"""
import json, os

FPS, DUR = 30, 30.0
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open('../out/vo/durations.json'))

# typewriter lines: key -> (text, start, seconds per char); '|' marks a line break (not typed)
TYPE = {
    'h1':  ("Got your|CES ticket?",                 1.15, .050),
    'h2':  ("…but no one|to go with?",               4.55, .045),
    'h4':  ("Open|ConfCrew",                         9.35, .050),
    'h5':  ("Pick your|conference",                 10.75, .040),
    'h6':  ("See who's|going",                      12.15, .045),
    'h7':  ("See who's going —|and who's going solo", 14.25, .022),
    'h8a': ("Message.",                             17.20, .050),
    'h8b': ("Make a plan.",                         17.75, .050),
    'msg': ("Hey! Going solo to CES too — want to meet at the entrance?", 18.45, .017),
    'h9':  ("Meet up IRL",                          22.60, .055),
    'word': ("ConfCrew",                            26.35, .055),
    'tag': ("Never go solo again.",                 27.15, .035),
}
C = {
    # 1 ticket
    'notif': .25, 'badge': .5,
    # 2 empty chat
    'b1': 4.45, 'b2': 4.8, 'seen': 5.1, 'zero': 5.65, 'dark': [6.2, 7.0],
    # 3 logo reveal
    'spark': 7.05, 'arcW': [7.3, 8.2], 'arcP': [7.7, 8.45], 'icon': 8.45, 'flash': 8.9,
    # 4 open
    'chips': [9.75, 9.85, 9.95], 'tapIcon': 10.05, 'open': [10.2, 10.6],
    # 5 discover
    'tapCes': 11.3, 'zoomCes': [11.45, 12.0],
    # 6 list
    'scroll': [12.55, 13.8],
    # 7 wall
    'wall': 14.0, 'toggleIn': 14.95, 'toggle': 15.4, 'count': [15.5, 16.3],
    # 8 message
    'tapMsg': 17.95, 'push': [18.1, 18.4], 'send': 19.65, 'dots': [20.05, 20.8], 'reply': 20.85, 'plan': 21.2,
    # 9 IRL
    'irl': 22.0, 'bang': 23.2, 'meet': [24.4, 25.2], 'together': [25.2, 26.1],
    # 10 end card
    'flash2': 25.9, 'icon10': 26.15, 'btn': [27.8, 27.95], 'conf': 28.2, 'tapCta': 28.9,
}
SCENES = {'s1': [0, 4.0], 's2': [4.0, 7.0], 's3': [6.2, 9.1], 's4': [9.0, 10.7], 's5': [10.2, 14.35],
          's7': [13.9, 17.35], 's8': [16.9, 22.6], 's9': [22.0, 26.1], 's10': [25.9, 30.0]}
WHIPS = [4.0, 14.0, 17.0]          # motion-blur whip transitions (outgoing up, incoming from below)
VO = [('ticket', .45), ('nobody', 4.4), ('open', 9.3), ('see', 12.25), ('msg', 17.35), ('meet', 22.55), ('cta', 26.45)]

# --- SFX list derived from the cues ---
sfx = []
for k, (txt, t0, per) in TYPE.items():
    n = len(txt.replace('|', ''))
    step = 2 if per < .03 else 1                     # fast typing: a tick every other char
    sfx += [('type', round(t0 + i * per, 3)) for i in range(0, n, step) if txt.replace('|', '')[i] != ' ']
sfx += [('whoosh', t) for t in WHIPS + [.5, 12.0, 22.0]]
sfx += [('pop', t) for t in [C['notif'], C['b1'], C['b2'], *C['chips'], C['send'] + .05, C['reply'], C['bang'], C['plan'], C['icon10'], *C['btn'], C['toggleIn']]]
sfx += [('thud', C['zero'])]
sfx += [('click', t) for t in [C['tapIcon'], C['tapCes'], C['tapMsg'], C['send'], C['toggle'], C['tapCta']]]
sfx += [('riser', 7.0), ('boom', C['flash']), ('impact', 26.0), ('chime', C['bang']), ('shimmer', C['icon'])]
for v in VO:
    assert v[1] + D[v[0]] < DUR, v

out = {'FPS': FPS, 'DUR': DUR, 'frames': int(DUR * FPS), 'type': {k: [t0, per] for k, (_, t0, per) in TYPE.items()},
       'text': {k: txt for k, (txt, _, _) in TYPE.items()}, 'c': C, 'scenes': SCENES, 'whips': WHIPS, 'vo': VO, 'sfx': sorted(sfx, key=lambda s: s[1])}
os.makedirs('out', exist_ok=True)
json.dump(out, open('out/timeline.json', 'w'), indent=1)
open('timeline.js', 'w').write('window.TL = ' + json.dumps(out) + ';\n')
print(f"{DUR}s, {out['frames']} frames, {len(sfx)} sfx")
for k, t in VO: print(f'  VO {k:7s} {t:5.2f} – {t + D[k]:5.2f}')
