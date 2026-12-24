"""The opening of Dirty Dish in six shots, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir> <words.json of the spoken lines>     art_bible.json says what each shot is for
Cuts land .06 s before the word they show (studio/audio_qa.py and logic.py check the rest)."""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio')); import cine

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
SAID = [x for r in json.load(open(sys.argv[2])) for x in r['words']]
def when(word, end=False): return next((b if end else a) for w, a, b in SAID if w.strip(".,!?'").lower() == word)
CUTS = [0.0, *(round(when(w) - .06, 3) for w in ('rotting', 'his', 'he', 'flicked', 'and'))]
SLAM = round(when('cracked', True) + .12, 3)   # the door hits just after the last word
CUTS += [round(SLAM + .75, 3), round(SLAM + 2.1, 3)]; DUR = [round(b - a, 3) for a, b in zip(CUTS, CUTS[1:])]
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#6e5f50', seed='fleming', hair='slick', skin=.25, nose=.3, glasses=True, bowtie='#7a2a2a'))),
            sick_girl=dict(who='kid', cast=dict(era='1920s', outfit='girl_child', body=dict(hair='bob', skin=.47))), sick_boy=dict(who='kid', cast=dict(era='1920s', outfit='child', body=dict(hair='part', skin=.49))),
            boss=dict(who='man', cast=dict(era='1920s', outfit='clerk', body=dict(seed='boss', hair='bald', hairCol='#4a3a30', skin=.4, mustache=True, torso=1.3, height=1.04))),
            sick_man=dict(who='kid', cast=dict(era='1920s', outfit='child', body=dict(hair='curly', skin=.3))))
r = lambda v: [round(float(x), 3) for x in v]
V = lambda x, y, z: (x, y, z)


def man(x, y, act='idle', expr='happy', look=None, held=None, R=None, t=.3, moves=None):
    d = dict(act=act, expr=expr, t=t, pos=[x, y, 0.0], face=r(look or (x, y - 2)))
    if R: d.update(hands=dict(R=R), grip='fist')
    if held: d['held'] = dict(dict(hand='R', deg=0, size=1 / 1.2), **held)   # size: the thing keeps its own, not the drawing's
    if moves: d['moves'] = moves
    return d


def thing(i, kind, at=(0, 0), z=0.0, moves=None, **opts):
    a = dict(id=i, kind=kind, at=list(at), z=z, yaw=0, opts=opts)
    if moves: a['moves'] = moves
    return a


TXY, TN = (-.62, 4.68), 12   # the tower of dishes on the bench
TOP = [TXY[0] + .09, TXY[1], round(.92 + TN * .029, 3)]
tower = lambda top=True, moves=None: thing('tower', 'dish_tower', TXY, .92, moves, n=TN, top=top, lean=.09)
door = lambda open_=0.0, moves=None: thing('door', 'lab_door', (1.3, 5.58), 0.0, moves, open=open_, hollow=True)
air = lambda p, k='motes', **o: dict(kind=k, t=0, pos=r(p), **o)
file3 = lambda p: [p[0], p[2], -p[1]]   # world to file axes (arc ends are given in those)

SHOTS, t0 = [], 0.0
def shot(dur, place, beat, aim, distance, side, assets=(), subject='doctor', fx=(), sfx=(), dark=None, closeup=False, hold=.7, travel=1.0, still=.5, **extra):
    global t0
    keys, L, fstop = cine.shot(beat, aim, distance, side, dur, hold, travel); chars = {k: extra.pop(k) for k in list(extra) if k in CAST}
    path = [dict(t=t, loc=e, tgt=g, lens=L, focus=round(sum((p - q) ** 2 for p, q in zip(e, g)) ** .5, 3), pull=False) for t, e, g in keys]; c = dict(loc=path[0]['loc'], tgt=path[0]['tgt'], lens=L, fstop=fstop, focus=path[0]['focus'])
    SHOTS.append(dict(id=f'shot_{len(SHOTS) + 1:03d}', start=round(t0, 3), duration=dur, scene=place, location=place, subject=subject, size='MS', shot='MS', movement='none', template=beat, beat_intent=beat, camera=c, camera_path=path, characters=chars, assets=list(assets), state={}, energy=3, settle=False, still=still, char_scale=1.2, light_mod=None, twos=True, dark=dark, closeup=closeup, fx=list(fx), sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[], **extra))
    t0 += dur


# 1  "A doctor locked a tower of": low, past glass in the foreground; he eases one more dish onto the tower, it sways, he smirks
H = lambda *p: dict(L=r(p))
UP, SET, REST = H(TOP[0] + .02, TOP[1], TOP[2] + .22), H(TOP[0], TOP[1], TOP[2] + .03), H(-.3, 4.45, 1.05)
shot(DUR[0], 'lab_1928', 'PARADOX_HOOK', (-.2, 4.6, 1.2), 3.9, 15, [tower(False, [[0, dict(lean=.09)], [.74, dict(lean=.125), .05], [.81, dict(lean=.062), .05], [.88, dict(lean=.09), .06]]), door(1.5), thing('near', 'near_glass', (-.4, 3.4))],
     sfx=[['glass clink', .72, -11]], fx=[air((-.9, 3.6, 1.9), n=40)], still=.72,
     doctor=dict(man(.01, 4.45, act='idle_smug', expr='neutral', look=(-.6, 1.0), held=dict(kind='lab_dish', hand='L', size=1.4, drop=dict(t=.72, lasts=.06, arc=0, pos=r(TOP), rot=[0, 0, 0])),
                     moves=[[0, dict(hands=REST)], [0, dict(hands=UP), .34, 'both'], [.4, dict(hands=SET), .3, 'both'], [.8, dict(hands=REST), .2, 'both'], [.76, dict(expr='smug')]]), hands=SET, grip='fist'))
# 2  "rotting germs inside for a month": crash down among them; they are at it from the first frame
germ = lambda kind, p, size, n: dict(kind=kind, t=0, pos=r(p), power=size, n=n)
shot(DUR[1], 'petri_world', 'MICRO_DIVE', (-.05, 3.6, .98), 2.27, 6, subject='agar', sfx=[['wet lick', 0, -14], ['wet lick', .3, -12], ['low rumble', .45, -22], ['wet lick', .68, -12]],
     fx=[germ('germs', (-.1, 2.72, .93), .46, 2), germ('germs2', (.14, 2.9, .93), .42, 1), germ('germs', (-.05, 3.55, .93), .34, 6), germ('germs2', (-.45, 3.9, .93), .3, 3), germ('germs', (.45, 4.55, .93), .2, 7), germ('stink', (-.1, 3.7, .93), .42, 5)])
# 3  the boss: a snap onto him, jabbing a finger; his mouth moves only for his own words
POINT = dict(R=dict(local=[.34, .9]), L=dict(local=[-.24, .62]))
shot(DUR[2], 'lab_1928', 'COMEDY_PUNCH', (.5, 4.3, 1.12), 4.2, 16, [tower(True), door(1.5)], subject='boss', sfx=[['bright sting', 0, -16]], closeup=True,
     boss=dict(man(.45, 4.3, act='idle', expr='rage', look=(.2, 1.0), t=.3), hands=POINT, grip='point'))
SHOTS[-1].update(twos=False, speaker='boss', talk=[[round(when("you're") - CUTS[2], 3), round(when('lab', True) - CUTS[2], 3)]])
# 4  "He just smirked": the face that does nothing
shot(DUR[3], 'lab_1928', 'KULESHOV_REACTION', (-.05, 4.45, 1.15), 2.8, -6, [tower(True), door(1.5)], closeup=True, sfx=[['metal tick', .25, -22]],
     doctor=man(-.05, 4.45, act='idle', expr='smug', look=(-.05, 1.0)))
# 5  "flicked one more dish on top, grabbed his bag": the camera walks with him; case in the near hand, the far hand flicks a dish back onto the tower
DROP, LASTS, WALK = .42, .34, (-.05, .35)
C = [TOP[0], TOP[1], round(TOP[2] + .029, 3)]
A = [round(WALK[0] + (WALK[1] - WALK[0]) * DROP - .5, 3), 4.25, .85]
hand = lambda f, z: dict(R=dict(local=[.34, .55]), L=dict(local=[f, z]))   # [ahead of him, height]; R is the near hand
shot(DUR[4], 'lab_1928', 'ACTION_TRACK', (.14, 4.4, 1.05), 3.7, -18, [tower(True), door(1.5)], closeup=True, travel=WALK[1] - WALK[0], still=.1,
     sfx=[['sleeve whoosh', DROP - .05, -10], ['glass clink', DROP + LASTS, -10], ['glass clink', DROP + LASTS + .04, -16], ['footsteps on wood', .05, -18]],
     fx=[dict(kind='arc', t=round(DROP * DUR[4], 3), pos=r(A), a=file3(A), b=file3(C), h=.5, lasts=round(LASTS * DUR[4], 3))], hero_prop=dict(name='KCP_doctor_suitcase', area=.03),
     doctor=dict(man(WALK[0], 4.25, act='walk', expr='smug', look=(3, 3.9), held=dict(kind='suitcase', hand='R', size=1.15),
                     moves=[[0, dict(pos=[WALK[0], 4.25, 0.0])], [0, dict(pos=[WALK[1], 4.25, 0.0]), 1.0, 'line'], [0, dict(hands=hand(.22, .7))], [.08, dict(hands=hand(.3, .72)), .2, 'both'], [.28, dict(hands=hand(-.46, .72)), .2, 'both'], [.55, dict(hands=hand(-.05, .55)), .2, 'both']]),
                 hands=hand(.22, .7), grip='fist', held2=dict(kind='lab_dish', hand='L', deg=0, size=1.5, drop=dict(t=DROP, lasts=LASTS, arc=.5, spin=1, pos=r(C), rot=[0, 0, 0]))))
# 6  "and left the window cracked": out through the door, pulled shut; the slam, the lights go, the night air finds the dishes through the open casement
D6 = DUR[5]; SHUT = round((SLAM - CUTS[5]) / D6, 3); R6 = lambda f, z: dict(R=dict(local=[f, z]))
shot(D6, 'lab_1928', 'SUSPENSE_PAYOFF', (.27, 5.15, 1.45), 5.8, -12, [tower(True), door(1.5, [[0, dict(open=1.5)], [round(SHUT - .5 / D6, 3), dict(open=0), round(.5 / D6, 3), 'in']])], subject='tower', dark=round(SHUT + .02, 3), closeup=True, shake=SHUT, hold=round(SHUT + .05, 3),
     sfx=[['footsteps on wood', .02, -18], ['door shuts', SHUT - .01, -5], ['soft thud', SHUT, -8]], fx=[air((-.75, 5.15, 2.0), 'beam', power=.7), air((TXY[0], TXY[1] - .2, 1.6), n=60), air((TXY[0] + .05, TXY[1] - .15, 1.35), 'beam', power=.45, col=[.55, .75, 1.7]), air((TXY[0] + .05, TXY[1] - .1, 1.05), 'rise', power=.2, col=[.6, .9, 1.8])],
     doctor=dict(man(1.15, 5.2, act='walk', expr='smug', look=(1.7, 9), moves=[[0, dict(pos=[1.15, 5.2, 0.0])], [0, dict(pos=[1.3, 5.95, 0.0]), round(SHUT * .75, 3), 'line'], [0, dict(hands=R6(.2, .62))], [round(SHUT * .3, 3), dict(hands=R6(.5, .92)), .15, 'both'], [round(SHUT - .1, 3), dict(hands=R6(.12, .7)), .08, 'both']]), hands=R6(.5, .92), grip='fist'))

# 7  end on the clue: the open casement, and the night air on the dishes below it
shot(DUR[6], 'lab_1928', 'FMB_MEDIUM_STORY', (-.5, 5.0, 1.62), 2.7, -8, [tower(True), door(0.0)], subject='tower', dark=0.0, closeup=True,
     sfx=[['sleeve whoosh', .05, -20]], fx=[air((-.42, 5.25, 2.0), 'beam', power=.5, col=[.55, .75, 1.6]), air((-.5, 4.9, 1.65), n=90, col=[.8, .9, 1.4])])

places = dict(lab_1928=dict(theme='warm_afternoon_int', subjects=dict(tower=[[-.75, 4.6, .92], [-.45, 4.8, 1.4]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]], boss=[[0, 4.1, 0.0], [.9, 4.5, 1.86]])),
                           petri_world=dict(theme='warm_afternoon_int', subjects=dict(agar=[[-1.0, 3.0, .9], [1.0, 4.8, 1.2]])))
for name, p in places.items():
    mine = [s for s in SHOTS if s['location'] == name]
    spec = dict(id=name, template='env', seed=7, res=[540, 960], samples=24, assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind=name, opts={}), clear_view=False, **p,
                shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=s['camera']['fstop'], focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in mine])
    json.dump(spec, open(f'{W}/scene_specs/{name}.json', 'w'), indent=1)
json.dump(dict(shots=SHOTS, total_s=round(t0, 3)), open(W + '/shots.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1)
# sound: studio/sound_mix.py makes and places every event, the room tone and the music, and lowers them under the voice
# f below 0: the sound leads its picture (a J-cut)
EV = [dict(shot=s['id'], sound=n, t=round(max(0, s['start'] + f * s['duration']), 3), level_db=db) for s in SHOTS for n, f, db in s['sfx']]
J = .22
json.dump(dict(total_s=round(t0, 3), events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, stop=SLAM, rows=[[0, CUTS[1] - J, 'hook_mystery'], [CUTS[1] - J, CUTS[2], 'micro_creepy'], [CUTS[2], CUTS[3], 'silence_drop'], [CUTS[3], CUTS[4], 'reveal_wonder'], [CUTS[4], CUTS[5], 'chaos_comedy'], [CUTS[5], SLAM, 'hook_mystery'], [SLAM, round(t0, 3), 'silence_drop']])), open(W + '/audio.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
