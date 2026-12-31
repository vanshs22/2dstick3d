"""env_assets: structures and props the environment builders need, each built from its real parts (frame, cover, fixings), registered in assets_lib.CATALOGUE.
   church shop_modern cabin barn windpump lighthouse palm parasol towel rowboat hay_bale luggage bench_lab flasks petri_dish soda_glass germ_wall bed blackboard shavings
   Fronts face -Y, origin on the ground at the centre."""
import bpy, bmesh, math, random
from mathutils import Vector
import sbl, materials_lib as ml, assets_lib as al, dishes, sets_1928
from rail_assets import Rig
_m = lambda kind, color=None, region='', **o: ml.get(kind, color, region=region, **o); rad = math.radians; _w = al._window


def mesh(R, verts, faces, mat, smooth=False):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); me.materials.append(mat); [setattr(p, 'use_smooth', smooth) for p in me.polygons]; o = bpy.data.objects.new('m', me); sbl.link(o); return R._add(o, (0, 0, 0), (0, 0, 0))


def gable(R, w, d, z, rise, roof, wall, over=.35, th=.12):
    """pitched roof with gable walls, ridge along Y: two covered slopes with thickness, bargeboards, ridge cap"""
    a = math.atan2(rise, w / 2); L = math.hypot(w / 2, rise) + over
    mesh(R, [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (0, -d / 2, z + rise), (-w / 2, d / 2, z), (w / 2, d / 2, z), (0, d / 2, z + rise)], [(0, 1, 2), (4, 3, 5)], wall)
    for s in (-1, 1):
        cx = s * (w / 4 + over / 2 * math.cos(a)); cz = z + rise / 2 - over / 2 * math.sin(a) + th / 2; R.box((L, d + 2 * over, th), (cx, 0, cz), roof, rot=(0, s * a, 0))
        for y in (-1, 1): R.box((L, .07, .24), (cx, y * (d / 2 + over), cz - .04), _m('wood', '#efe6d2', 'barge'), rot=(0, s * a, 0))
    R.box((.3, d + 2 * over, .1), (0, 0, z + rise + th), roof, bevel=.03)


def church(name='church', seed=1):
    R = Rig(name); st = _m('stone_block', '#b5a88c', 'wall'); sl = _m('slate', '#59606c', 'roof'); tr = _m('stone', '#d9cfb8', 'trim'); gl = _m('ceramic', '#26384e', 'window')
    R.box((9, 16, 7), (0, 5, 3.5), st); R2 = Rig(name + '_roof'); gable(R2, 9, 16, 7, 5, sl, st); R2.root.parent = R.root; R2.root.location = (0, 5, 0)
    R.box((5, 5, 15), (0, -4.5, 7.5), st); [R.box((5.4, 5.4, .3), (0, -4.5, z), tr, bevel=.04) for z in (5, 10, 15)]
    R.cyl(3.4, 10, (0, -4.5, 20.1), sl, 'z', r2=.03, seg=4).rotation_euler = (0, 0, rad(45)); R.cyl(.04, 1.6, (0, -4.5, 25.6), _m('metal', '#c79a3e', 'gilt'), 'z', seg=8); R.box((.7, .05, .07), (0, -4.5, 25.9), _m('metal', '#c79a3e', 'gilt'))
    R.box((1.9, .3, 3.1), (0, -7.05, 1.55), _m('planks', '#4a2e1c', 'door')); R.cyl(.95, .3, (0, -7.05, 3.1), _m('planks', '#4a2e1c', 'door'), 'y', seg=24); R.cyl(1.15, .2, (0, -7.0, 3.1), tr, 'y', seg=24)
    R.cyl(1.0, .16, (0, -7.06, 12.4), _m('ceramic', '#f3ecd8', 'clock'), 'y', seg=32); R.cyl(1.12, .1, (0, -7.04, 12.4), _m('metal', '#c79a3e', 'gilt'), 'y', seg=32); R.box((.06, .05, .75), (0, -7.17, 12.75), _m('metal', '#1a1a1c', 'hand')); R.box((.5, .05, .06), (.22, -7.17, 12.4), _m('metal', '#1a1a1c', 'hand'))
    for s in (-1, 1):
        for y in (1, 5, 9): R.box((.12, 1.2, 2.6), (s * 4.5, y, 3.6), gl); R.cyl(.6, .12, (s * 4.5, y, 4.9), gl, 'x', seg=20); R.box((.5, .5, 5.4), (s * 4.7, y + 2, 2.7), st)
    R.box((1.0, .12, 2.0), (0, -7.03, 7.4), gl); return R.root


def _front(R, w, yf, h, trim, seed, night=False):
    """glazed shop front with something behind the glass: display deck, stock on two shelves, lit back wall, door recess. h = height of the opening"""
    rnd = random.Random(seed); x0, x1 = -w / 2 + .35, w / 2 - 1.55; cx = (x0 + x1) / 2; ww = x1 - x0; deck = _m('wood', '#7a5434', 'deck'); back = sbl.principled(f'shopback{seed % 5}', ('#c9a468', '#b98a5a', '#c2b083', '#b39a78', '#c78f56')[seed % 5], rough=.9, emit='#ffcf8a', emit_strength=.35)
    R.box((w - .5, .04, h), (0, yf + 1.15, .2 + h / 2), back); R.box((ww, 1.1, .5), (cx, yf + .6, .25), deck); R.box((w - .4, 1.2, .05), (0, yf + .55, h + .12), deck)
    for z in (1.3, 2.0): R.box((ww * .92, .3, .04), (cx, yf + .95, z), deck)
    pal = ['#b3402f', '#e0b04a', '#3f7a6a', '#efe3c8', '#3a5a8a', '#c9713a', '#8a4a6a', '#6f8f4a']
    for z, dy, hs in ((.5, .35, .42), (.5, .75, .5), (1.32, .95, .4), (2.02, .95, .36)):
        x = x0 + .2
        while x < x1 - .2:
            s = rnd.uniform(.14, .3); hh = hs * rnd.uniform(.5, 1); m = _m(rnd.choice(('plastic', 'ceramic', 'fabric', 'wood')), rnd.choice(pal), 'stock')
            if rnd.random() < .5: R.cyl(s / 2, hh, (x, yf + dy, z + .02 + hh / 2), m, 'z', r2=s / 2 * rnd.choice((1, .6)), seg=12)
            else: R.box((s, s * .8, hh), (x, yf + dy, z + .02 + hh / 2), m, bevel=.012)
            x += s + rnd.uniform(.04, .16)
    g = _m('glass', None, 'glass'); R.box((ww, .02, h - .55), (cx, yf + .03, .55 + (h - .55) / 2), g); R.box((ww + .1, .16, .55), (cx, yf + .02, .275), trim, bevel=.01); R.box((ww * .94, .03, .3), (cx, yf - .07, .29), _m('wood', '#e8d9b4', 'panel'), bevel=.008)
    for u in (0, 1 / 3, 2 / 3, 1): R.box((.07, .12, h - .5), (x0 + ww * u, yf + .02, .5 + (h - .5) / 2), trim, bevel=.008)
    R.box((ww, .1, .06), (cx, yf + .02, h - .5), trim)
    dx = w / 2 - .85; R.box((.95, .06, h - .25), (dx, yf + .5, (h - .25) / 2), trim, bevel=.01); R.box((.66, .08, 1.15), (dx, yf + .49, 1.5), g); R.sph(.045, (dx - .36, yf + .42, 1.02), _m('metal', '#c79a3e', 'knob')); R.box((1.1, .5, .12), (dx, yf + .22, .06), _m('stone', '#b8ad98', 'step'))


def _awning(R, w, yf, z, col, depth=1.25):
    n = max(6, int(w / .55)); a = _m('fabric', col, 'awning'); b = _m('fabric', '#f1e8d2', 'awning2'); q = rad(24); L = depth / math.cos(q)
    for i in range(n): m = a if i % 2 == 0 else b; x = -w / 2 + (i + .5) * w / n; R.box((w / n, L, .03), (x, yf - depth / 2, z - math.tan(q) * depth / 2), m, rot=(q, 0, 0)); R.box((w / n, .02, .2), (x, yf - depth, z - math.tan(q) * depth - .09), m)
    for s in (-1, 1): R.box((.025, L, .025), (s * w * .49, yf - depth / 2, z - math.tan(q) * depth / 2 - .3), _m('metal', '#26282a', 'arm'), rot=(rad(8), 0, 0))


def shop_modern(name='shop_modern', w=7.9, d=8.0, floors=4, wall_col='#c9b79a', fascia='#2f6f73', sign='CAFE', awning='#c0563c', seed=1):
    """shop unit under flats: glazed front with stock, painted fascia, awning, balconies with railings and plants, big windows, parapet"""
    R = Rig(name); fh = 3.4; H = fh + 3.0 * (floors - 1); wm = _m('brick' if seed % 3 == 1 or wall_col in ('#8f4a38', '#b06a4a') else 'plaster', wall_col, 'wall'); fr = _m('painted_metal', '#2a2e33', 'frame'); fa = _m('painted_metal', fascia, 'fascia'); yf = -d / 2; st = _m('concrete', '#d2ccc0', 'trim')
    R.box((w, d, H - fh), (0, 0, fh + (H - fh) / 2), wm); R.box((w, d - 1.3, fh), (0, .65, fh / 2), wm); [R.box((.3, 1.4, fh), (s * (w / 2 - .15), yf + .65, fh / 2), wm) for s in (-1, 1)]; _front(R, w, yf, 2.7, fa, seed)
    R.box((w, .22, .62), (0, yf - .05, 3.05), fa, bevel=.02); t = sbl.text(f'{name}_s', sign, (0, yf - .18, 2.94), size=.36, color='#fbf3df', rot=(math.pi / 2, 0, 0)); R._add(t, (0, yf - .18, 2.94), (math.pi / 2, 0, 0)); awning and _awning(R, w * .62, yf - .1, 2.72, awning)
    g = _m('metal', '#5f7688', 'pane', rough=.1, tex=False)
    for f in range(1, floors):
        z = fh + 3.0 * (f - 1)
        for k, wx in enumerate((-w * .3, 0, w * .3)):
            if k == 1 and (seed + f) % 2 == 0:
                R.box((1.7, .06, 2.3), (wx, yf - .02, z + 1.3), g); [R.box((.07, .12, 2.3), (wx + q, yf - .03, z + 1.3), fr) for q in (-.85, 0, .85)]; R.box((2.3, 1.0, .12), (wx, yf - .5, z + .08), st, bevel=.02); R.box((2.3, .04, .05), (wx, yf - .98, z + 1.05), fr); [R.box((.025, .025, .95), (wx - 1.1 + i * .2, yf - .98, z + .58), fr) for i in range(12)]; R.sph((.26, .22, .28), (wx + .8, yf - .7, z + .5), _m('leaves', '#4f8a3a', 'plant')); R.cyl(.16, .3, (wx + .8, yf - .7, z + .28), _m('ceramic', '#b5603c', 'pot'), 'z', r2=.2, seg=16)
            else: _w(R, wx, yf, z + 1.5, 1.3, 1.6, fr, g, -1)
        R.box((w + .05, .1, .1), (0, yf - .03, z), st)
    R.box((w + .3, d + .2, .3), (0, 0, H + .15), st, bevel=.03); R.box((1.4, 1.4, 1.1), (w * .2, 1, H + .8), _m('corrugated', '#8f969c', 'plant')); return R.root


def cabin(name='cabin', w=6.0, d=5.0, h=2.5):
    """log cabin: stone footing, stacked logs crossing at the corners, shingle roof, porch with posts, chimney, shuttered windows"""
    R = Rig(name); lg = _m('wood', '#8a5c36', 'log'); R.box((w + .3, d + .3, .7), (0, 0, .2), _m('rock', '#8f8880', 'foot', tsize=1.8)); n = int(h / .24)
    for i in range(n):
        z = .62 + i * .24
        for s in (-1, 1): R.cyl(.135, w + .6, (0, s * d / 2, z), lg, 'x', seg=12); R.cyl(.135, d + .6, (s * w / 2, 0, z + .12), lg, 'y', seg=12)
    Q = Rig(name + '_r'); gable(Q, w + .2, d + .2, .55 + h, 2.0, _m('planks', '#5d4632', 'shingle', tsize=1.0), lg, over=.6); Q.root.parent = R.root
    R.box((1.0, .16, 2.0), (-.9, -d / 2 - .12, 1.6), _m('planks', '#6a2f22', 'door')); tr = _m('wood', '#e6d8b8', 'trim'); _w(R, 1.2, -d / 2 - .12, 1.8, 1.1, .9, tr, None and tr or _m('ceramic', '#f2c46a', 'lit'), -1, shutters=_m('planks', '#6a2f22', 'shutter')); R.box((w * .95, 1.7, .14), (0, -d / 2 - .95, .5), _m('planks', '#8a6a48', 'porch'))
    for x in (-w * .44, 0, w * .44): R.cyl(.09, 2.2, (x, -d / 2 - 1.65, 1.6), lg, 'z', seg=12)
    R.box((w + .7, 2.2, .1), (0, -d / 2 - .95, 2.86), _m('planks', '#5d4632', 'shingle'), rot=(rad(11), 0, 0)); R.box((.9, .9, 4.6), (w / 2 + .45, .5, 2.3), _m('rock', '#8a837a', 'chimney', tsize=1.6)); return R.root


def barn(name='barn', w=10.0, d=13.0, h=4.6, col='#a5382c'):
    """gambrel barn: board walls, white trim, X-braced double doors, hay door with hoist beam, metal roof, cupola"""
    R = Rig(name); wl = _m('painted_wood', col, 'boards'); wh = _m('wood', '#f0e8d6', 'trim'); rf = _m('corrugated', '#7d868d', 'roof'); R.box((w, d, h), (0, 0, h / 2), wl); prof = [(-w / 2, h), (-w * .33, h + 2.7), (0, h + 4.0), (w * .33, h + 2.7), (w / 2, h)]
    for y in (-d / 2, d / 2): mesh(R, [(x, y, z) for x, z in prof], [tuple(range(5)) if y < 0 else tuple(reversed(range(5)))], wl)
    for (ax, az), (bx, bz) in zip(prof, prof[1:]):
        L = math.hypot(bx - ax, bz - az); a = math.atan2(bz - az, bx - ax); R.box((L + .3, d + 1.0, .12), ((ax + bx) / 2, 0, (az + bz) / 2 + .08), rf, rot=(0, -a, 0)); R.box((L + .3, .1, .26), ((ax + bx) / 2, -d / 2 - .5, (az + bz) / 2 + .02), wh, rot=(0, -a, 0))
    yf = -d / 2 - .06
    for s in (-1, 1): R.box((1.75, .1, 3.3), (s * .9, yf, 1.65), wl, bevel=.01); [R.box((1.75, .08, .16), (s * .9, yf - .07, z), wh) for z in (.1, 1.65, 3.2)]; [R.box((.16, .08, 3.3), (s * .9 + q, yf - .07, 1.65), wh) for q in (-.8, .8)]; [R.box((.13, .07, 2.15), (s * .9, yf - .06, z), wh, rot=(0, rad(47) * q, 0)) for z, q in ((.88, 1), (2.42, -1))]; R.box((.2, .12, h), (s * (w / 2 - .05), yf + .02, h / 2), wh); _w(R, s * 3.4, -d / 2, 2.0, 1.0, 1.0, wh, _m('metal', '#5f7688', 'pane', rough=.1, tex=False), -1)
    R.box((1.6, .1, 1.5), (0, yf, h + 1.5), _m('planks', '#3a2418', 'loft')); [R.box((.14, .12, 1.6), (q, yf - .04, h + 1.5), wh) for q in (-.8, .8)]; R.box((1.8, .12, .14), (0, yf - .04, h + 2.3), wh); R.box((.16, 1.6, .18), (0, yf - .6, h + 3.0), _m('wood', '#4a3020', 'hoist')); R.cyl(.02, 1.2, (0, yf - 1.2, h + 2.4), _m('fabric', '#c9b07a', 'rope'), 'z', seg=6)
    R.box((1.4, 1.4, 1.2), (0, 0, h + 4.5), wh); R.cyl(1.25, .9, (0, 0, h + 5.5), rf, 'z', r2=.02, seg=4).rotation_euler = (0, 0, rad(45)); return R.root


def windpump(name='windpump', h=9.0):
    R = Rig(name); st = _m('metal', '#8f979c', 'steel')
    for sx in (-1, 1):
        for sy in (-1, 1): a = Vector((sx * 1.2, sy * 1.2, 0)); b = Vector((sx * .2, sy * .2, h)); _bar(R, a, b, .05, st)
    for i in range(6):
        t = i / 6; q = 1.2 - 1.0 * t; q2 = 1.2 - 1.0 * (t + 1 / 6)
        for s in (-1, 1): _bar(R, (-q, s * q, h * t), (q2, s * q2, h * (t + 1 / 6)), .02, st); _bar(R, (s * q, -q, h * t), (s * q2, q2, h * (t + 1 / 6)), .02, st); _bar(R, (-q, s * q, h * t), (q, s * q, h * t), .025, st); _bar(R, (s * q, -q, h * t), (s * q, q, h * t), .025, st)
    for k in range(18): a = k * math.tau / 18; o = R.box((.34, .03, 1.15), (math.sin(a) * 1.05, -.5, h + .3 + math.cos(a) * 1.05), st, rot=(0, a, 0)); o.rotation_euler.rotate_axis('Z', rad(24))
    R.cyl(.14, .7, (0, -.2, h + .3), st, 'y'); R.box((.03, 1.6, .06), (0, 1.0, h + .3), st); R.box((.03, 1.1, .8), (0, 2.1, h + .4), _m('painted_metal', '#a63a30', 'tail')); return R.root


def tube(R, P, r, mat, seg=12, steps=6):
    """one smooth round stick through the points P (Catmull-Rom), radius r (number or one per point): hafts, strands, handles, stems"""
    from mathutils import Vector
    P = [Vector(p) for p in P]; rr = [r] * len(P) if isinstance(r, (int, float)) else list(r); Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; C, W = [], []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for k in range(steps + (i == len(P) - 2)): t = k / steps; C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); W.append(rr[i] + (rr[i + 1] - rr[i]) * t)
    u = (C[1] - C[0]).normalized(); s = u.cross(Vector((0, 1, 0)) if abs(u.y) < .9 else Vector((1, 0, 0))).normalized(); V = []; n = len(C)
    for i, c in enumerate(C):
        u = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized(); s = (s - u * s.dot(u)).normalized(); t = u.cross(s); V += [tuple(c + (s * math.cos(math.tau * k / seg) + t * math.sin(math.tau * k / seg)) * W[i]) for k in range(seg)]
    return mesh(R, V, [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))], mat, smooth=True)


def _bar(R, a, b, r, mat, seg=8):
    a, b = Vector(a), Vector(b); d = b - a; o = sbl.cylinder('bar', r=r, h=d.length, mat=mat, seg=seg); R._add(o, (0, 0, 0), (0, 0, 0)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = (a + b) / 2; return o


def lighthouse(name='lighthouse', h=16.0):
    R = Rig(name); w = _m('plaster', '#f3eee2', 'white'); r = _m('plaster', '#b8392e', 'red')
    for i in range(6): R.cyl(2.2 - i * .16, h / 6 + .02, (0, 0, h * (i + .5) / 6), w if i % 2 else r, 'z', r2=2.2 - (i + 1) * .16, seg=36)
    R.cyl(1.9, .25, (0, 0, h + .1), _m('metal', '#2a2e33', 'deck'), 'z', seg=36); R.cyl(.95, 1.7, (0, 0, h + 1.05), sbl.principled('beacon', '#fff2c0', emit='#ffe08a', emit_strength=3), 'z', seg=20); R.cyl(1.3, 1.1, (0, 0, h + 2.4), r, 'z', r2=.05, seg=24)
    for k in range(16): a = k * math.tau / 16; R.cyl(.03, 1.0, (1.8 * math.cos(a), 1.8 * math.sin(a), h + .7), _m('metal', '#2a2e33', 'rail'), 'z', seg=6)
    R.box((9, 6, 3.2), (6.0, 1, 1.6), w); return R.root


def palm(name='palm', h=7.0, seed=1):
    """leaning ringed trunk and arching fronds with separate leaflets"""
    rnd = random.Random(seed); R = Rig(name); bk = _m('wood', '#8a6a4a', 'bark'); lf = [_m('leaves', c, f'frond{i}') for i, c in enumerate(('#3f8a3a', '#5aa045', '#76b04a'))]; lean = rnd.uniform(.5, 1.5); p = Vector((0, 0, 0)); n = 14
    for i in range(n): t = (i + 1) / n; q = Vector((lean * t * t, .15 * math.sin(t * 3), h * t)); _bar(R, p, q + (q - p) * .06, .19 - .08 * t, bk, 10); p = q
    for i in range(15):
        a = i * math.tau / 15 + rnd.uniform(-.2, .2); L = rnd.uniform(2.3, 3.1); up = rnd.uniform(.15, 1.0); V = []; F = []; m = 30   # ragged leaflets: a regular comb throws a woven pattern on the sand
        for k in range(m):
            t = k / (m - 1); c = p + Vector((math.cos(a) * L * t, math.sin(a) * L * t, up * t * 1.6 - 2.3 * t * t)); sd = Vector((-math.sin(a), math.cos(a), 0)); w = .62 * math.sin(math.pi * min(1, t * .9 + .12)); fw = Vector((math.cos(a), math.sin(a), 0))
            for s in (-1, 1): b = len(V); j = rnd.uniform(.6, 1.15); V += [c, c + fw * rnd.uniform(.06, .1), c + sd * s * w * j + fw * rnd.uniform(.12, .5) + Vector((0, 0, -rnd.uniform(.25, .75) * w)), ]; F.append((b, b + 1, b + 2) if s > 0 else (b + 1, b, b + 2))
        mesh(R, V, F, lf[i % 3])
    for k in range(4): R.sph(.15, tuple(p + Vector((math.cos(k * 1.6) * .2, math.sin(k * 1.6) * .2, -.18))), _m('wood', '#6a4528', 'nut'))
    return R.root


def parasol(name='parasol', r=1.45, h=2.3, cols=('#d8432f', '#f7efdc')):
    R = Rig(name); R.cyl(.03, h, (0, 0, h / 2), _m('wood', '#e6d2a4', 'pole'), 'z', seg=10); n = 16
    for i in range(n): a, b = i * math.tau / n, (i + 1) * math.tau / n; mid = lambda q: (r * .55 * math.cos(q), r * .55 * math.sin(q), h - .16); e = lambda q: (r * math.cos(q), r * math.sin(q), h - .5); f = lambda q: (r * math.cos(q), r * math.sin(q), h - .66); mesh(R, [(0, 0, h), mid(a), mid(b), e(a), e(b), f(a), f(b)], [(0, 1, 2), (1, 3, 4, 2), (3, 5, 6, 4)], _m('fabric', cols[i // 2 % 2], f'canvas{i // 2 % 2}'))
    R.root.rotation_euler = (0, rad(8), 0); R.sph(.05, (0, 0, h + .04), _m('wood', '#e6d2a4', 'pole')); return R.root


def towel(name='towel', col='#e0563c'):
    R = Rig(name); [R.box((.9, .2, .025), (0, -.8 + i * .2, .03), _m('fabric', col if i % 2 else '#f6efdf', f'tw{i % 2}'), bevel=.008) for i in range(9)]; return R.root


def rowboat(name='rowboat', L=3.6, col='#2f6f8a'):
    """clinker boat: curved hull from stations, gunwale, thwarts, oars"""
    R = Rig(name); N = 15; V = []; F = []; M = 7
    for i in range(N):
        t = i / (N - 1); x = (t - .5) * L; b = .68 * math.sin(math.pi * (.12 + .82 * t)) ** .7 if t < 1 else .02; sh = .5 + .28 * (2 * t - 1) ** 2
        for k in range(M): q = (k / (M - 1) - .5) * 2; V.append((x, b * math.copysign(abs(q) ** .8, q), sh - (sh - .06) * (1 - abs(q) ** 2.4)))
    for i in range(N - 1): F += [(i * M + k, (i + 1) * M + k, (i + 1) * M + k + 1, i * M + k + 1) for k in range(M - 1)]
    o = mesh(R, V, F, _m('painted_wood', col, 'hull', tsize=1.0), True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035
    for e in (0, M - 1): [_bar(R, V[i * M + e], V[(i + 1) * M + e], .03, _m('wood', '#f0e4c6', 'gunwale')) for i in range(N - 1)]
    for x in (-.9, .1, 1.0): R.box((.26, 1.15, .04), (x, 0, .38), _m('wood', '#c08a52', 'thwart'))
    for s_ in (-1, 1): _bar(R, (-1.3, s_ * .2, .45), (1.2, s_ * .42, .5), .022, _m('wood', '#d9b27a', 'oar')); R.box((.5, .13, .02), (1.4, s_ * .44, .51), _m('wood', '#d9b27a', 'oar'))
    return R.root


def hay_bale(name='hay_bale', r=.62):
    R = Rig(name); m = _m('fabric', '#d9b659', 'hay', rough=.95, tsize=.5); R.cyl(r, 1.2, (0, 0, r), m, 'x', seg=36); [R.cyl(r + .012, .035, (x, 0, r), _m('fabric', '#8a6a34', 'twine'), 'x', seg=36) for x in (-.35, 0, .35)]; [R.cyl(r * k, .012, (s * (.603 + .006 * i), 0, r), _m('fabric', ('#c49c42', '#e3c36c')[i % 2], f'spiral{i % 2}'), 'x', seg=30) for s in (-1, 1) for i, k in enumerate((.92, .7, .48, .26))]; return R.root


def luggage(name='luggage', seed=1):
    """stacked trunks and cases: leather bodies, brass corners, straps, handles"""
    rnd = random.Random(seed); R = Rig(name); z = 0; br = _m('metal', '#c79a3e', 'brass')
    for w, d, h, c in ((.95, .55, .5, '#7a4526'), (.78, .5, .26, '#9a6a3a'), (.6, .42, .2, '#4a5a4a')):
        a = rnd.uniform(-.2, .2); dx = rnd.uniform(-.06, .06); lm = _m('leather', c, 'case' + c); R.box((w, d, h), (dx, 0, z + h / 2), lm, rot=(0, 0, a), bevel=.025)
        P = lambda x, y: (dx + x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
        for q in (-.28, .28): R.box((.05, d + .02, h + .015), (*P(q * w, 0), z + h / 2), _m('leather', '#3a2216', 'strap'), rot=(0, 0, a), bevel=.004)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (0, 1): R.box((.07, .07, .07), (*P(sx * (w / 2 - .025), sy * (d / 2 - .025)), z + .03 + sz * (h - .06)), br, rot=(0, 0, a), bevel=.012)
        R.box((.2, .03, .035), (*P(0, -d / 2 - .03), z + h * .6), _m('leather', '#3a2216', 'handle'), rot=(0, 0, a), bevel=.01); z += h + .005
    return R.root


def bench_lab(name='bench_lab', L=3.0):
    R = Rig(name); R.box((L, .75, .06), (0, 0, .89), _m('stone', '#3a3d42', 'top', rough=.35), bevel=.01); w = _m('wood', '#8a5c36', 'carcass'); R.box((L - .1, .66, .76), (0, .02, .46), w); R.box((L - .16, .58, .08), (0, .04, .04), _m('wood', '#3a2618', 'plinth')); n = max(2, int(L / .6))
    for i in range(n): x = -L / 2 + .05 + (i + .5) * (L - .1) / n; W = (L - .1) / n - .04; R.box((W, .03, .18), (x, -.32, .73), w, bevel=.006); R.box((W, .03, .5), (x, -.32, .36), w, bevel=.006); R.box((W - .14, .015, .36), (x, -.34, .36), _m('wood', '#6a4428', 'panel'), bevel=.006); R.sph(.018, (x, -.36, .73), _m('metal', '#c79a3e', 'knob')); R.sph(.018, (x + W * .36, -.36, .5), _m('metal', '#c79a3e', 'knob'))
    return R.root


def flasks(name='flasks', seed=1):
    """conical and round flasks, test tubes in a rack, beakers with coloured liquid"""
    rnd = random.Random(seed); R = Rig(name); g = _m('glass', '#dff0f2', 'glassware'); C = ['#3fa0c8', '#e0643a', '#6fb04a', '#d8b53a', '#a04ab0']
    for i in range(4):
        x = -.45 + i * .24; c = _m('ceramic', C[(i + seed) % 5], 'liquid' + str((i + seed) % 5), rough=.1); y = rnd.uniform(-.08, .1)
        if i % 2: R.cyl(.095, .11, (x, y, .06), c, 'z', r2=.06, seg=20); R.cyl(.1, .17, (x, y, .09), g, 'z', r2=.025, seg=20); R.cyl(.025, .09, (x, y, .215), g, 'z', seg=14)
        else: R.sph(.082, (x, y, .09), c); R.cyl(.028, .14, (x, y, .21), g, 'z', seg=14); R.cyl(.05, .015, (x, y, .01), _m('wood', '#8a5c36', 'ring'), 'z', seg=20)
    R.box((.36, .1, .02), (.62, 0, .13), _m('wood', '#a5713f', 'rack')); R.box((.36, .1, .02), (.62, 0, .01), _m('wood', '#a5713f', 'rack')); [R.box((.02, .1, .14), (.62 + s * .17, 0, .07), _m('wood', '#a5713f', 'rack')) for s in (-1, 1)]
    for i in range(5): R.cyl(.014, .17, (.49 + i * .065, 0, .11), _m('ceramic', C[i], f'tube{i}', rough=.1), 'z', seg=10)
    return R.root


def petri_dish(name='petri_dish', r=.13, seed=1, mould=True):
    """a glass culture dish, larger than life so that it reads: jelly, rows of pale colonies, a furry green mould and the clear ring round it; the lid leans on the rim. mould = how far it has grown, 0 (none yet) to 1: every state has the same parts, so between two of them it spreads"""
    rnd = random.Random(seed); R = Rig(name); g = _m('glass', '#dff0f2', 'glassware'); jelly = _m('plaster', '#d9a24e', 'agar', tsize=.35); col = _m('plaster', '#f3e6c0', 'colony', tsize=.2); fur = _m('grass', '#5f9a6c', 'mould', tsize=.12); m = Vector((r * .3, -r * .22)); q = max(float(mould), .004); up = .0225 if mould else .008   # not grown yet: a speck under the jelly
    R.cyl(r * .95, .016, (0, 0, .014), jelly, 'z', seg=48); R.cyl(r, .008, (0, 0, .004), g, 'z', seg=48); n = 48
    V = [(k * math.cos(i * math.tau / n), k * math.sin(i * math.tau / n), z) for k, z in ((r, 0), (r, .042), (r * .965, .042), (r * .965, .008)) for i in range(n)]; mesh(R, V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)], g, True)
    R.cyl(r * .56 * q, .002, (m.x, m.y, up), _m('plaster', '#e9c27c', 'clear', tsize=.35), 'z', seg=40)
    for k in range(34): a, d = rnd.uniform(0, 6.28), r * .26 * math.sqrt(rnd.random()); R.sph(r * rnd.uniform(.05, .095) * q, (m.x + d * q * math.cos(a), m.y + d * q * math.sin(a), up + .0005), fur if k % 6 else col)
    for k in range(110):
        a, d = rnd.uniform(0, 6.28), r * .88 * math.sqrt(rnd.random()); x, y = d * math.cos(a), d * math.sin(a); dead = math.hypot(x - m.x, y - m.y) < r * .6 * q
        R.sph(r * rnd.uniform(.02, .042) * (.02 if dead else 1), (x, y, .021), col)   # the mould's juice kills what lies near it
    return R.root


def germ_wall(name='germ_wall', r=.16, broken=False, seed=4):
    """a bacterium as a microscope shows Fleming's: a grape-like cluster of round cells inside a wall of small pale blocks; broken=True: the wall has a gap, the blocks lie outside and the cells have slumped"""
    rnd = random.Random(seed); R = Rig(name); br = _m('ceramic', '#cfc49a', 'wallblock', rough=.45); n = 22; h = r * .24
    cells = [_m('ceramic', c, 'coccus' + c[1:], rough=.3) for c in ('#77822f', '#66702a', '#8b9440')]
    for row in range(3):
        for i in range(n):
            a = (i + .5 * (row % 2)) * math.tau / n; gap = broken and -2.35 < math.atan2(math.sin(a), math.cos(a)) < -.8
            q = r * rnd.uniform(1.2, 1.55) if gap else r; z = h * .5 if gap else h * (row + .5)
            R.box((r * .25, r * .13, h * .88), (q * math.cos(a), q * math.sin(a), z), br, rot=(0, 0, a + math.pi / 2 + (rnd.uniform(-.9, .9) if gap else 0)), bevel=.008)
    for k in range(26):   # packed like grapes: a low wide layer, then fewer on top
        layer = 0 if k < 14 else 1 if k < 23 else 2; a = k * 2.4; d = r * (.62 if layer == 0 else .4 if layer == 1 else .15) * (.35 + .65 * ((k * 7) % 10) / 10) ** .5
        R.sph(r * rnd.uniform(.2, .25), (d * math.cos(a), d * math.sin(a), r * (.24 + .3 * layer) * (.55 if broken else 1)), cells[k % 3])
    return R.root


def soda_glass(name='soda_glass', h=.24, col='#e2503a', frozen=False, stick=True, empty=False):
    """a tumbler of coloured soda with a stirring stick, larger than life; frozen = 0 (liquid) to 1: a dome of ice stands over the rim, frost on the glass; empty=True: only the glass, once somebody took out what was in it"""
    if empty: stick = False
    rnd = random.Random(3); R = Rig(name); r = h * .32; g = _m('glass', '#dff0f2', 'glassware'); dr = _m('ceramic', col, 'soda', rough=.16); q = max(float(frozen), .02)
    if not empty: R.cyl(r * .84, h * .72, (0, 0, h * .4), dr, 'z', r2=r * .95, seg=40)
    R.cyl(r * .9, h * .05, (0, 0, h * .025), g, 'z', seg=40); n = 40
    V = [(q * math.cos(i * math.tau / n), q * math.sin(i * math.tau / n), z) for q, z in ((r * .9, 0), (r * 1.06, h), (r * 1.0, h), (r * .86, h * .05)) for i in range(n)]; mesh(R, V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)], g, True)
    if not empty:   # frozen = 0 to 1: the ice swells out of the glass and frost creeps up from the foot and down from the rim. The parts are always there, so it grows
        R.sph((r * .97 * min(1, .9 + q / 10), r * .97 * min(1, .9 + q / 10), h * .3 * q), (0, 0, h * (.735 + .065 * q)), dr); fr = _m('ceramic', '#fbe3dc', 'frost', rough=.75); N = 150
        for z0, z1, q0 in ((.9, .72, .955), (.02, .3, .93)): V = [(r * (q0 - .2 * (q <= .02) + .012 + .08 * z) * math.cos(t), r * (q0 - .2 * (q <= .02) + .012 + .08 * z) * math.sin(t), h * z) for u in (0, 1) for t in [i * math.tau / N for i in range(N)] for z in [z0 + (z1 - z0) * q * u * (.35 + .65 * rnd.random())]]; mesh(R, V, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], fr, True)
    if stick: R.box((h * .075, h * .03, h * 1.15), (r * .12, 0, h * .98), _m('wood', '#d9b27a', 'stick', tsize=.4), rot=(0, .1, 0), bevel=.003)
    return R.root


def bed(name='bed', L=1.75, w=.95, lies=False, seed=2):
    """a sickbed along X, pillow at -X: iron ends, mattress, pillow. lies=True: the blanket is drawn over somebody (auto_direct sets it), else it lies flat"""
    R = Rig(name); fe = _m('metal', '#e8e2d4', 'bedframe', rough=.4); ma = _m('plaster', '#f1ead9', 'linen', tsize=.6); bl = _m('fabric', '#7f9fb8', 'blanket', tsize=.5); top = .56
    for s in (-1, 1):
        H = 1.0 if s < 0 else .82
        for y in (-1, 1): R.cyl(.028, H, (s * L / 2, y * w / 2, H / 2), fe, 'z', seg=14); R.sph(.045, (s * L / 2, y * w / 2, H), fe)
        for z in (.42, H - .04): R.cyl(.02, w, (s * L / 2, 0, z), fe, 'y', seg=12)
        for k in range(5): y = (k - 2) * w / 6; R.cyl(.012, H - .46, (s * L / 2, y, (H - .04 + .42) / 2), fe, 'z', seg=10)
    for y in (-1, 1): R.box((L, .05, .1), (0, y * w / 2, .38), fe, bevel=.01)
    R.box((L - .06, w - .04, .2), (0, 0, top - .1), ma, bevel=.05); R.box((.4, w - .2, .13), (-L / 2 + .26, 0, top + .06), ma, bevel=.06)
    rise = .25 if lies else .035; n, k = 26, 14; x0, x1 = -L / 2 + .58, L / 2 - .05
    V = [(x0 + (x1 - x0) * i / (n - 1), (j / (k - 1) - .5) * (w + .05), z) for i in range(n) for j in range(k) for e in [abs(2 * j / (k - 1) - 1)] for z in [top - .2 if e == 1 else top + .035 + rise * max(0, 1 - e ** 3) * (1 - .45 * i / (n - 1)) + .008 * math.sin(i * 1.7 + j * 2.3)]]
    mesh(R, V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], bl, True); return R.root


def blackboard(name='blackboard', w=2.0, h=1.1, legs=.85):
    """on its own stand; legs=0 hangs on a wall"""
    R = Rig(name); R.box((w, .04, h), (0, 0, h / 2), _m('concrete', '#24453a', 'slate', tsize=1.4)); f = _m('wood', '#8a5c36', 'frame'); [R.box((w + .12, .07, .07), (0, -.01, z), f, bevel=.01) for z in (0, h)]; [R.box((.07, .07, h), (s * (w / 2 + .03), -.01, h / 2), f, bevel=.01) for s in (-1, 1)]; R.box((w * .8, .1, .03), (0, -.07, -.03), f); ch = sbl.principled('chalk', '#eef2ea', rough=1.0)
    for i, (x0, x1, z) in enumerate(((-.8, .1, .9), (-.8, -.2, .75), (-.7, .2, .6), (-.8, -.1, .45))): R.box((x1 - x0, .008, .014), ((x0 + x1) / 2, -.025, z), ch)
    for k in range(20): a = k * math.tau / 20; R.box((.075, .008, .014), (.55 + .23 * math.cos(a), -.025, .62 + .23 * math.sin(a)), ch, rot=(0, -a + math.pi / 2, 0))
    _bar(R, (.55, -.025, .62), (.72, -.025, .78), .007, ch); _bar(R, (.3, -.025, .28), (.85, -.025, .28), .007, ch)
    for o in R.root.children if legs else (): o.location.z += legs
    if legs: [(R.box((.06, .06, legs + .1), (q * (w / 2 + .03), .02, (legs + .1) / 2), f), R.box((.06, .6, .05), (q * (w / 2 + .03), .02, .025), f)) for q in (-1, 1)]
    return R.root


def bookcase(name='bookcase', w=1.0, h=2.1, d=.32, seed=1, jars=False):
    """full shelves: upright and leaning books, stacks, boxes, jars. An empty shelf reads as a placeholder"""
    rnd = random.Random(seed); R = Rig(name); wd = _m('wood', '#5f3c22', 'case'); [R.box((.04, d, h), (s * (w / 2 - .02), 0, h / 2), wd, bevel=.004) for s in (-1, 1)]; R.box((w, .02, h), (0, d / 2 - .01, h / 2), wd); n = max(3, int(h / .38)); R.box((w + .06, d + .04, .06), (0, 0, h + .02), wd, bevel=.012)
    pal = ['#8a2f2c', '#2f5a6a', '#c9a03e', '#3f6a45', '#6a3f5a', '#d9c9a4', '#b8623a', '#2f3f5a', '#7a5a3a']
    for i in range(n):
        z = .08 + i * (h - .1) / n; R.box((w - .06, d - .02, .03), (0, 0, z - .015), wd); x = -w / 2 + .06; gap = (h - .1) / n - .06
        while x < w / 2 - .12:
            q = rnd.random()
            if jars and q < .55 or q < .08: r = rnd.uniform(.04, .06); hh = min(gap, rnd.uniform(.13, .22)); R.cyl(r, hh, (x + r, -.03, z + hh / 2), _m('ceramic', rnd.choice(('#7fb0a8', '#c98a3a', '#e6dcc4', '#8a4a3a', '#4f7a9a')), 'jar'), 'z', seg=16); R.cyl(r * .8, .03, (x + r, -.03, z + hh + .012), wd, 'z', seg=16); x += 2 * r + .015
            elif q < .2: ww = rnd.uniform(.14, .2); [R.box((ww, .2, .035), (x + ww / 2, -.03, z + .018 + k * .037), _m('leather', rnd.choice(pal), 'cover'), rot=(0, 0, rnd.uniform(-.08, .08)), bevel=.004) for k in range(rnd.randint(2, 4))]; x += ww + .02
            elif q < .27: x += rnd.uniform(.04, .1)
            else: t = rnd.uniform(.025, .05); hh = min(gap, rnd.uniform(.2, .3)); c = rnd.choice(pal); R.box((t, .2, hh), (x + t / 2, -.03, z + hh / 2), _m('leather', c, 'cover'), bevel=.005); rnd.random() < .5 and R.box((t + .001, .003, .02), (x + t / 2, -.131, z + hh * .75), _m('metal', '#d0a848', 'gilt')); x += t + .003
    return R.root


def letters(name='letters', seed=1):
    rnd = random.Random(seed); R = Rig(name); [R.box((.21, .297, .002), (rnd.uniform(-.1, .1), rnd.uniform(-.05, .05), .002 + i * .003), _m('paper', '#f1ead8', 'sheet'), rot=(0, 0, rnd.uniform(-.5, .5))) for i in range(7)]; R.cyl(.03, .05, (.25, .1, .025), _m('ceramic', '#1f2a4a', 'ink'), 'z', seg=16); R.cyl(.004, .2, (.26, .1, .12), _m('wood', '#e6dcc4', 'pen'), 'z').rotation_euler = (.3, .3, 0); return R.root


def shavings(name='shavings', seed=1, n=70):
    rnd = random.Random(seed); R = Rig(name); m = _m('wood', '#e6c48a', 'curl'); V = []; F = []
    for _ in range(n):
        x, y, a = rnd.gauss(0, .55), rnd.gauss(0, .6), rnd.uniform(0, 6.28); r = rnd.uniform(.012, .03); w = .02
        for k in range(8): b = k * .75; px, pz = r * math.cos(b), r + r * math.sin(b) * .9; V += [(x + px * math.cos(a), y + px * math.sin(a), pz), (x + px * math.cos(a) - w * math.sin(a), y + px * math.sin(a) + w * math.cos(a), pz)]
        i = len(V) - 16; F += [(i + 2 * k, i + 2 * k + 2, i + 2 * k + 3, i + 2 * k + 1) for k in range(7)]
    mesh(R, V, F, m); return R.root


def organic(name, blobs, mat, res=.045):
    """one smooth body from overlapping ellipsoids (metaballs turned into a mesh): animals and statues instead of stuck-together balls. blobs = [((x,y,z), (rx,ry,rz), yrot deg)]"""
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = .12; o = bpy.data.objects.new(name, mb); sbl.link(o)
    for (c, r, a) in blobs: e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = 1.0; e.size_x, e.size_y, e.size_z = [v * 1.18 for v in r]; from_eul = __import__('mathutils').Euler((0, rad(a), 0)); e.rotation = from_eul.to_quaternion()
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); me.materials.clear(); me.materials.append(mat); [setattr(p, 'use_smooth', True) for p in me.polygons]; q = bpy.data.objects.new(name, me); sbl.link(q); return q


def sponge_parts(R, z=0.0): R.box((.22, .14, .065), (0, 0, z + .033), _m('fabric', '#f0c63a', 'sponge'), bevel=.022); R.box((.22, .14, .026), (0, 0, z + .076), _m('fabric', '#3f7a52', 'scour'), bevel=.01)


def sponge(name='sponge'):
    R = Rig(name); sponge_parts(R); return R.root


def _lit(name, col, k): return sbl.principled(name, col, rough=.9, emit=col, emit_strength=k)


def sink_counter(name='sink_counter', L=3.0):
    """a lab washing counter along X: cupboards, stone top with a sunk white basin, a brass swan-neck tap, tiled splashback, shelf of bottles"""
    R = Rig(name); w = _m('wood', '#4f3220', 'carcass'); top = _m('stone', '#4a5258', 'top', rough=.3); br = _m('metal', '#c79a3e', 'brass', rough=.3); wh = _m('ceramic', '#eef1ee', 'basin', rough=.15); rnd = random.Random(9)
    bx = .55; bw, bd, deep = dishes.BASIN['w'], dishes.BASIN['d'], dishes.BASIN['deep']; fz = .92 - deep   # the basin: middle, inside size, floor height
    for x0, x1, h in ((-L / 2 + .04, bx - bw / 2 - .03, .8), (bx - bw / 2 - .03, bx + bw / 2 + .03, fz - .07), (bx + bw / 2 + .03, L / 2 - .04, .8)): R.box((x1 - x0, .62, h), ((x0 + x1) / 2, .03, .04 + h / 2), w)
    R.box((bw + .09, .012, .16), (bx, -.319, .778), w)
    R.box((L - .2, .5, .08), (0, .06, .04), _m('wood', '#3a2618', 'plinth'))
    for x0, x1 in ((-L / 2, bx - bw / 2), (bx + bw / 2, L / 2)): R.box((x1 - x0, .72, .06), ((x0 + x1) / 2, 0, .89), top, bevel=.012)
    for y in (-1, 1): R.box((bw, .36 - bd / 2, .06), (bx, y * (.36 + bd / 2) / 2, .89), top, bevel=.01)
    R.box((bw + .06, bd + .06, .03), (bx, 0, fz - .015), wh); [R.box((.03, bd + .06, deep), (bx + s * (bw / 2 + .015), 0, fz + deep / 2 - .003), wh, bevel=.008) for s in (-1, 1)]; [R.box((bw, .03, deep), (bx, s * (bd / 2 + .015), fz + deep / 2 - .003), wh, bevel=.008) for s in (-1, 1)]
    R.box((bw - .005, bd - .005, .004), (bx, 0, fz + .085), sbl.principled('dishwater', '#8d9c86', rough=.05, spec=.8, alpha=.42))
    foam = _m('ceramic', '#f6f7f2', 'foam', rough=.6)
    for i in range(90): x, y = rnd.choice(((-1, 0), (1, 0), (0, -1), (0, 1))); x = x * (bw / 2 - .03) + (rnd.uniform(-bw / 2, bw / 2) * .9 if not x else rnd.uniform(-.02, .02)); y = y * (bd / 2 - .03) + (rnd.uniform(-bd / 2, bd / 2) * .9 if not y else rnd.uniform(-.02, .02)); R.sph(rnd.uniform(.005, .014), (bx + x, y, fz + .085), foam)
    _bar(R, (bx - .1, .32, .92), (bx - .1, .32, 1.34), .024, br); _bar(R, (bx - .1, .32, 1.34), (bx - .05, .16, 1.42), .02, br); _bar(R, (bx - .05, .16, 1.42), (bx, .04, 1.34), .018, br); R.cyl(.028, .055, (bx, .04, 1.32), br, 'z', seg=16)
    for s in (-1, 1): R.cyl(.02, .07, (bx - .1 + s * .12, .32, .96), br, 'z', seg=12); R.box((.09, .022, .022), (bx - .1 + s * .12, .32, 1.01), br, bevel=.006)
    for i in range(int(L / .6)):
        x = -L / 2 + .04 + (i + .5) * (L - .08) / int(L / .6); W = (L - .08) / int(L / .6) - .04; R.box((W, .03, .16), (x, -.3, .74), w, bevel=.006); R.box((W, .03, .5), (x, -.3, .38), w, bevel=.006); R.box((W - .14, .016, .36), (x, -.32, .38), _m('wood', '#6a4428', 'panel'), bevel=.006); [R.sph(.018, (x, -.34, q), br) for q in (.74, .58)]
    R.box((L, .02, .6), (0, .35, 1.22), _m('floor_tile', '#d6e2da', 'splash', tsize=.5))
    tr = _m('wood', '#d8ccb0', 'trim')
    for i, c in enumerate(('#f3c98f', '#e8cfa8', '#cbd6d6', '#a9cbe0', '#86b4da')): R.box((1.05, .02, .19), (.2, .37, 1.835 + i * .184), _lit(f'sky{i}', c, .85))   # evening sky, warm low down
    town = _lit('town', '#4a4652', .5)
    for x, wd, h in ((-.24, .26, .2), (-.02, .2, .12), (.2, .18, .27), (.45, .3, .16), (.66, .14, .22)): R.box((wd, .012, h), (x, .352, 1.74 + h / 2), town); R.cyl(wd * .62, .012, (x, .352, 1.74 + h), town, 'y', seg=4)
    for x in (-.14, .28, .5): R.box((.035, .012, .1), (x, .35, 2.02), town)   # chimneys
    [R.box((.07, .09, 1.02), (.2 + s * .56, .33, 2.2), tr, bevel=.01) for s in (-1, 1)]; [R.box((1.2, .09, .07), (.2, .33, 2.2 + s * .49), tr, bevel=.01) for s in (-1, 1)]; R.box((.035, .03, .92), (.2, .33, 2.2), tr); R.box((1.05, .03, .03), (.2, .33, 2.28), tr); R.box((1.3, .2, .05), (.2, .28, 1.68), tr, bevel=.012)
    R.cyl(.07, .12, (-.22, .26, 1.77), _m('ceramic', '#b4603c', 'pot'), 'z', r2=.09, seg=20); [R.sph((.05, .03, .09), (-.22 + .05 * math.cos(k * 1.3), .26 + .03 * math.sin(k * 2), 1.9 + .02 * (k % 3)), _m('grass', '#4f8a44', 'leaf', tsize=.2)) for k in range(7)]
    gl = _m('glass', '#e6f4f6', 'glassware'); br_ = _m('metal', '#c79a3e', 'brass', rough=.3)
    for x0, x1, z in ((-1.5, -.45, 1.86), (-1.5, -.45, 2.26), (.86, 1.5, 1.72), (.86, 1.5, 2.12)):   # reagent shelves: bottles of every colour
        R.box((x1 - x0, .2, .03), ((x0 + x1) / 2, .27, z), w, bevel=.006); x = x0 + .08
        while x < x1 - .05:
            h = rnd.uniform(.11, .22); r = rnd.uniform(.032, .052); c = rnd.choice(('#2f6a5a', '#8a4a2a', '#2f4a7a', '#b08a2e', '#6a2f3a', '#3c6c8c', '#d8d2c0'))
            R.cyl(r, h * .72, (x, .27, z + .015 + h * .36), _m('ceramic', c, 'bot' + c[1:], rough=.08), 'z', seg=14); R.cyl(r * .36, h * .2, (x, .27, z + .015 + h * .82), gl, 'z', seg=10); R.cyl(r * .42, .025, (x, .27, z + .015 + h * .93), _m('wood', '#c08a4e', 'cork'), 'z', seg=10); R.box((r * 1.2, .004, h * .26), (x, .27 - r, z + .015 + h * .36), _m('paper', '#efe6cc', 'label'))
            x += r * 2 + rnd.uniform(.012, .05)
    for z in (.93, 1.06): R.box((.34, .07, .015), (-.45, .26, z), w, bevel=.004)   # test tubes in their rack
    for k in range(5): x = -.58 + k * .065; R.cyl(.016, .2, (x, .26, 1.04), gl, 'z', seg=10); R.cyl(.012, .05 + .02 * (k % 3), (x, .26, .96), _m('ceramic', ('#c84a3a', '#4a9a5a', '#3a7ac8', '#d8a83a', '#8a4ab0')[k], f'tube{k}', rough=.1), 'z', seg=10)
    R.cyl(.008, .5, (-1.42, .27, 3.0), br_, 'z', seg=8); R.cyl(.15, .1, (-1.42, .27, 2.72), _m('painted_metal', '#2f4a40', 'shade'), 'z', r2=.04, seg=20)
    return R.root


def shroud(name='shroud', pull=1.0):
    """a white sheet drawn up over somebody's head; origin at the pillow under the middle of the head. pull 0..1: how far up it has come"""
    R = Rig(name); w = _m('fabric', '#eef0f4', 'shroudlinen'); n, k = 30, 19; x1 = 1.05; x0 = x1 - .06 - 1.45 * pull
    def H(x): return max(.17 + .19 * max(0, 1 - (x / .3) ** 2) ** .5, .27 - .1 * max(0, x - .3)) + .07 * max(0, 1 - ((x - .95) / .09) ** 2)   # head, chest, feet: a body, not one dome   # a head, then the chest
    V = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1); round_ = min(1, .3 + ((x - x0) / .2) ** .5)
        for j in range(k):
            e = 2 * j / (k - 1) - 1; V.append((x, e * (.3 + .1 * abs(e) ** 3), -.35 * (1 - min(1, 5 * pull)) - .15 + .11 * (1 - abs(e) ** 6) + H(x) * round_ * max(0, 1 - e ** 4) ** .5 + .012 * math.sin(i * 1.9 + j * 2.7) * (1 - e ** 4)))
    mesh(R, V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], w, True); return R.root


def lab_door(name='lab_door', open=0.0, hollow=False):
    """a panelled door in its frame; open = radians it has swung into the room about its right edge, so who comes from the left has the opening free"""
    R = Rig(name); w = _m('wood', '#a8673a', 'door'); tr = _m('wood', '#8a5a32', 'trim')   # the bench's wood, one step darker
    for x in (-.53, .53): R.box((.09, .09, 2.16), (x, 0, 1.08), tr, bevel=.018)
    R.box((1.15, .09, .09), (0, 0, 2.18), tr, bevel=.018)
    if not hollow:   # no real opening behind: a corridor painted in perspective
        def quad(c, col, k=.55): mesh(R, [(x, .052, z) for x, z in c], [(0, 1, 2, 3)], _lit('hall' + col[1:], col, k))
        O, I = [(-.485, 0), (.485, 0), (.485, 2.12), (-.485, 2.12)], [(-.17, .62), (.2, .62), (.2, 1.62), (-.17, 1.62)]   # a corridor painted in perspective: floor, walls, ceiling, a bright window at its end
        for i, (col, k) in enumerate((('#6a4a34', .5), ('#b08a62', .55), ('#8a7058', .45), ('#caa474', .6))): quad((O[i], O[(i + 1) % 4], I[(i + 1) % 4], I[i]), col, k)
        quad(I, '#e0c49a', .7)
        for x0, x1, z0, z1, col in ((-.1, .13, .95, 1.45, '#fff2cc'), (.008, .022, .95, 1.45, '#7a6248'), (-.1, .13, 1.19, 1.21, '#7a6248')): mesh(R, [(x, .046, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [(0, 1, 2, 3)], _lit('end' + col[1:], col, 1.1 if col == '#fff2cc' else .4))
    D = Rig('leaf'); [D.box((.13, .05, 2.12), (x, 0, 1.06), w) for x in (-.065, -.895)]; [D.box((.7, .05, h), (-.48, 0, z), w) for z, h in ((.085, .17), (1.18, .22), (2.035, .17))]; [D.box((.7, .03, h), (-.48, 0, z), _m('wood', '#8f5a34', 'panel')) for z, h in ((.62, .9), (1.62, .66))]; D.sph(.04, (-.86, -.07, 1.04), _m('metal', '#c79a3e', 'knob'))
    D.root.parent = R.root; D.root.location = (.48, 0, 0); D.root.rotation_euler = (0, 0, open); R.parts += D.parts
    return R.root


dish_heap = dishes.heap
dish_tower = dishes.tower
lone_dish = dishes.lone
import lab_1928
import rooms_1928
ward_shell_ = rooms_1928.ward_shell
lab_shell, ward_shell, agar_world, near_glass = lab_1928.lab_shell, ward_shell_, rooms_1928.agar_world, sets_1928.near_glass
oxford_lab, works, cutaway, lab_flask, casement = rooms_1928.oxford_lab, rooms_1928.works, rooms_1928.cutaway, sets_1928.lab_flask, sets_1928.casement
study_shelf = rooms_1928.study_shelf


def mould_dish(name='mould_dish'):
    R = Rig(name); dishes.culture(R, 7, ring=True); return R.root


FAMILIES = {k: (globals()[k], dim, tags) for k, dim, tags in (('church', (10, 22, 26), 'building background era:any'), ('shop_modern', (7.9, 8, 13), 'building street era:modern'), ('cabin', (6.6, 7, 5), 'building mountain'), ('barn', (10, 13, 9.5), 'building farm'), ('windpump', (2.6, 4, 10.6), 'farm'), ('lighthouse', (10, 5, 19), 'building coast'), ('palm', (6, 6, 7), 'vegetation beach'), ('parasol', (2.9, 2.9, 2.3), 'prop beach'), ('towel', (.9, 1.8, .04), 'prop beach'),
    ('rowboat', (3.6, 1.4, .8), 'vehicle coast'), ('hay_bale', (1.25, 1.25, 1.25), 'prop farm'), ('luggage', (1, .6, 1), 'prop railway'), ('bench_lab', (3, .75, .92), 'interior laboratory'), ('flasks', (1.3, .3, .3), 'prop laboratory'), ('petri_dish', (.26, .26, .05), 'prop laboratory'), ('dish_heap', (1.6, .6, .5), 'prop laboratory'), ('sponge', (.17, .11, .07), 'prop laboratory'), ('dish_tower', (.2, .2, .4), 'prop laboratory'), ('lone_dish', (.2, .2, .03), 'prop laboratory'), ('lab_shell', (5, 6, 3.4), 'interior laboratory'), ('ward_shell', (5, 6, 3.4), 'interior'), ('agar_world', (3.6, 3.6, .6), 'interior'), ('near_glass', (.4, .3, .9), 'prop laboratory'), ('oxford_lab', (4, 2, 3.4), 'interior laboratory'), ('works', (6, 4, 3.4), 'interior industry'), ('cutaway', (3.2, 1.3, 3.6), 'interior laboratory'), ('study_shelf', (3.2, 1.4, 3.0), 'interior'), ('lab_flask', (.2, .2, .4), 'prop laboratory'), ('casement', (.5, .4, 1), 'interior laboratory'), ('mould_dish', (.2, .2, .03), 'prop laboratory'), ('sink_counter', (3, .72, 2.1), 'interior laboratory'), ('lab_door', (1.15, .1, 2.2), 'interior'), ('shroud', (.95, .5, .75), 'prop hospital'), ('soda_glass', (.16, .16, .37), 'prop kitchen'), ('germ_wall', (.36, .36, .27), 'prop laboratory'), ('bed', (1.85, 1, 1.05), 'interior bedroom'), ('blackboard', (2.1, .1, 1.1), 'interior laboratory'), ('shavings', (2, 2, .06), 'prop workshop'), ('bookcase', (1, .32, 2.1), 'interior'), ('letters', (.4, .4, .2), 'prop office'))}
def register():
    for k, v in FAMILIES.items(): al.CATALOGUE[k] = v
    return list(FAMILIES)
