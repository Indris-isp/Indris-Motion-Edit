"""Master timeline — ConfCrew launch video, Option D · Color Block (9:16, 30 s).
Picture, SFX and voiceover all read their times from here.
Run:  python3 timeline.py  ->  timeline.js + out/timeline.json
"""
import json, os

FPS, DUR = 30, 30.0
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open('../out/vo/durations.json'))

# shot windows (the panel colour changes at each boundary)
SHOTS = [('s1', 0.0, 3.0, 'pink'), ('s2', 3.0, 7.0, 'black'), ('s3', 7.0, 10.0, 'blue'), ('s4', 10.0, 14.0, 'black'),
         ('s5', 14.0, 17.0, 'pink'), ('s6', 17.0, 21.0, 'blue'), ('s7', 21.0, 24.0, 'pink'), ('s8', 24.0, 27.0, 'black'), ('s9', 27.0, 30.0, 'pink')]

# two-line headlines: line 1 slides up word by word at t1, line 2 types on from t2 (seconds per char)
HEAD = {
    'h1': ('GOT YOUR', 'CES TICKET?', 0.85, 1.15, .045),
    'h2': ('…BUT NO ONE', 'TO GO WITH?', 3.30, 3.70, .045),
    'h3': ('OPEN', 'CONFCREW', 7.35, 7.55, .050),
    'h4': ("SEE WHO'S GOING.", "AND WHO'S SOLO.", 10.20, 10.55, .038),
    'h5': ('JUMP INTO ROOMS', 'WITH YOUR PEOPLE.', 14.15, 14.45, .032),
    'h6': ('MESSAGE.', 'MAKE A PLAN.', 17.20, 17.55, .045),
    'h7': ('THEN MEET UP', 'IN REAL LIFE.', 21.15, 21.45, .040),
    'h8': ('WORKS FOR', 'ANY CONFERENCE.', 24.15, 24.40, .035),
    'h9': ('Never go solo again.', 'Your crew is waiting.', 27.85, 28.15, .030),
}
TYPE_EXTRA = {'msg': ("Hey! Going solo to CES too — want to meet at the entrance?", 18.25, .015)}

C = {
    # 1 ticket
    'ticket': .05, 'sheen': [.6, 1.3], 'notif': .55,
    # 2 empty chat
    'phone2': 3.2, 'roll': [3.35, 4.05], 'bubble': 3.65, 'seen': 4.15,
    # 3 open
    'iris3': [6.72, 7.12], 'icon3': 7.05, 'tapIcon': 8.05, 'phone3': [8.15, 8.65], 'tapCes': 9.15, 'push': [9.45, 10.05],
    # 4 who's going
    'phone4': 10.0, 'togCard': 10.95, 'toggle': 11.45, 'faces': 11.5, 'count': [11.55, 12.35], 'attCard': 11.9, 'swipe4': 13.78,
    # 5 rooms
    'rooms': 14.0, 'lift': [15.05, 15.65], 'swipe5': 16.75,
    # 6 message
    'profile6': 17.05, 'tapMsg': 17.65, 'chat6': [17.8, 18.25], 'send': 19.2, 'dots': [19.5, 20.1], 'reply': 20.15, 'heart': 20.5, 'iris6': [20.72, 21.12],
    # 7 meet IRL
    'meetCard': 21.25, 'cardsIn': [21.55, 22.05], 'line7': [22.0, 22.55], 'together': [22.6, 23.2], 'burst': 23.15, 'swipe7': 23.76,
    # 8 any conference
    'fan': [24.25, 24.9], 'chips': [24.85, 25.05, 25.25, 25.45, 25.65], 'swipe8': 26.76,
    # 9 end card
    'logo9': 27.15, 'orbit': 27.25, 'word9': 27.5, 'btn9': 28.85, 'tapCta': 29.4,
}
VO = [('ticket', .3), ('nobody', 3.35), ('open', 7.35), ('see', 10.3), ('rooms', 14.25), ('msg', 17.3), ('meet', 21.3), ('works', 24.3), ('cta', 27.35)]

# ---------- SFX derived from the cues ----------
sfx = []
def ticks(txt, t0, per):
    step = 2 if per < .03 else 1
    return [('type', round(t0 + i * per, 3)) for i in range(0, len(txt), step) if txt[i] != ' ']
for k, (l1, l2, t1, t2, per) in HEAD.items():
    sfx += ticks(l2, t2, per)
    sfx.append(('swish', t1))
for k, (txt, t0, per) in TYPE_EXTRA.items(): sfx += ticks(txt, t0, per)
sfx += [('whoosh', t) for t in [3.0, 7.0, 10.0, 14.0, 17.0, 21.0, 24.0, 27.0]]
sfx += [('pop', t) for t in [C['ticket'], C['notif'], C['bubble'], C['icon3'], C['togCard'], C['attCard'], C['send'] + .05, C['reply'], C['heart'],
                             C['meetCard'] + .2, *C['chips'], C['logo9'], C['btn9']]]
sfx += [('roll', round(C['roll'][0] + i * .05, 3)) for i in range(14)] + [('thud', C['roll'][1])]
sfx += [('roll', round(C['count'][0] + i * .05, 3)) for i in range(16)]
sfx += [('click', t) for t in [C['tapIcon'], C['tapCes'], C['tapMsg'], C['send'], C['toggle'], C['tapCta']]]
sfx += [('riser', 5.25), ('impact', 7.0), ('chime', C['burst']), ('shimmer', C['lift'][0]), ('shimmer', C['logo9'] + .1)]
for v in VO: assert v[1] + D[v[0]] < DUR, v

out = {'FPS': FPS, 'DUR': DUR, 'frames': int(DUR * FPS), 'shots': SHOTS, 'head': HEAD, 'extra': TYPE_EXTRA, 'c': C, 'vo': VO,
       'sfx': sorted(sfx, key=lambda s: s[1])}
os.makedirs('out', exist_ok=True)
json.dump(out, open('out/timeline.json', 'w'), indent=1)
open('timeline.js', 'w').write('window.TL = ' + json.dumps(out) + ';\n')
print(f"{DUR}s, {out['frames']} frames, {len(sfx)} sfx")
for k, t in VO: print(f'  VO {k:7s} {t:5.2f} – {t + D[k]:5.2f}')
