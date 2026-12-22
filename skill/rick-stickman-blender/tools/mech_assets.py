"""mech_assets: machines with working states (a machine that can only stand still cannot tell a story).
   hoist         open-platform goods hoist: timber guide posts with iron ratchet teeth, crown beam with sheaves, platform with deck boards, uprights and crosshead, a leaf ("wagon") spring as the safety catch, rope to a hand winch.
                 states: p = platform height, rope 'taut' | 'cut' | 'frayed', safety True / False; the spring is bowed and clear of the teeth while the rope pulls, flat and in the teeth when it does not
   leaf_spring   the spring alone (bench prop)      winch   hand winch       lift_modern   steel lift with glass doors, `open` 0..1, floor display
   Fronts face -Y, origin on the ground at the centre."""
import bpy, math, random
import sbl, materials_lib as ml, assets_lib as al
from rail_assets import Rig
from env_assets import _bar, mesh
_m = lambda k, c=None, r='', **o: ml.get(k, c, region=r, **o); rad = math.radians
HOIST = dict(rail_x=1.18, h=8.4, deck=(1.86, 1.7), head=2.35, pitch=.17, side_x=2.0, stage_z=5.3)


def _spring(R, x0, x1, z, bow, y=0.0, leaves=5):
    """laminated leaf spring: each leaf one continuous arched strip, shorter below, centre clamp. bow = rise of the middle over the ends"""
    st = _m('metal', '#8494a2', 'spring', rough=.32); dk = _m('metal', '#566370', 'spring2', rough=.4); L = (x1 - x0) / 2; cx = (x0 + x1) / 2; n = 28
    for k in range(leaves):
        l = L * (1 - .17 * k); P = [(-l + 2 * l * i / n) for i in range(n + 1)]; Z = [z + bow * (1 - (p / L) ** 2) - .034 * k for p in P]; V = [(cx + p, y + s * .055, q + t) for p, q in zip(P, Z) for s, t in ((-1, -.013), (1, -.013), (1, .013), (-1, .013))]
        F = [tuple(4 * i + a for a in q[:2]) + tuple(4 * i + 4 + a for a in q[2:]) for i in range(n) for q in ((0, 1, 1, 0), (1, 2, 2, 1), (2, 3, 3, 2), (3, 0, 0, 3))]; mesh(R, V, F + [(3, 2, 1, 0), tuple(4 * n + a for a in (0, 1, 2, 3))], (st, dk)[k % 2])
    R.box((.14, .15, .034 * leaves + .07), (cx, y, z + bow - .017 * leaves + .012), _m('metal', '#3a4148', 'clamp'), bevel=.012); R.cyl(.03, .17, (cx, y, z + bow + .0), _m('metal', '#c79a3e', 'brass'), 'y', seg=14); return (cx, y, z + bow + .04)


def _rope(R, a, b, r=.026):
    """three-strand laid rope as one mesh: the section is a rounded trefoil that turns along the length"""
    from mathutils import Vector
    A, B = Vector(a), Vector(b); d = B - A; L = d.length; u = d.normalized(); s = u.cross(Vector((0, 1, 0)) if abs(u.y) < .9 else Vector((1, 0, 0))).normalized(); t = u.cross(s); n = max(2, int(L / .028)); q = 12; V, F = [], []
    for i in range(n + 1):
        for k in range(q): w = math.tau * k / q; e = r * (1 + .24 * math.cos(3 * w)); h = w + i * .028 * L / (L or 1) * 17; V.append(tuple(A + d * (i / n) + s * (e * math.cos(h)) + t * (e * math.sin(h))))
    F = [(i * q + k, i * q + (k + 1) % q, (i + 1) * q + (k + 1) % q, (i + 1) * q + k) for i in range(n) for k in range(q)]; mesh(R, V, F, _m('fabric', '#c9a366', 'rope', tex=False))


def _fray(R, p, up=1, r=.02): rnd = random.Random(4); [_bar(R, p, (p[0] + rnd.uniform(-.09, .09), p[1] + rnd.uniform(-.05, .05), p[2] + up * rnd.uniform(.07, .17)), .006, _m('fabric', '#e2c48c', 'fray'), 5) for _ in range(14)]


def winch(R, x, y, z=0.0):
    ir = _m('painted_metal', '#2f4f46', 'winch'); [mesh(R, [(x - .35, y + s * .32 - .03, z), (x + .35, y + s * .32 - .03, z), (x, y + s * .32 - .03, z + .8), (x - .35, y + s * .32 + .03, z), (x + .35, y + s * .32 + .03, z), (x, y + s * .32 + .03, z + .8)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], ir) for s in (-1, 1)]
    R.cyl(.15, .56, (x, y, z + .6), _m('fabric', '#cfae72', 'rope'), 'y', seg=24); [R.cyl(.24, .03, (x, y + s * .27, z + .6), ir, 'y', seg=28) for s in (-1, 1)]; R.cyl(.3, .05, (x, y - .4, z + .6), _m('metal', '#6d757c', 'gear'), 'y', seg=28)
    for k in range(20): a = k * math.tau / 20; R.box((.05, .05, .05), (x + .31 * math.cos(a), y - .4, z + .6 + .31 * math.sin(a)), _m('metal', '#6d757c', 'gear'), rot=(0, -a, 0))
    _bar(R, (x, y - .45, z + .6), (x + .2, y - .5, z + .92), .02, ir); _bar(R, (x + .2, y - .45, z + .92), (x + .2, y - .68, z + .92), .022, _m('wood', '#8a5c36', 'handle'))


def hoist(name='hoist', p=3.2, rope='taut', safety=True, staging=True, load=None, h=None, seed=1, wood='#8f6a45'):
    """see the module text. p is the deck height; a cut rope with safety=False belongs to p near 0 (the load has hit the floor)"""
    H = h or HOIST['h']; X = HOIST['rail_x']; dw, dd = HOIST['deck']; hd = HOIST['head']; R = Rig(name); tb = _m('wood', wood, 'timber'); dk = _m('planks', '#a98256', 'deck'); ir = _m('metal', '#5b646d', 'iron', rough=.38); br = _m('metal', '#c79a3e', 'brass'); sx = HOIST['side_x']; pt = HOIST['pitch']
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
    if safety: a = _spring(R, -(X - (.17 if rope == 'taut' else .05)), X - (.17 if rope == 'taut' else .05), ztop + (.0 if rope == 'taut' else .02), .24 if rope == 'taut' else .03); [R.box((.07, .12, .1), (s * (X - (.19 if rope == 'taut' else .07)), 0, ztop + .0), _m('painted_metal', '#d0442f', 'pawl'), bevel=.01) for s in (-1, 1)]
    else: a = (0, 0, ztop); R.cyl(.07, .03, (0, 0, ztop), ir, 'y', seg=18)
    cut = HOIST['stage_z'] + 1.0
    if rope == 'taut': _rope(R, a, (0, 0, H - .1)); _rope(R, (.2, 0, H + .08), (sx - .2, 0, H + .08)); _rope(R, (sx, 0, H - .1), (sx, 0, .75))
    elif rope == 'cut' and staging: _rope(R, a, (.05, 0, min(H - .1, a[2] + 1.6))) if a[2] + .4 < H else None; _rope(R, (.2, 0, H + .08), (sx - .2, 0, H + .08)); _rope(R, (sx, 0, H - .1), (sx + .05, 0, cut + .16)); _fray(R, (sx + .05, 0, cut + .16), -1); _rope(R, (sx, 0, cut - .1), (sx, 0, .75)); _fray(R, (sx, 0, cut - .1), 1)
    else: _rope(R, a, (.12, -.05, a[2] + .5)); _fray(R, (.12, -.05, a[2] + .5), 1); _rope(R, (0, 0, H - .1), (.03, 0, H - 1.5)); _fray(R, (.03, 0, H - 1.5), -1); _rope(R, (.2, 0, H + .08), (sx - .2, 0, H + .08)); _rope(R, (sx, 0, H - .1), (sx, 0, .75))
    winch(R, sx - .15, 0)
    if staging:   # the cutter's perch beside the rope
        z = HOIST['stage_z']; cx = sx + .78; [R.box((1.3 / 6 - .008, 1.2, .05), (cx - .65 + (i + .5) * 1.3 / 6, 0, z - .025), dk) for i in range(6)]; [R.box((.12, .12, z), (cx + q * .58, y * .52, z / 2), tb, bevel=.01) for q in (-1, 1) for y in (-1, 1)]; [_bar(R, (cx - .58, y * .52, a0), (cx + .58, y * .52, a0 + 1.3), .03, tb) for y in (-1, 1) for a0 in (.6, 2.2, 3.8)]
        R.box((.05, 1.2, .06), (cx + .62, 0, z + .95), br); [R.box((.05, .05, .95), (cx + .62, y, z + .48), br) for y in (-.55, 0, .55)]; [R.box((.5, .05, .06), (cx + .3, .62, .35 + i * .35), tb) for i in range(int(z / .35))]
        for i in range(6): R.box((1.3 / 6, .03, .3), (cx - .65 + (i + .5) * 1.3 / 6, -.62, z - .2), _m('fabric', '#a5302c' if i % 2 else '#efe2c4', f'skirt{i % 2}'))
    if load:
        rnd = random.Random(seed); wr = rope != 'taut' and not safety
        for i in range(load): q = [(-.45, -.3, 0), (.42, -.25, 0), (-.05, .35, 0), (-.35, .0, .62), (.4, .05, .6)][i % 5]; c = al.build('crate', s=.58); R._add(c, (q[0] + (rnd.uniform(-.7, .7) if wr else 0), q[1] - (rnd.uniform(0, 1.1) if wr else 0), p + (q[2] if not wr else .06)), (rnd.uniform(-.6, .6) if wr else 0, rnd.uniform(-.7, .7) if wr else 0, rnd.uniform(-.4, .4)))
        if wr:
            for i in range(26): R.box((rnd.uniform(.2, .8), rnd.uniform(.05, .12), .025), (rnd.gauss(0, .9), rnd.gauss(-.5, .7), rnd.uniform(.03, .3) + p), _m('planks', '#b98650', 'shard'), rot=(rnd.uniform(-.7, .7), rnd.uniform(-.6, .6), rnd.uniform(0, 3.1)))
    R.root['p'] = p; return R.root


def leaf_spring(name='leaf_spring', L=1.1):
    R = Rig(name); _spring(R, -L / 2, L / 2, .115, .17); [R.cyl(.03, .12, (s * L / 2, 0, .115), _m('metal', '#26292d', 'clamp'), 'y', seg=16) for s in (-1, 1)]; return R.root


def lift_modern(name='lift_modern', open=1.0, floor='12'):
    """lift lobby bay: stone surround, steel frame, two sliding doors, lit cabin with handrail, mirror and button panel, call button, floor display"""
    R = Rig(name); st = _m('metal', '#b9c0c6', 'steel', rough=.28); wl = _m('marble', '#d9d2c4', 'surround'); W, H, D = 1.6, 2.3, 1.6
    [R.box((1.7, .3, 3.4), (s * (W / 2 + .95), .15, 1.7), wl) for s in (-1, 1)]; R.box((W + .2, .3, 1.02), (0, .15, 2.89), wl); [R.box((.1, .36, H + .1), (s * (W / 2 + .05), .13, H / 2), st, bevel=.01) for s in (-1, 1)]; R.box((W + .2, .36, .12), (0, .13, H + .06), st, bevel=.01)
    [R.box((W / 2, .04, H), (s * (W / 4 + open * W / 2 * .94), .12, H / 2), st) for s in (-1, 1)]; pn = _m('wood', '#8a5a3a', 'cabin'); [R.box((.05, D, H + .2), (s * (W / 2 + .06), .32 + D / 2, H / 2), pn) for s in (-1, 1)]; R.box((W + .1, .05, H + .2), (0, .32 + D, H / 2), pn); R.box((W * .8, .02, 1.1), (0, .29 + D, 1.5), _m('metal', '#dfe6ea', 'mirror', rough=.04)); R.box((W, D, .03), (0, .32 + D / 2, .015), _m('stone', '#4a4d52', 'cabfloor'))
    R.box((W, D, .05), (0, .32 + D / 2, H + .1), sbl.principled('cablight', '#fff6e4', emit='#fff0d8', emit_strength=5)); [R.cyl(.02, D * .8, (s * (W / 2 - .02), .32 + D / 2, .95), st, 'y', seg=10) for s in (-1, 1)]; R.box((.02, .22, .7), (W / 2 + .02, .75, 1.25), st, bevel=.008); [R.cyl(.022, .015, (W / 2 + .0, .7 + .1 * (i % 2), 1.0 + .085 * (i // 2)), sbl.principled('btn', '#fff0c8', emit='#ffcf7a', emit_strength=2.5), 'x', seg=14) for i in range(12)]
    R.box((.12, .03, .26), (W / 2 + .4, -.01, 1.15), st, bevel=.008); [R.cyl(.026, .02, (W / 2 + .4, -.035, 1.15 + s * .055), sbl.principled('btn', '#fff0c8', emit='#ffcf7a', emit_strength=2.5), 'y', seg=14) for s in (-1, 1)]; R.box((.5, .03, .22), (0, -.02, H + .32), _m('plastic', '#101317', 'display')); t = sbl.text(name + '_f', floor, (0, -.045, H + .26), size=.15, color='#ff8a3a', rot=(math.pi / 2, 0, 0)); R._add(t, (0, -.045, H + .26), (math.pi / 2, 0, 0)); return R.root


FAMILIES = {'hoist': (hoist, (4.6, 1.8, 8.6), 'machinery industrial era:1850s'), 'leaf_spring': (leaf_spring, (1.1, .14, .35), 'machinery prop'), 'lift_modern': (lift_modern, (5.1, 2.2, 3.4), 'building interior era:modern')}
def register():
    for k, v in FAMILIES.items(): al.CATALOGUE[k] = v
    return list(FAMILIES)
