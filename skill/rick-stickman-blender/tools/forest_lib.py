"""forest_lib: organic trees, understory, forest floor and camera-aware forest layout (replaces block / icosphere trees).

WHY: foliage used to be faceted icospheres on thin poles. Here foliage is built from real leaf polygons (species-shaped, bent along the midrib) grown on a
hierarchical branch skeleton (trunk -> primary -> secondary -> tertiary), with a smooth lumpy core that closes the gaps, three tonal shades, and a lit-top / shaded-belly rule.

Public API (all return a root empty; run inside bpy):
  tree(species, h=None, seed=1, lod='mid', autumn=0.0, mature=False)  species: oak birch maple poplar willow pine spruce
  shrub, sapling, grass_clump, leaf_litter, twig, root, moss, mushroom, rock, log, canopy_mass
  LODS: 'hi' (hero, inspectable from any angle), 'mid' (detailed canopy), 'lo' (bigger leaf cards, fewer branch levels), 'far' (canopy masses, silhouette only)
  forest_ground(ctx, spec) / build_forest(ctx, spec): camera-aware layout in 4 zones (edge, mid, dense, far) + floor; spec['forest'] = preset name or dict (see FOREST_TYPES)
  register(): puts every kind into assets_lib.CATALOGUE (done on import).
Self-test / sheet: python3 scenes/forest_sheet.py (species x lod contact sheet)."""
import bpy, bmesh, math, random
from mathutils import Vector
import sbl, materials_lib as ml, assets_lib as al, lighting_rigs as lr
from assets_lib import Rig, _mat, _shade

# ---------------------------------------------------------------------------- primitives
def _noise(p, s=0.0, f=1.0):
    x, y, z = p[0] * f, p[1] * f, p[2] * f
    return (math.sin(x * 1.7 + s) + math.sin(y * 2.3 + s * 1.3) + math.sin(z * 1.9 + s * 0.7) + math.sin((x + y + z) * 1.1 + s * 2.1) + 0.5 * math.sin((x - y) * 3.1 + s)) / 4.5


def _obj(name, verts, faces, mats, midx, smooth):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for m in mats: me.materials.append(m)
    for i, pl in enumerate(me.polygons): pl.material_index = midx[i]; pl.use_smooth = smooth[i]
    ob = bpy.data.objects.new(name, me); sbl.link(ob); return ob


def _tube(R, pts, radii, mat, seg=7, rnd=None, jitter=0.06, flat=0.9, name='limb'):
    """lofted tube through a polyline with parallel-transport frames and per-vertex radius jitter: continuous, smooth, irregular cross-section"""
    bm = bmesh.new(); rings = []; pu = None; P = [Vector(p) for p in pts]
    for i, (p, r) in enumerate(zip(P, radii)):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))).normalized() if pu is None else (pu - d * pu.dot(d)).normalized(); pu = u; v = d.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(math.tau * k / seg) + v * math.sin(math.tau * k / seg) * flat) * r * (1 + (jitter * (rnd.random() - 0.5) * 2 if rnd else 0))) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg): bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    tip = bm.verts.new(P[-1] + (P[-1] - P[-2]).normalized() * radii[-1] * 0.6)
    for k in range(seg): bm.faces.new((rings[-1][k], rings[-1][(k + 1) % seg], tip))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); sbl.link(ob); return R._add(ob, (0, 0, 0), (0, 0, 0))


LEAF = {   # outline (u along the leaf, v across), centre point used as the raised midrib
    'oak': ([(0, 0), (.15, -.3), (.28, -.55), (.4, -.35), (.55, -.5), (.68, -.28), (.85, -.3), (1, 0), (.85, .3), (.68, .28), (.55, .5), (.4, .35), (.28, .55), (.15, .3)], .45, 0.55),
    'maple': ([(0, 0), (.12, -.25), (.15, -.7), (.38, -.42), (.62, -.85), (.7, -.3), (1, 0), (.7, .3), (.62, .85), (.38, .42), (.15, .7), (.12, .25)], .4, 0.62),
    'birch': ([(0, 0), (.3, -.5), (.5, -.3), (.7, -.42), (1, 0), (.7, .42), (.5, .3), (.3, .5)], .45, 0.5),
    'poplar': ([(0, 0), (.15, -.55), (.55, -.6), (1, 0), (.55, .6), (.15, .55)], .5, 0.55),
    'willow': ([(0, 0), (.3, -.14), (.7, -.12), (1, 0), (.7, .12), (.3, .14)], .5, 0.18),
    'frond': ([(0, 0)] + [(k / 8, -.26 * math.sin(math.pi * k / 8) ** .8 * (1 if k % 2 else .62)) for k in range(1, 8)] + [(1, 0)] + [(k / 8, .26 * math.sin(math.pi * k / 8) ** .8 * (1 if k % 2 else .62)) for k in range(7, 0, -1)], .5, 0.5),
}
SPECIES = {   # h range, trunk radius, clear trunk fraction, primaries, polar angle deg, primary length / h, levels, cluster radius / h, leaf shape, leaf length, leaves per cluster, colours
    'oak':    dict(h=(7.5, 10), tr=.30, clear=.28, prim=(5, 7), ang=(40, 70), plen=.42, lvl=3, cr=.15, leaf='oak', L=.55, n=60, bark='#5a4430', col='#4f8a2c', up=.35, wob=.8, droop=.0, shape='round'),
    'birch':  dict(h=(8, 11), tr=.13, clear=.36, prim=(6, 9), ang=(22, 48), plen=.34, lvl=3, cr=.095, leaf='birch', L=.34, n=80, core=.5, coremi=1, bark='#e9e5da', col='#86b043', up=.45, wob=.9, droop=.45, shape='narrow'),
    'maple':  dict(h=(7, 9.5), tr=.26, clear=.30, prim=(5, 7), ang=(35, 62), plen=.40, lvl=3, cr=.16, leaf='maple', L=.62, n=55, bark='#6a5240', col='#5a9a34', up=.30, wob=.7, droop=.0, shape='round'),
    'poplar': dict(h=(10, 14), tr=.20, clear=.16, prim=(11, 15), ang=(12, 28), plen=.15, lvl=2, cr=.085, leaf='poplar', L=.46, n=70, core=.6, bark='#7a6a56', col='#6aa03a', up=.9, wob=.5, droop=.0, shape='column'),
    'willow': dict(h=(6, 8.5), tr=.34, clear=.16, prim=(4, 6), ang=(32, 55), plen=.55, lvl=2, cr=.1, leaf='willow', L=1.1, n=110, core=0, bark='#5c4c38', col='#8fb24a', up=.5, wob=.7, droop=.0, shape='weeping'),
    'pine':   dict(h=(10, 14), tr=.22, clear=.55, prim=(7, 10), ang=(62, 85), plen=.22, lvl=2, cr=.09, leaf='frond', L=.34, n=90, core=.22, coremi=2, bark='#7a4c30', col='#3a6a3c', up=.15, wob=.5, droop=.1, shape='umbrella'),
    'spruce': dict(h=(9, 13), tr=.20, clear=.08, prim=(5, 6), ang=(75, 95), plen=.26, lvl=1, cr=.07, leaf='frond', L=.28, n=100, core=.22, coremi=2, bark='#4d3a2c', col='#2b5a3e', up=-.1, wob=.3, droop=.35, shape='cone'),
}
FALL = {'oak': ('#a8641f', '#c98a2c', '#7b4a1c'), 'birch': ('#dcb12c', '#e8c84a', '#b88a20'), 'maple': ('#c8401c', '#e0701f', '#d8a020'), 'poplar': ('#d6b030', '#e8d048', '#a8901f'), 'willow': ('#c8b040', '#b09a30', '#d8c860'), 'pine': ('#3a6a3c',) * 3, 'spruce': ('#2b5a3e',) * 3}


def _hex(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _lerp(a, b, t):
    A, B = _hex(a), _hex(b); return '#%02x%02x%02x' % tuple(int(255 * (x + (y - x) * t)) for x, y in zip(A, B))


def _leafmats(sp, rnd, autumn=0.0, tint=None, tag='leaf'):
    """5 tonal materials: light, mid, dark + 2 hue variants (autumn: reds / ochres). Per-tree hue jitter keeps neighbours different."""
    S = SPECIES[sp]; base = _shade(S['col'], 1.0, rnd.uniform(-.03, .03), rnd.uniform(.9, 1.12))
    if tint: base = _lerp(base, tint[0], tint[1])
    cols = [_shade(base, 1.3, .01), _shade(base, 1.05), _shade(base, .8, -.02, 1.05), _shade(base, 1.08, .045), _shade(base, .9, -.045)]
    if autumn > 0:
        fa = FALL[sp]; cols = [_lerp(c, fa[i % 3], min(1, autumn * (0.85 + 0.15 * (i % 2)))) for i, c in enumerate(cols)]
    return [_mat('leaves', c, f'{tag}{i}') for i, c in enumerate(cols)]


class Batch:
    """accumulates leaf polygons into one mesh (+ optional smooth core masses): one object per cluster"""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []

    def leaf(s, shape, p, d, side, L, W, mi, fold=.22, droop=.25):
        pts, cu, rib = LEAF[shape]; n = d.cross(side).normalized(); b = len(s.v)
        def at(u, v, zr=0.0): return p + d * (u * L) + side * (v * W * L) + n * (-abs(v) * fold * W * L + zr * L * .05) + Vector((0, 0, -1)) * droop * (u * u) * L * .5
        for (u, v) in pts: s.v.append(at(u, v))
        s.v.append(at(cu, 0, rib)); c = len(s.v) - 1
        for i in range(len(pts)): s.f.append((c, b + i, b + (i + 1) % len(pts))); s.m.append(mi); s.sm.append(False)

    def blob(s, c, r, mi, rnd, amp=.22, sub=2, f=1.3, basis=None):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); seed = rnd.uniform(0, 50); verts = []
        for v in bm.verts:
            q = v.co.copy(); k = 1 + amp * _noise(q * 1, seed, f * 1.6); x, y, z = q.x * r[0] * k, q.y * r[1] * k, q.z * r[2] * k
            w = Vector((x, y, z))
            if basis: w = basis[0] * x + basis[1] * y + basis[2] * z
            v.co = w + c
        b0 = len(s.v); idx = {v.index: b0 + i for i, v in enumerate(bm.verts)}; s.v += [v.co.copy() for v in bm.verts]
        for fc in bm.faces: s.f.append(tuple(idx[v.index] for v in fc.verts)); s.m.append(mi); s.sm.append(True)
        bm.free()

    def build(s, R, name, mats):
        if s.v: R._add(_obj(name, s.v, s.f, mats, s.m, s.sm), (0, 0, 0), (0, 0, 0))


def _cluster(R, c, rad, sp, mats, rnd, lod, basis=None, hang=0.0, tier=0.5, shape=None, nmul=1.0, Lmul=1.0):
    """one foliage mass: smooth lumpy dark core (closes gaps) + leaves on a noisy shell; light on top, dark underneath. rad=(a,b,c) ellipsoid radii, basis=orientation."""
    S = SPECIES[sp]; shape = shape or S['leaf']; B = Batch(); c = Vector(c); basis = basis or (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    n = int(S['n'] * nmul * {'hi': 1.3, 'mid': 1.0, 'lo': .8, 'far': .3}[lod] * max(.45, (rad[0] * rad[1] * rad[2]) ** (1 / 3) / (S['cr'] * 9)) ** .0 * 1.0)
    Lm = {'hi': 1.0, 'mid': 1.25, 'lo': 1.5, 'far': 3.0}[lod] * Lmul
    if S.get('core', .72) > 0: B.blob(c, tuple(x * S.get('core', .72) for x in rad), S.get('coremi', 1), rnd, amp=.28, sub=1 if lod in ('lo', 'far') else 2, basis=basis)
    for _ in range(n):
        th = rnd.uniform(0, math.tau); ph = math.acos(rnd.uniform(-.85, 1)); rr = rnd.uniform(.62, 1.05)
        o = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        k = 1 + .3 * _noise(o, c.x + c.y, 1.7); loc = c + basis[0] * o.x * rad[0] * rr * k + basis[1] * o.y * rad[1] * rr * k + basis[2] * o.z * rad[2] * rr * k
        outn = (basis[0] * o.x / max(rad[0], .01) + basis[1] * o.y / max(rad[1], .01) + basis[2] * o.z / max(rad[2], .01)).normalized()
        d = (outn * .7 + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.6, .8))) * .55 + Vector((0, 0, -1)) * hang).normalized()
        side = d.cross(Vector((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 1))).normalized(); lit = outn.z * .7 + (tier - .5) * .6 + rnd.uniform(-.25, .25)
        mi = 0 if lit > .42 else (2 if lit < -.12 else (1 if rnd.random() < .6 else rnd.choice((3, 4)))); L = S['L'] * Lm * rnd.uniform(.75, 1.2)
        B.leaf(shape, loc, d, side, L, LEAF[shape][2], mi, droop=.25 + hang * .6)
    B.build(R, 'foliage', mats)


# ---------------------------------------------------------------------------- trees
def tree(species='oak', h=None, seed=1, lod='mid', autumn=0.0, mature=False, tint=None, name=None):
    S = SPECIES[species]; rnd = random.Random(seed * 7919 + hash(species) % 997); h = h or rnd.uniform(*S['h']) * (1.25 if mature else 1.0)
    R = Rig(name or f'tree_{species}_{seed}'); bark = _mat('wood', _shade(S['bark'], rnd.uniform(.85, 1.1)), 'bark'); mats = _leafmats(species, rnd, autumn, tint); seg = 8 if lod in ('hi', 'mid') else 5
    if lod == 'far': return canopy_mass(species, h, seed, autumn, tint, name=name or f'tree_{species}_{seed}')
    tr = S['tr'] * h / 9 * (1.3 if mature else 1.0) * rnd.uniform(.9, 1.15); lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * h * rnd.uniform(.0, .05 if species != 'birch' else .1)
    zs = [-.06, .12, .4, h * .12, h * .3, h * .5, h * .7, h * .88, h]; top_t = 1.0 if S['shape'] not in ('weeping',) else .72; zs = [z * top_t if i > 3 else z for i, z in enumerate(zs)]
    pts = []; rs = []
    for z in zs:
        t = max(0, z) / (h * top_t); o = lean * t * t + Vector((_noise((0, 0, z), seed, .8) * h * .03, _noise((z, 0, 0), seed + 3, .8) * h * .03, 0)); pts.append((o.x, o.y, z))
        rs.append(tr * (.18 + .82 * (1 - t) ** 1.15) * (1 + .7 * math.exp(-max(z, 0) / .35)))
    _tube(R, pts, rs, bark, seg=seg, rnd=rnd, jitter=.07, name='trunk')
    for i in range(5 if lod != 'lo' else 3):   # buttress roots: the trunk visibly grips the ground
        a = i * math.tau / 5 + rnd.uniform(-.3, .3); ln = tr * rnd.uniform(2.2, 4.0); c, s_ = math.cos(a), math.sin(a)
        _tube(R, [(c * tr * .5, s_ * tr * .5, .35 * tr * 3), (c * tr * 1.3, s_ * tr * 1.3, .12 * tr * 3), (c * ln, s_ * ln, -.03)], [tr * .42, tr * .26, tr * .08], bark, seg=5, rnd=rnd, name='root')
    top = Vector(pts[-1]); cap = {'hi': 3, 'mid': 3, 'lo': 2}.get(lod, 2); lvl_max = min(S['lvl'], cap); crad = S['cr'] * h
    def clus(c, k, basis=None, rad=None, **kw):
        r_ = crad * [1.0, .7, .5][min(k, 2)] * rnd.uniform(.85, 1.15); stretch = {'column': (1.0, 1.0, 1.3), 'weeping': (1, 1, .9), 'umbrella': (1.5, 1.5, .5), 'cone': (1.2, 1.2, .6), 'narrow': (1, 1, 1.1)}.get(S['shape'], (1.15, 1.15, .85))
        _cluster(R, c, rad or tuple(r_ * x for x in stretch), species, mats, rnd, lod, basis=basis, tier=(c[2] / h), **kw)
    def branch(p0, d, L, r0, lv):
        P = [Vector(p0)]; dd = Vector(d).normalized()
        for _ in range(4):
            dd = (dd + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * S['wob'] * .22 + Vector((0, 0, 1)) * S['up'] * .2 - Vector((0, 0, 1)) * S['droop'] * .2 * lv).normalized(); P.append(P[-1] + dd * L / 4)
        R_ = [r0 * (1 - .6 * i / 4) for i in range(5)]; _tube(R, P, R_, bark, seg=max(4, seg - 2), rnd=rnd, jitter=.05, name='branch')
        if lv < lvl_max:
            for _ in range(rnd.randint(2, 3) if lv == 1 else 2):
                t = rnd.uniform(.38, .92); i = min(3, int(t * 4)); base = P[i] + (P[i + 1] - P[i]) * (t * 4 - i); perp = dd.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, 1)))).normalized()
                a = math.radians(rnd.uniform(28, 62)); branch(base, dd * math.cos(a) + perp * math.sin(a), L * rnd.uniform(.42, .58), R_[i] * .62, lv + 1)
            if lv == 1 and S['shape'] in ('round', 'narrow', 'weeping'): clus(P[2] + Vector((0, 0, crad * .2)), 1)
        else:
            clus(P[-1] + dd * crad * .25, lv)
            if S['shape'] == 'weeping': clus(P[-1] + dd * crad * .3 + Vector((0, 0, -crad * 1.5)), 2, rad=(crad * .5, crad * .5, crad * 1.7), hang=.9)
    if S['shape'] == 'cone' or S['shape'] == 'umbrella':   # whorls of drooping boughs: conifers are not just round trees
        z0 = max(1.1, h * S['clear']); n_w = int((h - z0) / (.75 if S['shape'] == 'cone' else 1.0)) + 1
        for w in range(n_w):
            t = w / max(1, n_w - 1); z = z0 + (h * .96 - z0) * t; wid = (S['plen'] * h) * ((1 - t) ** .9 + .12) * (1 if S['shape'] == 'cone' else rnd.uniform(.7, 1.2)); a0 = rnd.uniform(0, math.tau)
            for k in range(rnd.randint(4, 6)):
                a = a0 + k * math.tau / 5 + rnd.uniform(-.25, .25); dirh = Vector((math.cos(a), math.sin(a), -S['droop'] + .12 * t - (.3 * (1 - t) if S['shape'] == 'cone' else -.05))).normalized(); o = Vector(pts[min(8, int(z / h * 8))]); p0 = Vector((o.x, o.y, z))
                tip = p0 + dirh * wid; tip.z = max(tip.z, .25); mid = p0 + dirh * wid * .5 + Vector((0, 0, wid * .05)); _tube(R, [p0, mid, tip], [tr * .25 * (1 - t * .6), tr * .15, tr * .04], bark, seg=4, rnd=rnd, name='bough')
                ex = dirh; ey = ex.cross(Vector((0, 0, 1))).normalized(); ez = ey.cross(ex).normalized(); rr = wid * (.62 if S['shape'] == 'cone' else .5)
                _cluster(R, p0 + dirh * wid * .58, (rr, rr * .55 if S['shape'] == 'cone' else rr * .8, rr * .2), species, mats, rnd, lod, basis=(ex, ey, ez), tier=t, **(dict(nmul=.35, Lmul=1.6) if lod == 'lo' else dict(nmul=.9)))   # a conifer has some 40 boughs: far ones get few, longer sprays
        _cluster(R, top + Vector((0, 0, h * .03)), (h * .035, h * .035, h * .07) if S['shape'] == 'cone' else (h * .09, h * .09, h * .05), species, mats, rnd, lod, tier=1.0, nmul=.6)
    else:
        npr = rnd.randint(*S['prim']); ga = rnd.uniform(0, math.tau); z0 = h * S['clear']
        for i in range(npr):
            t = (i + .5) / npr; z = z0 + (h * top_t * .93 - z0) * t ** .85; ga += 2.399 + rnd.uniform(-.25, .25); lo_, hi_ = S['ang']; ang = math.radians(lo_ + (hi_ - lo_) * (1 - t) ** .8 + rnd.uniform(-5, 5))
            fac = {'round': math.sin(math.pi * (.15 + .75 * t)), 'narrow': 1 - .5 * t, 'column': 1.0, 'weeping': 1.0}[S['shape']]; L = S['plen'] * h * max(.35, fac) * rnd.uniform(.82, 1.18)
            o = Vector(pts[min(8, max(0, int(z / (h * top_t) * 8)))]); p0 = Vector((o.x, o.y, z)); d = Vector((math.sin(ang) * math.cos(ga), math.sin(ang) * math.sin(ga), math.cos(ang)))
            branch(p0, d, L, tr * (.34 - .14 * t) * 1.0, 1)
        clus(top + Vector((0, 0, crad * .3)), 0)
    return R.root


def canopy_mass(species, h, seed, autumn=0.0, tint=None, name=None):
    """far LOD: trunk + noisy leafy masses (no individual leaves), recognisable per-species silhouette, tinted toward the haze"""
    S = SPECIES[species]; rnd = random.Random(seed * 131 + 7); R = Rig(name or f'mass_{species}_{seed}'); mats = _leafmats(species, rnd, autumn, tint); bark = _mat('wood', S['bark'], 'bark'); B = Batch()
    _tube(R, [(0, 0, -.05), (0, 0, h * .55), (0, 0, h * .8)], [S['tr'] * h / 9, S['tr'] * h / 9 * .5, S['tr'] * h / 9 * .25], bark, seg=5, name='trunk')
    cr = S['cr'] * h * 4.2
    if S['shape'] in ('cone', 'umbrella'):
        for i in range(4 if S['shape'] == 'cone' else 3):
            t = i / 3; z = h * (S['clear'] * .6 + (.9 - S['clear'] * .6) * t); r_ = cr * (1.05 - .8 * t) * (1 if S['shape'] == 'cone' else .8); B.blob(Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), z)), (r_, r_, r_ * (.55 if S['shape'] == 'cone' else .35)), 0 if t > .6 else (1 if t > .25 else 2), rnd, amp=.3, sub=1)
    else:
        sx = {'column': (.5, 1.9), 'narrow': (.8, 1.2), 'weeping': (1.1, 1.0)}.get(S['shape'], (1.15, .95))
        for i in range(rnd.randint(4, 6)):
            a = rnd.uniform(0, math.tau); rr = cr * rnd.uniform(0, .55) * sx[0]; z = h * (.62 + rnd.uniform(-.12, .26)) * (1 if sx[1] < 1.5 else 1.0)
            B.blob(Vector((math.cos(a) * rr, math.sin(a) * rr, z)), (cr * rnd.uniform(.55, .85) * sx[0], cr * rnd.uniform(.55, .85) * sx[0], cr * rnd.uniform(.5, .75) * sx[1]), 0 if z > h * .72 else (1 if rnd.random() < .6 else 2), rnd, amp=.32, sub=2, f=1.8)
    B.build(R, 'crown', mats); return R.root


# ---------------------------------------------------------------------------- understory + floor
def shrub(name='shrub', r=.7, seed=1, species='oak', lod='mid', tint=None, autumn=0.0):
    rnd = random.Random(seed * 17); R = Rig(name); S = SPECIES[species]; mats = _leafmats(species, rnd, autumn, tint, 'shr'); bark = _mat('wood', '#5a4630', 'bark')
    for i in range(rnd.randint(4, 6)):
        a = rnd.uniform(0, math.tau); l = r * rnd.uniform(.9, 1.5); tip = Vector((math.cos(a) * r * .5, math.sin(a) * r * .5, l * .8))
        _tube(R, [(0, 0, -.02), (math.cos(a) * r * .2, math.sin(a) * r * .2, l * .4), tuple(tip)], [.03, .02, .01], bark, seg=4, name='stem')
        sp_ = dict(S); _cluster(R, tip, (r * .42, r * .42, r * .34), species, mats, rnd, 'lo' if lod == 'far' else lod, tier=.6, nmul=.45, Lmul=.55)
    return R.root


def sapling(name='sapling', h=2.0, seed=1, species='birch', lod='mid', autumn=0.0):
    rnd = random.Random(seed * 29); R = Rig(name); S = SPECIES[species]; mats = _leafmats(species, rnd, autumn, None, 'sap'); bark = _mat('wood', S['bark'], 'bark'); lean = Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0)) * h
    P = [(lean.x * t * t, lean.y * t * t, h * t) for t in (0, .3, .6, 1.0)]; _tube(R, P, [.035, .028, .02, .008], bark, seg=5, rnd=rnd, name='trunk')
    for i in range(rnd.randint(4, 6)):
        t = rnd.uniform(.35, 1.0); b = Vector((lean.x * t * t, lean.y * t * t, h * t)); e = b + Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, .3)))
        _tube(R, [b, (b + e) / 2 + Vector((0, 0, .05)), e], [.012, .009, .005], bark, seg=4, name='limb'); _cluster(R, e, (.22, .22, .17), species, mats, rnd, lod, tier=t, nmul=.4, Lmul=.5)
    return R.root


def grass_clump(name='grass', h=.35, seed=1, color='#5f8f36', blades=16):
    """curved tapered blades in a natural clump (not identical spikes); height is the knob: short .12 / medium .3 / tall .6"""
    rnd = random.Random(seed * 13); R = Rig(name); v = []; f = []; mi = []; mats = [_mat('grass', _shade(color, l, rnd.uniform(-.03, .03)), f'blade{i}') for i, l in enumerate((1.2, 1.0, .8))]
    for _ in range(blades):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(0, .07) * (h / .3) ** .5; bx, by = r * math.cos(a), r * math.sin(a); H = h * rnd.uniform(.55, 1.15); la = a + rnd.uniform(-.8, .8); lean = rnd.uniform(.1, .6) * H; w0 = rnd.uniform(.012, .022) * (h / .3) ** .4; sa = la + math.pi / 2
        b0 = len(v); col = rnd.randrange(3)
        for k in range(4):
            t = k / 3; off = lean * t ** 1.8; w = w0 * (1 - t) ** .75 + .0015; cx, cy, cz = bx + math.cos(la) * off, by + math.sin(la) * off, H * t * (1 - .15 * t)
            v += [(cx - math.cos(sa) * w, cy - math.sin(sa) * w, cz), (cx + math.cos(sa) * w, cy + math.sin(sa) * w, cz)]
        for k in range(3): j = b0 + 2 * k; f.append((j, j + 1, j + 3, j + 2)); mi.append(col)
    R._add(_obj('blades', v, f, mats, mi, [True] * len(f)), (0, 0, 0), (0, 0, 0)); return R.root


def leaf_litter(name='litter', species='oak', n=14, r=.42, seed=1, autumn=0.4):
    """real leaf shapes lying flat: species silhouette, size, curl, rotation, colour from dead-leaf palettes; overlapping, partly on soil, never a uniform carpet"""
    rnd = random.Random(seed * 41); R = Rig(name); sh = 'birch' if species == 'birch' else ('maple' if species == 'maple' else ('willow' if species == 'willow' else ('oak' if species in ('oak', 'poplar') else 'frond')))
    sz = {'oak': .13, 'maple': .15, 'birch': .06, 'willow': .16, 'poplar': .08, 'pine': .0, 'spruce': .0}.get(species, .1) or .1
    pal = list(FALL.get(species, FALL['oak'])) + ['#7a5a2a', '#6a4a22', '#8a7a3a'] + (['#6f9a34'] if autumn < .6 else []); mats = [_mat('leaves', _shade(c, rnd.uniform(.8, 1.15)), f'dead{i}') for i, c in enumerate(pal)]
    B = Batch()
    for _ in range(n):
        a = rnd.uniform(0, math.tau); rr = r * math.sqrt(rnd.random()); p = Vector((math.cos(a) * rr, math.sin(a) * rr, rnd.uniform(.004, .02))); ya = rnd.uniform(0, math.tau); d = Vector((math.cos(ya), math.sin(ya), rnd.uniform(-.05, .15))).normalized(); side = Vector((-math.sin(ya), math.cos(ya), 0))
        B.leaf(sh, p, d, side, sz * rnd.uniform(.7, 1.3), LEAF[sh][2], rnd.randrange(len(mats)), fold=rnd.uniform(.1, .5), droop=rnd.uniform(.0, .5))
    B.build(R, 'leaves', mats); return R.root


def twig(name='twig', seed=1, L=.9):
    rnd = random.Random(seed * 5); R = Rig(name); bark = _mat('wood', '#5a4630', 'twig'); a = rnd.uniform(0, math.tau); d = Vector((math.cos(a), math.sin(a), 0)); P = [Vector((0, 0, .012))]
    for i in range(4): d = (d + Vector((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0))).normalized(); P.append(P[-1] + d * L / 4 + Vector((0, 0, rnd.uniform(-.004, .01))))
    _tube(R, P, [.016, .013, .01, .007, .003], bark, seg=4, name='main')
    for _ in range(2):
        i = rnd.randint(1, 3); e = P[i] + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .02)).normalized() * L * .3; _tube(R, [P[i], (P[i] + e) / 2, e], [.008, .006, .003], bark, seg=4, name='fork')
    return R.root


def root(name='root', seed=1, L=1.2, r=.07):
    rnd = random.Random(seed * 23); R = Rig(name); bark = _mat('wood', '#4d3a2a', 'root'); a = rnd.uniform(0, math.tau); P = []; d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((0, 0, .03))
    for i in range(5): P.append(p.copy()); d = (d + Vector((rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), 0))).normalized(); p = p + d * L / 4 + Vector((0, 0, -.012 * i + rnd.uniform(-.01, .01)))
    _tube(R, P, [r, r * .8, r * .55, r * .35, r * .15], bark, seg=6, rnd=rnd, name='root'); return R.root


def moss(name='moss', r=.5, seed=1, color='#3f6a2a'):
    """soft mossy mound: flattened noisy blob + 3-6 small bumps (no flat polygon edge)"""
    rnd = random.Random(seed * 3); R = Rig(name); m = _mat('leaves', _shade(color, rnd.uniform(.75, 1.05)), 'moss'); B = Batch()
    B.blob(Vector((0, 0, r * .02)), (r, r * rnd.uniform(.65, .95), r * .3), 0, rnd, amp=.5, sub=2, f=3.0)
    for i in range(rnd.randint(3, 6)): a = rnd.uniform(0, math.tau); rr = r * rnd.uniform(0, .6); B.blob(Vector((math.cos(a) * rr, math.sin(a) * rr, r * .07)), (r * .2, r * .2, r * .1), 0, rnd, amp=.3, sub=1)
    B.build(R, 'moss', [m]); return R.root


def mushroom(name='mushroom', seed=1):
    rnd = random.Random(seed * 9); R = Rig(name); cap = _mat('plastic', rnd.choice(('#b8482f', '#c9a070', '#d8cfae', '#8a5a3a')), 'cap'); stem = _mat('plastic', '#e8dfc8', 'stem')
    for i in range(rnd.randint(2, 5)):
        x, y = rnd.uniform(-.1, .1), rnd.uniform(-.1, .1); hh = rnd.uniform(.04, .1); rr = rnd.uniform(.025, .055)
        _tube(R, [(x, y, 0), (x, y, hh * .5), (x, y, hh)], [rr * .35, rr * .3, rr * .28], stem, seg=6, name='stem')
        B = Batch(); B.blob(Vector((x, y, hh)), (rr, rr, rr * .55), 0, rnd, amp=.08, sub=1); B.build(R, 'cap', [cap])
    return R.root


def rock(name='rock', r=.45, seed=1, moss_cap=True):
    rnd = random.Random(seed * 3); R = Rig(name); B = Batch(); B.blob(Vector((0, 0, r * .3)), (r, r * rnd.uniform(.7, 1.0), r * .62), 0, rnd, amp=.25, sub=2, f=2.0)
    if moss_cap: B.blob(Vector((r * .1, 0, r * .72)), (r * .6, r * .5, r * .2), 1, rnd, amp=.3, sub=1)
    B.build(R, 'rock', [_mat('stone', _shade('#6c6a62', rnd.uniform(.75, 1.1)), 'rock'), _mat('leaves', '#5f8c3e', 'moss')]); return R.root


def log(name='log', L=2.2, r=.17, seed=1):
    rnd = random.Random(seed * 7); R = Rig(name); bark = _mat('wood', '#4a3626', 'bark'); P = [(-L / 2 + L * k / 5, math.sin(k * .9 + seed) * L * .02, r * (.95 - .12 * k / 5)) for k in range(6)]
    _tube(R, P, [r * (1 - .12 * k / 5) for k in range(6)], bark, seg=8, rnd=rnd, jitter=.08, flat=.9, name='trunk')
    for i in range(rnd.randint(1, 2)): x = rnd.uniform(-L * .3, L * .3); _tube(R, [(x, 0, r * 1.3), (x + .12, rnd.uniform(-.1, .1), r * 2.1)], [r * .2, r * .1], bark, seg=4, name='stub')
    B = Batch(); mt = _mat('leaves', '#5d8a3a', 'moss')
    for k in range(3): B.blob(Vector((-L * .3 + k * L * .28 + rnd.uniform(-.1, .1), 0, r * 1.55)), (L * .11, r * .8, r * .3), 0, rnd, amp=.3, sub=1)
    B.build(R, 'moss', [mt]); return R.root


# ---------------------------------------------------------------------------- registry
def register():
    for sp in SPECIES:
        al.CATALOGUE[f'tree_{sp}'] = ((lambda sp=sp: lambda **k: tree(sp, **{x: v for x, v in k.items() if x in ('h', 'seed', 'lod', 'autumn', 'mature', 'tint', 'name')}))(), (6, 6, 9), 'vegetation forest park organic')
    al.CATALOGUE.update({
        'shrub': (shrub, (1.4, 1.4, 1.0), 'vegetation understory'), 'sapling': (sapling, (.8, .8, 2.0), 'vegetation understory'), 'grass_clump': (grass_clump, (.4, .4, .4), 'vegetation ground-cover'),
        'leaf_litter': (leaf_litter, (.9, .9, .04), 'ground-cover'), 'twig': (twig, (.9, .3, .03), 'ground-cover forest'), 'root': (root, (1.2, .4, .1), 'ground-cover forest'), 'moss': (moss, (1, 1, .06), 'ground-cover'),
        'mushroom': (mushroom, (.2, .2, .1), 'ground-cover forest'), 'rock': (rock, (1, 1, .6), 'terrain'), 'log': (log, (2.2, .4, .5), 'forest deadwood'), 'canopy_mass': (lambda **k: canopy_mass(k.pop('species', 'oak'), k.pop('h', 9), k.pop('seed', 1)), (6, 6, 9), 'vegetation far')})
    al.CATALOGUE['bush'] = (lambda **k: shrub(r=k.get('r', .7), seed=k.get('seed', 1), species=k.get('species', 'oak')), (1.4, 1.4, .9), 'vegetation')
    al.CATALOGUE['sapling'] = (sapling, (.8, .8, 2.0), 'vegetation understory')


# ---------------------------------------------------------------------------- lighting presets (added to lighting_rigs.RIGS)
def _rigs():
    B = lr.RIGS
    B['forest_bright'] = dict(B['bright_day'], key=(52, 50, 8.0, '#fff1d2', 1.2), amb=(1.8, '#d2e6bc'), ev=.3, haze=('#c8dcc0', .30), grade=((0.99, 1.0, .99), (1.04, 1.02, .95), 1.10), tod='day')
    B['forest_dense'] = dict(B['bright_day'], key=(40, 38, 6.0, '#f4ecc8', 1.0), fill=.55, fill_col='#a9ccaa', amb=(1.9, '#b4d4aa'), ev=.7, haze=('#9fb8a4', .45), grade=((.98, 1.0, .99), (1.04, 1.03, .97), 1.08), tod='day')
    B['forest_autumn'] = dict(B['autumn'], key=(58, 26, 8.0, '#ffc47e', 1.4), amb=(1.5, '#e6c898'), ev=.6, haze=('#dcc7a0', .40), grade=((1.0, .99, .97), (1.06, 1.0, .90), 1.10))
    B['forest_misty'] = dict(B['overcast'], key=(35, 62, 2.6, '#e6eee8', 10.0), fill=.6, fill_col='#d6e2dc', amb=(2.6, '#d8e4dc'), ev=.7, haze=('#d3dfda', .80), mist=(2.5, 34.0), grade=((.99, 1.0, 1.01), (1.0, 1.01, 1.0), .92), tod='overcast')
    B['forest_golden'] = dict(B['golden_hour'], ev=.2, haze=('#f0cf9a', .50))
_rigs()

# ---------------------------------------------------------------------------- layout
FOREST_TYPES = {   # species weights per zone, understory densities, ground colours, theme (lighting rig), autumn 0..1
    'summer':  dict(theme='forest_bright', zones=dict(edge=dict(oak=3, birch=2, maple=1), mid=dict(oak=3, maple=2, birch=2, poplar=1), dense=dict(oak=3, maple=2, poplar=1, birch=1), far=dict(oak=3, maple=2, poplar=2)), autumn=0.0, soil='#5c4630',
                    floor=dict(grass=1.0, fern=.5, shrub=.9, litter=.35, moss=.5, mush=.15, twig=.5, rock=.5), tree_h=1.0, spacing=3.0, density=.8),
    'dense':   dict(theme='forest_dense', zones=dict(edge=dict(spruce=3, oak=1, birch=1), mid=dict(spruce=3, pine=2, oak=1), dense=dict(spruce=4, pine=2), far=dict(spruce=4, pine=2)), autumn=0.0, soil='#3f3126',
                    floor=dict(grass=.35, fern=1.2, shrub=.6, litter=.9, moss=1.2, mush=.5, twig=1.0, rock=.9), tree_h=1.1, spacing=2.6, density=1.0),
    'autumn':  dict(theme='forest_autumn', zones=dict(edge=dict(birch=3, maple=2, oak=1), mid=dict(maple=3, birch=2, oak=2, poplar=1), dense=dict(maple=3, oak=3, birch=1), far=dict(maple=3, oak=2, poplar=2)), autumn=.85, soil='#5a4028',
                    floor=dict(grass=.5, fern=.4, shrub=.7, litter=1.4, moss=.3, mush=.3, twig=.8, rock=.5), tree_h=1.0, spacing=3.2, density=.75),
    'misty':   dict(theme='forest_misty', zones=dict(edge=dict(birch=4, spruce=1), mid=dict(birch=3, spruce=2, willow=1, poplar=1), dense=dict(spruce=3, birch=2, pine=1), far=dict(spruce=3, birch=2, poplar=1)), autumn=0.1, soil='#4a3d2e',
                    floor=dict(grass=.8, fern=.9, shrub=.7, litter=.55, moss=1.0, mush=.4, twig=.6, rock=.7), tree_h=1.05, spacing=3.0, density=.8),
}


class Pool:
    """prototype pool: N seeded variants per (species, lod), then linked duplicates (shared mesh data) -> cheap instancing, no visible repetition"""
    def __init__(s, nvar=5): s.protos = {}; s.nvar = nvar

    def get(s, key, build, rnd):
        L = s.protos.setdefault(key, [])
        if len(L) < s.nvar: p = build(len(L) + 1); L.append(p); return p
        return rnd.choice(L)

    def place(s, proto, x, y, z, yaw, scale, squash=1.0):
        o = bpy.data.objects.new(proto.name + '_i', None); sbl.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, yaw); o.scale = (scale, scale, scale * squash)
        for ch in proto.children_recursive:
            if ch.type == 'MESH': c = bpy.data.objects.new(ch.name + '_i', ch.data); sbl.link(c); c.parent = o; c.matrix_basis = ch.matrix_basis.copy()
        return o

    def hide(s):
        for L in s.protos.values():
            for p in L:
                for ch in p.children_recursive: ch.hide_render = True; ch.hide_viewport = True
                p.hide_render = True


def _wchoice(rnd, w):
    k = list(w); t = rnd.random() * sum(w.values())
    for s_ in k:
        t -= w[s_]
        if t <= 0: return s_
    return k[-1]


def forest_ground(ctx, spec):
    ft = _ftype(spec); g = spec.get('ground', {})
    m = ml.get('soil', g.get('color') or ft['soil'], region='ground', scale=.9, variation=1.0, wear=.35, bump=.5)
    o = sbl.plane('ground', size=(500, 500), loc=(0, 0, -.012), mat=m); ctx.layers['terrain'] += 1; return o


def _ftype(spec):
    f = spec.get('forest', 'summer'); base = dict(FOREST_TYPES[f if isinstance(f, str) else f.get('type', 'summer')])
    if isinstance(f, dict):
        for k, v in f.items():
            if isinstance(v, dict) and isinstance(base.get(k), dict): base[k] = dict(base[k], **v)
            else: base[k] = v
    return base


def _seg_d(x, y, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]; dx, dy = bx - ax, by - ay; t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0))); return math.hypot(x - (ax + t * dx), y - (ay + t * dy))


def build_forest(ctx, spec):
    """camera-aware, zoned forest. Zones around the focus (subject / cameras): edge 0-14 m (irregular, visible trunks, shrubs), mid 14-38 (overlapping canopies), dense 38-85 (mature, layered),
    far 85-200 (canopy masses, hazed). Density follows a noise field (clearings + thickets), trunks keep a Poisson spacing, 2 framing trunks per camera, the camera->subject corridor stays open.
    Understory is a fan 1-12 m ahead of each camera (grass heights mixed, ferns, shrubs, saplings, rocks, logs, roots, twigs, moss, litter in blotches, mushrooms)."""
    ft = _ftype(spec); rnd = random.Random(spec.get('seed', 1) + 11); P = Pool(nvar=spec.get('variants', 4)); fl = ft['floor']; au = ft['autumn']; dens = ft['density'] * spec.get('density', 1.0)
    pts = [p for sp in ctx.subjects.values() for p in sp] or [(0, 0, 0)]; fx = sum(p[0] for p in pts) / len(pts); fy = sum(p[1] for p in pts) / len(pts)
    cams = [c for c in ctx.cams.values() if c['loc'][2] < 12]; occ = []
    def free(x, y, r=1.2):   # crowns reach 4-5 m: keep trees off the camera and well off the camera->subject line so the sky / light reaches the character
        return not ctx.avoid(x, y) and all(math.hypot(x - c['loc'][0], y - c['loc'][1]) > 6.5 for c in cams) and all(_seg_d(x, y, c['loc'], (fx, fy)) > 3.6 for c in cams) and all(math.hypot(x - a, y - b) > max(r, rr) for a, b, rr in occ[-400:])
    def tree_at(sp, x, y, lod, scale=1.0, mature=False, tint=None):
        h = rnd.uniform(*SPECIES[sp]['h']) * ft['tree_h'] * scale; p = P.get((sp, lod, mature, tint is None), lambda v: tree(sp, h=h, seed=v * 13 + len(sp), lod=lod, autumn=au, mature=mature, tint=tint, name=f'tree_{sp}_{lod}'), rnd)
        o = P.place(p, x, y, -.02, rnd.uniform(0, math.tau), rnd.uniform(.85, 1.2) * scale * (h / max(1e-3, h)), rnd.uniform(.9, 1.1)); ctx.layers['vegetation' if lod != 'far' else 'background'] += 1; return o
    # framing trunks: vertical anchors at the screen edges, 4-9 m ahead of each camera
    for c in cams:
        ang = math.atan2(c['target'][1] - c['loc'][1], c['target'][0] - c['loc'][0])
        for side in (-1, 1):
            a = ang + side * math.radians(rnd.uniform(20, 30)); r_ = rnd.uniform(7.0, 11.0); x, y = c['loc'][0] + math.cos(a) * r_, c['loc'][1] + math.sin(a) * r_
            if free(x, y, 1.5): tree_at(_wchoice(rnd, ft['zones']['edge']), x, y, 'mid' if spec.get('web') else 'hi'); occ.append((x, y, 1.8))
    noisef = lambda x, y: .5 + .5 * math.sin(x * .09 + 1.3) * math.cos(y * .07 + spec.get('seed', 1)) + .25 * math.sin((x + y) * .21)
    zones = (('edge', 4, 14, 'hi', 1.0, 55), ('mid', 14, 38, 'mid', 1.0, 150), ('dense', 38, 85, 'lo', 1.15, 160)); far_n = spec.get('far_n', 170); seen = lambda x, y: True
    if spec.get('web'):   # three.js holds every tree as real triangles (Cycles repeats one): trees stand where a lens can see them, each one step lighter. The near ring stays closed for shade
        zones = (('edge', 4, 14, 'mid', 1.0, 24), ('mid', 14, 38, 'lo', 1.0, 60), ('dense', 38, 85, 'lo', 1.15, 60)); far_n = 70
        A = [(c['loc'][0], c['loc'][1], math.atan2(c['target'][1] - c['loc'][1], c['target'][0] - c['loc'][0])) for c in cams]
        if A: seen = lambda x, y: any(abs((math.atan2(y - b, x - a) - t + math.pi) % math.tau - math.pi) < .65 for a, b, t in A)
    for zn, r0, r1, lod, sc, cap in zones:
        n = 0; tries = 0
        while n < cap * dens and tries < cap * 40:
            tries += 1; a = rnd.uniform(0, math.tau); r_ = math.sqrt(rnd.uniform(r0 * r0, r1 * r1)); x, y = fx + math.cos(a) * r_, fy + math.sin(a) * r_
            if rnd.random() > noisef(x, y) * dens * (.8 if zn == 'edge' else 1.0) or not free(x, y, ft['spacing'] * (1.25 if zn == 'dense' else 1.0)) or zn != 'edge' and not seen(x, y): continue
            tree_at(_wchoice(rnd, ft['zones'][zn]), x, y, lod, sc, mature=(zn == 'dense')); occ.append((x, y, ft['spacing'] * .5)); n += 1
    fn = 0; tries = 0   # far canopy masses
    while fn < far_n * dens and tries < 6000:
        tries += 1; a = rnd.uniform(0, math.tau); r_ = rnd.uniform(85, 210); x, y = fx + math.cos(a) * r_, fy + math.sin(a) * r_
        if not seen(x, y) or any(math.hypot(x - a_, y - b_) < 9 for a_, b_, _ in occ[-60:]): continue
        t = (r_ - 85) / 125; tree_at(_wchoice(rnd, ft['zones']['far']), x, y, 'far', rnd.uniform(1.1, 1.8), mature=True, tint=lr.RIGS[ft['theme']]['haze'][0:1] + (.25 + .5 * t,) if False else (lr.RIGS[ft['theme']]['haze'][0], .18 + .5 * t)); occ.append((x, y, 6)); fn += 1
    # understory + floor, camera-aware fans
    kinds = {'grass': (.12, .3, .6), 'sap': ('birch', 'oak', 'maple', 'spruce')}
    for ci, c in enumerate(cams or [dict(loc=(fx, fy - 8, 1.6), target=(fx, fy, 1.0))]):
        lx, ly = c['loc'][0], c['loc'][1]; ang = math.atan2(c['target'][1] - ly, c['target'][0] - lx); half = math.radians(40)
        infan = lambda x, y, lo=1.0, hi=13.0: lo < math.hypot(x - lx, y - ly) < hi and abs((math.atan2(y - ly, x - lx) - ang + math.pi) % math.tau - math.pi) < half
        def spot(lo=1.0, hi=13.0, big=True):
            for _ in range(60):
                r_ = rnd.uniform(lo, hi); a = ang + rnd.uniform(-half, half); x, y = lx + math.cos(a) * r_, ly + math.sin(a) * r_
                if (ctx.avoid(x, y) if big else ctx.avoid_ground(x, y)) or (big and any(math.hypot(x - a_, y - b_) < r2 * .6 for a_, b_, r2 in occ[-120:] if r2 > 1.5)): continue
                return x, y
            return None
        def put(kind, n, builder, lo=1.0, hi=13.0, big=True, sc=(.8, 1.3), layer='foreground'):
            for _ in range(int(n)):
                s_ = spot(lo, hi, big)
                if s_ is None: continue
                p = P.get((kind, ci % 2), builder, rnd); P.place(p, s_[0], s_[1], -.005, rnd.uniform(0, math.tau), rnd.uniform(*sc)); ctx.layers[layer] += 1
        sps = list(ft['zones']['mid']) or ['oak']
        put('gs', 170 * fl['grass'], lambda v: grass_clump(seed=v + ci * 7, h=.12, color=_lerp('#5f8f36', '#9a8a3c', au * .7)), .8, 9, False, (.8, 1.4)); put('gm', 150 * fl['grass'], lambda v: grass_clump(seed=v + ci * 9, h=.28, color=_lerp('#6a9a3a', '#a09040', au * .7)), 2.5, 11, False, (.8, 1.2))
        put('gt', 40 * fl['grass'], lambda v: grass_clump(seed=v + ci * 11, h=.5, blades=18, color=_lerp('#7aa042', '#b0993e', au * .7)), 5, 13, False, (.8, 1.1))
        put('fern', 55 * fl['fern'], lambda v: al.fern(seed=v + ci, h=.55), 1.5, 12, True, (.8, 1.5)); put('shr', 11 * fl['shrub'], lambda v: shrub(seed=v + ci, species=rnd.choice(sps), r=rnd.uniform(.5, .9), autumn=au), 3, 13, True, (.8, 1.4), 'vegetation')
        put('sap', 12, lambda v: sapling(seed=v + ci, species=rnd.choice(sps), h=rnd.uniform(1.4, 2.8), autumn=au), 3, 14, True, (.8, 1.3), 'vegetation')
        put('rock', 9 * fl['rock'], lambda v: rock(seed=v + ci, r=rnd.uniform(.25, .6)), 2, 13, True, (.8, 1.5)); put('log', 3, lambda v: log(seed=v + ci, L=rnd.uniform(1.6, 2.8), r=rnd.uniform(.12, .2)), 3, 12, True, (.9, 1.2))
        put('root', 14, lambda v: root(seed=v + ci, L=rnd.uniform(.9, 1.7)), 1.5, 12, False, (.8, 1.3)); put('twig', 50 * fl['twig'], lambda v: twig(seed=v + ci), .8, 10, False, (.8, 1.4)); put('mush', 8 * fl['mush'] * 2.5, lambda v: mushroom(seed=v + ci), 1.5, 10, False, (.9, 1.5))
        put('moss', 45 * fl['moss'], lambda v: moss(seed=v + ci, r=rnd.uniform(.06, .16)), 1, 12, False, (.7, 1.1))
        blobs = [(spot(1, 11, False)) for _ in range(9)]; blobs = [b for b in blobs if b]   # litter in blotches, soil stays exposed between them
        for sp_i, sp in enumerate(set(sps) | {'oak'}):
            for _ in range(int(14 * fl['litter'] * (1.0 + au))):
                if not blobs: break
                bx, by = rnd.choice(blobs); x, y = bx + rnd.gauss(0, 1.4), by + rnd.gauss(0, 1.4)
                if ctx.avoid_ground(x, y): continue
                p = P.get(('lit', sp), lambda v: leaf_litter(species=sp, seed=v + sp_i * 5, n=rnd.randint(9, 15), autumn=au), rnd); P.place(p, x, y, -.003, rnd.uniform(0, math.tau), rnd.uniform(.8, 1.4)); ctx.layers['foreground'] += 1
    P.hide(); return P


try: register()
except Exception as e: print('forest_lib.register', e)
