"""mech_assets: machines with working states (a machine that can only stand still cannot tell a story).
   hoist         open-platform goods hoist: timber guide posts with iron ratchet teeth, crown beam with sheaves, platform with deck boards, uprights and crosshead, a leaf ("wagon") spring as the safety catch, rope to a hand winch.
                 states: p = platform height, rope 'taut' | 'cut' | 'frayed', safety True / False; the spring is bowed and clear of the teeth while the rope pulls, flat and in the teeth when it does not
   leaf_spring   the spring alone (bench prop)      winch   hand winch       lift_modern   steel lift with glass doors, `open` 0..1, floor display
   Fronts face -Y, origin on the ground at the centre."""
import bpy, math, random
import sbl, materials_lib as ml, assets_lib as al
from rail_assets import Rig
from env_assets import _bar, mesh, tube
_m = lambda k, c=None, r='', **o: ml.get(k, c, region=r, **o); rad = math.radians
HOIST = dict(rail_x=1.18, h=8.4, deck=(1.86, 1.7), head=2.35, pitch=.17, side_x=2.0, stage_z=5.3)


def _spring(R, x0, x1, z, bow, y=0.0, leaves=5):
    """laminated leaf spring: each leaf one continuous arched strip, shorter below, centre clamp. bow = rise of the middle over the ends"""
    st = _m('metal', '#94979b', 'spring', rough=.32); dk = _m('metal', '#64635f', 'spring2', rough=.4); L = (x1 - x0) / 2; cx = (x0 + x1) / 2; n = 40
    for k in range(leaves):
        l = L * (1 - .15 * k); P = [(-l + 2 * l * i / n) for i in range(n + 1)]; Z = [z + bow * (1 - (p / L) ** 2) - .034 * k for p in P]; V = [(cx + p, y + s * .055, q + t) for p, q in zip(P, Z) for s, t in ((-1, -.013), (1, -.013), (1, .013), (-1, .013))]
        F = [tuple(4 * i + a for a in q[:2]) + tuple(4 * i + 4 + a for a in q[2:]) for i in range(n) for q in ((0, 1, 1, 0), (1, 2, 2, 1), (2, 3, 3, 2), (3, 0, 0, 3))]; mesh(R, V, F + [(3, 2, 1, 0), tuple(4 * n + a for a in (0, 1, 2, 3))], (st, dk)[k % 2])
    for s in (-1, 1): R.cyl(.032, .15, (x0 if s < 0 else x1, y, z), dk, 'y', seg=20); R.box((.05, .135, .034 * leaves * .7), (cx + s * L * .42, y, z + bow * (1 - .42 ** 2) - .034), _m('metal', '#3a4148', 'clamp'), bevel=.006)   # rolled eyes and rebound clips
    R.box((.14, .15, .034 * leaves + .07), (cx, y, z + bow - .017 * leaves + .012), _m('metal', '#3a4148', 'clamp'), bevel=.012); R.cyl(.03, .17, (cx, y, z + bow + .0), _m('metal', '#c79a3e', 'brass'), 'y', seg=14); return (cx, y, z + bow + .04)


def _rope(R, a, b, r=.026, tip=(0, 0), slack=0.0):
    """three-strand laid rope as one mesh: three round strands with sharp grooves between, turning along the length. tip: which ends are cut, those grow thin where the lay opens. slack: metres it hangs out of line when nothing pulls it"""
    from mathutils import Vector
    A, B = Vector(a), Vector(b); d = B - A; L = d.length; u = d.normalized(); s = u.cross(Vector((0, 1, 0)) if abs(u.y) < .9 else Vector((1, 0, 0))).normalized(); t = u.cross(s); n = max(2, int(L / .016)); q = 24; V, F = [], []
    for i in range(n + 1):
        f = i / n; g = min([1.0] + [.42 + .58 * min(1, x * L / .07) for x, on in ((f, tip[0]), (1 - f, tip[1])) if on])
        for k in range(q): w = math.tau * k / q; e = r * g * (.74 + .42 * abs(math.cos(1.5 * w)) ** .8); h = w + i * .016 * 21; V.append(tuple(A + d * f + Vector((1, .35, 0)) * (slack * (math.sin(math.pi * f) ** 2 + .55 * math.sin(math.tau * f) * math.sin(math.pi * f))) + s * (e * math.cos(h)) + t * (e * math.sin(h))))
    F = [(i * q + k, i * q + (k + 1) % q, (i + 1) * q + (k + 1) % q, (i + 1) * q + k) for i in range(n) for k in range(q)] + [tuple(range(q))[::-1], tuple(n * q + k for k in range(q))]; mesh(R, V, F, _m('rope', '#c9a366', 'rope'), smooth=True)


def _fray(R, p, up=1, r=.02):
    """a cut end: three strands unlay and bend away, each ends in a brush of yarns"""
    rnd = random.Random(4); rp, yn = _m('rope', '#c9a366', 'rope'), _m('rope', '#e0c48e', 'yarn'); at = lambda o, k: (p[0] + o[0], p[1] + o[1], p[2] + up * k)
    for j in range(3):
        a = j * math.tau / 3 + .5; c, s = math.cos(a), math.sin(a) * .7; h = rnd.uniform(.075, .11); E = [at((.006 * c, .006 * s), -.05), at((.014 * c, .014 * s), .02), at((.034 * c, .034 * s), h * .65), at((.058 * c, .058 * s), h)]; tube(R, E, [.011, .012, .0105, .007], rp, 10)
        for _ in range(16): b, w = a + rnd.gauss(0, .55), rnd.uniform(.02, .055); l = rnd.uniform(.03, .09); tube(R, [at((.034 * c, .034 * s), h * .6), at((.052 * c, .052 * s), h * .95), at((.055 * c + w * .5 * math.cos(b), .055 * s + w * .5 * math.sin(b)), h + l * .55), at((.055 * c + w * math.cos(b), .055 * s + w * math.sin(b)), h + l * rnd.uniform(.6, 1))], [.0024, .0022, .0018, .001], yn, 5, 4)


def winch(R, x, y, z=0.0):
    ir = _m('painted_metal', '#2f4f46', 'winch'); [mesh(R, [(x - .35, y + s * .32 - .03, z), (x + .35, y + s * .32 - .03, z), (x, y + s * .32 - .03, z + .8), (x - .35, y + s * .32 + .03, z), (x + .35, y + s * .32 + .03, z), (x, y + s * .32 + .03, z + .8)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], ir) for s in (-1, 1)]
    R.cyl(.15, .56, (x, y, z + .6), _m('fabric', '#cfae72', 'rope'), 'y', seg=24); [R.cyl(.24, .03, (x, y + s * .27, z + .6), ir, 'y', seg=28) for s in (-1, 1)]; R.cyl(.3, .05, (x, y - .4, z + .6), _m('metal', '#6d757c', 'gear'), 'y', seg=28)
    for k in range(20): a = k * math.tau / 20; R.box((.05, .05, .05), (x + .31 * math.cos(a), y - .4, z + .6 + .31 * math.sin(a)), _m('metal', '#6d757c', 'gear'), rot=(0, -a, 0))
    _bar(R, (x, y - .45, z + .6), (x + .2, y - .5, z + .92), .02, ir); _bar(R, (x + .2, y - .45, z + .92), (x + .2, y - .68, z + .92), .022, _m('wood', '#8a5c36', 'handle'))


def hoist(name='hoist', p=3.2, rope='taut', safety=True, staging=True, load=None, h=None, seed=1, wood='#8f6a45'):
    """see the module text. p is the deck height; a cut rope with safety=False belongs to p near 0 (the load has hit the floor)"""
    H = h or HOIST['h']; X = HOIST['rail_x']; dw, dd = HOIST['deck']; hd = HOIST['head']; R = Rig(name); tb = _m('wood', wood, 'timber'); dk = _m('wood', '#9a7a58', 'deck'); ir = _m('metal', '#6b6864', 'iron', rough=.38); br = _m('metal', '#c79a3e', 'brass'); sx = HOIST['side_x']; pt = HOIST['pitch']
    for s in (-1, 1):
        R.box((.2, .26, H), (s * (X + .1), 0, H / 2), tb, bevel=.012); R.box((.5, .9, .16), (s * (X + .1), 0, .08), tb, bevel=.015)
        for y in (-1, 1): _bar(R, (s * (X + .1), y * .1, 1.3), (s * (X + .1), y * .75, .1), .05, tb)
        if safety:   # ratchet: undercut iron teeth up the inner face
            R.box((.03, .13, H - .5), (s * (X - .012), 0, H / 2 + .1), ir)
            for k in range(int((H - .7) / pt)): z = .4 + k * pt; mesh(R, [(s * (X - .02), -.065, z), (s * (X - .125), -.065, z + pt * .92), (s * (X - .02), -.065, z + pt * .92), (s * (X - .02), .065, z), (s * (X - .125), .065, z + pt * .92), (s * (X - .02), .065, z + pt * .92)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)], ir)
    R.box((2 * X + 1.9, .3, .3), (.55, 0, H + .12), tb, bevel=.015); R.box((2 * X + .5, .06, .1), (0, -.17, H + .12), ir)
    for x in (0.0, sx): R.cyl(.2, .08, (x + (-.2 if x else .2), 0, H - .12), _m('metal', '#4e565e', 'sheave'), 'y', seg=28); R.cyl(.05, .3, (x + (-.2 if x else .2), 0, H - .12), br, 'y', seg=14); [R.box((.07, .02, .36), (x + (-.2 if x else .2), t * .1, H - .1), ir) for t in (-1, 1)]
    # platform
    n = 9; [R.box((dw / n - .008, dd, .05), (-dw / 2 + (i + .5) * dw / n, 0, p - .025), dk, bevel=.004) for i in range(n)]; [R.box((dw, .12, .14), (0, y, p - .12), tb, bevel=.01) for y in (-dd / 2 + .06, 0, dd / 2 - .06)]; R.box((dw + .02, .03, .2), (0, -dd / 2 - .01, p - .1), _m('painted_metal', '#a5382c', 'fascia'), bevel=.006)
    for s in (-1, 1): R.box((.11, .14, hd), (s * (dw / 2 - .05), 0, p + hd / 2), tb, bevel=.01); [_bar(R, (s * (dw / 2 - .05), y * .06, p + 1.0), (s * (dw / 2 - .05), y * (dd / 2 - .1), p), .025, ir) for y in (-1, 1)]; [R.box((.1, .1, .16), (s * (X - .2), 0, p + z), br, bevel=.01) for z in (.12, hd - .5)]
    R.box((dw, .16, .18), (0, 0, p + hd), tb, bevel=.012); ztop = p + hd + .16
    if safety:   # taut: bowed, catches clear of the teeth. Cut: flat, each catch sits on the top face of the tooth below it
        on = rope != 'taut'; zc = ztop + (.02 if on else 0); xe = X - (.105 if on else .19)
        if on: zc = .4 + pt * .92 + math.floor((zc - .4 - pt * .92) / pt) * pt + .034   # the tooth it landed on
        a = _spring(R, -xe, xe, zc, .03 if on else .24)
        for s in (-1, 1): R.box((.085, .12, .062), (s * (xe + (.035 if on else 0)), 0, zc), _m('painted_metal', '#c8452f', 'pawl'), bevel=.008)
    else: a = (0, 0, ztop); R.cyl(.07, .03, (0, 0, ztop), ir, 'y', seg=18)
    cut = HOIST['stage_z'] + 1.0
    if rope == 'taut': _rope(R, a, (0, 0, H + .05)); _rope(R, (.2, 0, H + .08), (sx - .2, 0, H + .08)); _rope(R, (sx, 0, H + .05), (sx, 0, .75))
    elif rope == 'cut' and staging: _rope(R, a, (.05, 0, min(H + .05, a[2] + 1.6)), slack=.13) if a[2] + .4 < H else None; _rope(R, (.2, 0, H + .08), (sx - .2, 0, H + .08)); _rope(R, (sx, 0, H + .05), (sx + .05, 0, cut + .16), tip=(0, 1)); _fray(R, (sx + .05, 0, cut + .16), -1); _rope(R, (sx, 0, cut - .1), (sx, 0, .75), tip=(1, 0)); _fray(R, (sx, 0, cut - .1), 1)
    else: _rope(R, a, (.12, -.05, a[2] + .5), tip=(0, 1)); _fray(R, (.12, -.05, a[2] + .5), 1); _rope(R, (0, 0, H + .05), (.03, 0, H - 1.5), tip=(0, 1)); _fray(R, (.03, 0, H - 1.5), -1); _rope(R, (.2, 0, H + .08), (sx - .2, 0, H + .08)); _rope(R, (sx, 0, H + .05), (sx, 0, .75))
    winch(R, sx - .15, 0)
    if staging:   # the cutter's perch beside the rope
        z = HOIST['stage_z']; cx = sx + .78; [R.box((1.3 / 6 - .008, 1.2, .05), (cx - .65 + (i + .5) * 1.3 / 6, 0, z - .025), dk) for i in range(6)]; [R.box((.12, .12, z), (cx + q * .58, y * .52, z / 2), tb, bevel=.01) for q in (-1, 1) for y in (-1, 1)]; [_bar(R, (cx - .58, y * .52, a0), (cx + .58, y * .52, a0 + 1.3), .03, tb) for y in (-1, 1) for a0 in (.6, 2.2, 3.8)]
        R.box((.05, 1.2, .06), (cx + .62, 0, z + .95), br); [R.box((.05, .05, .95), (cx + .62, y, z + .48), br) for y in (-.55, 0, .55)]; [R.box((.5, .05, .06), (cx + .3, .62, .35 + i * .35), tb) for i in range(int(z / .35))]
        for i in range(6): R.box((1.3 / 6, .03, .3), (cx - .65 + (i + .5) * 1.3 / 6, -.62, z - .2), _m('fabric', '#a5302c' if i % 2 else '#efe2c4', f'skirt{i % 2}'))
    if load:
        rnd = random.Random(seed); wr = rope != 'taut' and not safety and p < 1   # a wreck only once it has hit the floor
        for i in range(load): q = [(-.45, -.3, 0), (.42, -.25, 0), (-.05, .35, 0), (-.35, .0, .62), (.4, .05, .6)][i % 5]; c = al.build('crate', s=.58); R._add(c, (q[0] + (rnd.uniform(-.7, .7) if wr else 0), q[1] - (rnd.uniform(0, 1.1) if wr else 0), p + (q[2] if not wr else .06)), (rnd.uniform(-.6, .6) if wr else 0, rnd.uniform(-.7, .7) if wr else 0, rnd.uniform(-.4, .4)))
        if not safety:   # loose boards: a flat pile on the deck, thrown about by the crash. The same boards in both states, so they fly instead of appearing
            q = random.Random(seed + 1)
            for i in range(26): size = (q.uniform(.2, .8), q.uniform(.05, .12), .025); far = (q.gauss(0, .9), q.gauss(-.5, .7), q.uniform(.03, .3) + p); turn = (q.uniform(-.7, .7), q.uniform(-.6, .6), q.uniform(0, 3.1)); R.box(size, far if wr else (0, -.5 + i % 6 * .13, p + .02 + i // 6 * .027), _m('planks', '#b98650', 'shard'), rot=turn if wr else (0, 0, 0))
    R.root['p'] = p; return R.root


def leaf_spring(name='leaf_spring', L=1.1):
    R = Rig(name); _spring(R, -L / 2, L / 2, .115, .17); [R.cyl(.03, .12, (s * L / 2, 0, .115), _m('metal', '#26292d', 'clamp'), 'y', seg=16) for s in (-1, 1)]; return R.root


def lift_modern(name='lift_modern', open=1.0, floor='12'):
    """lift lobby bay: stone slabs with shadow joints, deep steel frame, two sliding doors with pressed panels, wood-panelled lit cabin with rails and button panel, call button, floor display, brass direction lamps"""
    R = Rig(name); st = _m('metal', '#c3c9ce', 'steel', rough=.3); dk = _m('metal', '#6d757c', 'steel2', rough=.36); wl = _m('marble', '#cfc3ae', 'surround'); jn = _m('stone', '#5c564c', 'joint'); br = _m('metal', '#c79a3e', 'brass'); W, H, D = 1.6, 2.3, 1.6
    glow = lambda n, c, e, k: sbl.principled(n, c, emit=e, emit_strength=k)
    for s in (-1, 1):
        R.box((1.68, .24, 3.4), (s * (W / 2 + .95), .19, 1.7), jn)
        for i in range(2):
            for j in range(4): R.box((.825, .05, .835), (s * (W / 2 + .115 + .4175 + i * .84), .045, .4225 + j * .85), wl, bevel=.006)   # slabs on a dark backing: real joints
        R.box((.13, .4, H + .1), (s * (W / 2 + .065), .1, H / 2 + .05), st, bevel=.012); R.box((.02, .1, H), (s * (W / 2 + .005), .06, H / 2), dk)
    R.box((W + .22, .24, 1.0), (0, .19, 2.9), jn); [R.box((.9, .05, .92), (s * .455, .045, 2.93), wl, bevel=.006) for s in (-1, 1)]; R.box((W + .26, .4, .13), (0, .1, H + .165), st, bevel=.012); R.box((W + .2, .3, .012), (0, .1, .008), dk)
    for s in (-1, 1):   # doors: brushed steel, one pressed panel, edge strip
        x = s * (W / 4 + open * W / 2 * .94); R.box((W / 2, .04, H), (x, .12, H / 2), st, bevel=.004); R.box((W / 2 - .2, .012, H - .36), (x, .098, H / 2), dk, bevel=.005); R.box((W / 2 - .24, .014, H - .4), (x, .096, H / 2), st, bevel=.006); R.box((.018, .05, H), (x - s * (W / 4 - .009), .118, H / 2), dk)
    pn = _m('wood', '#9a6a42', 'cabin'); yb = .32 + D; R.box((W + .1, .05, H + .2), (0, yb, H / 2), dk)
    for i in range(3):
        for z, h in ((.48, .84), (1.6, 1.3)): R.box((W / 3 - .02, .03, h), ((i - 1) * W / 3, yb - .035, z), pn, bevel=.006)
    for s in (-1, 1):
        R.box((.05, D, H + .2), (s * (W / 2 + .06), .32 + D / 2, H / 2), dk)
        for i in range(3):
            for z, h in ((.48, .84), (1.6, 1.3)): R.box((.03, D / 3 - .02, h), (s * (W / 2 + .02), .32 + (i + .5) * D / 3, z), pn, bevel=.006)
        R.cyl(.019, D * .86, (s * (W / 2 - .05), .32 + D / 2, .97), st, 'y', seg=16); [R.cyl(.012, .07, (s * (W / 2 - .02), .32 + D * q, .97), st, 'x', seg=10) for q in (.2, .8)]
    R.cyl(.019, W * .84, (0, yb - .09, .97), st, 'x', seg=16); [R.cyl(.012, .07, (q, yb - .055, .97), st, 'y', seg=10) for q in (-.5, 0, .5)]; R.box((W, .02, .09), (0, yb - .055, .05), st)
    R.box((W, D, .03), (0, .32 + D / 2, .015), _m('floor_tile', '#8a8276', 'cabfloor')); R.box((W, D, .05), (0, .32 + D / 2, H + .1), st); [R.box((W * .82, .16, .02), (0, .32 + D * q, H + .07), glow('cablight', '#fff6e4', '#fff0d8', 7)) for q in (.22, .5, .78)]
    R.box((.02, .22, .7), (W / 2 - .005, .75, 1.25), st, bevel=.008); [R.cyl(.022, .015, (W / 2 - .018, .7 + .1 * (i % 2), 1.0 + .085 * (i // 2)), glow('btn', '#fff0c8', '#ffcf7a', 2.5), 'x', seg=14) for i in range(12)]
    R.box((.13, .03, .3), (W / 2 + .42, .005, 1.15), br, bevel=.01); [(R.cyl(.03, .02, (W / 2 + .42, -.012, 1.15 + s * .062), dk, 'y', seg=20), R.cyl(.021, .024, (W / 2 + .42, -.014, 1.15 + s * .062), glow('btn', '#fff0c8', '#ffcf7a', 2.5), 'y', seg=18)) for s in (-1, 1)]
    R.box((.56, .05, .26), (0, .0, H + .42), br, bevel=.012); R.box((.5, .03, .2), (0, -.018, H + .42), _m('plastic', '#101317', 'display', rough=.12)); t = sbl.text(name + '_f', floor, (0, -.036, H + .36), size=.15, color='#ff8a3a', rot=(math.pi / 2, 0, 0)); R._add(t, (0, -.036, H + .42), (math.pi / 2, 0, 0)); return R.root


FAMILIES = {'hoist': (hoist, (4.6, 1.8, 8.6), 'machinery industrial era:1850s'), 'leaf_spring': (leaf_spring, (1.1, .14, .35), 'machinery prop'), 'lift_modern': (lift_modern, (5.1, 2.2, 3.4), 'building interior era:modern')}
def register():
    for k, v in FAMILIES.items(): al.CATALOGUE[k] = v
    return list(FAMILIES)
