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


TXY, TN = (-.8, 4.68), 24   # the tower of dishes on the bench
TOP = [TXY[0] + .09, TXY[1], round(.92 + TN * .029, 3)]
tower = lambda top=True: thing('tower', 'dish_tower', TXY, .92, n=TN, top=top, lean=.09)
door = lambda open_=0.0, moves=None: thing('door', 'lab_door', (1.3, 5.58), 0.0, moves, open=open_, hollow=True)
air = lambda p, k='motes', **o: dict(kind=k, t=0, pos=r(p), **o)

SHOTS, t0 = [], 0.0
def shot(dur, place, template, aim, distance, side, assets=(), subject='doctor', fx=(), sfx=(), dark=None, closeup=False, lens=None, **extra):
    global t0
    keys, L, fstop = cine.shot(template, aim, distance, side); L = lens or L; chars = {k: extra.pop(k) for k in list(extra) if k in CAST}
    path = [dict(t=round(f * dur, 3), loc=e, tgt=r(aim), lens=L, focus=round(sum((p - q) ** 2 for p, q in zip(e, aim)) ** .5, 3), pull=False) for f, e in keys]; c = dict(loc=path[0]['loc'], tgt=path[0]['tgt'], lens=L, fstop=fstop, focus=path[0]['focus'])
    SHOTS.append(dict(id=f'shot_{len(SHOTS) + 1:03d}', start=round(t0, 3), duration=dur, scene=place, location=place, subject=subject, size='MS', shot='MS', movement='none', template=template, camera=c, camera_path=path, characters=chars, assets=list(assets), state={}, energy=3, settle=False, still=.5, char_scale=1.2, light_mod=None, twos=True, dark=dark, closeup=closeup, fx=list(fx), sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[], **extra))
    t0 += dur


# 1  "This man never washed his dishes": low, past glass in the dark foreground, at a tower of dishes; he sets one more on top without a care
shot(1.8, 'lab_1928', 'HERO_HOOK_LOW', (-.37, 4.6, 1.36), 5.4, -12, [tower(False), door(), thing('near', 'near_glass', (-1.52, 1.9))], sfx=[['glass clink', .66, -14]], fx=[air((-.9, 3.6, 1.9), n=40)],
     doctor=man(-.02, 4.3, act='stack_casual', expr='smug', look=(-.9, 1.0), held=dict(kind='lab_dish', hand='L', size=1.5 / 1.2, drop=dict(t=.82, lasts=.1, arc=.03, pos=r(TOP), rot=[0, 0, 0]))))
# 2  "and it saved millions of lives": no sponge. What that dish became, warming a night ward, and the people in it
bed = lambda x, y, act='cheer': dict(act=act, expr='happy', t=.3, pos=[x, y, .14], face=[x * .3, 1.0], scale=.95)
shot(2.0, 'ward_1928', 'CONTRAST_METAPHOR_CUTAWAY', (0, 4.4, .98), 4.3, 14, subject='ward', sfx=[['bright sting', -.1, -18]], abed=['sick_girl', 'sick_boy', 'sick_man'],
     fx=[air((0, 2.9, 1.35), 'beam', power=.4), air((0, 2.9, 1.28), 'rise', power=.32), air((0, 2.8, 1.4), n=40)],
     sick_girl=bed(-.74, 4.75), sick_boy=bed(.74, 4.75, act='idle'), sick_man=bed(.5, 6.3, act='idle'))
# 3  "crawling with germs": down among them, big ones near, small ones by the mould
germ = lambda kind, p, size, n: dict(kind=kind, t=0, pos=r(p), power=size, n=n)
shot(2.4, 'petri_world', 'MINI_WORLD_DIVE', (-.05, 3.6, .98), 2.35, 6, subject='agar', sfx=[['wet lick', -.08, -14], ['wet lick', .3, -12], ['low rumble', .45, -22], ['wet lick', .68, -12]],
     fx=[germ('germs', (-.1, 2.72, .93), .46, 2), germ('germs2', (.14, 2.9, .93), .42, 1), germ('germs', (-.05, 3.55, .93), .34, 6), germ('germs2', (-.45, 3.9, .93), .3, 3), germ('germs', (.45, 4.55, .93), .2, 7), germ('stink', (-.1, 3.7, .93), .42, 5)])
# 4  from the door side: case in hand, the last dish goes over his shoulder without a look, the corridor waits
A, B, C = [.05, 4.5, 1.62], [-.45, 4.62, 2.02], [TOP[0], TOP[1], round(TOP[2] + .029, 3)]
shot(2.1, 'lab_1928', 'SIDE_TRACK_PROFILE', (.8, 4.7, 1.2), 4.6, -27,
     [tower(True), door(1.5), thing('near', 'near_glass', (-.86, 2.5)), thing('flyer', 'lone_dish', moves=[[0, dict(d=A)], [0, dict(d=B), .5, 'line'], [.5, dict(d=C), .45, 'line']], d=A)],
     sfx=[['sleeve whoosh', .15, -16], ['glass clink', .9, -12], ['footsteps on wood', .3, -20]], fx=[dict(kind='arc', t=0, pos=r(A), a=[A[0], A[2], -A[1]], b=[C[0], C[2], -C[1]], h=.45, lasts=2.1 * .95)],
     doctor=man(.3, 4.25, act='walk', expr='proud', look=(3, 3.9), R=dict(local=[.2, .62]), held=dict(kind='suitcase', size=1), moves=[[0, dict(pos=[-.25, 4.25, 0.0])], [0, dict(pos=[.85, 4.25, 0.0]), 1.0, 'line']]))
# 5  from behind the tower: he is a shape in the lit corridor, the door swings, the room goes to night, the dishes stay
shot(2.2, 'lab_1928', 'WIDE_REVERSE_PAYOFF', (-.12, 4.95, 1.34), 2.49, -44, [tower(True), door(1.5, [[0, dict(open=1.5)], [.6, dict(open=0), .22, 'in']])], subject='tower', dark=.28, closeup=True, shake=.82,
     sfx=[['door shuts', .8, -7], ['soft thud', .82, -9]], fx=[air((TXY[0], TXY[1] - .05, 1.62), 'beam', power=.6), air((TXY[0], TXY[1] - .3, 1.7), n=40)],
     doctor=man(1.45, 5.9, act='walk', expr='happy', look=(1.45, 9), moves=[[0, dict(pos=[1.45, 5.72, 0.0])], [0, dict(pos=[1.45, 6.08, 0.0]), 1.0, 'line']]))

places = dict(lab_1928=dict(theme='warm_afternoon_int', subjects=dict(tower=[[-.9, 4.65, .92], [-.66, 4.85, 1.6]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]])),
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
json.dump(dict(total_s=round(t0, 3), events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, stop=round(at(4) + .6 * SHOTS[4]['duration'], 3), rows=[[0, at(1) - .22, 'hook_mystery'], [at(1) - .22, at(2) - .22, 'reveal_wonder'], [at(2) - .22, at(3), 'micro_creepy'], [at(3), at(4), 'chaos_comedy'], [at(4), round(t0, 3), 'silence_drop']])), open(W + '/audio.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
