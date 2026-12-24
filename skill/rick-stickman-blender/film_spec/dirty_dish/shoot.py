"""Rows 1 and 2 of Dirty Dish in five shots and three worlds, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir>          art_bible.json beside this file says what each shot is for"""
import json, os, sys

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#6e5f50', seed='fleming', hair='slick', skin=.25, nose=.3, glasses=True, bowtie='#7a2a2a'))))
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


TXY, TN = (-.8, 4.68), 30   # the tower of dishes on the bench
TOP = [TXY[0] + .05, TXY[1], round(.92 + TN * .029, 3)]
tower = lambda top=True: thing('tower', 'dish_tower', TXY, .92, n=TN, top=top, lean=.05)
door = lambda open_=0.0, moves=None: thing('door', 'lab_door', (1.3, 5.58), 0.0, moves, open=open_, hollow=True)
air = lambda p, k='motes', **o: dict(kind=k, t=0, pos=r(p), **o)

SHOTS, t0 = [], 0.0
def shot(dur, place, eye, eye2, aim, lens, assets=(), subject='doctor', fstop=4, fx=(), sfx=(), dark=None, closeup=False, **chars):
    global t0
    k = lambda t, e, l: dict(t=t, loc=r(e), tgt=r(aim), lens=l, focus=round(sum((p - q) ** 2 for p, q in zip(e, aim)) ** .5, 3), pull=False)
    path = [k(0, eye, lens), k(dur, eye2, lens + 1.5)]; c = dict(loc=path[0]['loc'], tgt=path[0]['tgt'], lens=lens, fstop=fstop, focus=path[0]['focus'])
    SHOTS.append(dict(id=f'shot_{len(SHOTS) + 1:03d}', start=round(t0, 3), duration=dur, scene=place, location=place, subject=subject, size='MS', shot='MS', movement='none', camera=c, camera_path=path, characters=chars, assets=list(assets), state={}, energy=3, settle=False, still=.5, char_scale=1.2, light_mod=None, twos=True, dark=dark, closeup=closeup, fx=list(fx), sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[]))
    t0 += dur


# 1  "This man never washed his dishes": low, past glass in the dark foreground, at a tower of dishes; he puts one more on top without a care
shot(1.8, 'lab_1928', V(-1.6, -.7, 1.05), V(-1.55, -.45, 1.07), V(-.44, 4.6, 1.42), 40, [tower(False), door()], fstop=2.2,
     sfx=[['glass clink', .8, -14]], fx=[air((-.9, 3.6, 1.9), n=40)],
     doctor=man(-.12, 4.3, act='stack_casual', expr='smug', look=(-.9, 1.0), held=dict(kind='lab_dish', hand='L', drop=dict(t=.8, lasts=.12, arc=.04, pos=r(TOP), rot=[0, 0, 0]))))
# 2  "and it saved millions of lives": no sponge. What that dish became, warming a night ward
shot(2.0, 'ward_1928', V(0, .25, 2.05), V(0, .7, 1.95), V(0, 4.4, .98), 33, subject='ward', fstop=2.8,
     sfx=[['bright sting', .25, -18]], fx=[air((0, 2.9, 1.35), 'beam', power=.45), air((0, 2.8, 1.4), n=46)])
# 3  "crawling with germs": down among them
shot(2.4, 'petri_world', V(.3, 1.45, 1.82), V(.18, 1.85, 1.66), V(-.1, 3.7, .98), 31, subject='agar', fstop=2.8,
     sfx=[['wet lick', .1, -12], ['wet lick', .42, -12], ['low rumble', .5, -22], ['wet lick', .74, -12]],
     fx=[dict(kind=k, t=0, pos=r(p), power=q) for k, p, q in (('germs', (-.22, 3.45, .93), .5), ('germs2', (.12, 3.2, .93), .42), ('stink', (-.1, 3.7, .93), .42))])
# 4  side on: case in hand, the last dish goes over his shoulder without a look, the corridor waits
A, B, C = [.05, 4.5, 1.62], [-.42, 4.62, 2.0], [TOP[0], TOP[1], round(TOP[2] + .029, 3)]
shot(2.1, 'lab_1928', V(1.95, .7, 1.4), V(1.8, .85, 1.4), V(.22, 4.55, 1.28), 31,
     [tower(True), door(1.5), thing('flyer', 'lone_dish', moves=[[0, dict(d=A)], [0, dict(d=B), .5, 'line'], [.5, dict(d=C), .45, 'line']], d=A)],
     sfx=[['sleeve whoosh', .15, -16], ['glass clink', .9, -12], ['footsteps on wood', .3, -20]], fx=[dict(kind='arc', t=0, pos=r(A), a=[A[0], A[2], -A[1]], b=[C[0], C[2], -C[1]], h=.45, lasts=2.1 * .95)],
     doctor=man(.3, 4.25, act='walk', expr='proud', look=(3, 4.25), R=dict(local=[.2, .62]), held=dict(kind='suitcase', size=1), moves=[[0, dict(pos=[-.25, 4.25, 0.0])], [0, dict(pos=[.85, 4.25, 0.0]), 1.0, 'line']]))
# 5  from behind the tower: he is a shape in the lit corridor, the door swings, the room goes to night, the dishes stay
shot(2.2, 'lab_1928', V(-1.85, 3.15, 1.12), V(-1.78, 3.22, 1.13), V(-.12, 4.95, 1.34), 27, [tower(True), door(1.5, [[0, dict(open=1.5)], [.6, dict(open=0), .22, 'in']])], subject='tower', fstop=2.8, dark=.28, closeup=True,
     sfx=[['door shuts', .8, -8], ['soft thud', .82, -10]], fx=[air((TXY[0], TXY[1] - .05, 1.62), 'beam', power=.6), air((TXY[0], TXY[1] - .3, 1.7), n=40)],
     doctor=man(1.3, 5.9, act='walk', expr='happy', look=(1.3, 9)))

places = dict(lab_1928=dict(theme='warm_afternoon_int', subjects=dict(tower=[[-.9, 4.65, .92], [-.66, 4.85, 1.6]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]])),
              ward_1928=dict(theme='dramatic_interior', subjects=dict(ward=[[-1.8, 2.8, .5], [1.8, 6.6, 1.4]])),
              petri_world=dict(theme='warm_afternoon_int', subjects=dict(agar=[[-1.0, 3.0, .9], [1.0, 4.8, 1.2]])))
for name, p in places.items():
    mine = [s for s in SHOTS if s['location'] == name]
    spec = dict(id=name, template='env', seed=7, res=[540, 960], samples=24, assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind=name, opts={}), clear_view=False, **p,
                shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=s['camera']['fstop'], focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in mine])
    json.dump(spec, open(f'{W}/scene_specs/{name}.json', 'w'), indent=1)
json.dump(dict(shots=SHOTS, total_s=round(t0, 3)), open(W + '/shots.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1)
# sound: studio/sound_mix.py makes and places every event, the room tone and the music, and lowers them under the voice
EV = [dict(shot=s['id'], sound=n, t=round(s['start'] + f * s['duration'], 3), level_db=db) for s in SHOTS for n, f, db in s['sfx']]
at = lambda i: SHOTS[i]['start']
json.dump(dict(total_s=round(t0, 3), events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, stop=round(at(4) + .6 * SHOTS[4]['duration'], 3), rows=[[0, at(1), 2], [at(1), at(2), 4], [at(2), at(3), 1], [at(3), at(4), 3], [at(4), round(t0, 3), 1]])), open(W + '/audio.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
