"""Rows 1 and 2 of Dirty Dish, third telling, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir>"""
import json, os, sys

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
COUNTER = .92; PX, PY = -.72, 4.72   # where the pile stands
TOP = (PX + .04, PY, COUNTER + .59)  # its top dish (9 dishes)
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#8a8580', seed='fleming', hair='curly', skin=.25))))
r = lambda v: [round(float(x), 3) for x in v]


def man(x, y, act='idle', expr='happy', R=None, L=None, held=None, look=None, t=.3, moves=None):
    d = dict(act=act, expr=expr, t=t, pos=[x, y, 0.0], face=r(look or (x, y - 2)))
    h = {k: (v if isinstance(v, dict) else r(v)) for k, v in (('R', R), ('L', L)) if v is not None}
    if h: d.update(hands=h, grip='fist')
    if held: d['held'] = dict(kind=held, hand='R', deg=0)
    if moves: d['moves'] = moves
    return d


def wash(moves=None, **opts):
    a = dict(id='wash', kind='washup', at=[PX, PY], z=COUNTER, yaw=0, opts=dict(n=9, **opts))
    if moves: a['moves'] = moves
    return a


def door(open=0.0, moves=None):
    a = dict(id='door', kind='lab_door', at=[1.3, 5.05], z=0.0, yaw=0, opts=dict(open=open))
    if moves: a['moves'] = moves
    return a


def cam(*keys):   # (t, eye, aim, lens)
    return [dict(t=t, loc=r(e), tgt=r(a), lens=l, focus=round(sum((p - q) ** 2 for p, q in zip(e, a)) ** .5, 3), pull=False) for t, e, a, l in keys]


SHOTS, t0 = [], 0.0
def shot(dur, path, assets, subject='doctor', energy=3, light=None, sfx=(), **chars):
    global t0
    i = f'shot_{len(SHOTS) + 1:03d}'; k = path[0]; c = dict(loc=k['loc'], tgt=k['tgt'], lens=k['lens'], fstop=4, focus=k['focus'])
    SHOTS.append(dict(id=i, start=round(t0, 3), duration=dur, scene='sink', location='sink', subject=subject, size='MS', shot='MS', movement='none', camera=c, camera_path=path, characters=chars, assets=assets, state={}, energy=energy, settle=False, still=.5, char_scale=1.2, light_mod=light, fx=[], sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[]))
    t0 += dur


V = lambda x, y, z: (x, y, z)
# 1a: high over the pile; a hand lays one more dish on top, the pile sways
up = (.2, -.08, .16)
shot(1.15, cam((0, V(-1.2, 2.2, 2.35), V(-.42, 4.62, 1.38), 36), (1.15, V(-1.15, 2.35, 2.3), V(-.45, 4.64, 1.38), 38)),
     [wash([[0, dict(top=list(up))], [.12, dict(top=[0, 0, 0], lean=0), .4, 'in'], [.55, dict(lean=.1), .16, 'out'], [.73, dict(lean=-.055), .15, 'both'], [.9, dict(lean=.02), .1, 'both']], top=list(up))],
     doctor=man(-.04, 4.36, expr='worried', R=(TOP[0] + .2, TOP[1] - .08, TOP[2] + .12), L=(TOP[0] + .2, TOP[1] - .08, TOP[2] + .12), look=(-.7, 4.7)))
# 1b: pull back: the whole mess; he holds the sponge as if he meant it
sp = (.55, -.38, .3)
shot(1.15, cam((0, V(.15, 1.45, 1.95), V(-.22, 4.55, 1.22), 33), (1.15, V(.15, 1.25, 1.92), V(-.2, 4.55, 1.2), 31)),
     [wash([[0, dict(sponge=[.42, -.14, .04])], [.1, dict(sponge=list(sp)), .35, 'out']], sponge=[.42, -.14, .04])],
     doctor=man(.14, 4.2, expr='worried', R=(PX + sp[0], PY + sp[1], COUNTER + sp[2]), look=(-.3, 2.5)))
# 1c: drops it, shrugs
shot(1.2, cam((0, V(.15, 1.25, 1.92), V(-.2, 4.55, 1.2), 31), (1.2, V(.12, 1.35, 1.9), V(-.2, 4.55, 1.2), 32)),
     [wash([[0, dict(sponge=list(sp))], [.04, dict(sponge=[.95, -.05, -.14]), .3, 'in']], sponge=list(sp))],
     doctor=man(.14, 4.2, act='shrug', expr='happy', look=(0, 2)))
# 2a: into the top dish: it is crawling
jig = [[0, dict(jig=0)]] + [[round(.08 + .115 * k, 3), dict(jig=(1 if k % 2 == 0 else -1) * .22), .11, 'both'] for k in range(8)]
shot(1.55, cam((0, V(-.55, 3.95, 2.12), V(TOP[0], TOP[1], TOP[2] - .02), 52), (1.55, V(-.62, 4.2, 2.02), V(TOP[0], TOP[1], TOP[2] - .02), 64)), [wash(jig, jig=0)], subject='wash')
# 2b: one more, thrown from where he stands, like a teenager
start = (1.0, -.5, .1); arc = (.55, -.3, .75)
shot(1.55, cam((0, V(.3, 1.2, 1.75), V(-.22, 4.55, 1.3), 30), (1.55, V(.25, 1.3, 1.75), V(-.26, 4.58, 1.3), 31)),
     [wash([[0, dict(loose=list(start), loose_r=0)], [.18, dict(loose=list(arc), loose_r=3.2), .2, 'out'], [.38, dict(loose=[.07, 0, .66], loose_r=6.283), .2, 'in'], [.58, dict(lean=.13), .12, 'out'], [.71, dict(lean=-.07), .13, 'both'], [.85, dict(lean=.02), .12, 'both']], loose=list(start))],
     doctor=man(.2, 4.2, expr='happy', R=(PX + .52, PY - .45, COUNTER + .66), L=(PX + .52, PY - .45, COUNTER + .66), look=(-1, 3.4)))
# 2c: coat on, case in hand, off to the door
shot(1.55, [dict(k, on='door') for k in cam((0, V(0, 1.0, 1.5), V(.72, 4.7, 1.1), 26), (1.55, V(.1, 1.15, 1.5), V(.85, 4.75, 1.1), 28))],
     [wash(loose=[.07, 0, .66], loose_r=6.283), door(0, [[0, dict(open=0)], [.25, dict(open=1.5), .35, 'out']])],
     doctor=man(.15, 4.05, act='walk', expr='happy', R=dict(local=[.2, .62]), held='suitcase', look=(1.6, 4.9), moves=[[0, dict(pos=[.15, 4.05, 0.0])], [0, dict(pos=[1.35, 5.1, 0.0]), 1.0, 'line']]))
# 2d: the door shuts; the dishes are left alone in the dusk
shot(.95, cam((0, V(0, 1.55, 1.5), V(-.35, 4.7, 1.2), 30), (.95, V(-.5, 2.2, 1.65), V(-.68, 4.72, 1.28), 34)),
     [wash(loose=[.07, 0, .66], loose_r=6.283), door(1.5, [[0, dict(open=1.5)], [.05, dict(open=0), .3, 'in']])], subject='wash', light=dict(key_scale=.35), energy=1)

SPEC = dict(id='sink', template='env', theme='warm_afternoon_int', seed=7, res=[540, 960], samples=24, subjects=dict(wash=[[-.95, 4.55, .9], [-.45, 4.9, 1.5]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]]), assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind='sink_room', opts={}), clear_view=False,
            shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=4, focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in SHOTS])
json.dump(dict(shots=SHOTS, total_s=round(t0, 3)), open(W + '/shots.json', 'w'), indent=1); json.dump(SPEC, open(W + '/scene_specs/sink.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
