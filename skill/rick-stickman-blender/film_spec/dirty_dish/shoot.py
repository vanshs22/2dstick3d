"""Rows 1 and 2 of Dirty Dish, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir>"""
import json, math, os, sys

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
COUNTER = .92
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#8a8580', seed='fleming', hair='curly', skin=.25, glasses=True))))
r = lambda v: [round(float(x), 3) for x in v]


def man(x, y, act='idle', expr='happy', R=None, held=None, look=None, t=.3, moves=None):
    d = dict(act=act, expr=expr, t=t, pos=[x, y, 0.0], face=r(look or (x, y - 2)))
    if R is not None: d.update(hands=dict(R=R if isinstance(R, dict) else r(R)), grip='fist')
    if held: d['held'] = dict(dict(hand='R', deg=0, size=1 / 1.2), **held)   # size: the thing keeps its own, not the drawing's
    if moves: d['moves'] = moves
    return d


def reach(x, y, keys, hand='R', face=(), **kw):
    """a man whose hand goes places: keys = [(at, point, lasts)], face = [(at, expression)]. The staged hand is where it is on the still frame"""
    now = keys[0][1]
    for at, to, lasts in keys[1:]:
        k = min(1, max(0, (.5 - at) / lasts)) if lasts else float(.5 >= at); now = [a + (b - a) * k * k * (3 - 2 * k) for a, b in zip(now, to)]
    moves = [[0, dict(hands={hand: r(keys[0][1])})]] + [[at, dict(hands={hand: r(to)}), lasts, 'both'] for at, to, lasts in keys[1:]] + [[at, dict(expr=e)] for at, e in face]
    for at, e in face:
        if at <= .5: kw['expr'] = e
    d = man(x, y, moves=moves, **kw); d.update(hands={hand: r(now)}, grip='fist')
    if 'held' in d: d['held']['hand'] = hand
    return d


BX, BY = -.2, 4.82   # the middle of the basin
LIE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/settled/sink.json')))
def lies(k): _, _, p, q = LIE[k]; return dict(pos=r((BX + p[0], BY + p[1], COUNTER + p[2])), rot=r(q))


def tower(top=False): return dict(id='tower', kind='dish_tower', at=list(TXY), z=COUNTER, yaw=0, opts=dict(top=top))
def heap(*having): return dict(id='heap', kind='dish_heap', at=[BX, BY], z=COUNTER, yaw=0, opts=dict(having=list(having)))
TXY, TN = (-.92, 4.62), 10
TOP = [TXY[0], TXY[1], round(COUNTER + TN * .029, 3)]   # where one more lands on the tower
SPONGE, WET = dict(pos=[-.34, 4.52, COUNTER], rot=[0, 0, .2]), dict(pos=[-.52, 4.62, .8], rot=[0, 0, .9])   # on the edge, then in the water
def sponge(at): return dict(id='sponge', kind='sponge', at=at['pos'][:2], z=at['pos'][2], yaw=round(math.degrees(at['rot'][2]), 2), opts={})


def door(open=0.0, moves=None):
    a = dict(id='door', kind='lab_door', at=[1.3, 5.05], z=0.0, yaw=0, opts=dict(open=open))
    if moves: a['moves'] = moves
    return a


def cam(*keys):   # (t, eye, aim, lens)
    return [dict(t=t, loc=r(e), tgt=r(a), lens=l, focus=round(sum((p - q) ** 2 for p, q in zip(e, a)) ** .5, 3), pull=False) for t, e, a, l in keys]


SHOTS, t0 = [], 0.0
def shot(dur, path, assets, subject='doctor', energy=3, light=None, sfx=(), drip=True, fx=(), dark=None, **chars):
    global t0
    i = f'shot_{len(SHOTS) + 1:03d}'; k = path[0]; c = dict(loc=k['loc'], tgt=k['tgt'], lens=k['lens'], fstop=4, focus=k['focus'])
    fx = [dict(kind=q, t=0, pos=[BX, BY + .04, 1.285], power=.22) for q in ('drip', 'ring')] * bool(drip) + list(fx)
    SHOTS.append(dict(id=i, start=round(t0, 3), duration=dur, scene='sink', location='sink', subject=subject, size='MS', shot='MS', movement='none', camera=c, camera_path=path, characters=chars, assets=assets, state={}, energy=energy, settle=False, still=.5, char_scale=1.2, light_mod=light, twos=True, dark=dark, fx=fx, sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[]))
    t0 += dur


V = lambda x, y, z: (x, y, z)
Y = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]   # a point as the renderer counts: y up
def view(dur, a, b, aim, la, lb, aim2=None): return cam((0, V(*a), V(*aim), la), (dur, V(*b), V(*(aim2 or aim)), lb))
LID = [p for k, (kind, _, p, _) in LIE.items() if kind == 'culture' and k not in ('added', 'tossed')]; P4 = max(LID, key=lambda p: p[2]); P4 = (BX + P4[0], BY + P4[1], COUNTER + P4[2] + .03)

# 1  the hook: a tower of filthy lab dishes, and he puts one more on top
shot(1.6, view(1.6, (-.5, 2.35, 1.62), (-.54, 2.47, 1.6), (-.7, 4.5, 1.27), 31, 33), [tower(), heap(), sponge(SPONGE), door()], sfx=[['glass clink', .62, -14]],
     fx=[dict(kind='glint', t=1.05, power=.6, pos=list((TOP[0] - .09, TOP[1], TOP[2] + .06)))],
     doctor=reach(-.4, 4.3, [(0, [-.62, 4.3, 1.0], 0), (.08, [TOP[0], TOP[1], TOP[2] + .12], .38), (.56, TOP, .08), (.74, [-.66, 4.3, 1.05], .2)], hand='L', face=[(0, 'smug'), (.64, 'surprised'), (.82, 'smug')], look=(-1.0, 2.5), held=dict(kind='lab_dish', drop=dict(t=.64, lasts=.08, pos=r(TOP), rot=[0, 0, 0]))))
# 2  close on the face: the sponge, the disgust, plop
shot(1.3, view(1.3, (.42, 2.85, 1.62), (.36, 2.98, 1.6), (-.38, 4.38, 1.2), 33, 37), [tower(True), heap(), door()], sfx=[['splash', .94, -15]],
     fx=[dict(kind='sweat', t=.55, pos=list((-.42, 4.25, 1.62))), dict(kind='splash', t=1.22, pos=list((WET['pos'][0], WET['pos'][1], .83)), power=.7)],
     doctor=reach(-.45, 4.3, [(0, [-.36, 4.3, 1.0], 0), (.06, [SPONGE['pos'][0], SPONGE['pos'][1], .99], .2), (.34, [-.08, 4.3, .99], .2), (.56, [-.44, 4.3, 1.02], .24)], hand='L', face=[(0, 'neutral'), (.3, 'worried'), (.76, 'smug')], look=(.42, 2.85), held=dict(kind='sponge', pick=dict(t=.26, **SPONGE), drop=dict(t=.82, lasts=.14, arc=.04, **WET))))
# 3  shrugs, from the other side
shot(1.05, view(1.05, (1.3, 3.2, 1.55), (1.22, 3.24, 1.54), (-.45, 4.38, 1.2), 40, 42), [tower(True), heap(), sponge(WET), door()], sfx=[['pop', .2, -24]],
     doctor=man(-.45, 4.3, act='shrug', expr='smug', look=(1.3, 3.2)))
# 4  into one lab dish: it is crawling
shot(2.3, view(2.3, (P4[0] - .1, P4[1] - .5, P4[2] + .68), (P4[0] - .06, P4[1] - .34, P4[2] + .46), P4, 46, 56), [tower(True), heap(), sponge(WET), door()], subject='heap', drip=False, sfx=[['wet lick', .12, -14], ['wet lick', .45, -12], ['low rumble', .6, -22], ['wet lick', .78, -12]],
     fx=[dict(kind=k, t=.1, pos=list((P4[0], P4[1], P4[2])), power=p) for k, p in (('germs', .11), ('germs2', .1), ('stink', .09))])
# 5  side on: the toss flies across us
FROM = [-.04, 4.45, 1.12]; TO = lies('tossed')['pos']
shot(1.4, view(1.4, (-1.75, 3.55, 1.5), (-1.7, 3.6, 1.5), (.1, 4.4, 1.2), 29, 30), [tower(True), heap(), sponge(WET), door()], sfx=[['sleeve whoosh', .28, -16], ['glass clink', .66, -11]],
     fx=[dict(kind='arc', t=.45, pos=FROM, a=Y(FROM), b=Y(TO), h=.2, lasts=.45), dict(kind='glint', t=.92, pos=list((TO[0], TO[1], TO[2] + .1)))],
     doctor=reach(.22, 4.2, [(0, [.2, 4.1, 1.02], 0), (.12, [.3, 3.98, .92], .14), (.28, FROM, .1), (.6, [.2, 4.2, 1.45], .2)], hand='L', face=[(0, 'smug'), (.2, 'worried'), (.34, 'surprised'), (.66, 'proud')], look=(-1.75, 3.55), held=dict(kind='lab_dish', drop=dict(t=.32, lasts=.32, arc=.2, spin=1, **lies('tossed')))))
# 6  case in hand, out through the door
shot(1.55, [dict(k, on='door') for k in view(1.55, (-.25, 1.55, 1.7), (-.15, 1.7, 1.68), (.98, 4.7, 1.12), 31, 33)], [tower(True), heap('tossed'), sponge(WET), door(0, [[0, dict(open=0)], [.06, dict(open=1.5), .26, 'out']])], sfx=[['door opens', .08, -16], ['footsteps on tile', .3, -20]],
     doctor=man(.73, 4.3, act='walk', expr='proud', t=.55, R=dict(local=[.2, .62]), held=dict(kind='suitcase', size=1), look=(2.4, 4.3), moves=[[0, dict(pos=[.55, 4.3, 0.0])], [.28, dict(pos=[1.27, 4.32, 0.0]), .4, 'in'], [.68, dict(pos=[1.27, 4.88, 0.0]), .32, 'line']]))
# 7  lights out: the dishes are left to grow
shot(1.3, view(1.3, (-.66, 2.6, 2.0), (-.66, 2.85, 1.9), (-.52, 4.7, 1.0), 36, 40), [tower(True), heap('tossed'), sponge(WET), door(1.5, [[0, dict(open=1.5)], [.04, dict(open=0), .2, 'in']])], subject='heap', energy=1, dark=.24, fx=[dict(kind='beam', t=.35, pos=[-.7, 4.6, 1.3], power=.5)], sfx=[['door shuts', .22, -8], ['soft thud', .24, -10]])

SPEC = dict(id='sink', template='env', theme='warm_afternoon_int', seed=7, res=[540, 960], samples=24, subjects=dict(heap=[[-1.0, 4.5, .75], [.3, 5.1, 1.3]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]]), assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind='sink_room', opts={}), clear_view=False,
            shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=4, focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in SHOTS])
json.dump(dict(shots=SHOTS, total_s=round(t0, 3)), open(W + '/shots.json', 'w'), indent=1); json.dump(SPEC, open(W + '/scene_specs/sink.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1)
# sound: studio/sound_mix.py makes and places every event, the room tone and the music, and lowers them under the voice
EV = [dict(shot=s['id'], sound=n, t=round(s['start'] + f * s['duration'], 3), level_db=db) for s in SHOTS for n, f, db in s['sfx']]
json.dump(dict(total_s=round(t0, 3), events=EV, ambience=dict(sink='quiet room'), music=dict(mood='playful', answer=None, stop=round(SHOTS[6]['start'] + .28, 3), rows=[[0, SHOTS[3]['start'], 3], [SHOTS[3]['start'], SHOTS[4]['start'], 1], [SHOTS[4]['start'], SHOTS[6]['start'], 4], [SHOTS[6]['start'], round(t0, 3), 1]])), open(W + '/audio.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
