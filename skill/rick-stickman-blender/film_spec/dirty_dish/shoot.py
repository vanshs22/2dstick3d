"""Rows 1 and 2 of Dirty Dish in five shots and three worlds, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir>          art_bible.json beside this file says what each shot is for"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio')); import cine

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#6e5f50', seed='fleming', hair='slick', skin=.25, nose=.3, glasses=True, bowtie='#7a2a2a'))),
            sick_girl=dict(who='kid', cast=dict(era='1920s', outfit='girl_child', body=dict(hair='bob', skin=.47))), sick_boy=dict(who='kid', cast=dict(era='1920s', outfit='child', body=dict(hair='part', skin=.49))),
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


# 1  "This man never washed his dishes": low, past glass in the dark foreground; he lifts one more dish, eases it on top of the tower, the tower sways, he grins
H = lambda *p: dict(L=r(p))
UP, SET, REST = H(TOP[0] + .02, TOP[1], TOP[2] + .22), H(TOP[0], TOP[1], TOP[2] + .03), H(-.3, 4.45, 1.05)
shot(1.8, 'lab_1928', 'PARADOX_HOOK', (-.25, 4.6, 1.2), 3.9, -12, [tower(False, [[0, dict(lean=.09)], [.72, dict(lean=.12), .03], [.76, dict(lean=.065), .03], [.8, dict(lean=.09), .04]]), door(), thing('near', 'near_glass', (-1.05, 2.4))],
     sfx=[['glass clink', .72, -11]], fx=[air((-.9, 3.6, 1.9), n=40)],
     still=.72, doctor=dict(man(.01, 4.45, act='idle_smug', expr='neutral', look=(-.6, 1.0), held=dict(kind='lab_dish', hand='L', size=1.4, drop=dict(t=.72, lasts=.05, arc=0, pos=r(TOP), rot=[0, 0, 0])),
                        moves=[[0, dict(hands=REST)], [0, dict(hands=UP), .34, 'both'], [.4, dict(hands=SET), .3, 'both'], [.8, dict(hands=REST), .2, 'both'], [.76, dict(expr='smug')]]), hands=SET, grip='fist'))
# 2  "and it saved millions of lives": what that dish became. A night ward, three in their beds, and the warm light of one vial spreading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
BEDS, VIAL = ((-.1, 4.45, 0), (.15, 5.55, 180), (-.1, 6.65, 0)), (.36, 3.1)   # as in tools/sets_1928.py WARD_BEDS, VIAL
def lying(i, expr):
    x, y, turn = BEDS[i]; d = -1 if turn else 1
    return dict(act='idle', expr=expr, t=.3, pose_mode='lying_in_bed', pos=[round(x - .6 * d, 3), y, .7], face=[x - .6 * d, y - 3], view='front', dir=d, scale=.95)
shot(2.0, 'ward_1928', 'EMOTIONAL_STAKES', (0, 5.0, .85), 6.0, 14, subject='ward', sfx=[['bright sting', -.1, -18]], abed=['sick_girl', 'sick_boy', 'sick_man'],
     furniture=[dict(tag='bed', box=[x - .9, x + .9, y - .5, y + .5]) for x, y, _ in BEDS],
     fx=[air((*VIAL, 1.35), 'beam', power=.4), air((*VIAL, 1.28), 'rise', power=.36), air((VIAL[0], VIAL[1] - .1, 1.4), n=40)],
     sick_girl=lying(0, 'happy'), sick_boy=lying(1, 'closed'), sick_man=lying(2, 'happy'))
# 3  "crawling with germs": crash down among them; they are already at it on the first frame
germ = lambda kind, p, size, n: dict(kind=kind, t=0, pos=r(p), power=size, n=n)
shot(2.4, 'petri_world', 'MICRO_DIVE', (-.05, 3.6, .98), 2.27, 6, subject='agar', sfx=[['wet lick', -.02, -14], ['wet lick', .3, -12], ['low rumble', .45, -22], ['wet lick', .68, -12]],
     fx=[germ('germs', (-.1, 2.72, .93), .46, 2), germ('germs2', (.14, 2.9, .93), .42, 1), germ('germs', (-.05, 3.55, .93), .34, 6), germ('germs2', (-.45, 3.9, .93), .3, 3), germ('germs', (.45, 4.55, .93), .2, 7), germ('stink', (-.1, 3.7, .93), .42, 5)])
# 4  the camera walks beside him: case in the far hand, the near hand winds up and flicks a dish back over the shoulder onto the tower
DROP, LASTS, WALK = .47, .35, (-.05, .75)
C = [TOP[0], TOP[1], round(TOP[2] + .029, 3)]
A = [round(WALK[0] + (WALK[1] - WALK[0]) * DROP - .55, 3), 4.25, .8]   # where the hand lets go
hand = lambda f, z: dict(L=dict(local=[-.3, .62]), R=dict(local=[f, z]))   # [ahead of him, height]
shot(2.1, 'lab_1928', 'ACTION_TRACK', (.1, 4.4, 1.15), 6.4, -10, [tower(True), door(1.5), thing('near', 'near_glass', (-1.35, 2.3))], travel=WALK[1] - WALK[0], still=.1,
     sfx=[['sleeve whoosh', DROP - .06, -10], ['glass clink', DROP + LASTS, -10], ['glass clink', DROP + LASTS + .05, -16], ['footsteps on wood', .05, -18]],
     fx=[dict(kind='arc', t=round(DROP * 2.1, 3), pos=r(A), a=file3(A), b=file3(C), h=.5, lasts=round(LASTS * 2.1, 3))],
     doctor=dict(man(WALK[0], 4.25, act='walk', expr='proud', look=(3, 3.9), held=dict(kind='suitcase', hand='L', size=.75),
                     moves=[[0, dict(pos=[WALK[0], 4.25, 0.0])], [0, dict(pos=[WALK[1], 4.25, 0.0]), 1.0, 'line'], [0, dict(hands=hand(.22, .58))], [.1, dict(hands=hand(.34, .6)), .22, 'both'], [.3, dict(hands=hand(-.46, .66)), .23, 'both'], [.56, dict(hands=hand(-.05, .55)), .2, 'both']]),
                 hands=hand(.22, .58), grip='fist', held2=dict(kind='lab_dish', hand='R', deg=0, size=1.2, drop=dict(t=DROP, lasts=LASTS, arc=.5, spin=1, pos=r(C), rot=[0, 0, 0]))))
# 5  he goes out through the door and pulls it shut behind him; the slam, the lights go, and the camera creeps in on what he left
SHUT = .68
shot(2.2, 'lab_1928', 'SUSPENSE_PAYOFF', (.2, 5.0, 1.48), 2.5, -44, [tower(True), door(1.5, [[0, dict(open=1.5)], [SHUT - .18, dict(open=0), .18, 'in']])], subject='tower', dark=SHUT + .01, closeup=True, shake=SHUT, hold=SHUT + .03,
     sfx=[['footsteps on wood', .02, -18], ['door shuts', SHUT - .02, -6], ['soft thud', SHUT, -9], ['metal tick', SHUT + .04, -16]], fx=[air((TXY[0], TXY[1] - .05, 1.5), 'beam', power=.6), air((TXY[0], TXY[1] - .3, 1.6), n=40)],
     doctor=dict(man(1.0, 5.3, act='walk', expr='happy', look=(1.6, 9), moves=[[0, dict(pos=[1.0, 5.3, 0.0])], [0, dict(pos=[1.3, 5.95, 0.0]), .6, 'line'], [0, dict(hands=dict(R=dict(local=[.2, .62])))], [.28, dict(hands=dict(R=dict(local=[.5, .92]))), .2, 'both'], [.55, dict(hands=dict(R=dict(local=[.12, .7]))), .12, 'both']]), hands=dict(R=dict(local=[.5, .92])), grip='fist'))

places = dict(lab_1928=dict(theme='warm_afternoon_int', subjects=dict(tower=[[-.75, 4.6, .92], [-.45, 4.8, 1.4]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]])),
              ward_1928=dict(theme='ward_night', subjects=dict(ward=[[-1.8, 2.8, .5], [1.8, 6.6, 1.4]])),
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
at = lambda i: SHOTS[i]['start']
json.dump(dict(total_s=round(t0, 3), events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, stop=round(at(4) + SHUT * SHOTS[4]['duration'], 3), rows=[[0, at(1) - .22, 'hook_mystery'], [at(1) - .22, at(2) - .22, 'reveal_wonder'], [at(2) - .22, at(3), 'micro_creepy'], [at(3), at(4), 'chaos_comedy'], [at(4), round(t0, 3), 'silence_drop']])), open(W + '/audio.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
