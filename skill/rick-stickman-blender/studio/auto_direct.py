"""auto_direct: a film module without one coordinate becomes a staged and shot film. The author says who does what to which thing, where to look and how big the shot is; this file finds the free floor, turns people to
each other, puts a hand on the thing, and tries every camera round them against the REAL geometry of the place (scenes/probe.py), so nothing hides a face, no lens looks out of an open wall and no frame is one flat surface.
    BPY=... <python with numpy + embreex> studio/auto_direct.py <film module.py>        writes film/<id>/directed.json; studio.py build reads it
    PLACES = {'shop': dict(kind='workshop', summary='...', things={'clock': dict(kind='cc0:mantel_clock_01', opts=dict(height=.3), on='workbench')})}
    shot   = dict(size='MS', who={'anna': dict(do='grab', at='clock', expr='happy')}, focus='anna', move='push', event='...', understand='...')
    who    : 'action[:phase]' or dict(do, at=thing, look=person|thing|'camera'|'away', on=thing[.part], spot=SPOTS, expr, hold=prop, side='left|right|far')      a person stays where he was until told otherwise
    crowd  : dict(ids=[...], look=..., do=..., expr=..., spot=...)       state: {'hoist': dict(rope='cut')} = builder options of a thing from this shot on     turns: ('#5', 2.2) = it changes in the picture, from word 5 on, in 2.2 s; False = it is already changed when the shot begins
    focus  : person | thing | thing.part | 'crowd' | 'place'             also: more things that must be in the frame     same: 'name of an earlier shot' = its camera again     angle: 'front|side|behind|low|high'
A shot that cannot be shot is an error that says why. Units metres, +Y into the picture, as everywhere in the kit."""
import hashlib, importlib.util, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path[:0] = [p for p in (HERE, os.path.join(ROOT, 'tools')) if p not in sys.path]
import camera_grammar as cg, actions, env_builders as eb
from shot_director import has_action
HANDLE = ('stick', 'handle', 'lever', 'crank')   # parts of a thing that are there for the hand
K = 1.2   # people are drawn 1.2 times their own metres in these places (scene_templates.place_characters)
SPOTS = dict(centre=(0, 0), left=(-1.05, .1), right=(1.05, .1), back=(-.4, 1.7), front=(.5, -1.6), front_left=(-1.0, -1.4), front_right=(1.1, -1.4), back_left=(-1.4, 1.6), back_right=(1.4, 1.6), far=(0, 6.0), far_left=(-2.6, 6.5), far_right=(2.6, 6.5))
# part of a standing person that a size shows (metres from the feet), share of the frame height it fills, where its middle sits (0 bottom .. 1 top), lens list
BODY = dict(ECU=(.92, 1.55, .95), CU=(.80, 1.80, .82), MCU=(.60, 1.82, .78), MS=(.36, 1.84, .78), TWO=(.30, 1.84, .70), OTS=(.40, 1.84, .60), MWS=(.0, 1.86, .74), LOW=(.0, 1.86, .62), POV=(.0, 1.86, .6), WS=(.0, 1.86, .46), HIGH=(.0, 1.86, .36), EWS=(.0, 1.86, .20))
THING = dict(ECU=.88, CU=.64, MCU=.52, MS=.46, TWO=.46, OTS=.4, MWS=.42, LOW=.6, POV=.5, WS=.42, HIGH=.4, EWS=.22); MID = dict(WS=.42, EWS=.34, HIGH=.45, LOW=.44, MWS=.48)
LENS = dict(ECU=(35, 50, 70), CU=(28, 40, 55), MCU=(24, 32, 45), MS=(20, 28, 38), TWO=(20, 26, 35), OTS=(20, 28, 36), MWS=(18, 24, 32), LOW=(16, 20, 26), POV=(20, 28, 36), WS=(16, 20, 26, 32), HIGH=(16, 20, 26), EWS=(15, 18, 22, 28)); WIDE = ('EWS', 'WS', 'HIGH', 'LOW'); ORDER = ['EWS', 'HIGH', 'WS', 'LOW', 'MWS', 'POV', 'TWO', 'MS', 'OTS', 'MCU', 'CU', 'ECU']
SOUND = dict(exhibition_hall='hall', factory='factory', workshop='factory', street_modern='modern', office_modern='modern', living_room='modern')
# words of an event that the drawing must carry: (word, actions that show it, faces that show it)
CARRY = [(r'\bpoint(s|ing)?\b(?! of)', {'point'}, None), (r'\bgasp', {'gasp', 'react'}, None), (r'\bcheer', {'cheer'}, None), (r'\bwalk(s|ing)\b', {'walk', 'carry'}, None), (r'\brun(s|ning)\b(?! (along|up|down|through))', {'run'}, None), (r'\bsmil|\bgrin|\blaugh', None, {'happy', 'smirk', 'grin'}),
         (r'\bfear|\bfrighten|\bafraid|\bterrif', None, {'fearful', 'worried', 'shock'}), (r'\bshock|\bwiden', None, {'shock', 'surprised'}), (r'\bsit(s|ting)\b', {'sit'}, None), (r'\blick', {'lick'}, None), (r'\b(lies|lying) (ill|sick|in bed)', {'lie_down'}, None), (r'\bread(s|ing)\b', {'read'}, None), (r'\bcarr(y|ies|ying)\b', {'carry'}, None)]
# what a beat without written shots draws: role -> (phase, action when the beat gives none, face when it gives none)
ROLE = dict(geography=('main', 'idle', 'neutral'), action=('main', 'operate', 'neutral'), context=('anticipation', 'look', 'neutral'), detail=('contact', None, None), setup=(None, 'idle', 'neutral'), reaction=('main', 'react', 'surprised'), discovery=(None, None, None), overview=('main', 'idle', 'neutral'), human=('main', 'speak', 'neutral'), before=('anticipation', 'idle', 'neutral'), after=('follow', 'idle', 'happy'), threat=('anticipation', 'react', 'worried'))


def load(path): s = importlib.util.spec_from_file_location('film_module', path); M = importlib.util.module_from_spec(s); s.loader.exec_module(M); return M
def out_of(M, path): return getattr(M, 'OUT', None) or os.path.join(ROOT, '..', '..', 'film', os.path.basename(os.path.dirname(os.path.abspath(path))))
def place_spec(pid, p):
    k = p['kind']
    if k not in eb.ENVS: raise SystemExit(f"place '{pid}': no builder for '{k}'. There are: {', '.join(eb.ENVS)}. Build a new one in tools/env_builders.py (skills/env docs) or choose the nearest; never let it pass")
    m = eb.layout(k); return dict(id=pid, template=m.get('template', 'env'), forest=p.get('season', 'summer'), theme=p.get('light') or m['theme'], seed=p.get('seed', 7), subjects=dict(stage=[[m['stage'][0] - .5, m['stage'][1] - .5, m['z']], [m['stage'][0] + .5, m['stage'][1] + .5, m['z'] + 1.8]]), assets=[], shots=[], bounds=None, clear_view=False, scene_gate=False, zfight_fix=False, zfight=False, env=dict(kind=k, opts=p.get('opts', {})))
def who_of(v): d = dict(do=v) if isinstance(v, str) else dict(v); a, _, ph = d.get('do', 'idle').partition(':'); d['do'] = a; d['phase'] = d.get('phase') or ph or None; return d


def written(beat, text):
    """the shots of a beat; a beat with only an intent gets them from the director's table, each with its own pose and face"""
    if beat.get('hold'): return []   # the last picture runs on under this line
    if beat.get('shots'): return [dict(s) for s in beat['shots']]
    from shot_director import INTENTS, fill
    out = []; words = [w for w in re.sub(r'[^\w\s\'-]', '', text).split()]; tmpl = INTENTS[beat['intent']]; acc = 0.0
    for i, (code, role, w, el, move, ev) in enumerate(tmpl):
        ph, act, face = ROLE.get(role, ('main', 'idle', 'neutral')); a = beat.get('agent'); do = beat.get('act') if beat.get('act') and role not in ('setup', 'reaction', 'threat') else act; sh = dict(size=beat.get('size') if i == 0 and beat.get('size') else code, move=move if move != 'pan' else 'track', role=role, event=beat.get('event_' + role) or fill(ev, beat), focus=beat.get('object') if role in ('detail', 'discovery') else beat.get('subject') or a)
        if a and role == 'overview' and beat.get('subject', a) == a: sh.update(size='WS', move='pull', event=beat.get('event_overview') or f'{a} stands in the middle of it all and the whole place comes into view')   # from above one person leaves an empty floor
        if a and do and role != 'discovery': sh['who'] = {a: dict(do=do, phase=ph, at=beat.get('object') if actions.ACTIONS.get(do, {}).get('target') else None, look=beat.get('object') or beat.get('look'), expr=beat.get('expr') if beat.get('expr') and role not in ('reaction', 'threat') else face)}
        if beat.get('state') and role in ('after', 'detail', 'overview', 'discovery'): sh['state'] = beat['state']
        if i: n = max(1, min(len(words) - 1, round(acc * len(words)))); u = [q for q in range(n, len(words)) if words.index(words[q]) == q]; sh['at'] = words[u[0]] if u else words[n]
        acc += w; out.append(sh)
    return out


def walk(M):
    """(beat, shot, place) in story order: a place lasts until another one is named"""
    pl = next(iter(M.PLACES))
    for b in M.BEATS:
        for sh in b.get('shots') or ([] if b.get('hold') else [b]): pl = sh.get('place') or b.get('place') or pl; yield b, sh, pl


# ------------------------------------------------------------------------------------------------------------ geometry
class Place:
    """the probed triangles of a place plus the things the story puts into it"""
    def __init__(s, pid, p, probes):
        import numpy as np; s.np = np; s.id = pid; s.p = p; s.m = eb.layout(p['kind']); s.z = s.m['z']; s.b = s.m['bounds']; s.inside = not s.m['ext'] and p['kind'] in eb.ROOMS; d = np.load(probes[pid]); s.T, s.I, s.L, s.N = d['T'], d['I'], d['L'], list(d['N']); s.probes = probes; s.things = {}; s.at = {}; s.state = {}; s.side = {}; s.last = None; s.mem = {}
        s.roots = {}; s.gone = []
        for i, n in enumerate(s.N): s.roots.setdefault(n.split('|')[0], []).append(i)
        s.lo = {}; o = np.argsort(s.I, kind='stable'); cut = np.searchsorted(s.I[o], np.arange(len(s.N) + 1)); s.box_of = [(s.T[o[a:b]].reshape(-1, 3).min(0), s.T[o[a:b]].reshape(-1, 3).max(0)) if b > a else None for a, b in zip(cut, cut[1:])]
        s.floor = s.scene(s.T); s.free = None; [s.add(n, t) for n, t in p.get('things', {}).items()]
    def scene(s, T):
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; q = rs.EmbreeScene(); return q, TriangleMesh(q, T.astype('f4'))   # the mesh must live as long as the scene
    def hit(s, sc, o, d): np = s.np; r = sc[0].run(np.broadcast_to(np.asarray(o, 'f4'), d.shape).copy(), np.asarray(d, 'f4'), output=True); return r['primID'].astype('i8'), r['tfar']
    def ground(s, xy, top=1.95, sc=None): np = s.np; xy = np.asarray(xy, float).reshape(-1, 2); o = np.c_[xy, np.full(len(xy), s.z + top)]; p, t = s.hit(sc or s.full(), o, np.tile([[0, 0, -1.0]], (len(xy), 1))); return np.where(p >= 0, s.z + top - t, -99.0)
    def full(s):   # place + things as they stand now
        key = json.dumps([(n, s.state.get(n), s.things[n]['pos']) for n in s.things], default=str, sort_keys=True)
        if s.mem.get('k') != key: g = [s.geo(n) for n in s.things]; np = s.np; T = np.concatenate([s.T] + [x[0] for x in g]); names = list(s.N); I = [s.I]; [(I.append(x[1] + len(names)), names.extend(f'{n}|' + y.split('|', 1)[1] for y in x[2])) for n, x in zip(s.things, g)]; L = np.concatenate([s.L] + [x[3] for x in g]); s.mem = dict(k=key, T=T, I=np.concatenate(I), N=names, L=L, sc=s.scene(T))
        return s.mem['sc']
    def geo(s, n):
        t = s.things[n]; d = s.np.load(s.probes[thing_key(t, s.state.get(n))]); a = math.radians(t.get('yaw', 0)); c, q = math.cos(a), math.sin(a); R = s.np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]); return (d['T'] @ R + s.np.array(t['pos'])).astype('f4'), d['I'], list(d['N']), d['L']
    def known(s): return sorted(set(s.things) | {re.sub(r'(_\d+)?(\.\d+)?$', '', r) for r in s.roots if not re.match(r'(floor|wall|joist|garden|win|land|path|yard|sky|ceil|skirt|Empty|beam)', r)})
    def handle(s, name):
        """(lo, hi) of the part a hand belongs on, None when the thing has none"""
        if name not in s.things: return s.box(name) if name.partition('.')[2] in HANDLE else None
        n = next((w for w in HANDLE if any(w in q.lower() for q in s.geo(name)[2])), None); return s.box(f'{name}.{n}') if n else None
    def box(s, name):
        """(lo, hi) of a thing, of a part of it ('hoist.spring': the part's object or material carries that word) or of what the place is dressed with ('workbench')"""
        np = s.np; base, _, part = name.partition('.')
        if base in s.things:
            T, I, N, _ = s.geo(base)
            if part: k = np.isin(I, [i for i, n in enumerate(N) if part.lower() in n.lower()]); T = T[k]
            if not len(T): raise SystemExit(f"place '{s.id}': '{base}' has no part '{part}'. Parts: {', '.join(sorted({re.sub(r'^ml_|_[0-9]+$', '', n.split('|')[2]) for n in N}))}")
            return T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        R = [r for r in s.roots if base.lower() in r.lower()]
        if not R: raise SystemExit(f"place '{s.id}' ({s.p['kind']}): nothing is called '{name}'. There are: {', '.join(s.known())}. Or add it to the place's things")
        out = []
        for r in R:
            b = [s.box_of[i] for i in s.roots[r] if s.box_of[i] is not None and (not part or part.lower() in s.N[i].lower())]
            if b: out.append((np.min([x[0] for x in b], 0), np.max([x[1] for x in b], 0)))
        st = np.array(s.m['stage']); return min(out, key=lambda b: np.hypot(*((b[0] + b[1])[:2] / 2 - st)))
    def seat(s, name):
        """(point on the floor at the open edge of a seat, direction the sitter faces): the high side of it is the back"""
        np = s.np; b = s.box(name); X, Y = np.meshgrid(np.linspace(b[0][0] + .04, b[1][0] - .04, 21), np.linspace(b[0][1] + .04, b[1][1] - .04, 21)); q = np.c_[X.ravel(), Y.ravel()]; h = s.ground(q) - s.z; low = (h > .28) & (h < .66); high = h >= .66
        if low.sum() < 12: raise SystemExit(f"nobody can sit on '{name}' in '{s.id}': it has no free flat top between 0.28 and 0.66 m")
        v = q[low].mean(0) - q[high].mean(0) if high.sum() > 8 else np.array([0, -1.0]); k = int(np.argmax(np.abs(v))); d = np.zeros(2); d[k] = np.sign(v[k]) or -1; p = q[low].mean(0); p[k] = (b[1] if d[k] > 0 else b[0])[k] + d[k] * .04; return p, d
    def headroom(s, xy, z):
        """free distance (up to .5 m) round a head that stands at each of these points: ropes, posts and lamps that looking down at the floor cannot find"""
        np = s.np; a = np.linspace(0, 2 * np.pi, 65)[:-1]; d = np.c_[np.cos(a), np.sin(a), 0 * a]; n = len(xy); z = np.broadcast_to(z, n); sc = s.full(); out = np.full(n, .5)
        for h in (1.0, 1.25, 1.5): o = np.repeat(np.c_[xy, z + h], 64, 0); p, t = s.hit(sc, o, np.tile(d, (n, 1))); out = np.minimum(out, np.where(p >= 0, t, 9).reshape(n, 64).min(1))
        return out
    def cells(s, wide=1.0):
        """floor points where a person can stand: level ground for a body's width all round; wide = his size, 1 for an adult"""
        np = s.np; s.full(); x0, x1, y0, y1 = s.b[:4]; cx, cy = s.m['stage']; X, Y = np.meshgrid(np.arange(max(x0, cx - 6), min(x1, cx + 6), .12), np.arange(max(y0, cy - 5), min(y1, cy + 9), .12)); P = np.c_[X.ravel(), Y.ravel()]; g = s.ground(P); ok = np.abs(g - s.z) < (.14 if not s.m['ext'] else .8)
        for a in range(8): e = s.ground(P + .27 * wide * np.array([math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)])); ok &= np.abs(e - g) < (.09 if not s.m['ext'] else .16)
        for n in s.things:   # nobody stands under a raised platform or inside a cage: only on= puts him there
            b = s.box(n); w = (b[1] - b[0])[:2]
            if w.max() < 7 and b[1][2] - s.z > .3: ok &= ~((P > b[0][:2] - .2 * wide) & (P < b[1][:2] + .2 * wide)).all(1)
        if not ok.any(): raise SystemExit(f"place '{s.id}': no free floor near the stage")
        P, g = P[ok], g[ok]; free = s.headroom(P, g) > .3; return (P[free], g[free]) if free.any() else (P, g)
    def way(s, p, side, far=3.0):
        """where somebody who walks off goes: the longest free stretch through where he stands. Returns its middle (the film shows as much of the walk before that moment as after it) and its end; motion.py stops half a metre short of the end"""
        np = s.np; sc = s.full(); best = None
        def free(v): n = np.array([-v[1], v[0]]) * .28; o = np.array([[*(np.array(p[:2]) + n * k), s.z + h] for k in (-1, 0, 1) for h in (.35, .9, 1.4)]); q, t = s.hit(sc, o, np.tile([*v, 0.0], (len(o), 1))); return float(min(far, np.where(q >= 0, t, 99).min()))
        for x in (side, -side):
            for y in (.2, 0, -.2, .45, -.45): v = np.array([x, y]) / math.hypot(x, y); a, b = free(v), free(-v); k = a + b + (.4 if x == side else 0) - .2 * abs(y); best = max(best or (-9,), (k, a, b, *v))
        _, a, b, *v = best; v = np.array(v); m = np.array(p[:2]) + (a - b) / 2 * v; return m.tolist(), m + (a + b) / 2 * v
    def clear(s, p, r):
        """the thing a story turns on stands free: loose pieces of the dressing within r of it leave the table, each with whatever it touches (a rack goes with its tubes)"""
        np = s.np; B = {}
        for i, n in enumerate(s.N):
            if s.box_of[i] is not None: o = n.split('|')[1]; b = B.get(o, s.box_of[i]); B[o] = (np.minimum(b[0], s.box_of[i][0]), np.maximum(b[1], s.box_of[i][1]))
        B = {o: b for o, b in B.items() if p[2] - .05 < b[0][2] < p[2] + .8 and (b[1] - b[0]).max() < .8}; go = [o for o, b in B.items() if np.hypot(*(np.clip(p, b[0], b[1]) - p)[:2]) < r and b[0][2] < p[2] + .3]; out = set(go)
        while go: a = B[go.pop()]; new = [o for o, b in B.items() if o not in out and (b[0] < a[1] + .008).all() and (b[1] > a[0] - .008).all()]; out |= set(new); go += new
        k = [i for i, n in enumerate(s.N) if n.split('|')[1] in out]
        if not k: return
        keep = ~np.isin(s.I, k); s.T, s.I, s.L = s.T[keep], s.I[keep], s.L[keep]; s.floor = s.scene(s.T); s.mem = {}; s.gone = sorted(set(s.gone) | out)
        for i in k: s.box_of[i] = None
    def add(s, n, t):
        t = dict(t); np = s.np; d = np.load(s.probes[thing_key(t)])['T'].reshape(-1, 3); lo, hi = d.min(0), d.max(0); w = (hi - lo)[:2] / 2; stage = np.array(s.m['stage']); off = t.get('spot', 'centre'); off = np.array(SPOTS[off] if isinstance(off, str) else off, float) * (1 if s.inside else max(1, w.max() / .8))
        if t.get('on'):
            b = s.box(t['on']); X, Y = np.meshgrid(np.linspace(b[0][0] + .05, b[1][0] - .05, 25), np.linspace(b[0][1] + .05, b[1][1] - .05, 25)); P = np.c_[X.ravel(), Y.ravel()]; h = s.ground(P, top=max(1.95, b[1][2] - s.z + .3)); top = max(1.95, b[1][2] - s.z + .3)
            for yaw in dict.fromkeys((t.get('yaw', 0), t.get('yaw', 0) + 90)):   # all of it lies on the surface, nothing hangs over the edge; turned a quarter if only that fits
                y_ = math.radians(yaw); M2 = np.array([[math.cos(y_), math.sin(y_)], [-math.sin(y_), math.cos(y_)]]); ok = (h > b[0][2] + .12) & (h < b[1][2] + .4)
                for u in np.linspace(0, 1, max(3, int(w[0] / .06))):
                    for v in np.linspace(0, 1, max(3, int(w[1] / .06))): ok &= np.abs(s.ground(P + (lo[:2] + (hi - lo)[:2] * [u, v]) @ M2, top=top) - h) < .02
                if ok.any(): t['yaw'] = yaw; break
            else: raise SystemExit(f"place '{s.id}': '{n}' ({2 * w[0]:.2f} x {2 * w[1]:.2f} m) does not fit on the free top of '{t['on']}'")
            q = P[ok]; tall = np.max([np.maximum(0, s.ground(q + 1.0 * d * np.array([math.cos(a), math.sin(a)]), top=top) - h[ok]) for d in (max(w) + .08, max(w) + .2) for a in np.linspace(0, 6.28, 9)[:-1]], 0); k = np.argmin(np.hypot(*(q - stage).T) - .5 * h[ok] + 5 * tall); t['pos'] = [float(q[k][0]), float(q[k][1]), float(h[ok][k])]; s.clear(np.array(t['pos']), float(w.max()) + .2)   # where nothing tall stands round it
        else:   # on the floor, as near its spot as it fits
            P, g = s.cells() if w.max() < 3 else (np.array([stage + off]), s.ground([stage + off])); r = float(np.hypot(*w)) * .8; ok = np.ones(len(P), bool)
            if w.max() < 3: ok = np.array([True if r < .3 else (np.abs(s.ground(p + r * np.array([[math.cos(a), math.sin(a)] for a in np.linspace(0, 6.28, 13)])) - z) < (.1 if not s.m['ext'] else .5)).all() for p, z in zip(P, g)])
            if not ok.any(): raise SystemExit(f"place '{s.id}': '{n}' ({2 * w[0]:.1f} x {2 * w[1]:.1f} m) does not fit on the free floor")
            q = P[ok]; k = np.argmin(np.hypot(*(q - stage - off).T)); t['pos'] = [float(q[k][0]), float(q[k][1]), float(g[ok][k]) if s.m['ext'] else s.z]
        s.things[n] = t; s.mem = {}


def thing_key(t, state=None): return 'thing:' + json.dumps([t['kind'], {**t.get('opts', {}), **(state or {})}], sort_keys=True)


# ------------------------------------------------------------------------------------------------------------ people
def stand(P, cid, d, taken, lead):
    """where a person's feet are in this shot"""
    np = P.np; cells, g = P.cells(min(1.0, d.get('tall', 1))); far = np.min([np.hypot(*(cells - q[:2]).T) for q in taken], 0) if taken else np.full(len(cells), 9.0); old = P.at.get(cid); stage = np.array(P.m['stage'])
    if d.get('on'):
        b = P.box(d['on']); X, Y = np.meshgrid(np.linspace(b[0][0] + .25, b[1][0] - .25, 9), np.linspace(b[0][1] + .2, b[1][1] - .2, 7)); q = np.c_[X.ravel(), Y.ravel()]; z = P.ground(q, top=b[1][2] - P.z + .03); ok = np.abs(z - b[1][2]) < .06; m = np.array([(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2]) + (np.array(SPOTS[d['spot']]) * .35 if d.get('spot') else 0)
        if not ok.any(): raise SystemExit(f"{cid} cannot stand on '{d['on']}': its top is not free")
        q = q[ok]; apart = np.min([np.hypot(*(q - t[:2]).T) for t in taken], 0) if taken else 9.0; far_old = np.hypot(*(q - old[:2]).T) if old and abs(old[2] - b[1][2]) < .06 else None
        cost = (.4 * np.hypot(*(q - m).T) if far_old is None or far_old.min() > .3 else far_old) + 5 * np.maximum(0, .76 - apart) + 4 * np.maximum(0, .44 - P.headroom(q, b[1][2])); k = int(np.argmin(cost))
        for _ in range(d.get('alt', 0)): cost = cost + 4 * (np.hypot(*(q - q[k]).T) < .4); k = int(np.argmin(cost))
        return [*map(float, q[k]), float(b[1][2])]
    if d['do'] == 'lie_down': b = P.box(d['at']); h = K * d.get('tall', 1) / 1.2; r = math.radians(78); return [float(b[0][0] + .33 + 1.27 * h * math.sin(r)), float((b[0][1] + b[1][1]) / 2), P.z + .64]   # head on the pillow at the -X end, the feet lie where the length of the body puts them
    if d['do'] == 'sit' and d.get('at'): p, _ = P.seat(d['at']); return [float(p[0]), float(p[1]), float(P.z)]
    if d.get('at') and d['at'] not in lead:
        b = P.box(d['at']); c = (b[0] + b[1])[:2] / 2; near = np.maximum(np.maximum(b[0][:2] - cells, cells - b[1][:2]), 0); gap = np.hypot(*near.T); rel = cells - c; sideways = np.abs(rel[:, 0]) / (np.hypot(*rel.T) + 1e-6); cost = np.abs(gap - (.42 if d.get('tall', 1) > .9 else .2)) * (2.2 if d.get('tall', 1) > .9 else 5) + (gap > 1.0) * 6 + (1 - sideways) * .5 + (rel[:, 1] > .5) * .7 + np.maximum(0, .72 - far) * 9 + .06 * np.hypot(*(cells - (old[:2] if old else stage)).T)
        if d.get('side'): cost += (np.sign(rel[:, 0]) != dict(left=-1, right=1).get(d['side'], np.sign(rel[:, 0]))) * 3
        k = int(np.argmin(cost)); k0 = k
        for _ in range(d.get('alt', 0)): cost = cost + 4 * (np.hypot(*(cells - cells[k]).T) < .7); k = int(np.argmin(cost))
        if gap[k] > max(.5, gap[k0] + .05) and d.get('alt'): k = k0   # another place for the camera's sake must still be within an arm of the thing
        if gap[k] > 1.35: raise SystemExit(f"{cid} cannot get to '{d['at']}' in '{P.id}': nearest free floor is {gap[k]:.1f} m away")
        return [*map(float, cells[k]), float(g[k])]
    if d.get('at') in lead: base = np.array(lead[d['at']][:2]) + np.array([-.95 if lead[d['at']][0] >= stage[0] else .95, .1])
    elif d.get('spot'): base = stage + np.array(SPOTS[d['spot']]) * ([.24 + .1 * d.get('tall', 1), 1] if d.get('close') else [1, 1])
    elif old and np.hypot(*(cells - old[:2]).T).min() < .3: return old
    elif d.get('look') in P.things and not taken:   # he watches a thing: beside it and a little in front, so that both are in the picture
        b = P.box(d['look']); base = np.array([b[1][0] + .55 if (b[0][0] + b[1][0]) / 2 <= stage[0] else b[0][0] - .55, b[0][1] - .3])
    else: base = stage + np.array([(0, 0), (-1.0, .15), (1.0, .2), (-.5, 1.1), (.6, 1.2), (1.6, .9), (-1.6, .9)][len(taken) % 7]) * ([.55 + .15 * d.get('tall', 1), 1] if d.get('close') else [1, 1])
    k = int(np.argmin(np.hypot(*(cells - base).T) + np.maximum(0, (.55 + .13 * d.get('tall', 1) if d.get('close') else .78) - far) * 9)); return [*map(float, cells[k]), float(g[k])]


def crowd(P, c, taken):
    """rows of people with shoulders overlapping and heads in the gaps, all turned to what they look at"""
    np = P.np; cells, g = P.cells(); look = P.box(c['look']) if c.get('look') else None; stage = np.array(P.m['stage']); aim = (look[0] + look[1])[:2] / 2 if look else stage + [0, 6]; base = stage + np.array(SPOTS[c['spot']]) if c.get('spot') else None
    if base is None: v = np.array([0, -1.0]); gap = np.array([aim[0], (look[0][1] if look else aim[1]) - 2.4]); base = gap
    f = aim - base; f = f / (np.hypot(*f) + 1e-6); r = np.array([f[1], -f[0]]); out = []; n = len(c['ids']); per = max(3, math.ceil(math.sqrt(n * 2.0))); used = list(taken)
    for i in range(n):
        row, k = divmod(i, per); m = min(per, n - row * per); want = base - f * row * .8 + r * ((k - (m - 1) / 2) * .74 + (.37 if row % 2 else 0)); far = np.min([np.hypot(*(cells - q[:2]).T) for q in used], 0) if used else np.full(len(cells), 9.0); j = int(np.argmin(np.hypot(*(cells - want).T) + np.maximum(0, .62 - far) * 9)); p = [*map(float, cells[j]), float(g[j])]; used.append(p); out.append(p)
    return dict(zip(c['ids'], out)), aim


def person(P, cid, d, pos, look, tall):
    """shot-character fields of one person: pose of the action, hands on the thing, face to what he looks at"""
    do, ph = d['do'], d.get('phase'); f = list(map(float, look)); base = dict(expr=d.get('expr', 'neutral'))
    if do in ('idle', 'stand'): q = dict(act='idle', t=round((sum(map(ord, cid)) * .37) % 1, 2))
    elif do in actions.ACTIONS:
        a = actions.ACTIONS[do]; ph = ph or ('contact' if a.get('target') or do == 'sit' else 'main'); tg = {}
        if a.get('target'):
            if not d.get('at'): raise SystemExit(f"{cid}: '{do}' touches something: say at='<thing>'")
            b = P.box(d['at']); np = P.np; h = P.z if not d.get('on') else pos[2]; p = np.clip([pos[0], pos[1], h + .78 * K * tall], b[0], b[1]); p[2] = min(max(p[2], h + .42), h + 1.5); tg = dict(target=[round(float(x), 3) for x in p])
            if a.get('both'): r = np.array([-(p[1] - pos[1]), p[0] - pos[0]]); r = r / (np.hypot(*r) + 1e-6) * .16; tg['target2'] = [round(float(p[0] + r[0]), 3), round(float(p[1] + r[1]), 3), round(float(p[2]) - .06, 3)]
            g = P.handle(d['at']) if do in ('operate', 'pull') else None
            if g and np.linalg.norm((p := np.array([*(g[0] + g[1])[:2] / 2, g[1][2] - .4 * (g[1][2] - g[0][2])])) - [pos[0], pos[1], h + .77 * K * tall]) < .56 * K * tall:   # what has a handle is held by it, one hand under the other
                tg['target'] = [round(float(x), 3) for x in p]
                if a.get('both'): tg['target2'] = [*tg['target'][:2], round(float(p[2]) - .07, 3)]
                if do == 'pull': v = p[:2] - np.array(pos[:2]); L = float(np.hypot(*v)); v = v / L * min(.12, max(0, L + .1 * K * tall - .41 * K * tall)); pos = [pos[0] + float(v[0]), pos[1] + float(v[1]), pos[2]]   # who pulls leans back with straight arms, so his feet stand closer
            elif g: base['misses'] = True
        q = actions.pose(do, ph, prop=d.get('hold'), expr=d.get('expr'), **tg); base['expr'] = q.pop('expr', base['expr'])
    else: q = dict(act=do, t=.4)
    n = d.get('at') or d.get('look')
    if do == 'point' and ph in ('main', 'contact') and (str(n).split('.')[0] in P.things):   # the arm goes toward the thing, not to the drawn default side
        np = P.np; b = P.box(n); sh = np.array([pos[0], pos[1], pos[2] + .82 * K * tall]); v = (b[0] + b[1]) / 2 - sh; v = v / (np.linalg.norm(v) + 1e-6) * .5 * K * tall; q.update(act='idle', hands={'R' if v[0] > 0 else 'L': [round(float(x), 3) for x in sh + v]}, grip='point')
    if len(q.get('hands') or {}) == 2 and 'target2' in (tg if do in actions.ACTIONS else {}) and math.dist(tg['target2'], [pos[0], pos[1], pos[2] + .77 * K * tall]) > .56 * K * tall: q['hands'] = {'R': q['hands']['R']}   # the other hand does not reach: it stays at his side
    if d.get('hold') and 'held' not in q: q.update(hands=dict(R=dict(local=[.2, .62])), grip='fist', held=dict(kind=d['hold'], hand='R', deg=0))
    return dict(base, **q, pos=[round(x, 3) for x in pos], face=[round(f[0], 3), round(f[1], 3)])


# ------------------------------------------------------------------------------------------------------------ camera
class Eye:
    """a scene ready to be looked at: place, things and stand-ins for the people"""
    def __init__(s, P, people, talls):
        np = P.np; P.full(); s.P = P; s.np = np; s.people = people; T, I, N = [P.mem['T']], [P.mem['I']], list(P.mem['N']); s.pid = {}
        for c, q in people.items():
            h = K * talls[c] / 1.2; x, y, z = q['pos']; flat = abs(q.get('roll') or 0) > 45; tip = 1.27 * h * math.sin(math.radians(q.get('roll') or 0)); lo = 0 if q['act'] not in ('sit_chair', 'sit_ground') else -.35; B = [([x - .24, y - .14, z + .02], [x + .24, y + .14, z + 1.0 * h + lo]), ([x + tip - .36, y - .2, z + .92 * h + lo], [x + tip + .36, y + .2, z + 1.62 * h + lo])]; s.pid[c] = len(N)
            if flat: o = 1.27 * h * math.cos(math.radians(q['roll'])); B = [([x + tip, y - .14, z], [x, y + .14, z + .2]), ([x + tip - .3 * h, y - .2, z + o - .3 * h], [x + tip + .3 * h, y + .2, z + o + .3 * h])]
            for k, (a, b) in enumerate(B):
                v = np.array([[b[0] if i & 1 else a[0], b[1] if i & 2 else a[1], b[2] if i & 4 else a[2]] for i in range(8)], 'f4'); F = np.array([(0, 1, 5), (0, 5, 4), (1, 3, 7), (1, 7, 5), (3, 2, 6), (3, 6, 7), (2, 0, 4), (2, 4, 6), (4, 5, 7), (4, 7, 6), (0, 3, 1), (0, 2, 3)]); T.append(v[F]); I.append(np.full(12, len(N))); N.append(f'person|{c}|{("body", "head")[k]}')
        s.T, s.I, s.N = np.concatenate(T), np.concatenate(I), N; s.L = np.concatenate([P.mem['L'], np.zeros(len(s.T) - len(P.mem['L']), bool)]); k = ~s.L; s.idx = np.nonzero(k)[0]; s.sc = P.scene(s.T[k]); u = {}; s.grp = np.array([u.setdefault(re.sub(r'\.\d+', '', n.split('|')[0]) + '|' + n.split('|')[2], len(u)) for n in N]); s.isp = np.array([n.startswith('person|') for n in N])
    def head(s, c, talls): x, y, z = s.people[c]['pos']; h = K * talls[c] / 1.2; r = math.radians(s.people[c].get('roll') or 0); return s.np.array([x + 1.27 * h * math.sin(r), y, z + 1.27 * h * (math.cos(r) if abs(r) > .8 else 1)])
    def seen(s, eye, pts, own=()):
        """share of points that nothing covers. What belongs to `own` is taken away first: a rope that hangs inside the box of somebody's head still crosses his face"""
        np = s.np; own = tuple(sorted(own)); s.bare = getattr(s, 'bare', {})
        if own not in s.bare: s.bare[own] = s.P.scene(s.T[~s.L & ~np.isin(s.I, own)]) if own else s.sc
        v = pts - eye; r = np.linalg.norm(v, axis=1); p, t = s.P.hit(s.bare[own], eye, v / r[:, None]); return float(((p < 0) | (t > r - .06)).mean())
    def grid(s, cam, w=27, h=48):
        np = s.np; e = np.array(cam['loc']); f = np.array(cam['target']) - e; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); H = 12.45 / cam['lens']; x, y = np.meshgrid(2 * (np.arange(w) + .5) / w - 1, 1 - 2 * (np.arange(h) + .5) / h); d = f + r * (x.ravel() * H * 9 / 16)[:, None] + u * (y.ravel() * H)[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); p, t = s.P.hit(s.sc, e, d); return np.where(p >= 0, s.I[s.idx[np.maximum(p, 0)]], -1), np.where(p >= 0, t, 1e6), e + d * np.minimum(t, 1e4)[:, None]


def lying(p, tall):
    """head and shoulders of somebody who lies down"""
    import numpy as np; h = K * tall / 1.2; r = math.radians(p['roll']); c = np.array(p['pos']) + [1.27 * h * math.sin(r) + .2, 0, 1.27 * h * math.cos(r)]; return c - [.55, .25, .4 * h + .1], c + [.55, .25, .4 * h + .12]
def corners(b): return [(b[i][0], b[j][1], b[k][2]) for i in (0, 1) for j in (0, 1) for k in (0, 1)]


def solve(E, sh, focus, boxes, talls, lookdir, prev, axis, near_=None):
    """the best camera for one shot. boxes: [(lo, hi)] that must be in the frame, the first is the subject. near_ = (direction, degrees): the next framing of a travelling camera stays that close to where it looked, with nothing between. Returns (camera, score, notes)"""
    np = E.np; P = E.P; size = sh['size']; man = focus in E.people; lo = np.min([b[0] for b in boxes], 0); hi = np.max([b[1] for b in boxes], 0); C = (lo + hi) / 2; span = hi - lo; fill = BODY[size][2] if man else THING[size]; mid = MID.get(size, .5); want = sh.get('angle') or ('walk' if man and E.people[focus].get('act') in ('walk', 'run') and size not in ('ECU', 'CU', 'OTS') else ''); cand = []; b = P.b; why = {}; key_crowd = bool(sh.get('crowd')) and sh.get('focus', 'crowd' if not sh.get('who') else '') == 'crowd'
    H0 = max((boxes[0][1][2] - boxes[0][0][2]) / fill if man else 0, span[2] / (fill if len(boxes) == 1 else .84)); face = math.degrees(math.atan2(lookdir[0], -lookdir[1])) if lookdir is not None else None   # azimuth of a camera that looks him in the eyes
    el = ((26, 38, 50) if not man and size not in WIDE and want != 'low' and span[2] < .22 * max(span[:2]) else (-9, -5) if size == 'LOW' or want == 'low' else ((11, 15) if E.people else (24, 34)) if size == 'HIGH' or want == 'high' else (3, 8, 14) if size == 'EWS' else (-3, 1, 6) if man else (4, 14, 26)); scr = (.5,) if size in WIDE or not man or len(boxes) > 1 else (.5, .42, .58)
    if near_: d0 = near_[0]; a0 = math.degrees(math.atan2(-d0[0], d0[1])); turn = lambda az: abs((az - a0 + 180) % 360 - 180)
    for az in range(0, 360, 12) if not near_ else [a0 + k * near_[1] / 2 for k in (-2, -1, 0, 1, 2)]:
        a = math.radians(az); width = abs(span[0] * math.cos(a)) + abs(span[1] * math.sin(a)); deep = abs(span[0] * math.sin(a)) + abs(span[1] * math.cos(a)); H = max(H0, width / (9 / 16 * (.86 if man or len(boxes) > 1 else 1.1 if size == 'ECU' else min(.92, fill + .2))))
        mid = min(MID.get(size, .5), .37) if man and H > 1.45 * H0 and len(boxes) + key_crowd > 1 else MID.get(size, .5)   # a wide group in a tall frame stands low in it: the place over their heads is worth more than bare floor
        for e in el:
            for lens in LENS[size]:
                for k in (1.0, 1.22) if size not in WIDE or man else (1.0, 1.22, .82, .66, .54):   # a tall thing in a small place: closer, cropped at the top at worst
                    D = H * k * lens / 24.9 + deep / 2 * (.55 if man else 1.0); er = math.radians(e); L = np.array([C[0] + D * math.cos(er) * math.sin(a), C[1] - D * math.cos(er) * math.cos(a), C[2] + D * math.sin(er)]); fl = P.z + .22
                    if L[2] < fl: L[2] = fl
                    if not (b[0] <= L[0] <= b[1] and b[2] <= L[1] <= b[3] and L[2] <= max(b[5], C[2] + 2.5)): why['outside the place'] = why.get('outside the place', 0) + 1; continue
                    steep = [q for c, q in E.people.items() if math.atan2(L[2] - q['pos'][2] - 1.27 * K * talls[c] / 1.2, math.hypot(L[0] - q['pos'][0], L[1] - q['pos'][1])) > .26]
                    if any(cg.in_frame(dict(loc=L, target=C + [0, 0, (.5 - mid) * H * k], lens=lens * .92, aspect=9 / 16), [*q['pos'][:2], q['pos'][2] + z_]) for q in steep for z_ in (.1, 1.6)): why['looks down on people'] = why.get('looks down on people', 0) + 1; continue   # film_spec.from_above, with room for the move
                    for sx in scr:
                        f = C - L; dist = np.linalg.norm(f); f /= dist; r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); vis = dist * 24.9 / lens; tgt = C + r * (.5 - sx) * vis * 9 / 16 + u * (.5 - mid) * vis; s = 0.0
                        if face is not None and man:
                            t = abs((az - face + 180) % 360 - 180); s += {'front': -abs(t - 8) / 25, 'side': -abs(t - 85) / 25, 'behind': -abs(t - 155) / 25, 'walk': -max(0, 40 - t) / 60 - max(0, t - 100) / 40}.get(want, (-max(0, t - 48) / 38 - max(0, 14 - t) / 60) if size not in ('OTS', 'EWS') else -abs(t - 150) / 30 if size == 'OTS' else -max(0, t - 95) / 80); right = lookdir @ r[:2]; s += .16 if (right > .25 and sx < .5) or (right < -.25 and sx > .5) else -.1 if sx != .5 else 0
                        elif not man and want != 'behind': t = abs((az + 180) % 360 - 180); s -= max(0, t - 35) / 60 * (1 if len(boxes) == 1 else .4)
                        for x in boxes[man:]: q = (x[1] - x[0])[:2]; s -= max(0, abs((az + 180) % 360 - 180) - 50) / 40 if q[1] < .3 * q[0] else 0   # a board or a picture is read from its front
                        if size in WIDE: line = P.m['line']; q = np.array(line[1]) - np.array(line[0]); s += .35 * max(0, float(f[:2] @ q / np.hypot(*q)))
                        if axis is not None: side = np.sign(axis[1][0] * (L[1] - axis[0][1]) - axis[1][1] * (L[0] - axis[0][0])); s -= .55 if axis[2] and side != axis[2] else 0
                        if prev: g = math.degrees(math.acos(max(-1, min(1, float(f @ prev['dir']))))); s -= (.6 if g < 24 and abs(ORDER.index(size) - ORDER.index(prev['size'])) < 2 else 0) + (.25 if g > 150 else 0)
                        s -= .12 * (k > 1) + (1 - k) * 1.1 * (k < 1) + .05 * abs(LENS[size].index(lens) - 1) + (.1 if e == el[-1] and len(el) > 2 else 0); cand.append((s, dict(loc=L, target=tgt, lens=lens, focus=float(dist)), f, az))
    if not cand: return None, -9, f'every camera is {max(why, key=why.get)}'
    cand.sort(key=lambda q: -q[0]); pts = [np.array(corners((x[0] + (x[1] - x[0]) * .12, x[1] - (x[1] - x[0]) * .12)) + [tuple((x[0] + x[1]) / 2)]) for x in boxes]; best = (None, -9, ''); tried = {}; own = [E.pid[focus], E.pid[focus] + 1] if man else [i for i, n in enumerate(E.N) if n.split('|')[0].split('.')[0].startswith(focus.split('.')[0])]
    hd = E.head(focus, talls) if man else None; n = 0; skin = None
    if not man and not boxes[0][0][2] < P.z - 5:   # points all over the thing itself: its corners alone do not tell that a bottle stands in front of it
        k = np.isin(E.I, own) & ((E.T.mean(1) >= boxes[0][0] - .01) & (E.T.mean(1) <= boxes[0][1] + .01)).all(1); q = E.T[k].mean(1); a = np.linalg.norm(np.cross(E.T[k][:, 1] - E.T[k][:, 0], E.T[k][:, 2] - E.T[k][:, 0]), axis=1); skin = q[np.random.default_rng(1).choice(len(q), 80, p=a / a.sum())] + [0, 0, .004] if len(q) and a.sum() > 0 else None
        if skin is not None: top = skin[:, 2] >= boxes[0][0][2] + .3 * span[2]; skin = skin[top] if top.sum() > 15 else skin
    def no(w): tried[w] = tried.get(w, 0) + 1
    for s, c, f, az in cand:
        if s + 1.2 < best[1] or n > 260: break
        n += 1; e = c['loc']; v = c['target'] - e; back = -f[:2]
        if man:   # the drawn head is a card that faces the lens
            r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); ring = np.array([hd + r * .24 * w_ * math.cos(q) + np.array([0, 0, .27]) * w_ * math.sin(q) for w_ in (.25, .5, .75, 1) for q in np.linspace(0, 6.28, 17)[:-1]] + [hd]); q = E.seen(e, ring, own); chest = E.seen(e, np.array([hd + r * x - [0, 0, z] for x in (-.18, 0, .18) for z in (.4, .55, .7, .85)]), own)
            if q < (.93 if size != 'EWS' else .7): no('the face is covered'); continue   # a rope down the middle of a face hides a tenth of it
            s -= 12 * (1 - q)
            s -= .9 * (1 - chest)
        else:
            q = E.seen(e, pts[0], own)
            if skin is not None: q = E.seen(e, skin, own)
            if q < .34: no(f'{focus} is covered'); continue
            s += .5 * min(q, .8) - 1.6 * max(0, .85 - q) * (size not in WIDE)
        for k, x in enumerate(pts[1:]):
            q = max(E.seen(e, x), E.seen(e, x, [i for i, n_ in enumerate(E.N) if n_.split('|')[0] in str(sh.get('_with', []))]));
            if q < .3: no('something else that must be seen is covered'); s -= .9
        w, d, X = E.grid(c); hit = w >= 0; near = float((d < .42 * c['focus']).mean())
        if d.min() < .22: no('the lens is inside something'); continue
        if near > .34: no('something close fills the frame'); continue
        if P.inside:
            void = float(((X[:, 1] < b[2] - .2) & ~((np.abs(X[:, 0]) > P.m['size'][0] / 2 + .1))).mean() + (~hit).mean() * .5)
            if void > .015: no('the lens looks out of the open side of the room'); continue
        g = np.where(hit, E.grp[np.maximum(w, 0)], -1); _, m = np.unique(g, return_counts=True); m = m / len(g); rich = float(-(m * np.log2(m)).sum()) / 3.6; big = float(m.max()); sky = float((~hit).mean()); z = [float(((d >= a_) & (d < b_)).mean()) for a_, b_ in ((0, .75 * c['focus']), (.75 * c['focus'], 1.35 * c['focus']), (1.35 * c['focus'], 3.5 * c['focus']), (3.5 * c['focus'], 1e9))]; lay = sum(q > .05 for q in z) / 4
        s += .75 * min(rich, 1) + .35 * lay - 1.6 * max(0, big - .36) - (1.3 * max(0, sky - .42) if P.m['ext'] else 0) - .8 * max(0, near - .12) - 1.8 * max(0, float(((d < .8 * c['focus']) & (X[:, 2] > P.z + .25) & hit & ~np.isin(w, own)).mean()) - .05)
        if near_ and E.seen(e, np.array([near_[2]])) < 1: no('something stands between the two framings'); continue
        for o in E.people:   # another head cut by the edge of the frame, or a head in front of the subject
            if o == focus: continue
            q, zz = cg.project(dict(loc=e, target=c['target'], lens=c['lens'], aspect=9 / 16), E.head(o, talls))
            if q and zz > .2: rr = .3 / (zz * 24.9 / c['lens']); edge = min(abs(q[0]), abs(1 - q[0])) * 9 / 16; s -= (.15 if key_crowd else .9) if edge < rr and -.02 < q[1] < 1.02 else 0
            if o in (sh.get('who') or {}) or key_crowd and o in sh['crowd']['ids']:   # everybody the story names in this shot is in it, with his head free
                out_ = not (q and zz > .2 and 0 < q[0] < 1 and 0 < q[1] < 1); h_ = np.array(E.head(o, talls)); s -= (.5 if size in WIDE or size in ('TWO', 'MWS') else 0) if out_ else (3.0 if size == 'TWO' else 1.2 if not key_crowd else .15) * (1 - E.seen(e, np.array([h_ + np.cross(f, (0, 0, 1)) * x_ + [0, 0, z_] for x_ in (-.2, -.1, 0, .1, .2) for z_ in (-.18, 0, .2)]), [E.pid[o], E.pid[o] + 1]))
        if s > best[1]: best = (dict(c, dir=f, az=az), s, f'rich {rich:.2f} layers {lay:.2f} biggest {big:.2f} near {near:.2f} sky {sky:.2f} az {az}')
    if best[0] is None: return None, -9, max(tried, key=tried.get) if tried else 'no camera'
    return best


NEAR = dict(street_1900s=('barrel', 'cc0:wooden_crate_01', 'hand_cart'), street_modern=('cc0:planter_box_01', 'cc0:fire_hydrant'), station=('luggage', 'barrel', 'cc0:wooden_crate_01'), forest=('fern', 'rock', 'stump'), mountain=('rock', 'bush'), beach=('rock', 'cc0:wicker_basket_01'), farm=('hay_bale', 'milk_churn', 'cc0:wine_barrel_01'),
    factory=('barrel', 'cc0:old_military_crate'), exhibition_hall=('cc0:wooden_crate_02', 'barrel'), parlour=('cc0:potted_plant_01', 'chair'), living_room=('cc0:potted_plant_02', 'chair'), office_modern=('cc0:potted_plant_01',), laboratory=('chair', 'cc0:wooden_crate_01'), workshop=('barrel', 'cc0:wooden_bucket_01', 'cc0:wooden_crate_02'), office_period=('cc0:potted_plant_01', 'chair'))
def near_thing(E, cams, boxes, seed):
    """something of the place that stands at the edge of the frame close to the lens, so the moving camera slides past it. Never over what the shot is about, never where somebody stands. -> asset dict or None"""
    np = E.np; P = E.P; cells, g = P.cells(); c = cams[0]; e, t = np.array(c['loc'], float), np.array(c['target'], float); f = (t - e)[:2]; f = f / np.hypot(*f); r = np.array([f[1], -f[0]]); D = c['focus']; best = None; kinds = NEAR.get(P.p['kind'], ())
    view = lambda q, k: cg.project(dict(loc=k['loc'], target=k['target'], lens=k['lens'], aspect=9 / 16), q)
    def rect(b, k): q = [view(x, k) for x in corners(b)]; q = [p for p, z in q if p and z > .15]; return (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)) if len(q) == 8 else None
    subj = [[rect(b, k) for b in boxes] for k in cams]
    for i, kind in enumerate(kinds[seed % len(kinds):] + kinds[:seed % len(kinds)] if kinds else ()):
        th = dict(kind=kind, opts={}); q = P.np.load(P.probes[thing_key(th)])['T'].reshape(-1, 3); lo, hi = q.min(0), q.max(0); R = float(np.hypot(*(np.maximum(abs(lo), abs(hi))[:2]))); m = cells - e[:2]; z, x = m @ f, m @ r; half = z * 24.9 / c['lens'] / 2 * 9 / 16; ok = (z > max(.7, R + .35)) & (z < .62 * D) & (abs(x) > half * .55) & (abs(x) < half * 1.05 + R * .6); ok &= np.min([np.hypot(*(cells - np.array(k['loc'])[:2]).T) for k in cams] + [np.full(len(cells), 9.)], 0) > R + .4
        for p in E.people.values(): ok &= np.hypot(*(cells - np.array(p['pos'][:2])).T) > R + .35
        for j in np.nonzero(ok)[0][::3]:
            b = (np.array([*(cells[j] + lo[:2]), g[j] + lo[2]]), np.array([*(cells[j] + hi[:2]), g[j] + hi[2]])); s = 0.0
            for k, S in zip(cams, subj):
                a = rect(b, k)
                if a is None: s -= .1 * (k is c); continue
                w = max(0, min(a[2], 1) - max(a[0], 0)) * max(0, min(a[3], 1) - max(a[1], 0)); s += (min(w, .10) * 8 - max(0, w - .16) * 9) * (1 if k is c else .3); s -= sum(6 * max(0, min(a[2], y[2]) - max(a[0], y[0])) * max(0, min(a[3], y[3]) - max(a[1], y[1])) / max(.004, (y[2] - y[0]) * (y[3] - y[1])) for y in S if y)
            s -= .12 * i
            if s > .22 and (best is None or s > best[0]): best = (s, dict(id='near', kind=kind, at=[round(float(v), 3) for v in cells[j]], z=round(float(g[j]), 3), yaw=0, opts={}))
    return best and best[1]


def end_of(E, c, kind, focus_pt):
    """where the camera is when the shot ends. A move that would run into something is made smaller, then dropped"""
    np = E.np; L, T = np.array(c['loc']), np.array(c['target']); f = T - L; f = f / np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); D = c['focus']
    for k in (1, .5):
        a = dict(push=f * D * .13, pull=-f * D * .13, track=r * D * .12, crane=np.array([0, 0, D * .14]), tilt=0 * f).get(kind); t = T + (np.array([0, 0, D * .16]) if kind == 'tilt' else r * D * .10 if kind == 'track' else 0 * f)
        if a is None: return None
        q = L + a * k; b = E.P.b
        if not (b[0] <= q[0] <= b[1] and b[2] <= q[1] <= b[3]): continue
        _, d, X = E.grid(dict(loc=q, target=t, lens=c['lens']), 9, 16)
        if d.min() > .25 and E.seen(q, focus_pt[None]) > .5 and not (E.P.inside and ((X[:, 1] < b[2] - .2) & (np.abs(X[:, 0]) < E.P.m['size'][0] / 2)).mean() > .02): return dict(loc=[round(float(x), 3) for x in q], **({'target': [round(float(x), 3) for x in t]} if kind in ('tilt', 'track') else {}))
    return None


# ------------------------------------------------------------------------------------------------------------ the film
def probes(M, out):
    J = {}
    src = hashlib.sha1(b''.join(open(os.path.join(ROOT, 'tools', f), 'rb').read() for f in sorted(os.listdir(os.path.join(ROOT, 'tools'))) if f.endswith('.py') and f not in ('camera_grammar.py', 'actions.py', 'lighting_rigs.py')) + open(os.path.join(ROOT, 'scenes', 'probe.py'), 'rb').read()).hexdigest()
    cd = os.environ.get('PROBES') or os.path.join(ROOT, 'assets', 'probes'); os.makedirs(cd, exist_ok=True); name = lambda x: os.path.join(cd, hashlib.sha1((src + x).encode()).hexdigest()[:16] + '.npz')
    for pid, p in M.PLACES.items():
        sp = place_spec(pid, p); J[pid] = dict(out=name(json.dumps(sp, sort_keys=True)), place=sp)
        for n, t in p.get('things', {}).items():
            st = [None]; cur = {}
            for _, sh, pl in walk(M):
                if pl == pid and n in (sh.get('state') or {}): cur = {**cur, **sh['state'][n]}; st.append(dict(cur))
            for q in st: k = thing_key(t, q); J[k] = dict(out=name(k), thing=dict(kind=t['kind'], opts={**t.get('opts', {}), **(q or {})}))
        for k_ in NEAR.get(p['kind'], ()) if M.BRIEF.get('rules', 2) > 2 else (): k = thing_key(dict(kind=k_, opts={})); J[k] = dict(out=name(k), thing=dict(kind=k_, opts={}))
    f = os.path.join(out, 'probe_jobs.json'); json.dump(list(J.values()), open(f, 'w'))
    if any(not os.path.exists(j['out']) for j in J.values()):
        if subprocess.call([os.environ['BPY'], os.path.join(ROOT, 'scenes', 'probe.py'), f]): raise SystemExit('a place or thing could not be built: see above')
    return {k: j['out'] for k, j in J.items()}


def direct(path):
    M = load(path); out = os.path.realpath(out_of(M, path)); os.makedirs(out, exist_ok=True); import numpy as np; pr = probes(M, out); talls = {c: r.get('tall', .68 if r.get('who') in ('kid', 'boy', 'girl') else 1.0) for c, r in M.ROLES.items()}; PL = {}; res = []; errs = []; names = {}; prev = None; place = None
    clean = [re.sub(r'\s*\{[^}]*\}', '', x) for x in M.SCRIPT]
    for bi, b in enumerate(M.BEATS):
        for si, sh in enumerate(written(b, clean[b['s']])):
            pid = sh.get('place') or b.get('place') or place; tag = f"line {b['s']} shot {si + 1}"
            if pid not in M.PLACES: raise SystemExit(f"{tag}: place '{pid}' is not in PLACES")
            new_here = pid not in PL; P = PL.get(pid) or PL.setdefault(pid, Place(pid, M.PLACES[pid], pr)); prev = prev if pid == place else None; place = pid; size = sh['size']
            if size not in BODY: raise SystemExit(f"{tag}: size '{size}' is not one of {', '.join(BODY)}")
            was = {}
            for n, q in (sh.get('state') or {}).items():
                if n not in P.things: raise SystemExit(f"{tag}: state for '{n}', which is not one of the things of '{pid}'")
                now = {**P.things[n].get('opts', {}), **(P.state.get(n) or {})}; old = {k: now[k] for k in q if k in now and now[k] != q[k]}
                if old and M.BRIEF.get('rules', 2) > 2 and not was and sh.get('turns') is not False and (sh.get('turns') or new_here or sh.get('transition') != 'dissolve'): was[n] = old   # it changes in front of our eyes, at the hit. A dissolve back to a place we know means time has passed: there it has already changed
                P.state[n] = {**(P.state.get(n) or {}), **q}; P.mem = {}
            if not sh.get('event') or not has_action(sh['event']): raise SystemExit(f"{tag}: event {sh.get('event')!r} has no verb: say what happens in the picture, as in 'he lifts the lid'")
            W = {c: who_of(v) for c, v in (sh.get('who') or {}).items()}; bad = [c for c in list(W) + list((sh.get('crowd') or {}).get('ids', [])) if c not in M.ROLES]
            if bad: raise SystemExit(f"{tag}: {', '.join(bad)} not in ROLES")
            for c, d in W.items():
                if d['do'] not in actions.ACTIONS and d['do'] not in ('idle', 'stand', 'proud', 'think', 'talk', 'present', 'lean', 'crouch', 'shrug', 'lookSide', 'bounce'): raise SystemExit(f"{tag}: {c} cannot '{d['do']}'. Actions: {', '.join(actions.ACTIONS)}, idle, proud, think, talk, present, lean, crouch, shrug")
            best = None; tries = 4 if any(d.get('on') or d.get('at') and d['at'] not in W for d in W.values()) and not sh.get('same') else 1
            for alt in range(tries):   # a person at a thing can stand on several sides of it: take the side that gives the best picture
                pos = {}
                for c, d in W.items(): pos[c] = stand(P, c, dict(d, alt=alt, close=size == 'TWO', tall=talls[c]), list(pos.values()), pos)   # two people in one frame stand together
                people = {}; talk = [c for c in W]
                def aim(c, d, sh=sh):
                    l = d.get('look') or (d.get('at') if d.get('at') else None)
                    if d['do'] == 'lie_down': return np.array(pos[c][:2]) + [0, -3]
                    if l == 'camera': return None
                    if d['do'] == 'sit' and not d.get('look'): return np.array(pos[c][:2]) + 3 * P.seat(d['at'])[1] if d.get('at') else None
                    if l in pos and l != c: return np.array(pos[l][:2])
                    if l in M.ROLES:   # someone who is not in this shot: where he was last
                        return np.array(P.at[l][:2]) if l in P.at else None
                    if l == 'away' and W.get(c, {}).get('do') in ('walk', 'run'): pos[c][:2], l = P.way(pos[c], -1 if pos[c][0] < P.m['stage'][0] else 1); return l   # he leaves: out of the nearer side, where the floor is free
                    if l == 'away': return np.array(pos[c][:2]) + [3.0 if pos[c][0] < P.m['stage'][0] else -3.0, -1.2]
                    if l:
                        x = P.box(l); m = (x[0] + x[1])[:2] / 2; w = (x[1] - x[0])[:2]
                        if w[1] < .3 * w[0] and x[1][2] - x[0][2] > .5 or d.get('at') == l and d['do'] not in ('sit', 'walk', 'run'): v = m - pos[c][:2]; v = v / (np.hypot(*v) + 1e-6) + [0, -1.1]; m = np.array(pos[c][:2]) + v   # at a board, or with a hand on a thing, he is turned half to us, as on a stage
                        return m
                    o = [q for q in talk if q != c]; return np.array(pos[o[0]][:2]) if o else None
                looks = {c: aim(c, d) for c, d in W.items()}; stage = np.array(P.m['stage'])
                for c, d in W.items():
                    if looks[c] is None: looks[c] = np.array(pos[c][:2]) + [1.2 if pos[c][0] <= stage[0] else -1.2, -2.6]   # a quarter turn from the default view: never flat on, never away
                    people[c] = person(P, c, d, pos[c], looks[c], talls[c])
                if sh.get('crowd'):
                    q = sh['crowd']; cp, ca = crowd(P, q, list(pos.values())); faces = q.get('expr', 'neutral'); faces = [faces] if isinstance(faces, str) else faces
                    for i, (c, p) in enumerate(cp.items()): d = who_of(q.get('do', 'idle')); d['expr'] = faces[i % len(faces)]; people[c] = person(P, c, d, p, ca, talls[c]); people[c]['t'] = round((i * .37) % 1, 2)
                reach = lambda c: max([.38 if size == 'TWO' else .78 if people[c].get('action') == 'point' and size in ('MS', 'MWS') else .5] + [abs(q['local'][0]) + .32 for q in (people[c].get('hands') or {}).values() if 'local' in q and people[c].get('held') and (size in ('MS', 'MWS', 'WS', 'LOW') or size == 'MCU' and 'shaft' in people[c]['held'])])   # what he swings is in the picture with him
                box = lambda c: lying(people[c], talls[c]) if abs(people[c].get('roll') or 0) > 45 else (lambda x, y, z, h, B: (np.array([x - reach(c), y - .25, z + B[0] * h]), np.array([x + reach(c), y + .25, z + B[1] * h])))(*people[c]['pos'], talls[c], BODY[size])
                focus = sh.get('focus') or (next(iter(W)) if W else 'crowd' if sh.get('crowd') else 'place'); also = list(sh.get('also', [])) + [d['at'] for c, d in W.items() if d.get('at') and d['at'] not in W and c == focus and size in ('WS', 'MWS', 'MS', 'TWO', 'EWS')] + ([c for c in W if c != focus and not W[c].get('extra')] if size in ('TWO', 'OTS', 'WS', 'MWS', 'EWS') and focus in W else []); key = focus
                if focus == 'crowd': ids = sh['crowd']['ids']; bb = [box(c) for c in ids]; first = (np.min([q[0] for q in bb], 0), np.max([q[1] for q in bb], 0)); w_ = np.array([1.0, 9, 9]) if size not in WIDE else 9; m_ = (first[0] + first[1]) / 2; first = (np.maximum(first[0], m_ - w_), np.minimum(first[1], m_ + w_)); key = ids[min(len(ids), max(3, math.ceil(math.sqrt(len(ids) * 2.0)))) // 2]   # faces near enough to read: the ends of the rows may leave the frame
                elif focus == 'place': x, y = P.m['stage']; q = P.m['line'][1]; first = (np.array([x - 1.8, y - .5, P.z]), np.array([x + 1.8, y + .5, P.z + 3.0]))
                elif focus in people: first = box(focus)
                else: first = P.box(focus)
                boxes = [first]
                for n in dict.fromkeys(also):
                    q = box(n) if n in people else P.box(n)
                    if n in people or max((q[1] - q[0])[:2]) < 3.4 or n in sh.get('also', []): boxes.append(q)
                if sh.get('crowd') and size in WIDE and focus in people and focus not in sh['crowd']['ids']: bb = [box(c) for c in sh['crowd']['ids']]; boxes.append((np.min([q[0] for q in bb], 0), np.max([q[1] for q in bb], 0)))   # a crowd the shot speaks of is in the picture, not at its edge
                sh['_with'] = also; E = Eye(P, people, talls); lead = focus if focus in people else None; ld = None
                if lead or focus == 'crowd': c = lead or key; v = np.array(people[c]['face']) - people[c]['pos'][:2]; ld = v / (np.hypot(*v) + 1e-6)
                ak = '|'.join(sorted(W)) or focus; axis = (people[lead]['pos'], ld, P.side.get(ak)) if lead else None; c = None
                if sh.get('same'):
                    if sh['same'] not in names: raise SystemExit('\n'.join(errs + [f"{tag}: same='{sh['same']}': no earlier shot has that name, or it found no camera"]))
                    c = names[sh['same']]; note = 'camera of ' + sh['same']; score = 0
                else: c, score, note = solve(E, sh, focus if focus != 'crowd' else key, boxes, talls, ld, prev, axis)
                if any(p.pop('misses', None) for p in people.values()): score -= .6   # from here the hand does not get to the handle: only when no other side gives a picture
                if best is None or score > best[0]: best = (score, c, note, pos, people, talk, looks, boxes, first, E, axis)
                if score > .75: break
            score, c, note, pos, people, talk, looks, boxes, first, E, axis = best; P.at.update({c: p for c, p in pos.items() if W.get(c, {}).get('do') != 'lie_down'})
            if c is None: errs.append(f"{tag} ({size} of {focus} in {pid}): {note}. Use another size, another spot, or another place"); res.append(None); continue
            if sh.get('name'): names[sh['name']] = c
            if lead and not P.side.get(ak): P.side[ak] = float(np.sign(ld[0] * (c['loc'][1] - people[lead]['pos'][1]) - ld[1] * (c['loc'][0] - people[lead]['pos'][0])))
            prev = dict(dir=c['dir'], size=size); mv = sh.get('move', 'none' if sh.get('same') else 'push'); mid = E.head(lead, talls) if lead else (first[0] + first[1]) / 2; to = end_of(E, c, mv, mid) if mv != 'none' else None
            for rx, acts, fc in CARRY:   # what the text claims, the drawing must show
                if people and re.search(rx, sh.get('event', ''), re.I) and not any((acts and p.get('action', p['act']) in acts) or (fc and p['expr'] in fc) for p in people.values()): errs.append(f"{tag}: the event says '{re.search(rx, sh['event'], re.I).group(0)}' but nobody in the shot does or looks it: {', '.join(c + ' ' + p.get('action', p['act']) + '/' + p['expr'] for c, p in people.items())}")
            route = None; frame = lambda f_, z_: (lambda q: q)((np.array(first[0]), np.array(first[1])) if f_ == focus and z_ == size else lying(people[f_], talls[f_]) if f_ in people and abs(people[f_].get('roll') or 0) > 45 else (lambda x, y, z, h, B: (np.array([x - .5, y - .25, z + B[0] * h]), np.array([x + .5, y + .25, z + B[1] * h])))(*people[f_]['pos'], talls[f_], BODY[z_]) if f_ in people else (np.array([P.m['stage'][0] - 1.8, P.m['stage'][1] - .5, P.z]), np.array([P.m['stage'][0] + 1.8, P.m['stage'][1] + .5, P.z + 3.0])) if f_ == 'place' else (np.min([people[q]['pos'] for q in sh['crowd']['ids']], 0) + [-.4, -.3, .5], np.max([people[q]['pos'] for q in sh['crowd']['ids']], 0) + [.4, .3, 1.9]) if f_ == 'crowd' else P.box(f_))
            if sh.get('path'):   # the camera goes on to other framings in the same take
                touch = any(not isinstance(h, dict) for p in people.values() for h in (p.get('hands') or {}).values()); route = [dict(cam=c, size=size, focus=focus)]
                for k in sh['path']:
                    z_, f_ = k.get('size', size), k.get('focus', focus); last = route[-1]['cam']; b_ = [frame(f_, z_)] + [frame(q, z_) for q in k.get('also', [])]; man_ = f_ in people; b_ += [(np.array(h) - .07, np.array(h) + .07) for q, p in people.items() if (W.get(q, {}).get('at') or '').partition('.')[0] == f_ for h in (p.get('hands') or {}).values() if not isinstance(h, dict)]; v = np.array(people[f_]['face']) - people[f_]['pos'][:2] if man_ else None; got = (None, -9, '')
                    for wide in (14 if touch else 26, 40 if not touch else 22):
                        got = solve(E, dict(sh, size=z_, focus=f_, angle=k.get('angle')), f_ if man_ or f_ != 'crowd' else sh['crowd']['ids'][0], b_, talls, None, None, None, (c['dir'], wide, np.array(last['loc'])))
                        if got[0] is not None: break
                    if got[0] is None: print(f"{tag:16} the camera cannot go on to {z_} of {f_}: {got[2]}; it moves on its own line instead"); u = np.array(last['target']) * .5 + (b_[0][0] + b_[0][1]) * .25; q = .72 if ORDER.index(z_) >= ORDER.index(route[-1]['size']) else 1.0; got = (dict(last, loc=u + (np.array(last['loc']) - last['target']) * q, target=u, focus=float(last['focus'] * q)), 0, 'own line')
                    route.append(dict(cam=got[0], size=z_, focus=f_, at=k.get('at'), pull=ORDER.index(z_) < ORDER.index(route[-1]['size'])))
                route = [dict({k: v for k, v in q.items() if k != 'cam' and v is not None}, cam=dict(loc=[round(float(x), 3) for x in q['cam']['loc']], target=[round(float(x), 3) for x in q['cam']['target']], lens=round(float(q['cam']['lens']), 1), focus_on=[round(float(x), 3) for x in (E.head(q['focus'], talls) if q['focus'] in people else np.array(q['cam']['loc']) + (np.array(q['cam']['target']) - q['cam']['loc']) / np.linalg.norm(np.array(q['cam']['target']) - q['cam']['loc']) * q['cam']['focus'])])) for q in route]; to = None
            fx = []
            for f in sh.get('fx', []):
                n = f.get('on', focus); hand = next((h for p in people.values() for h in (p.get('hands') or {}).values() if not isinstance(h, dict)), None); b_ = None if n in people or n == 'hit' and hand else frame(n if n != 'hit' else focus, size); q = E.head(n, talls) + [0, 0, .1 if f['kind'] == 'shock' else 0] if n in people else np.array(hand) if b_ is None else np.array([(b_[0][0] + b_[1][0]) / 2 + (.46 * (b_[1][0] - b_[0][0]) if f['kind'] == 'glint' else 0), (b_[0][1] + b_[1][1]) / 2, b_[0][2] + .03 if f['kind'] == 'dust' else b_[1][2] if f['kind'] != 'glint' else b_[1][2]]); q = np.array([*(np.array(c['loc'])[:2] * .45 + np.array(c['target'])[:2] * .55), P.z + 1.5]) if f['kind'] in ('motes', 'snow', 'beam') else q; fx.append(dict(f, pos=[round(float(x), 3) for x in q]))
            fs = {**dict(EWS=11, WS=8, HIGH=8, LOW=7, MWS=5.6, TWO=5.6, OTS=4.5, POV=5.6, MS=4, MCU=3.2, CU=2.8, ECU=4)}[size]; focus_on = mid
            moving = {n: dict(id=n, kind=t['kind'], at=[round(x, 3) for x in t['pos'][:2]], z=round(t['pos'][2], 3), yaw=t.get('yaw', 0), opts={**t.get('opts', {}), **(P.state.get(n) or {})}) for n, t in P.things.items() if n in changing(M, pid)}
            for n, old in was.items():
                F = [f for f in sh.get('fx') or [] if f['kind'] in ('debris', 'dust', 'shock', 'sparks')]; at = next((f['t'] for f in F if 't' in f), 'hit') if F else .5; dur, ez = (.24, 'in') if F else (1.5, 'both'); dur = max(dur, min(.6, (abs(old['p'] - P.state[n]['p']) / 4.9) ** .5)) if ez == 'in' and 'p' in old else dur; at, dur, ez = (*sh['turns'], 'in' if sh['turns'][1] < 1 else 'both') if sh.get('turns') else (at, dur, ez); moving[n].update(clock='s', moves=[[0, old], [at, {}, dur, ez]])
                for m_, d in W.items():   # who stands on it goes with it
                    if 'p' in old and str(d.get('on', '')).startswith(n + '.') and isinstance(d.get('on'), str) and d['on'].endswith('deck'): x, y, z = people[m_]['pos']; people[m_].update(clock='s', moves=[[0, dict(pos=[x, y, z + old['p'] - P.state[n]['p']])], [at, dict(pos=[x, y, z]), dur, ez]])
            if M.BRIEF.get('rules', 2) > 2 and size not in ('ECU', 'CU', 'POV') and not sh.get('same') and (q := near_thing(E, [c] + [dict(k['cam'], focus=1) for k in (route or [])[1:]] + ([dict(to and {**c, **to})] if to else []), [first] + boxes[1:] + [frame(k['focus'], k['size']) for k in (route or [])[1:]], len(res))): moving['near'] = q
            res.append(dict(beat=bi, shot=si, place=pid, focus=focus, box=[[round(float(x), 3) for x in q] for q in first], people=people, assets=list(moving.values()), cam=dict(loc=[round(float(x), 3) for x in c['loc']], target=[round(float(x), 3) for x in c['target']], lens=c['lens'], fstop=fs, focus_on=[round(float(x), 3) for x in focus_on]), path=route, fx=fx, to=to, move=mv if to or mv == 'none' else 'none', score=round(float(score), 2), note=note, spec={k: v for k, v in sh.items() if k[0] != '_'}))
            print(f"{tag:16} {size:4}{focus:14} score {score:5.2f}  lens {c['lens']}  {note}", flush=True)
    if errs: raise SystemExit('NOT DIRECTED\n  ' + '\n  '.join(errs))
    static = {pid: [dict(id=n, kind=t['kind'], at=[round(x, 3) for x in t['pos'][:2]], z=round(t['pos'][2], 3), yaw=t.get('yaw', 0), opts=t.get('opts', {})) for n, t in P.things.items() if n not in changing(M, pid)] for pid, P in PL.items()}
    json.dump(dict(key=stamp(path), source=hashlib.sha1(open(path, 'rb').read()).hexdigest(), shots=res, things=static, clear={pid: P.gone for pid, P in PL.items() if P.gone}), open(os.path.join(out, 'directed.json'), 'w'), indent=1); weak = [r for r in res if r['score'] < .35 and not r['spec'].get('same')]; print('directed', len(res), 'shots;', len(weak), 'weak:', *[f"line {M.BEATS[r['beat']]['s']} shot {r['shot'] + 1}" for r in weak])
def changing(M, pid): return {n for _, sh, pl in walk(M) if pl == pid for n in (sh.get('state') or {})}


def refs_of(B):
    from research import ref; F = {}; [F.setdefault(f['source'], []).append(f) for f in B['facts']]
    return [ref(u, q[0].get('title') or u.split('/')[2], str(B['year']), B['region'], '; '.join(f['text'] for f in q)[:200], 'facts of the narration', q[0].get('confidence', 'medium'), '; '.join(f['uncertainty'] for f in q if f.get('uncertainty')) or 'none known', 'secondary') for u, q in F.items()]


def apply(M, path):
    """the module with cameras, people and places filled in, in the form studio.produce reads"""
    out = os.path.realpath(out_of(M, path)); f = os.path.join(out, 'directed.json')
    if not os.path.exists(f) or json.load(open(f))['source'] != hashlib.sha1(open(path, 'rb').read()).hexdigest(): raise SystemExit(f'{path} has no cameras yet, or changed since: run studio/auto_direct.py on it first (film.sh does)')
    D = json.load(open(f)); B = [dict(b, shots=[], intent=b.get('intent') or 'process', loc=b.get('place') or None) for b in M.BEATS]; subj = {p: {} for p in M.PLACES}
    for r in D['shots']:
        s = r['spec']; n = r['focus']; S = subj[r['place']]
        while n in S and S[n] != r['box']: n = (n.rsplit('#', 1)[0]) + '#' + str(int(n.rsplit('#', 1)[1]) + 1 if '#' in n else 2)
        S[n] = r['box']; lead = r['focus'] if r['focus'] in r['people'] else next(iter(r['people']), None); lead_do = r['people'].get(lead, {}); hand = next((q.get('at') for q in (s.get('who') or {}).values() if isinstance(q, dict) and q.get('at')), None)
        B[r['beat']]['shots'].append({**{k: v for k, v in s.items() if k in ('at', 'role', 'event', 'understand', 'notice', 'change', 'sfx', 'craft', 'transition', 'overlay', 'light', 'light_mod', 'audio_lead', 'purpose', 'still', 'settle', 'talk', 'beat_intent')}, 'shot': s['size'], 'loc': r['place'], 'subject': n, 'agent': lead, 'object': s.get('object') or hand or (r['focus'] if r['focus'] not in r['people'] and r['focus'] not in ('place', 'crowd') else B[r['beat']].get('object')),
            'cam': r['cam'], 'path': r.get('path'), 'fx': r.get('fx'), 'to': r['to'], 'move': r['move'], 'people': r['people'], 'assets': r['assets'], 'act': lead_do.get('act', 'stand'), 'expr': lead_do.get('expr', 'neutral')})
    L = {}
    for pid, p in M.PLACES.items():
        sp = place_spec(pid, p); L[pid] = dict(summary=p.get('summary', p['kind'].replace('_', ' ')), template=sp['template'], template_opts=dict(env=dict(sp['env'], clear=D.get('clear', {}).get(pid, [])), clear_view=False, **({'forest': sp['forest']} if sp['template'] == 'forest' else {})), light=sp['theme'], sources=p.get('sources', ['daylight']), ambience=p.get('ambience', SOUND.get(p['kind'], p['kind']) + (' at night' if p.get('light') == 'night' else '')), seed=sp['seed'], assets=[dict(a, location=pid) for a in D['things'].get(pid, [])], states=[dict(id=n, kind=t['kind'], location=pid, at=[0, 0], opts=t.get('opts', {}), need=n) for n, t in p.get('things', {}).items() if n in changing(M, pid)], subjects=subj[pid] or dict(stage=sp['subjects']['stage']), **({'year': p['year']} if p.get('year') else {}))
    M.BEATS = B; M.OUT = out; M.WORLD = dict(cast_dir=getattr(M, 'CAST_DIR', os.path.join(out, 'cast')), locations=L); M.REFS = getattr(M, 'REFS', None) or refs_of(M.BRIEF); M.NEEDS = getattr(M, 'NEEDS', None) or [dict(id=n, what=n, category='prop', importance='hero', kind=t['kind']) for p in M.PLACES.values() for n, t in p.get('things', {}).items()]; return M


def offer():
    """everything a film module may name, read from the code itself"""
    import costume; T = lambda *p: open(os.path.join(ROOT, *p)).read(); C = {}; kit = T('..', '..', 'experimental', 'mromi_style', 'kit', 'src', 'engine', 'chars', 'charparts.ts')
    J = subprocess.run([os.environ['BPY'], '-c', 'import sys, json; sys.path.insert(0, sys.argv[1]); import scene_templates as st, env_assets, assets_lib as al; env_assets.register(); print("LIST" + json.dumps({k: v[2] for k, v in al.CATALOGUE.items()}))', os.path.join(ROOT, 'tools')], capture_output=True, text=True).stdout
    [C.setdefault(t.split()[0], []).append(k) for k, t in json.loads(J[J.index('LIST') + 4:].splitlines()[0]).items()]
    print('PLACES (kind)  ', ', '.join(k for k in eb.ENVS)); print('THINGS (kind)'); [print(f'  {t}: ' + ', '.join(sorted(v))) for t, v in sorted(C.items())]; print('  real models: ' + ', '.join('cc0:' + m for m in json.loads(T('assets', 'cc0_manifest.json'))['models']))
    print('LIGHT of a place', ', '.join(re.findall(r"^    '(\w+)': *dict\(kind='", T('tools', 'lighting_rigs.py'), re.M)))
    print('SIZES          ', ', '.join(BODY)); print('SPOTS          ', ', '.join(SPOTS)); print('DO             ', ', '.join(k + ('*' if v.get('target') else '') for k, v in actions.ACTIONS.items()), '  (* touches: give at=) idle, proud, think, talk, present, lean, crouch, shrug')
    print('HOLD           ', re.search(r'for f in \((axe[^)]*)\)', T('tools', 'props_held.py')).group(1)); print('EXPR           ', ', '.join(re.findall(r'(\w+): \{e:', kit[kit.index('export const EXPR:'):]))); print('OUTFITS by year'); [print(f"  {d['from']}-{d['to']}: " + ', '.join(d['outfits'])) for d in sorted(costume.eras().values(), key=lambda d: d['from'])]


def fresh(path):
    """already directed from exactly this story by exactly this director"""
    f = os.path.join(os.path.realpath(out_of(load(path), path)), 'directed.json'); return os.path.exists(f) and json.load(open(f)).get('key') == stamp(path)
def stamp(path): return hashlib.sha1(b''.join(open(p, 'rb').read() for p in (path, os.path.abspath(__file__)))).hexdigest()


if __name__ == '__main__':
    if '--list' in sys.argv: offer()
    elif fresh(os.path.abspath(sys.argv[1])): print('cameras are up to date')
    else: direct(os.path.abspath(sys.argv[1]))
