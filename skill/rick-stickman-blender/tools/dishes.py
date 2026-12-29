"""dishes: things a viewer knows at a glance (plate, bowl, mug, lab dish, spoon), turned from a profile with real thickness, dirt painted on.
Where they lie in a sink is found by physics, once:  python dishes.py settle   (needs bpy) writes settled/sink.json, which the film then builds from.
Origin of a dish is under its middle; a heap's origin is the middle of the basin at the height of the counter top."""
import json, math, os, random, sys
import bpy
import numpy as np
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sbl, materials_lib as ml
from rail_assets import Rig

PX = 512
BASIN = dict(w=.96, d=.56, deep=.19)   # inside; sink_counter is built to these


# ---- painted skins
def _rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


class Skin:
    """a picture to paint on: u across, v up, both 0..1"""
    def __init__(s, col): s.a = np.tile(_rgb(col), (PX, PX, 1)); s.v, s.u = np.mgrid[0:PX, 0:PX] / (PX - 1)

    def paint(s, mask, col, k=1.0): m = np.clip(mask * k, 0, 1)[..., None]; s.a = s.a * (1 - m) + _rgb(col) * m

    def blob(s, x, y, r, col, k=1.0, rnd=None, ragged=.25, soft=.15):
        dx, dy = s.u - x, s.v - y; a = np.arctan2(dy, dx); p = rnd.uniform(0, 6.3) if rnd else 0
        edge = r * (1 + ragged * (np.sin(a * 3 + p) * .6 + np.sin(a * 7 + 2 * p) * .4)); s.paint((edge - np.hypot(dx, dy)) / (soft * r + 1e-6), col, k)

    def ring(s, r, w, col, k=1.0, arc=None):
        dx, dy = s.u - .5, s.v - .5; m = 1 - np.abs(np.hypot(dx, dy) - r) / w
        if arc: m = m * (((np.arctan2(dy, dx) - arc[0]) % math.tau) < arc[1])
        s.paint(m * 2, col, k)

    def material(s, name, rough):
        im = bpy.data.images.new(name, PX, PX, alpha=True); im.pixels.foreach_set(np.dstack([s.a, np.ones((PX, PX))]).astype('f4').ravel()); im.pack()
        m = sbl.principled(name, '#ffffff', rough=rough, spec=.5); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); return m


def _food(S, rnd, reach, n=3):
    """sauce smears, crumbs and a dried crust"""
    for _ in range(n):
        a, d = rnd.uniform(0, 6.3), rnd.uniform(0, reach * .8); c = rnd.choice(('#a83c22', '#c98a1e', '#6b3f1d', '#8a2e1a'))
        for k in range(9): S.blob(.5 + d * math.cos(a) + k * .02 * math.cos(a + 1.9), .5 + d * math.sin(a) + k * .02 * math.sin(a + 1.9) + .004 * k * k * .2, .055 - .004 * k, c, .85, rnd, .5)
    for _ in range(60): a, d = rnd.uniform(0, 6.3), reach * rnd.random() ** .5; S.blob(.5 + d * math.cos(a), .5 + d * math.sin(a), rnd.uniform(.004, .016), rnd.choice(('#7a4a1c', '#b98b3f', '#4d2c10', '#d8b25a')), .95, rnd, .4)


# ---- turned shapes
def lathe(R, prof, mat, uv='flat', seg=48, at=(0, 0, 0)):
    """prof: (radius, height) from the middle of the underside, round the rim, back to the middle inside: a closed solid"""
    ring = [p for p in prof[1:-1]]; V = [(0, 0, prof[0][1])] + [(r * math.cos(i * math.tau / seg), r * math.sin(i * math.tau / seg), z) for r, z in ring for i in range(seg)] + [(0, 0, prof[-1][1])]
    at_ = lambda k, i: 1 + k * seg + i % seg; top = len(V) - 1
    F = [(0, at_(0, i + 1), at_(0, i)) for i in range(seg)] + [(at_(k, i), at_(k, i + 1), at_(k + 1, i + 1), at_(k + 1, i)) for k in range(len(ring) - 1) for i in range(seg)] + [(top, at_(len(ring) - 1, i), at_(len(ring) - 1, i + 1)) for i in range(seg)]
    o = sbl.mesh_obj('l', V, F, mat); big = max(r for r, _ in prof); hi = max(z for _, z in prof) or 1; L = o.data.uv_layers.new(name='uv')
    for p in o.data.polygons:
        a0 = math.atan2(p.center.y, p.center.x)
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index].co
            if uv == 'flat': L.data[li].uv = (v.x / (2 * big) + .5, v.y / (2 * big) + .5)
            else: a = math.atan2(v.y, v.x); a += math.tau * round((a0 - a) / math.tau); L.data[li].uv = (a / math.tau + .5, v.z / hi)
    return R._add(o, at, (0, 0, 0))


def plate(R, seed, r=.13):
    rnd = random.Random(seed); S = Skin(rnd.choice(('#f2efe6', '#eef1f0', '#f4ecd9'))); c = rnd.choice(('#2f5f9a', '#a8402f', '#3f7a52', '#2f5f9a'))
    S.ring(.455, .022, c); S.ring(.415, .006, c); S.ring(.30, .004, '#b9b4a6'); _food(S, rnd, .36, 5); S.blob(.5 + rnd.uniform(-.15, .15), .5 + rnd.uniform(-.15, .15), .2, '#a8792f', .35, rnd, .4, .5)
    lathe(R, [(0, .006), (r * .5, .006), (r * .52, 0), (r * .62, 0), (r * .66, .007), (r * .98, .022), (r, .027), (r * .97, .030), (r * .70, .017), (r * .62, .012), (0, .012)], S.material(f'plate{seed}', .16))


def bowl(R, seed, r=.085):
    rnd = random.Random(seed); c = rnd.choice(('#d9a13b', '#3a6ea5', '#b4533c')); S = Skin(c); S.paint((np.abs(S.v - .86) < .035).astype(float), '#f4eddc'); [S.blob(rnd.random(), rnd.uniform(.5, .95), rnd.uniform(.01, .045), '#7a4a1c', .7, rnd, .5) for _ in range(14)]
    lathe(R, [(0, .006), (r * .36, .006), (r * .38, 0), (r * .48, 0), (r * .5, .006), (r * .82, .025), (r, .058), (r * .99, .063), (r * .94, .060), (r * .78, .030), (r * .42, .014), (0, .013)], S.material(f'bowl{seed}', .2), uv='round')


def mug(R, seed, r=.046, h=.095):
    rnd = random.Random(seed); c = rnd.choice(('#f1ede2', '#3f7a8a', '#c0563c')); S = Skin(c); S.paint((S.v > .93).astype(float), '#7a4a22', .8); [S.blob(x, .9 - k * .09, .02 - k * .003, '#7a4a22', .75, rnd) for x in (.3, .72) for k in range(5)]
    m = S.material(f'mug{seed}', .2); lathe(R, [(0, .005), (r * .7, .005), (r * .75, 0), (r, .006), (r, h), (r * .95, h + .004), (r * .88, h), (r * .86, .012), (0, .012)], m, uv='round')
    pts = [(r * .95 + .032 * math.sin(a), 0, h * .5 + h * .3 * math.cos(a)) for a in (math.pi * k / 8 for k in range(9))]
    for p, q in zip(pts, pts[1:]): d = Vector(q) - Vector(p); o = R._add(sbl.cylinder('h', r=.0085, h=d.length + .006, mat=ml.get('ceramic', c, f'handle{seed}', rough=.2), seg=10), (Vector(p) + Vector(q)) / 2, (0, 0, 0)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    lathe(R, [(0, .012), (r * .84, .012), (r * .84, .016), (0, .0161)], sbl.principled(f'tea{seed}', '#5a3414', rough=.1))


def mould(R, rnd, at, q, fine=1):
    """a living Penicillium colony: a velvet blue-green dome with a white fringe and threads running out over the jelly. q: radius of the velvet"""
    ball = lambda d, col: R._add(sbl.sphere('s', r=(d, d, d * .8), mat=ml.get('plaster', col, 'myc' + col[1:], rough=.95), seg=8, rings=5), (0, 0, 0), (0, 0, 0))   # a few hundred of them: keep each light
    for n, lo, hi, high, size, cols in ((34, 1.0, 1.45, .02, .085, ('#e9efe0',)), (46, .62, 1.05, .14, .15, ('#b9d3c2', '#8fbaa6')), (48, .25, .7, .34, .16, ('#4f8f7c', '#69a58c')), (20, 0, .3, .5, .15, ('#2f6660', '#3d7b6e'))):
        for _ in range(int(n * fine)):
            a, d = rnd.uniform(0, 6.3), q * rnd.uniform(lo, hi); o = ball(q * size * rnd.uniform(.7, 1.25) / fine ** .5, rnd.choice(cols))
            o.location = (at[0] + d * math.cos(a), at[1] + d * math.sin(a), at[2] + q * high * rnd.uniform(.6, 1.2))
    for k in range(26):
        a = k * math.tau / 26 + rnd.uniform(-.1, .1); L = q * rnd.uniform(.3, .75); o = R._add(sbl.sphere('s', r=(L, q * .022, q * .022), mat=ml.get('plaster', '#e9efe0', 'mycthread', rough=1.0), seg=8, rings=4), (0, 0, 0), (0, 0, 0))
        o.location = (at[0] + (q * 1.25 + L * .7) * math.cos(a), at[1] + (q * 1.25 + L * .7) * math.sin(a), at[2] + q * .02); o.rotation_euler = (0, 0, a)


def culture(R, seed, r=.092, grown=1.0, ring=False):
    """a lab dish: clear glass, jelly, flat colonies, a furry patch, a loose lid a little bigger than the base. ring: the patch is big and nothing grows round it, and the lid is off"""
    rnd = random.Random(seed); g = ml.get('glass', '#e6f4f6', 'glassware'); S = Skin('#d6a044')
    x, y = (.66, .62) if ring else (None, None)
    for _ in range(90 if ring else rnd.randint(14, 24)):
        a, d = rnd.uniform(0, 6.3), .44 * rnd.random() ** .5; cx, cy, q = .5 + d * math.cos(a), .5 + d * math.sin(a), rnd.uniform(.015, .045) * grown
        if not (ring and math.hypot(cx - x, cy - y) < .33 + q): S.blob(cx, cy, q, rnd.choice(('#f1e2b0', '#e8c96a', '#fff2c9')), .9, rnd)
    if not ring: x, y = rnd.uniform(.3, .7), rnd.uniform(.3, .7)
    for k in range(1 if ring else 3): S.blob(x, y, (.15 - .045 * k) * grown * (1.1 if ring else 1), ('#cfd6b8', '#7f9a5a', '#4f6e3c')[k], .95, rnd, .35, .3)
    lathe(R, [(0, 0), (r * .94, 0), (r * .96, .022), (r * .93, .022), (r * .91, .004), (0, .004)], g)
    lathe(R, [(0, .004), (r * .89, .004), (r * .89, .010)] + [(r * k / 9, .010) for k in range(8, 0, -1)] + [(0, .0101)], S.material(f'agar{seed}', .1))   # rings: light is stored per corner, a bare fan shades like pie slices
    if ring: mould(R, rnd, ((x - .5) * 1.78 * r, (y - .5) * 1.78 * r, .010), .17 * r * grown); lathe(R, [(0, .0092), (r * .892, .0092), (r * .892, .0145), (r * .878, .0135), (r * .862, .0102), (0, .0093)], g)   # the jelly climbs the glass
    if not ring: lathe(R, [(0, .0255), (r * .985, .0255), (r * .99, .010), (r * 1.02, .010), (r * 1.015, .029), (0, .029)], g)


def spoon(R, seed):
    m = ml.get('metal', '#c9ccd2', f'spoon{seed}', rough=.25)
    o = R.sph((.026, .019, .006), (.075, 0, .006), m); o = R.box((.11, .011, .005), (-.005, 0, .006), m, bevel=.002); R.sph((.014, .010, .004), (-.062, 0, .006), m)


def pot(R, seed, r=.11, h=.11):
    rnd = random.Random(seed); S = Skin('#35607f'); [S.blob(rnd.random(), rnd.random(), rnd.uniform(.004, .012), '#e8eef2', .7, rnd) for _ in range(160)]; S.paint((S.v > .93).astype(float), '#1c2024'); [S.blob(rnd.random(), rnd.uniform(.6, .92), rnd.uniform(.02, .05), '#a9541f', .8, rnd, .6) for _ in range(6)]
    lathe(R, [(0, 0), (r * .92, 0), (r, .012), (r, h), (r * 1.05, h + .006), (r * .97, h + .008), (r * .93, h), (r * .92, .012), (0, .012)], S.material(f'pot{seed}', .22), uv='round')
    R.box((.14, .022, .014), (r + .06, 0, h * .85), ml.get('metal', '#26282b', 'pothandle', rough=.4), bevel=.006)


KINDS = dict(plate=plate, bowl=bowl, mug=mug, culture=culture, spoon=spoon, pot=pot)


def build(kind, name, seed):
    R = Rig(name); KINDS[kind](R, seed); return R


# ---- physics
def _body(o, kind, shape, mass=.3):
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); b = o.rigid_body; b.collision_shape = shape; b.friction = .8; b.restitution = 0; b.use_margin = True; b.collision_margin = .001
    if kind == 'ACTIVE': b.mass = mass; b.linear_damping = .3; b.angular_damping = .5
    o.select_set(False)


def _solid(size, loc):
    o = sbl.box('wall', size=size, loc=loc); _body(o, 'PASSIVE', 'BOX'); return o


def _joined(R):
    """one mesh with its origin under the dish, for the simulation alone"""
    bpy.context.view_layer.update(); V, F, o0 = [], [], R.root.matrix_world.inverted()
    for p in R.parts: M = o0 @ p.matrix_world; n = len(V); V += [M @ v.co for v in p.data.vertices]; F += [[n + i for i in q.vertices] for q in p.data.polygons]
    o = sbl.mesh_obj('hull', V, F); return o


def settle(things, walls, frames=60):
    """things: (name, kind, seed, (x, y, z) to drop from, (rx, ry, rz)). Dropped one after another, each comes to rest on those before. Returns {name: [kind, seed, location, rotation]}"""
    out = {}; sc = bpy.context.scene; placed = [(Vector((0, 0, -BASIN['deep'])), .9)]   # (points under, their reach) of what lies there already
    if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
    w = sc.rigidbody_world; w.substeps_per_frame = 30; w.solver_iterations = 60; [_solid(s, l) for s, l in walls]
    for name, kind, seed, loc, rot in things:
        R = build(kind, name, seed); o = _joined(R); [bpy.data.objects.remove(p) for p in R.parts]; bpy.data.objects.remove(R.root); o.rotation_euler = rot; bpy.context.view_layer.update(); own = [o.rotation_euler.to_matrix() @ v.co for v in o.data.vertices]; reach = max(math.hypot(v.x, v.y) for v in own)
        under = [p.z for p, r in placed if r == .9 and abs(loc[0]) < BASIN['w'] / 2] if abs(loc[0]) < BASIN['w'] / 2 else [0.0]
        under += [p.z for p, r in placed if r != .9 and math.hypot(p.x - loc[0], p.y - loc[1]) < reach]; o.location = (loc[0], loc[1], max(under) - min(v.z for v in own) + .012); _body(o, 'ACTIVE', 'CONVEX_HULL')
        o.rigid_body.collision_shape = 'CONVEX_HULL'; w.point_cache.frame_start = 1; w.point_cache.frame_end = frames; sc.frame_set(1); bpy.ops.ptcache.free_bake_all()
        for f in range(1, frames + 1): sc.frame_set(f)
        M = o.matrix_world.copy(); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_remove(); o.select_set(False); sc.frame_set(1); o.matrix_world = M; bpy.context.view_layer.update(); _body(o, 'PASSIVE', 'MESH'); o.rigid_body.mesh_source = 'BASE'
        placed += [(M @ v.co, 0) for v in o.data.vertices]; out[name] = [kind, seed, [round(v, 5) for v in M.translation], [round(v, 5) for v in M.to_euler()]]; print('settled', name, out[name][2], flush=True)
    return out


def sink_things(seed=4):
    """what stands in his sink, bottom first; positions from the middle of the basin, z from the counter top"""
    rnd = random.Random(seed); L = []; low = -BASIN['deep'] + .05
    def add(kind, x, y, z=low, tilt=.0, n=None): L.append((f'{kind}{n or len(L)}', kind, 11 + len(L), (x, y, z), (rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), rnd.uniform(0, 6.3))))
    add('pot', -.30, .08); add('plate', .16, .03); add('plate', -.05, -.08, tilt=.1); add('bowl', .34, -.10); add('plate', .28, .08, low + .06, .25); add('plate', -.12, .10, low + .08, .3)
    add('bowl', -.34, -.14); add('plate', .06, -.04, low + .13, .2); add('plate', -.20, -.06, low + .15, .35); add('mug', .38, .12, low + .12); add('bowl', .18, -.02, low + .19, .3); add('plate', -.02, .06, low + .23, .12)
    add('mug', -.30, .06, low + .26, .5); add('culture', -.02, .02, low + .30, .05); add('culture', -.015, .025, low + .34, .05); add('culture', -.025, .015, low + .38, .05); add('culture', .22, -.08, low + .30, .2); add('culture', -.18, -.12, low + .26, .25)
    add('spoon', .10, -.14, low + .30, .3); add('spoon', -.12, -.02, low + .40, .3); 
    for x, y, t in ((-.10, .05, .25), (.12, .06, .15), (-.04, -.06, .1), (.02, .08, .2), (-.14, .00, .2), (.08, -.02, .1)): add('plate', x, y, low + .5, t)
    add('bowl', -.06, .03, low + .6, .15); add('mug', .10, .07, low + .65, .4); add('plate', -.01, .03, low + .7, .08); add('culture', -.03, .02, low + .75, .04); add('culture', -.025, .025, low + .8, .04); add('spoon', .04, -.02, low + .85, .2)
    for k, (x, y) in enumerate(((.20, -.10), (.205, -.095), (.195, -.10), (-.10, -.12), (-.095, -.115))): add('culture', x, y, low + .9, .03)   # the worst, on top where they are seen
    L.append(('added', 'culture', 41, (.06, -.06, low + 1), (0, 0, 0))); L.append(('tossed', 'culture', 41, (.0, .04, low + 1), (0, 0, 1.0)))
    add('plate', .66, .02, .08); add('plate', .66, .03, .12, .04); add('bowl', .66, .0, .18, .04)
    return L


def sink_walls():
    w, d, h = BASIN['w'], BASIN['d'], BASIN['deep']
    return [((w + .1, d + .1, .1), (0, 0, -h - .05)), ((.05, d + .1, h), (-w / 2 - .025, 0, -h / 2)), ((.05, d + .1, h), (w / 2 + .025, 0, -h / 2)),
            ((w + .1, .05, h), (0, -d / 2 - .025, -h / 2)), ((w + .1, .05, h), (0, d / 2 + .025, -h / 2)), ((.36, d + .1, .06), (w / 2 + .23, 0, -.03))]   # the last is the draining board


def tower(name='dish_tower', n=10, top=False, lean=0.0):
    """used lab dishes stacked on the counter, origin under the lowest; top: the one he adds is on it"""
    R = bpy.data.objects.new(name, None); sbl.link(R); rnd = random.Random(8)
    for k in range(n + bool(top)):
        d = build('culture', f'tower{k}', 41 if k == n else 60 + k); d.root.parent = R; d.root.location = ((0 if k == n else rnd.uniform(-.008, .008)) + lean * (k / n) ** 2, 0 if k == n else rnd.uniform(-.008, .008), k * .029)
    fur = [ml.get('ceramic', c, f'goo{i}', rough=.3) for i, c in enumerate(('#6f9a3a', '#3f6a2c', '#c9b23a', '#8a5a2a'))]
    def goo(x, y, z, r, h, mat): o = sbl.sphere('goo', r=(r, r, h), loc=(x, y, z), mat=mat, seg=10, rings=6); o.parent = R
    for k in range(n):   # what spilt over the rims: a stack of clean glass reads as pancakes
        for _ in range(3):
            a = rnd.uniform(-3.0, -.15); x, y, z, m_ = lean * (k / n) ** 2 + .094 * math.cos(a), .094 * math.sin(a), k * .029 + rnd.uniform(.008, .026), rnd.choice(fur)
            goo(x, y, z, rnd.uniform(.012, .024), rnd.uniform(.007, .012), m_)
            if rnd.random() < .35: goo(x, y, z - .02, .006, .02, m_)
    hi = (n + bool(top) - 1) * .029 + .03
    for _ in range(60):
        a, d_ = rnd.uniform(0, 6.3), .06 * rnd.random() ** .5; goo(lean + d_ * math.cos(a), d_ * math.sin(a), hi + rnd.uniform(0, .02) * (1 - d_ / .07), .013, .012, fur[rnd.randrange(2)])
    return R


def lone(name='lone_dish', d=(0, 0, 0)):
    """one lab dish by itself: opts d moves it, so a flight is a list of states"""
    R = bpy.data.objects.new(name, None); sbl.link(R); q = build('culture', 'flyer', 41); q.root.parent = R; q.root.location = d; q.root.scale = (1.5, 1.5, 1.5); return R   # in the air it must read on a phone


SETTLED = os.path.join(HERE, 'settled', 'sink.json')


def heap(name='dish_heap', having=()):
    """the settled heap; each dish is its own thing, so it can be moved and checked alone. having: which of the two that arrive during the film already lie there"""
    R = bpy.data.objects.new(name, None); sbl.link(R)
    for k, (kind, seed, loc, rot) in json.load(open(SETTLED)).items():
        if k in ('added', 'tossed') and k not in having: continue
        d = build(kind, k, seed); d.root.parent = R; d.root.location = loc; d.root.rotation_euler = rot
    return R


if __name__ == '__main__':
    assert sys.argv[1] == 'settle'
    sbl.reset(); os.makedirs(os.path.dirname(SETTLED), exist_ok=True); json.dump(settle(sink_things(), sink_walls()), open(SETTLED, 'w'), indent=1)
