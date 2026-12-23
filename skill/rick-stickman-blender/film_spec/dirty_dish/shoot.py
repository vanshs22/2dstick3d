"""Rows 1 and 2 of Dirty Dish, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir>"""
import json, math, os, sys

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
COUNTER = .92
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#8a8580', seed='fleming', hair='curly', skin=.25))))
r = lambda v: [round(float(x), 3) for x in v]


def man(x, y, act='idle', expr='happy', R=None, held=None, look=None, t=.3, moves=None):
    d = dict(act=act, expr=expr, t=t, pos=[x, y, 0.0], face=r(look or (x, y - 2)))
    if R is not None: d.update(hands=dict(R=R if isinstance(R, dict) else r(R)), grip='fist')
    if held: d['held'] = dict(dict(hand='R', deg=0, size=1 / 1.2), **held)   # size: the thing keeps its own, not the drawing's
    if moves: d['moves'] = moves
    return d


def reach(x, y, keys, **kw):
    """a man whose hand goes places: keys = [(at, point, lasts)]. The staged hand is where it is on the still frame"""
    now = keys[0][1]
    for at, to, lasts in keys[1:]:
        k = min(1, max(0, (.5 - at) / lasts)) if lasts else float(.5 >= at); now = [a + (b - a) * k * k * (3 - 2 * k) for a, b in zip(now, to)]
    moves = [[0, dict(hands=dict(R=r(keys[0][1])))]] + [[at, dict(hands=dict(R=r(to))), lasts, 'both'] for at, to, lasts in keys[1:]]
    return man(x, y, R=now, moves=moves + kw.pop('walk', []), **kw)


BX, BY = -.2, 4.82   # the middle of the basin
LIE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/settled/sink.json')))
def lies(k): _, _, p, q = LIE[k]; return dict(pos=r((BX + p[0], BY + p[1], COUNTER + p[2])), rot=r(q))


def heap(*having): return dict(id='heap', kind='dish_heap', at=[BX, BY], z=COUNTER, yaw=0, opts=dict(having=list(having)))
SPONGE, WET = dict(pos=[.45, 4.53, COUNTER], rot=[0, 0, .2]), dict(pos=[.17, 4.6, .8], rot=[0, 0, .9])   # on the edge, then in the water
def sponge(at): return dict(id='sponge', kind='sponge', at=at['pos'][:2], z=at['pos'][2], yaw=round(math.degrees(at['rot'][2]), 2), opts={})


def door(open=0.0, moves=None):
    a = dict(id='door', kind='lab_door', at=[1.3, 5.05], z=0.0, yaw=0, opts=dict(open=open))
    if moves: a['moves'] = moves
    return a


def cam(*keys):   # (t, eye, aim, lens)
    return [dict(t=t, loc=r(e), tgt=r(a), lens=l, focus=round(sum((p - q) ** 2 for p, q in zip(e, a)) ** .5, 3), pull=False) for t, e, a, l in keys]


SHOTS, t0 = [], 0.0
def shot(dur, path, assets, subject='doctor', energy=3, light=None, sfx=(), drip=True, **chars):
    global t0
    i = f'shot_{len(SHOTS) + 1:03d}'; k = path[0]; c = dict(loc=k['loc'], tgt=k['tgt'], lens=k['lens'], fstop=4, focus=k['focus'])
    fx = [dict(kind=q, t=0, pos=[BX, 1.285, -(BY + .04)], power=.22) for q in ('drip', 'ring')] if drip else []
    SHOTS.append(dict(id=i, start=round(t0, 3), duration=dur, scene='sink', location='sink', subject=subject, size='MS', shot='MS', movement='none', camera=c, camera_path=path, characters=chars, assets=assets, state={}, energy=energy, settle=False, still=.5, char_scale=1.2, light_mod=light, fx=fx, sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[]))
    t0 += dur


V = lambda x, y, z: (x, y, z)
high = lambda a, b: cam((0, V(-.75, 2.15, 2.75), V(.14, 4.68, .98), a - 1), (b, V(-.72, 2.28, 2.68), V(.1, 4.7, .97), a + 1))
AIR, OVER = [.4, 4.3, .98], [.0, 4.3, 1.0]   # hand points on his side of the counter
# 1  a hand brings one more lab dish and sets it on the heap
shot(1.5, high(31, 1.5), [heap(), sponge(SPONGE), door()], sfx=[['glass clink', .66, -20]],
     doctor=reach(.44, 4.3, [(0, AIR, 0), (.1, OVER, .5), (.72, [.25, 4.3, 1.0], .25)], expr='worried', look=(-.6, 2), held=dict(kind='lab_dish', drop=dict(t=.62, lasts=.16, arc=.04, **lies('added')))))
# 2  will it hold? It holds. Then the sponge, as if he meant it
shot(1.45, cam((0, V(-.55, 1.7, 2.45), V(.27, 4.55, 1.1), 32), (1.45, V(-.4, 1.85, 2.3), V(.33, 4.5, 1.12), 37)), [heap('added'), door()],
     doctor=reach(.6, 4.3, [(0, [.25, 4.3, 1.0], 0), (.2, [.44, 4.3, .98], .22), (.52, [.3, 4.3, 1.05], .3)], expr='worried', look=(-.5, 2.4), held=dict(kind='sponge', pick=dict(t=.44, **SPONGE))))
# 3  drops it in the water and shrugs
shot(.92, cam((0, V(-.4, 1.85, 2.3), V(.33, 4.5, 1.12), 37), (.92, V(-.4, 1.9, 2.29), V(.33, 4.5, 1.12), 38)), [heap('added'), door()], sfx=[['splash', .4, -16]],
     doctor=man(.6, 4.3, act='shrug', expr='happy', look=(0, 2), held=dict(kind='sponge', hand='L', drop=dict(t=.12, lasts=.3, arc=.08, **WET))))
# 4  into the lab dishes
p = lies('added')['pos']
shot(2.39, cam((0, V(-.44, 4.1, 2.5), V(p[0] + .02, p[1], p[2]), 58), (2.39, V(-.38, 4.3, 2.28), V(p[0] + .02, p[1], p[2]), 74)), [heap('added'), sponge(WET), door()], subject='heap')
# 5  one more, thrown, like a teenager
shot(1.81, cam((0, V(-1.2, 1.7, 1.8), V(.25, 4.4, 1.12), 29), (1.81, V(-1.15, 1.8, 1.8), V(.22, 4.42, 1.12), 30)), [heap('added'), sponge(WET), door()], sfx=[['sleeve whoosh', .3, -20], ['glass clink', .72, -17]],
     doctor=reach(.4, 3.95, [(0, [.3, 3.95, .8], 0), (.16, [.08, 3.95, 1.25], .2), (.55, [.3, 3.95, 1.5], .2)], expr='happy', look=(-.9, 2.6), held=dict(kind='lab_dish', drop=dict(t=.3, lasts=.42, arc=.16, spin=1, **lies('tossed')))))
# 6  case in hand; the door opens away from the counter; out he goes
shot(1.23, [dict(k, on='door') for k in cam((0, V(-.1, 1.2, 1.6), V(.8, 4.6, 1.1), 28), (1.23, V(.0, 1.35, 1.6), V(.95, 4.7, 1.1), 30))],
     [heap('added', 'tossed'), sponge(WET), door(0, [[0, dict(open=0)], [.08, dict(open=1.5), .3, 'out']])], sfx=[['door opens', .1, -18], ['footsteps on tile', .35, -24]],
     doctor=man(.73, 4.3, act='walk', expr='happy', R=dict(local=[.2, .62]), held=dict(kind='suitcase', size=1), look=(2.4, 4.3), moves=[[0, dict(pos=[.55, 4.3, 0.0])], [.3, dict(pos=[1.27, 4.32, 0.0]), .4, 'in'], [.7, dict(pos=[1.27, 4.88, 0.0]), .3, 'line']]))
# 7  the door shuts; we stay with the dishes
shot(1.1, cam((0, V(-.75, 1.95, 2.55), V(.42, 4.72, 1.05), 29), (1.1, V(-.7, 2.1, 2.5), V(.4, 4.74, 1.04), 30)), [heap('added', 'tossed'), sponge(WET), door(1.5, [[0, dict(open=1.5)], [.05, dict(open=0), .28, 'in']])], subject='heap', light=dict(key_scale=.35), energy=1, sfx=[['door shuts', .3, -14], ['pop', .75, -28]])

SPEC = dict(id='sink', template='env', theme='warm_afternoon_int', seed=7, res=[540, 960], samples=24, subjects=dict(heap=[[-.7, 4.55, .75], [.3, 5.1, 1.2]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]]), assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind='sink_room', opts={}), clear_view=False,
            shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=4, focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in SHOTS])
json.dump(dict(shots=SHOTS, total_s=round(t0, 3)), open(W + '/shots.json', 'w'), indent=1); json.dump(SPEC, open(W + '/scene_specs/sink.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1)
# sound: studio/sound_mix.py makes and places every event, the room tone and the music, and lowers them under the voice
EV = [dict(shot=s['id'], sound=n, t=round(s['start'] + f * s['duration'], 3), level_db=db) for s in SHOTS for n, f, db in s['sfx']]
json.dump(dict(total_s=round(t0, 3), events=EV, ambience=dict(sink='quiet room'), music=dict(mood='playful', answer=None, rows=[[0, SHOTS[3]['start'], 2], [SHOTS[3]['start'], SHOTS[4]['start'], 1], [SHOTS[4]['start'], SHOTS[6]['start'], 4], [SHOTS[6]['start'], round(t0, 3), 1]])), open(W + '/audio.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
