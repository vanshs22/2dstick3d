"""props_held: objects that sit in a hand. Each is built with its GRIP at the origin, its long axis along +X, front to -Y, so `attach` can put the grip exactly on the hand card and turn it in the picture plane.
    props_held.attach(cast, 'otis', dict(kind='axe', hand='R', deg=-120), cam)  -> root empty, or raises if the hand card is missing
Sizes are for a 1.7 m character. contacts.check() measures grip -> hand distance after placing."""
import math, random, bpy
from mathutils import Euler, Matrix, Vector
import dishes, env_assets, sets_1928
import materials_lib as ml, sbl
from rail_assets import Rig
from env_assets import _bar, mesh, tube
m = lambda k, c, r='', **o: ml.get(k, c, region=r, **o)


def axe(R):
    w = m('wood', '#c08a4e', 'haft'); P = [(-.30, 0, .02), (-.12, 0, 0), (.12, 0, .012), (.42, 0, .0), (.66, 0, -.01)]
    tube(R, P, [.024, .02, .019, .021, .022], w, 16)
    R.sph((.035, .026, .034), (-.31, 0, .015), w); st = m('metal', '#8d969e', 'steel', rough=.42); ed = m('metal', '#e4eaee', 'edge', rough=.34); nx, S = 10, [(.062, .058, .024, 0), (.05, .06, .027, 0), (-.03, .06, .027, 0), (-.06, .058, .021, 0), (-.10, .066, .014, .004), (-.14, .084, .009, .012), (-.18, .108, .0055, .024), (-.196, .117, .004, .029), (-.215, .126, .0004, .034)]
    row = lambda z, hw, th, c, s: [(.61 + hw * u, s * th * (1 - .25 * abs(u) ** 3), z - c * (1 - u * u)) for u in [2 * i / nx - 1 for i in range(nx + 1)]]; k = nx + 1
    def shell(rows, mt, caps): V = [v for r in rows for s in (-1, 1) for v in row(*r, s)]; n = len(rows); F = [(2 * k * i + i0, 2 * k * i + i0 + 1, 2 * k * (i + 1) + i0 + 1, 2 * k * (i + 1) + i0) for i in range(n - 1) for i0 in list(range(nx)) + list(range(k, k + nx))] + [q for i in range(n - 1) for q in ((2 * k * i, 2 * k * i + k, 2 * k * (i + 1) + k, 2 * k * (i + 1)), (2 * k * i + nx, 2 * k * i + k + nx, 2 * k * (i + 1) + k + nx, 2 * k * (i + 1) + nx))] + [(2 * k * i + j, 2 * k * i + j + 1, 2 * k * i + k + j + 1, 2 * k * i + k + j) for i in caps for j in range(nx)]; mesh(R, V, F, mt, smooth=True)
    shell(S[:7], st, (0, 6)); shell(S[6:], ed, (0, 2)); _bar(R, (.6, 0, .0), (.66, 0, .0), .03, st)
def lantern(R): b = m('metal', '#b8892f', 'brass'); _bar(R, (0, 0, 0), (0, 0, -.1), .008, b); R.cyl(.07, .03, (0, 0, -.12), b, 'z'); R.cyl(.055, .16, (0, 0, -.22), sbl.principled('lampglow', '#ffd98a', emit='#ffb84a', emit_strength=6), 'z', seg=20); R.cyl(.075, .04, (0, 0, -.32), b, 'z'); [_bar(R, (.068 * c, .068 * s, -.13), (.068 * c, .068 * s, -.31), .005, b) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))]
def newspaper(R): p = m('paper', '#efe8d6', 'paper'); [R.box((.24, .006, .34), (x, 0, .1), p, rot=(0, 0, math.radians(a))) for x, a in ((-.01, 8), (-.24, -8))]; k = m('plastic', '#2a2824', 'ink'); R.box((.4, .004, .04), (-.12, -.024, .22), k); [R.box((.09, .004, .008), (x, -.028, .15 - i * .026), k) for i in range(7) for x in (-.29, -.17, -.05, .06)]
def top_hat(R): f = m('fabric', '#1f1c24', 'felt'); R.cyl(.17, .018, (.0, 0, 0), f, 'z', seg=32); R.cyl(.105, .2, (0, 0, .1), f, 'z', r2=.115, seg=32); R.cyl(.108, .04, (0, 0, .03), m('fabric', '#8a3a34', 'band'), 'z', seg=32)
def cane(R): _bar(R, (0, 0, .03), (0, 0, -.72), .013, m('wood', '#3a2216', 'cane')); R.sph(.03, (0, 0, .05), m('metal', '#c79a3e', 'knob'))
def hammer(R): _bar(R, (-.12, 0, 0), (.24, 0, 0), .015, m('wood', '#c08a4e', 'haft')); R.box((.05, .05, .15), (.25, 0, 0), m('metal', '#6f787f', 'steel'), bevel=.008)
def wrench(R): s = m('metal', '#9aa3aa', 'steel'); R.box((.34, .018, .035), (.08, 0, 0), s, bevel=.006); [R.box((.07, .022, .03), (.27, 0, z), s, bevel=.006) for z in (-.03, .035)]
def letter(R): R.box((.22, .005, .15), (.06, 0, .03), m('paper', '#f3ecd8', 'paper')); R.sph((.018, .005, .018), (.06, -.005, .03), m('plastic', '#a3241c', 'seal'))
def paper(R):
    """a written sheet: a heading and lines of ink"""
    R.box((.22, .004, .28), (.11, 0, .06), m('paper', '#f6f1e2', 'paper')); ink = m('plastic', '#2a2430', 'ink')   # held by its left edge: the fist is never over the writing
    R.box((.11, .002, .012), (.11, -.004, .17), ink)
    for k in range(7): R.box((.16 - .03 * (k == 6), .002, .006), (.11 - .015 * (k == 6), -.004, .135 - .027 * k), ink)
def pen(R):   # along x, nib at the far end
    R.box((.15, .014, .014), (.02, 0, 0), m('plastic', '#1e2a4a', 'pen', rough=.15), bevel=.005); R.box((.03, .008, .008), (.11, 0, 0), m('metal', '#c9a052', 'brass', rough=.3))
def rope_end(R): r = m('fabric', '#cfae72', 'rope'); [_bar(R, (0, 0, -.1 * i), (.01 * (-1) ** i, 0, -.1 * (i + 1)), .018, r) for i in range(5)]; [_bar(R, (0, 0, .0), (.02 * k, 0, .07), .005, r) for k in (-2, -1, 0, 1, 2)]
def suitcase(R): l = m('leather', '#8a5a34', 'case'); R.box((.46, .15, .32), (0, 0, -.22), l, bevel=.02); R.box((.13, .03, .03), (0, 0, -.02), m('leather', '#3a2216', 'handle'), bevel=.01); [R.box((.03, .155, .325), (x, 0, -.22), m('leather', '#3a2216', 'strap')) for x in (-.13, .13)]
def bucket(R): R.cyl(.1, .22, (0, 0, -.25), m('metal', '#9aa3a8', 'zinc'), 'z', r2=.13, seg=24); [_bar(R, a, b, .006, m('metal', '#5a6066', 'wire')) for a, b in (((-.125, 0, -.15), (0, 0, 0)), ((0, 0, 0), (.125, 0, -.15)))]
def flask(R): R.cyl(.075, .13, (0, 0, .0), m('ceramic', '#3fa0c8', 'liquid', rough=.1), 'z', r2=.04, seg=20); R.cyl(.08, .16, (0, 0, .02), m('glass', '#e2f1f3', 'glassware'), 'z', r2=.024, seg=20); R.cyl(.024, .08, (0, 0, .13), m('glass', '#e2f1f3', 'glassware'), 'z', seg=16)
def ice_pop(R): R.box((.03, .012, .16), (0, 0, .02), m('wood', '#d9b27a', 'stick'), bevel=.003); c = m('ceramic', '#e2503a', 'ice', rough=.2); R.box((.12, .055, .2), (0, 0, .2), c, bevel=.025); R.sph((.06, .0275, .05), (0, 0, .3), c)
def phone(R): R.box((.075, .012, .15), (0, 0, .03), m('plastic', '#16181c', 'phone', rough=.15), bevel=.008); R.box((.066, .004, .135), (0, -.007, .03), sbl.principled('screen', '#9fd0ff', emit='#7fb8ff', emit_strength=1.4))


def _by_the_rim(R):   # held from underneath: the fist sits at its near edge, not over the middle of what it shows
    for o in R.parts: o.location.y += .075
def lab_dish(R): dishes.culture(R, 41); _by_the_rim(R)
def mould_dish(R): dishes.culture(R, 7, ring=True); _by_the_rim(R)
def bedpan(R): sets_1928._bedpan(R, 0, 0, -.04, random.Random(3))
def juice(R): sets_1928._flask(R, 0, 0, -.12, '#ffb52e', 1.1)
def sponge(R): env_assets.sponge_parts(R, -.03)


def close_over(f, hk, ix, front):
    """one frame: the drawn fingers of each gripping hand come in front of the thing; a hand with none drawn gets a copy of itself there. Returns the keys added"""
    fk = [k for k in f if k[0].startswith('fingers')]; made, done = [], set()
    for j in ix:
        own = [k for k in fk if (f[k].translation - f[hk[j]].translation).length < .03 and k not in done]   # ink and fill are two cards: both come forward
        for k in own: f[k] = front @ f[k]; done.add(k)
        if not own and not any(k[0].startswith('fingers') for k in f): c = ('=' + hk[j][0], *hk[j][1:]); f[c] = front @ f[hk[j]]; made.append(c)
    return made


def handover(G, held):
    """where a thing is on every frame. G: where the hand would have it. held may say
    pick=dict(t, pos, rot): it lies there until fraction t of the shot, then it is in the hand
    drop=dict(t, pos, rot, lasts, arc, spin): let go at t, flies to pos (arc metres high, spin whole turns) and stays"""
    n = len(G); out = list(G); rest = lambda q, M: Matrix.LocRotScale(Vector(q['pos']), Euler(q.get('rot', (0, 0, 0))), M.to_scale() if M.to_scale().x > 0 else Vector((1, 1, 1)))
    p, d = held.get('pick'), held.get('drop')
    if p:
        k = round(p['t'] * (n - 1))
        for i in range(k): out[i] = rest(p, G[k])
        m = max(1, round(p.get('lasts', .12) * (n - 1))); A = rest(p, G[k])   # up into the fist, not all at once
        for i in range(k, min(n, k + m)): u = (i - k) / m; out[i] = Matrix.LocRotScale(A.translation.lerp(G[i].translation, u), A.to_quaternion().slerp(G[i].to_quaternion(), u), G[i].to_scale())
    if d:
        k = round(d['t'] * (n - 1)); m = max(1, round(d.get('lasts', .25) * (n - 1))); A = out[k]; B = rest(d, A); a, b = A.translation.copy(), B.translation.copy(); qa, qb = A.to_quaternion(), B.to_quaternion()
        for i in range(k + 1, n):
            u = min(1.0, (i - k) / m); pos = a.lerp(b, u) + Vector((0, 0, d.get('arc', 0) * 4 * u * (1 - u) - (0 if d.get('arc') else (a.z - b.z) * (u * u - u))))
            out[i] = Matrix.LocRotScale(pos, qa.slerp(qb, u) @ Euler((0, 0, math.tau * d.get('spin', 0) * u)).to_quaternion() if u < 1 else qb, B.to_scale())
    return out


KINDS = {f.__name__: f for f in (paper, lab_dish, mould_dish, bedpan, juice, sponge, axe, lantern, newspaper, top_hat, cane, hammer, wrench, letter, rope_end, suitcase, bucket, flask, ice_pop, phone, pen)}
UPRIGHT = {'paper', 'juice', 'bedpan', 'lantern', 'cane', 'suitcase', 'bucket', 'flask', 'ice_pop', 'phone', 'top_hat', 'newspaper', 'letter', 'rope_end'}   # hang or stand by gravity: `deg` is measured from vertical


def grip(hs, inv, b, held, scale=1.0, dr=1, H=None):
    """(which hands hold it, where the prop goes). hs: world centres of the drawn hands. H: where each hand was sent, {R: (x, y), L: ...} on the card plane; without it held['shaft'] says so"""
    fw = Vector((math.sin(b), -math.cos(b), 0)); rt = Vector((math.cos(b), math.sin(b), 0)); a = math.radians(held.get('deg', 0)); near = lambda q: min(range(len(hs)), key=lambda i: ((inv @ hs[i]).x - q[0]) ** 2 + ((inv @ hs[i]).z - q[1]) ** 2); at = H or {h: (q[0] * dr, q[1]) for h, q in (held.get('shaft') or {}).items()}
    if held.get('shaft'):   # both fists on it: the shaft runs through the two hands as drawn, not through an angle somebody typed
        G = [near(at[h]) for h in 'RL' if h in at]; v = hs[G[0]] - hs[G[-1]]
        if G[0] != G[-1] and v.length > .06: a = math.atan2(-v.z, v.dot(rt) * dr)
        G = list(dict.fromkeys(G))
    elif held.get('at') and not H: G = [min(range(len(hs)), key=lambda i: (hs[i] - Vector(held['at'])).length)]
    elif H and len(H) == 1: G = [near(next(iter(H.values())))]
    elif H and held.get('hand') in H: G = [near(H[held['hand']])]   # two hands sent two places: the one this thing was given to
    else: G = [(max if held.get('hand', 'R') == 'R' else min)(range(len(hs)), key=lambda i: (inv @ hs[i]).x * dr)]   # R = the hand on the side the person faces
    k = scale * held.get('size', 1.0); return G, Matrix.Translation(hs[G[0]] + fw * .03) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(a * dr, 4, 'Y') @ Matrix.Rotation(math.radians(held.get('tip', 0)), 4, 'X') @ Matrix.Diagonal((k * dr, k, k, 1)), Matrix.Translation(fw * (.03 + .035 * k))


def attach(cast, cid, held, cam, scale=1.0, dr=1):
    """put the prop's grip on the hand. deg turns it in the picture plane (0 = along the forward direction, negative = up for a +X facing person)."""
    root = cast.live[cid][0]; hs = [o for o in cast.live[cid] if str(o.get('pk', '')).startswith('hand')]
    if not hs: raise ValueError(f'{cid} has no hand card to hold {held["kind"]}')
    b = math.atan2(cam[0] - root.location.x, -(cam[1] - root.location.y)); G, M, front = grip([o.matrix_world.translation.copy() for o in hs], root.matrix_world.inverted(), b, held, scale, dr)
    R = Rig(f'KCP_{cid}_{held["kind"]}'); KINDS[held['kind']](R); R.root.matrix_world = M; R.root['grip'] = tuple(hs[G[0]].matrix_world.translation); R.root['held_by'] = cid
    bpy.context.view_layer.update()
    fk = [o for o in cast.live[cid] if str(o.get('pk', '')).startswith('fingers')]; done = set()
    for o in (hs[i] for i in G):   # the hand closes round it: its fingers come in front; a ball hand is drawn again in front
        if fk:
            for q in fk:
                if q not in done and (q.matrix_world.translation - o.matrix_world.translation).length < .03: q.matrix_world = front @ q.matrix_world; done.add(q)
            continue
        f = o.copy(); f.parent = None; f.matrix_world = front @ o.matrix_world; f['pk'] = 'fist'; bpy.context.scene.collection.objects.link(f); cast.live[cid].append(f)
    cast.live[cid] += [R.root] + R.parts; return R.root
