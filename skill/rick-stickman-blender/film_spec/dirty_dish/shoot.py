"""Rows 1 and 2 of Dirty Dish, set by hand: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir>"""
import json, os, sys

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
COUNTER = .92
CAST = dict(doctor=dict(who='man', cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#8a8580', seed='fleming', hair='curly', skin=.25))))
r = lambda v: [round(float(x), 3) for x in v]


def man(x, y, act='idle', expr='happy', R=None, L=None, held=None, look=None, t=.3, moves=None):
    d = dict(act=act, expr=expr, t=t, pos=[x, y, 0.0], face=r(look or (x, y - 2)))
    h = {k: (v if isinstance(v, dict) else r(v)) for k, v in (('R', R), ('L', L)) if v is not None}
    if h: d.update(hands=h, grip='fist')
    if held: d['held'] = dict(kind=held, hand='R', deg=0)
    if moves: d['moves'] = moves
    return d


BX, BY = -.2, 4.82   # the middle of the basin


def heap(**opts): return dict(id='heap', kind='dish_heap', at=[BX, BY], z=COUNTER, yaw=0, opts=opts)
def sponge(x=.52, y=4.54, z=COUNTER): return dict(id='sponge', kind='sponge', at=[x, y], z=z, yaw=12, opts={})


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
# the look: the sink, still
shot(1.0, cam((0, V(-.95, 1.95, 2.3), V(.14, 4.7, 1.1), 30), (1.0, V(-.92, 2.0, 2.28), V(.14, 4.7, 1.1), 31)), [heap(), sponge(), door()], doctor=man(.62, 4.34, act='shrug', expr='happy', look=(.3, 2)))
shot(1.0, cam((0, V(-.6, 3.55, 1.98), V(-.16, 4.79, .99), 47), (1.0, V(-.58, 3.6, 1.96), V(-.16, 4.79, .99), 49)), [heap(), sponge(), door()], subject='heap')

SPEC = dict(id='sink', template='env', theme='warm_afternoon_int', seed=7, res=[540, 960], samples=24, subjects=dict(heap=[[-.7, 4.55, .75], [.3, 5.1, 1.2]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]]), assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind='sink_room', opts={}), clear_view=False,
            shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=4, focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in SHOTS])
json.dump(dict(shots=SHOTS, total_s=round(t0, 3)), open(W + '/shots.json', 'w'), indent=1); json.dump(SPEC, open(W + '/scene_specs/sink.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1)
print(len(SHOTS), 'shots', round(t0, 2), 's')
