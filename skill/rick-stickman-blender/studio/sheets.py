"""sheets: the pages a producer signs besides the storyboard: every person from three sides, every built object from four sides and close, every place without people.
    python3 studio/sheets.py castfilm <film dir> <new dir>                a one-location film with everybody in a row, seen from the front, the side and the back. Then: studio.py cast, export_shots.py, bake.py, render.mjs --w 1920 --h 405 (twelve people fit)
    python3 studio/sheets.py placefilm <film dir> <new dir> [kinds]       every place the skill can build, gated and lit without a story. Then the same steps
    python3 studio/sheets.py views <film dir> <export dir> <views.json>   cameras for the objects and places of an exported film. Then: render.mjs <export> --views views.json --w 960 --h 540
    python3 studio/sheets.py package <film dir> <stills> <cast stills> <view stills> <check dir> <out dir>   puts everything together with the plans read from the film files"""
import copy, json, math, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
J = lambda f, n: json.load(open(os.path.join(f, n + '.json')))


def castfilm(film, out):
    os.makedirs(out + '/scene_specs', exist_ok=True); C = J(film, 'cast'); base = copy.deepcopy(J(film, 'shots')['shots'][0]); ids = list(C); n = len(ids); X = [(i - (n - 1) / 2) * .98 for i in range(n)]; S = []
    for k, (sid, turn) in enumerate((('front', (0, -40)), ('side', (40, 0)), ('back', (0, 40)))):
        ppl = {i: dict(act='idle', expr='neutral', t=.3, pos=[x, 7.0, 0], face=[x + turn[0], 7.0 + turn[1]], **(dict(view='side', dir=1) if sid == 'side' else {})) for i, x in zip(ids, X)}; cam = dict(loc=[0, -6, 1.25], tgt=[0, 7.0, 1.08], lens=round(12.45 * 13 / 1.28), fstop=11, focus=13)
        s = copy.deepcopy(base); s.update(id=sid, start=k * 2.0, duration=2.0, scene='studio', location='studio', subject=ids[0], shot='WS', movement='none', camera=cam, camera_end=None, characters=ppl, assets=[], keys=[], must_see=[], craft=[], light_mod=None, transition='cut'); S.append(s)
    json.dump(dict(shots=S), open(out + '/shots.json', 'w'), indent=1); shutil.copy(film + '/cast.json', out + '/cast.json')
    f = next(os.path.join(film, 'scene_specs', x) for x in sorted(os.listdir(film + '/scene_specs'))); sp = json.load(open(f)); keep = {k: sp[k] for k in ('res', 'samples', 'zfight_fix', 'zfight', 'scene_gate')}
    sp = dict(keep, id='studio', template='env', theme='cool_interior', seed=1, subjects={ids[0]: [[-1, 6.8, 0], [1, 7.2, 1.9]]}, assets=[], cast_dir=os.path.abspath(out + '/cast'), bounds=None, clear_view=False, env=dict(kind='office_modern', opts=dict(size=[max(9, n * 1.05 + 1.5), 9.0, 3.4], floor=['concrete', '#b8b2a8'], wall=['plaster', '#b9bdc2'], dress=[], win=[])),
        shots=[dict(id=s['id'], shot='WS', subject=ids[0], purpose='sheet', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=11, focus=13), faces=[], also=[], assets=[], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in S])
    json.dump(sp, open(out + '/scene_specs/studio.json', 'w'), indent=1); print('cast film', out, n, 'people')


def placefilm(film, out, kinds=''):
    """every place the skill can build, one person in it for size, one lens at eye height and one low and wide. Shows a weak builder before any story uses it"""
    sys.path.insert(0, os.path.join(HERE, '..', 'tools')); import env_builders as eb
    os.makedirs(out + '/scene_specs', exist_ok=True); base = J(film, 'shots')['shots'][0]; C = J(film, 'cast'); who = list(C)[0]; S = []; cdir = os.path.abspath(out + '/cast')
    for k in kinds.split(',') if kinds else eb.ENVS:
        m = eb.layout(k); x, y = m['stage']; z = m['z']; b = m['bounds']; T = []
        for n, (dx, back, up, aim, lens) in enumerate(((-.8, 5.2, 1.7, 1.5, 18), (1.3, 4.0, .55, 2.0, 15))):
            loc = [round(max(b[0] + .3, min(b[1] - .3, x + dx)), 2), round(max(b[2] + .2, y - back), 2), z + up]; tgt = [x + (.5 if n == 0 else -.7), y + 5.0 if m['ext'] else y + 1.5, z + aim]
            cam = dict(loc=loc, tgt=tgt, lens=lens, fstop=11, focus=round(math.dist(loc, (x, y, z + 1)), 2)); ch = {who: dict(act='idle', expr='neutral', t=.3, pos=[x, y, z], face=[loc[0], loc[1]])}
            q = copy.deepcopy(base); q.update(id=f'{k}_{n}', start=len(S) * 2.0, duration=2.0, scene=k, location=k, subject=who, shot='WS', movement='none', camera=cam, camera_end=None, characters=ch, assets=[], must_see=[], craft=[], light_mod=None); S.append(q); T.append(q)
        sp = dict(res=[540, 960], samples=8, zfight_fix=False, zfight=False, scene_gate=False, id=k, template=m.get('template', 'env'), forest='summer', theme=m['theme'], seed=3, subjects={who: [[x - .5, y - .3, z], [x + .5, y + .3, z + 1.9]]}, assets=[], cast_dir=cdir, bounds=None, clear_view=False, env=dict(kind=k, opts={}),
            shots=[dict(id=q['id'], shot='WS', subject=who, purpose='sheet', camera=dict(loc=q['camera']['loc'], target=q['camera']['tgt'], lens=q['camera']['lens'], fstop=11, focus=q['camera']['focus']), faces=[], also=[], assets=[], narration='', chars=[dict(id=who, **q['characters'][who])]) for q in T])
        json.dump(sp, open(f'{out}/scene_specs/{k}.json', 'w'), indent=1)
    json.dump(dict(shots=S), open(out + '/shots.json', 'w'), indent=1); json.dump({who: C[who]}, open(out + '/cast.json', 'w'), indent=1); print('place film', out, len(S), 'shots')


def views(film, exp, out):
    M = json.load(open(exp + '/manifest.json')); L = J(film, 'locations'); A = {(a['location'], a['id']): a for a in J(film, 'assets')['assets']}; V = []; K = lambda p: [p[0], p[2], -p[1]]
    def cam(vid, base, p, q, lens, fstop=11): e = dict(eye=K(p), aim=K(q), lens=lens, roll=0); V.append(dict(id=vid, glb=base['id'], place=base['place'], start=0, duration=1, a=e, b=e, focus=math.dist(p, q), fstop=fstop, people=False))
    for pl, l in L.items():
        ss = [s for s in M['shots'] if s['place'] == pl]; wide = min(ss, key=lambda s: s['a']['lens']); ex = [s for s in ss if s['a']['lens'] <= wide['a']['lens'] + 8][0]; e = ex['a']['eye']; t = ex['a']['aim']; p, q = [e[0], -e[2], e[1]], [t[0], -t[2], t[1]]; a0 = math.atan2(q[1] - p[1], q[0] - p[0]); d = math.dist(p[:2], q[:2])
        for k, (turn, up) in enumerate(((0, 0), (28, 0), (-28, 0))): a = a0 + math.radians(turn); cam(f'env_{pl}_{k}', ex, p, [p[0] + d * math.cos(a), p[1] + d * math.sin(a), q[2] + up], 15)
        for name, bx in l['subjects'].items():
            if (pl, name) not in A and not any(name in s for s in ('hoist', 'bad_hoist', 'lift')): continue
            b = [s for s in ss if name in str(J(film, 'shots')['shots'][[x['id'] for x in M['shots']].index(s['id'])].get('assets'))] or ss; lo, hi = bx; c = [(x + y) / 2 for x, y in zip(lo, hi)]; size = [y - x for x, y in zip(lo, hi)]; r = math.dist(lo, hi) / 2
            for k, az in enumerate((-90, -50, -130, -20)): h = math.radians(az); R = r * 1.95; cam(f'asset_{pl}-{name}_{k}', b[0], [c[0] + R * math.cos(h), c[1] + R * math.sin(h), max(.4, c[2] + r * .12)], c, 24)
    json.dump(V, open(out, 'w'), indent=1); print(len(V), 'views')


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'package': import package; package.make(*a[2:])
    else: dict(castfilm=castfilm, placefilm=placefilm, views=views)[a[1]](*a[2:])
