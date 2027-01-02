"""logic: could this happen in a real room? Runs on the exported files, on every frame, before light or pictures.
    python logic.py <export dir> [--shots a,b]        writes logic.json, prints one line per fault, exit 1 when something fails
    rest     every loose thing stands on something, is in a hand, or is on its way down
    clash    nobody walks through a solid thing (dish through dish is the physics settler's job: it cannot happen there)
    jump     a thing stays where it was left: from one frame to the next and across a cut
    inside   a thing is where the story says (shots.json "inside": {name: [[x,y,z lo],[x,y,z hi]]}, file axes, y up)
    angle    no camera repeats a side and size used in the last three shots
    touch    a hand or foot the exporter measured off its target (manifest "contacts")
    camera   a shot's camera goes one way on every axis (only an impact beat, COMEDY_PUNCH, may turn back)
    cut      across a cut in one room the camera does not travel back the way it came, and after a tracking shot the next angle clearly differs
    border   no limb or hand of a person in the picture touches the left or right edge
    hidden   no more than 35 % of the story's person is behind the furniture (shot peek_gag: true allows it)
    readable the prop a shot lives on (shot hero_prop {name, area}) takes that share of the picture
    near     no foreground prop (assets named near*) comes closer than 2 m to the lens
    furniture  nobody stands in a bed or a chair (shots.json "furniture": [{tag, box [x0, x1, y0, y1] world}], a character's pose_mode)
A thing is every node x_<name>_<nnn> of a shot file together. There is no list of exceptions."""
import json, math, os, re, sys
import numpy as np
from scipy.spatial import cKDTree
import bake

FPS = 30
GAP = .009        # 5 mm, plus what surface points 6 mm apart can miss
STEP = .004       # moving less than this is standing still
LEAP = .30        # no hand or fall here moves a thing this far in 1/30 s
CUT = .03         # across a cut a thing is where it was
BODY = .12        # half the depth a drawn person takes up at size 1.2: less than his width, so he can stand at a sink
REACH = .06       # a held thing and its hand
SPACE = .006
CAP = 150000     # points on one thing at most


def sample(T, space=SPACE, seed=1, by=None):
    """points on triangles [n,3,3], about one per space^2, corners included. by: take the count and places from these triangles, so two states of one mesh pair up point for point"""
    if not len(T): return np.zeros((0, 3))
    S = T if by is None else by; area = np.linalg.norm(np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]), axis=1) / 2
    n = np.minimum((area / space ** 2).astype(int) + 1, 40000)
    if n.sum() > CAP: n = np.maximum(1, (n * CAP / n.sum()).astype(int))   # a house front or a street needs no 6 mm points: the spacing grows with the thing, small loose things keep theirs
    i = np.repeat(np.arange(len(T)), n)
    r = np.random.default_rng(seed).random((len(i), 2)); s = np.sqrt(r[:, 0]); u, v = 1 - s, s * (1 - r[:, 1])
    P = T[i, 0] * u[:, None] + T[i, 1] * v[:, None] + T[i, 2] * (1 - u - v)[:, None]
    return np.vstack([P, T.reshape(-1, 3)])


def body_of(name): return re.sub(r'(_s?\d+|\.\d+)+$', '', name[2:] if name.startswith('x_') else name)


def thin(P, cell=.005):
    """one point per small cube: a fine model gives no more points than a coarse one"""
    return P[np.unique(np.floor(P / cell).astype('i8') @ np.array([1, 1000003, 1000003 ** 2]), return_index=True)[1]] if len(P) else P


class Memo(dict):
    """answers about point sets that have not moved: a set keeps its identity as long as it stands still"""
    def tree(s, P): return s.get(('t', id(P))) or s.setdefault(('t', id(P)), (cKDTree(P), P))
    def box(s, P): return s.get(('b', id(P))) or s.setdefault(('b', id(P)), (P.min(0), P.max(0), P))


def near(a, b, limit, memo=None):
    if not len(a) or not len(b): return False
    memo = Memo() if memo is None else memo; (la, ha, _), (lb, hb, _) = memo.box(a), memo.box(b)
    if (la - limit > hb).any() or (lb - limit > ha).any(): return False
    k = ('n', id(a), id(b), limit)
    if k not in memo:
        big, small = (a, b) if len(a) >= len(b) else (b, a); lo, hi = memo.box(big)[0] - limit, memo.box(big)[1] + limit; q = small[((small >= lo) & (small <= hi)).all(1)]
        memo[k] = (bool(len(q)) and bool(np.isfinite(memo.tree(big)[0].query(q, distance_upper_bound=limit)[0]).any()), a, b)
    return memo[k][0]


def supported(things, fixed, held=(), falling=(), memo=None):
    """names of the things that rest on nothing. things/fixed: {name: points}. Support is a chain of touches down to the set"""
    memo = Memo() if memo is None else memo
    ok = {k for k, p in things.items() if k in held or k in falling or any(near(q, p, GAP, memo) for q in fixed.values())}
    todo = list(ok)
    while todo:
        a = todo.pop()
        for k in things:
            if k not in ok and near(things[a], things[k], GAP, memo): ok.add(k); todo.append(k)
    return sorted(set(things) - ok)


def clashes(people, solids, body=BODY):
    """(person, thing, depth): a person is an upright pillar over the feet, from knee to shoulder. people: {name: (x, floor y, z, size)}"""
    out = []
    for who, (x, y, z, size) in people.items():
        r = body * size / 1.2
        for k, P in solids.items():
            if not len(P): continue
            q = P[(P[:, 1] > y + .25 * size) & (P[:, 1] < y + 1.2 * size)]
            if not len(q): continue
            d = r - np.hypot(q[:, 0] - x, q[:, 2] - z).min()
            if d > .01: out.append((who, k, float(d)))
    return out


# ---- reading the files
def nodes(path):
    """[(name, material name, triangles in world space)]"""
    g, B = bake.load(path); out = []
    for n in g['nodes']:
        if 'mesh' not in n: continue
        M = bake.mat4(n)
        for p in g['meshes'][n['mesh']]['primitives']:
            P = bake.acc(g, B, p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; F = bake.acc(g, B, p['indices']).reshape(-1, 3).astype('i8')
            out.append((n.get('name', ''), g['materials'][p['material']]['name'] if 'material' in p else '', P[F]))
    return out


def weights(rows, x):
    """how much of each state shows at fraction x of the shot: film.js pose()"""
    w = [1.0] + [0.0] * (len(rows) - 1)
    for j in range(1, len(rows)):
        at, dur, e = rows[j]; q = min(1, max(0, (x - at) / dur)) if dur else float(x >= at)
        k = dict(out=lambda q: 1 - (1 - q) ** 3, line=lambda q: q, **{'in': lambda q: q * q}).get(e, lambda q: q * q * (3 - 2 * q))(q)
        w = [v * (1 - k) if i < j else v for i, v in enumerate(w)]; w[j] = k
    return w


class Shot:
    def __init__(s, x, m, fixed_names):
        s.m = m; s.n = max(1, round(m['duration'] * FPS)); base = nodes(os.path.join(x, m['id'] + '.glb'))
        s.states = (m.get('states') or {}).get('rows'); alt = []
        if s.states: alt = [{(a, b): T for a, b, T in nodes(os.path.join(x, f"{m['id']}.s{k}.glb"))} for k in range(1, len(s.states) + 1)]   # one file a row, the first row too: film.js morph targets
        mv = m.get('move'); s.track = {}
        if mv and mv['names']:
            A = np.fromfile(os.path.join(x, m['id'] + '.move.bin'), 'f4').reshape(len(mv['names']), mv['frames'], 4, 3)
            s.track = {'x_' + n: A[i] for i, n in enumerate(mv['names'])}
        s.parts = []   # (thing, kind, points, track, state offsets)
        for name, mat, T in base:
            kind = 'hand' if mat.startswith('card_hand') else 'card' if mat.startswith('card_') else 'held' if name.startswith('x_KCP_') else 'thing'
            P = sample(T); thick = thin(P); track = s.track.get(name, s.track.get(re.sub(r'_\d+$', '', name)))
            off = None
            if alt and all((name, mat) in a and a[name, mat].shape == T.shape for a in alt):
                off = [sample(a[name, mat], by=T) - P for a in alt]
                if max(np.abs(o).max() for o in off) < 1e-4: off = None
            if off is None: P = thick
            s.parts.append((body_of(name), kind, P, track, off))
        s.body = [(name[5:].rsplit('_s', 1)[0], sample(T, .03), s.track.get(name, s.track.get(re.sub(r'_\d+$', '', name)))) for name, mat, T in base if name.startswith('x_KC_') and mat.startswith('card_')]
        s.limbs = []   # (who, centre of one limb or hand card, its track)
        for name, mat, T in base:
            if not name.startswith('x_KC_') or not mat.startswith('card_') or mat.startswith('card_head'): continue
            s.limbs.append((name[5:].rsplit('_s', 1)[0], T.reshape(-1, 3).mean(0), s.track.get(name, s.track.get(re.sub(r'_\d+$', '', name)))))
        s.cache = {}

    def body_at(s, f, who):
        """points all over one person's cards on frame f"""
        out = []
        for w, p, track in s.body:
            M = None if track is None else track[min(f, len(track) - 1)]
            if w != who or (M is not None and np.isnan(M).any()): continue
            out.append(p if M is None else p @ M[:3].astype(float) + M[3])
        return np.vstack(out) if out else np.zeros((0, 3))

    def limbs_at(s, f):
        """{who: points}: every limb and hand card seen on frame f"""
        out = {}
        for who, p, track in s.limbs:
            M = None if track is None else track[min(f, len(track) - 1)]
            if M is not None and np.isnan(M).any(): continue
            out.setdefault(who, []).append(p if M is None else p @ M[:3].astype(float) + M[3])
        return {k: np.array(v) for k, v in out.items()}

    def at(s, f):
        """{thing: points}, hands [points], on frame f"""
        W = weights(s.states, f / s.n) if s.states else None; things, hands, keys = {}, [], {}
        for i, (name, kind, P, track, off) in enumerate(s.parts):
            if kind == 'card': continue
            M = None if track is None else track[min(f, len(track) - 1)]
            if M is not None and np.isnan(M).any(): continue
            key = (i, None if off is None else tuple(np.round(W, 4)), None if M is None else M.tobytes())
            if key not in s.cache:
                Q = P if off is None else thin(P + sum(w * o for w, o in zip(W, off)))
                s.cache[key] = Q if M is None else Q @ M[:3].astype(float) + M[3]
            Q = s.cache[key]
            if kind == 'hand': hands.append(Q)
            else: things.setdefault(name, []).append(Q); keys.setdefault(name, []).append(key)
        out = {}
        for k, v in things.items():
            key = ('whole', *keys[k]); out[k] = s.cache.get(key) if key in s.cache else s.cache.setdefault(key, np.vstack(v))
        return out, hands


def airborne(a, b):
    """on its way down, or flying across (the top of a throw); a thing that only rises or stands is neither"""
    return bool(np.hypot(b[0] - a[0], b[2] - a[2]) > STEP or a[1] - b[1] > STEP)


def framing(c):
    """(azimuth in degrees, how much of the world the picture holds)"""
    d = np.subtract(c['aim'], c['eye']); return math.degrees(math.atan2(d[0], d[2])), float(np.linalg.norm(d)) / c['lens']


def same_angle(cams, places=None):
    """[(later, earlier)]: cameras within the last three shots that show the same side of the same room at the same size"""
    out = []; F = [framing(c) for c in cams]
    for i, (a, s) in enumerate(F):
        for j in range(max(0, i - 3), i):
            if (places is None or places[i] == places[j]) and abs((a - F[j][0] + 180) % 360 - 180) < 20 and max(s, F[j][1]) / min(s, F[j][1]) < 1.25: out.append((i, j)); break
    return out


def repeats(shots):
    """({shot: earlier shot it repeats}, same for whole set-ups). A shot past a foreground shoulder (ots) is a new picture of the same side and size"""
    A, PL, ID = [s['a'] for s in shots], [s['place'] for s in shots], [s['id'] for s in shots]; skip = {i for i, s in enumerate(shots) if s.get('ots')}
    return tuple({ID[i]: ID[j] for i, j in f(A, PL) if i not in skip and j not in skip} for f in (same_angle, duplicate_setups))


def on_screen(c, P):
    """(x, y) of world points in the picture: 0,0 top left, 1,1 bottom right"""
    e = np.array(c['eye'], float); f = np.subtract(c['aim'], e); f = f / np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r = r / np.linalg.norm(r); u = np.cross(r, f); d = P - e; h = 12.45 / c['lens']; z = np.maximum(d @ f, .05)
    return np.stack([.5 + (d @ r) / z / (h * 9 / 16) / 2, .5 - (d @ u) / z / h / 2], 1)


def framing_faults(c, head, closeup=False):
    """what is wrong with where a face sits: too big for anything but a reaction, or under the words"""
    q = on_screen(c, head); lo, hi = q.min(0), q.max(0); mid_, half = (lo + hi) / 2, (hi - lo) / 2 * .8; lo, hi = mid_ - half, mid_ + half   # a head card carries a clear margin round the drawing
    if hi[0] < 0 or lo[0] > 1 or hi[1] < 0 or lo[1] > 1: return []
    out = []
    if hi[1] - lo[1] > .25 and not closeup: out.append(f'the head is {hi[1] - lo[1]:.0%} of the picture high: 12 to 25 % unless it is a reaction close-up')
    if hi[1] > .74: out.append(f'the face reaches {hi[1]:.0%} down the picture, into the words')
    return out


def _strip(c):
    """what stretch of the wall behind the aim the picture shows, along x"""
    half = float(np.linalg.norm(np.subtract(c['aim'], c['eye']))) * 12.45 / c['lens'] * 9 / 16; return c['aim'][0] - half, c['aim'][0] + half


def duplicate_setups(cams, places):
    """[(later, earlier)]: the same room from about the same side, at the same size, against the same wall, again within four shots (later than that, an edit may come back)"""
    out = []
    for i, c in enumerate(cams):
        for j in range(max(0, i - 4), i):
            if places[i] != places[j]: continue
            (a, s), (b, t) = framing(c), framing(cams[j]); (l0, h0), (l1, h1) = _strip(c), _strip(cams[j]); share = (min(h0, h1) - max(l0, l1)) / min(h0 - l0, h1 - l1)
            if abs((a - b + 180) % 360 - 180) < 45 and max(s, t) / min(s, t) < 1.25 and share > .6: out.append((i, j)); break
    return out


def crossed_line(cams, places):
    """shots whose camera jumped to the far side from the shot just before in the same room: left and right swap"""
    return [i for i in range(1, len(cams)) if places[i] == places[i - 1] and abs((framing(cams[i])[0] - framing(cams[i - 1])[0] + 180) % 360 - 180) > 120]


def flat_staging(c, P):
    """what is missing from foreground, middle and background: nothing seen near the lens, or nothing behind"""
    q = on_screen(c, P); e = np.array(c['eye'], float); d = np.linalg.norm(P - e, axis=1); F = np.linalg.norm(np.subtract(c['aim'], e))
    seen = (q >= 0).all(1) & (q <= 1).all(1) & (((P - e) @ np.subtract(c['aim'], e)) > 0)
    return [w for w, ok in (('foreground', (d[seen] < .75 * F).any()), ('background', (d[seen] > 1.2 * F).any())) if not ok]


EDGE = .06   # share of the picture's width at each side that no limb may enter
TURNS_BACK = {'COMEDY_PUNCH'}


def cam_at(m, f):
    """the camera on frame f"""
    R = m.get('cam')
    if not R: return m['a']
    r = R[min(f, len(R) - 1)]; return dict(eye=r[:3], aim=r[3:6], lens=r[6])


def camera_monotonic_check(m):
    """axes on which the camera goes one way and then back. A shot with several framings lists in `legs` the frame ranges that each have to go one way"""
    if m.get('beat_intent') in TURNS_BACK or not m.get('cam'): return []
    if m.get('beat_intent') == 'ARC_ORBIT':   # going round a thing turns back on an axis; its one direction is the angle
        v = np.array([r[:3] for r in m['cam']], float) - np.array(m['cam'][0][3:6], float); d = np.diff(np.unwrap(np.arctan2(v[:, 0], v[:, 2])))
        return ['angle'] if d.max(initial=0) > 2e-3 and d.min(initial=0) < -2e-3 else []
    d = np.diff(np.array([r[:3] for r in m['cam']], float), axis=0); legs = m.get('legs') or [[0, len(d)]]
    return [n for i, n in enumerate(('x', 'height', 'depth')) if any(d[a:b, i].max(initial=0) > 2e-3 and d[a:b, i].min(initial=0) < -2e-3 for a, b in legs)]


def _travel(m):
    """sideways metres of a shot's camera, + = to the right of its own picture"""
    a, b = cam_at(m, 0), cam_at(m, 10 ** 9); f = np.subtract(a['aim'], a['eye']); r = np.cross(f, (0, 1, 0)); return float(np.dot(np.subtract(b['eye'], a['eye']), r / np.linalg.norm(r)))


def cut_direction_continuity(shots):
    """[(shot id, what)]: cuts in one room that bounce"""
    out = []
    for a, b in zip(shots, shots[1:]):
        if a['place'] != b['place']: continue
        u, v = _travel(a), _travel(b)
        if abs(u) > .15 and abs(v) > .15 and u * v < 0: out.append((b['id'], f"the camera travels back the way {a['id']} came"))
        elif abs(u) > .3 and abs(v) <= .15:
            c, d = cam_at(a, 10 ** 9), cam_at(b, 0); (za, sa), (zb, sb) = framing(c), framing(d); up = lambda q: math.degrees(math.asin((q['eye'][1] - q['aim'][1]) / np.linalg.norm(np.subtract(q['eye'], q['aim']))))
            if abs((za - zb + 180) % 360 - 180) < 30 and abs(up(c) - up(d)) < 12 and max(sa, sb) / min(sa, sb) < 1.6: out.append((b['id'], f"after the tracking shot {a['id']} the angle barely changes: go on across, or take a clearly other one"))
    return out


def limb_border_margin(c, P, edge=EDGE):
    """how many of a person's limb and hand points are in the side margins; 0 when the whole person is out of the picture"""
    if not len(P): return 0
    x = on_screen(c, P)[:, 0]
    return int(((x < edge) | (x > 1 - edge)).sum()) if ((x > 0) & (x < 1)).any() else 0


def hidden_share(c, person, solids, cell=(54, 96)):
    """share of a person's points with something nearer in the same small cell of the picture"""
    e = np.array(c['eye'], float); f = np.subtract(c['aim'], e); f = f / np.linalg.norm(f)
    def cells(P):
        q = on_screen(c, P); d = (P - e) @ f; ok = (q >= 0).all(1) & (q < 1).all(1) & (d > .05); ij = (q[ok] * cell).astype(int); return ij[:, 0] * cell[1] + ij[:, 1], d[ok]
    z = np.full(cell[0] * cell[1], np.inf); i, d = cells(solids); np.minimum.at(z, i, d); j, dp = cells(person)
    return float((z[j] < dp - .15).mean()) if len(j) else 0.0


def screen_area(c, P):
    """share of the picture inside the box round a thing"""
    q = np.clip(on_screen(c, P), 0, 1); return float(np.prod(q.max(0) - q.min(0)))


def too_near(c, P, least=2.0):
    """a foreground prop inside the picture and closer to the lens than least metres"""
    q = on_screen(c, P); seen = (q >= 0).all(1) & (q <= 1).all(1); return bool(seen.any() and np.linalg.norm(P[seen] - np.array(c['eye'], float), axis=1).min() < least)


def in_furniture(people, poses, furniture):
    """[(who, tag)]: people: {name: (x, floor y, z, ...)} in file axes; a box is in world x and y"""
    return [(who, q['tag']) for who, p in people.items() for q in furniture or []
            if q['tag'] in ('bed', 'chair') and poses.get(who) not in ('lying_in_bed', 'seated') and q['box'][0] < p[0] < q['box'][1] and q['box'][2] < -p[2] < q['box'][3]]


# things a room of its time cannot hold
ERA = {'1928': re.compile(r'^(plate|bowl|mug|spoon|pot\d|sink_counter|cc0_potted|potted)')}


def mid(P): return (P.min(0) + P.max(0)) / 2


def diving(m, eye, things, held, near=3.5):
    """the camera is on its way into a thing somebody holds (shot 'push_into': its name): the body then leaves the picture on purpose"""
    return bool(m.get('push_into')) and any(m['push_into'] in k and np.linalg.norm(np.asarray(eye) - mid(things[k])) < near for k in held if k in things)


def check(x, only=None):
    M = json.load(open(os.path.join(x, 'manifest.json'))); faults = {}; sets = {}; last = {}
    before = None; A = [s['a'] for s in M['shots']]; PL = [s['place'] for s in M['shots']]; ID = [s['id'] for s in M['shots']]
    again, twice = repeats(M['shots'])
    over = {ID[i] for i in crossed_line(A, PL)}
    def say(shot, kind, what, frame):
        faults.setdefault((shot, kind, what), [frame, 0]); faults[shot, kind, what][1] += 1
    for shot, w_ in cut_direction_continuity(M['shots']):
        if not only or shot in only: say(shot, 'cut', w_, 0)
    for m in M['shots']:
        if m['place'] not in sets:
            fx = {}
            for name, _, T in nodes(os.path.join(x, f"set_{m['place']}.glb")): fx.setdefault(body_of(name), []).append(T)
            sets[m['place']] = {k: np.vstack(v) for k, v in fx.items()}
        if only and m['id'] not in only: continue
        sh = Shot(x, m, sets[m['place']]); prev = None; fixed = None; memo = Memo()
        for ax in camera_monotonic_check(m): say(m['id'], 'camera', f'the camera goes one way and then back ({ax})', 0)
        if m['id'] in again: say(m['id'], 'angle', f"the same side at the same size as {again[m['id']]}", 0)
        head = [T.reshape(-1, 3) for _, mat, T in nodes(os.path.join(x, m['id'] + '.glb')) if mat.startswith('card_head')]
        whip = 10 if m.get('beat_intent') == 'WHIP_IN' else 0   # a whip is read from where it lands
        for w_ in framing_faults(cam_at(m, whip), np.vstack(head), m.get('closeup')) if head else []: say(m['id'], 'framing', w_, 0)
        for era, bad in ERA.items():
            if m['place'].endswith(era):
                for k in sorted({*sets[m['place']], *sh.at(0)[0]}):
                    if bad.match(k): say(m['id'], 'era', f'{k} has no place in {era}', 0)
        if m['id'] in twice: say(m['id'], 'setup', f"the same set-up as {twice[m['id']]}", 0)
        if m['id'] in over: say(m['id'], 'line', 'the camera jumped across the line: left and right swap', 0)
        if not m.get('closeup'):
            P = np.vstack([T.reshape(-1, 3) for q in (f"set_{m['place']}", m['id']) for _, mat, T in nodes(os.path.join(x, q + '.glb')) if not mat.startswith('card_')])
            for w_ in flat_staging(m['a'], P): say(m['id'], 'depth', f'no {w_} in the picture', 0)
        for c in m.get('contacts') or []: say(m['id'], 'touch', f"{c['char']}: {c['what']}, {c['gap']} m off", 0)
        for f in range(sh.n):
            things, hands = sh.at(f)
            if fixed is None:   # the set near this shot's things; the floor counts everywhere
                P = np.vstack(list(things.values()) or [np.zeros((1, 3))]); lo, hi = P.min(0) - .5, P.max(0) + .5; fixed = {}
                for k, T in sets[m['place']].items():
                    T = T[((T.max(1) >= lo) & (T.min(1) <= hi)).all(1)]
                    if len(T): q = thin(sample(T)); fixed[k] = q[((q >= lo) & (q <= hi)).all(1)]
            was = prev
            if was is None and sh.n > 1: nxt = sh.at(1)[0]; was = {k: 2 * mid(P) - mid(nxt[k]) for k, P in things.items() if k in nxt}   # the first frame: where it was a frame earlier, if it kept its way
            elif was is not None: was = {k: mid(P) for k, P in was.items()}
            move = {k: np.linalg.norm(mid(P) - was[k]) for k, P in things.items() if was and k in was}
            held = {k for k, P in things.items() if any(near(P, h, REACH, memo) for h in hands)}
            held |= {k for k in (m.get('move') or {}).get('physics', []) if k in things}   # Jolt moves it: it may fly, fall and lie where it lands
            falling = {k for k in move if airborne(was[k], mid(things[k]))}
            if prev is None or any(v > STEP for v in move.values()) or len(things) != len(prev):
                loose = supported(things, fixed, held, falling, memo)
            for k in loose: say(m['id'], 'rest', f'{k} rests on nothing', f)
            for k, v in move.items():
                if prev is not None and v > LEAP: say(m['id'], 'jump', f'{k} jumps {v:.2f} m in one frame', f)
            if f == 0 and before == m['place']:
                for k, P in things.items():
                    if k in last and k not in (m.get('changed') or []) and not k.startswith('KCP_') and np.linalg.norm(mid(P) - last[k]) > CUT: say(m['id'], 'jump', f'{k} is {np.linalg.norm(mid(P) - last[k]):.2f} m from where the last shot left it', 0)
            feet = {k: v for k, v in ((m.get('move') or {}).get('feet') or {}).items() if k not in (m.get('abed') or [])}   # who lies in a bed is in it
            people = {who: (*F[min(f, len(F) - 1)][:3], 1.2) for who, F in feet.items()}
            solids = {k: P for k, P in {**fixed, **things}.items() if k not in held and not k.startswith('KCP_') and k != 'floor'}   # what he holds or has just let go is not a wall he walks into
            for who, k, d in clashes(people, solids): say(m['id'], 'clash', f'{who} is inside {k}', f)
            everybody = {who: F[min(f, len(F) - 1)][:3] for who, F in ((m.get('move') or {}).get('feet') or {}).items()}
            for who, k in in_furniture(everybody, m.get('poses') or {}, m.get('furniture')): say(m['id'], 'furniture', f'{who} stands in a {k}', f)
            if f % 6 == 0:
                c = cam_at(m, f); who = (m.get('main') or [None])[0]; dark = m.get('dark') is not None and f / sh.n >= m['dark'] - .15
                if who and not dark and not m.get('peek_gag') and not m.get('abed'):
                    solid = [P for k, P in {**fixed, **things}.items() if k not in held and not k.startswith('KCP_') and k not in ('leaf', 'lab_door', 'floor')]
                    body = sh.body_at(f, who)
                    if len(body) and solid and hidden_share(c, body, np.vstack(solid)) > .35: say(m['id'], 'hidden', f'the furniture hides more than 35 % of {who}', f)
                for k, P in things.items():
                    if k.startswith('near') and too_near(c, P): say(m['id'], 'near', f'{k} is closer than 2 m to the lens', f)
            h = m.get('hero_prop')
            if h and f == round(m.get('still', .5) * (sh.n - 1)):
                P = things.get(body_of(h['name']), things.get(h['name']))
                if P is None or screen_area(cam_at(m, f), P) < h['area']: say(m['id'], 'readable', f"{h['name']} takes less than {h['area']:.1%} of the picture", f)
            for who, P in sh.limbs_at(f).items():
                if who != m.get('ots') and f >= whip and limb_border_margin(cam_at(m, f), P) and not diving(m, cam_at(m, f)['eye'], things, held): say(m['id'], 'border', f'a limb of {who} is at the edge of the picture', f)
            for k, (lo, hi) in (m.get('inside') or {}).items():
                if k in things and not ((mid(things[k]) >= lo) & (mid(things[k]) <= hi)).all(): say(m['id'], 'inside', f'{k} is not where the story puts it', f)
            prev = things
        last = {k: mid(P) for k, P in (prev or {}).items()}; before = m['place']
    return [dict(shot=s, kind=k, what=w, first_frame=v[0], frames=v[1]) for (s, k, w), v in faults.items()]


def main():
    A = sys.argv; F = check(A[1], A[A.index('--shots') + 1].split(',') if '--shots' in A else None)
    json.dump(F, open(os.path.join(A[1], 'logic.json'), 'w'), indent=1)
    for q in F: print('FAULT', q['shot'], q['kind'], q['what'], f"(from frame {q['first_frame']}, {q['frames']} frames)")
    print('logic:', len(F), 'faults'); sys.exit(bool(F))


if __name__ == '__main__': main()
