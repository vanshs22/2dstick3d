"""assets_lib: the reusable asset library. Every asset follows the modelling method in references/ASSET_METHOD.md:
  silhouette first (the outline must read at 10% size), real-scale metres, named components, bevelled edges, origin at the ground centre (z=0 is the underside),
  one material per REGION from materials_lib, no loose primitive stacks (parts are built from profiles / prisms / frames, not a pile of default cubes),
  `lod='hi'|'lo'` (segment counts), export-clean (applied scale, no hidden/zero-area faces).

    root = assets_lib.build('house', seed=3)          # -> Rig root empty (children parented)
    assets_lib.CATALOGUE                              # kind -> (builder, (w, d, h) nominal metres, tags)
    assets_lib.check(root, expect=(w, d, h))          # bounds, origin on ground, scale, material regions (numbers for qa_gates)
    assets_lib.scatter(kind_list, area, n, avoid, seed)  # instanced vegetation / props (shared meshes), density zones, never inside `avoid`
Kinds: house, shop, warehouse, tree_oak, tree_pine, tree_birch, tree_poplar, bush, flower_patch, table, chair, sofa, counter, fridge, stove, shelf, lamp_post, bench,
fence, crate, barrel, sign_post, mailbox, truck, car, road, cup, pot, plant."""
import bpy, bmesh, math, random
from mathutils import Vector
import sbl, materials_lib as ml
from rail_assets import Rig


def _mat(kind, color=None, region=''):
    return ml.get(kind, color, region=region)


def _prism(R, name, pts_xz, y0, y1, mat):
    """extrude a polygon given in (x,z) between y0..y1 (gable ends, roof profiles)"""
    n = len(pts_xz); vs = [(x, y0, z) for x, z in pts_xz] + [(x, y1, z) for x, z in pts_xz]
    fs = [list(range(n))[::-1], [i + n for i in range(n)]] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return R._add(sbl.mesh_obj(f'{R.name}_{name}', vs, fs, mat=mat, smooth=False), (0, 0, 0), (0, 0, 0))


def _blob(name, c, r, seed, mat, squash=0.85, rough=0.28, sub=2):
    rnd = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        k = 1 + rough * (rnd.random() - 0.5) * 2; v.co = Vector((v.co.x * r[0] * k, v.co.y * r[1] * k, v.co.z * r[2] * squash * k)) + Vector(c)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); sbl.link(ob)
    for p in me.polygons: p.use_smooth = True
    ob.data.materials.append(mat); return ob


def _window(R, x, y, z, w, h, mat_frame, mat_glass, face=-1, shutters=None, sill=True, depth=0.10):
    """framed window on a wall at (x,y,z) facing `face` (-1: -Y, +1: +Y, +2: +X, -2: -X): glass, 4-bar frame, mullion + transom, sill, optional shutters"""
    f = 0.05; ax = abs(face) == 2; s = 1 if face > 0 else -1
    def b(su, so, sz, u, o, dz, mat):   # su along the wall, so out of the wall
        R.box((so, su, sz) if ax else (su, so, sz), (x + s * o if ax else x + u, y + u if ax else y + s * o, z + dz), mat, bevel=0.006)
    b(w, depth * 0.4, h, 0, 0, 0, ml.get('metal', '#5f7688', region='pane', rough=0.1, tex=False) if (mat_glass and mat_glass.get('ml_region') == 'glass') else mat_glass)   # a pane by day is a dim mirror: clear glass over a solid wall showed the wall
    if not ax:
        for du in (-w * 0.38, w * 0.38): b(w * 0.2, 0.01, h * 0.96, du, depth * 0.22, 0, ml.get('fabric', '#e6dcc6', region='net'))   # curtains
    for dz in (-h / 2 - f / 2, h / 2 + f / 2): b(w + 2 * f, depth, f, 0, depth / 2, dz, mat_frame)
    for du in (-w / 2 - f / 2, w / 2 + f / 2): b(f, depth, h, du, depth / 2, 0, mat_frame)
    b(0.03, depth * 0.8, h, 0, depth / 2, 0, mat_frame); b(w, depth * 0.8, 0.03, 0, depth / 2, 0, mat_frame)
    if sill: b(w + 0.2, depth * 1.8, 0.05, 0, depth * 0.9, -h / 2 - f - 0.02, mat_frame)
    if shutters:
        for su in (-1, 1): b(w / 2, 0.04, h, su * (w / 2 + f + w / 4), 0.02, 0, shutters)


def house(name='house', w=7.5, d=6.0, h=3.0, floors=1, wall='brick', wall_col=None, roof_col='#6a3a30', seed=1, lod='hi'):
    rnd = random.Random(seed); R = Rig(name); H = h * floors
    wm = _mat(wall, wall_col, 'wall'); trim = _mat('wood', '#efe6d2', 'trim'); roof = _mat('stone', roof_col, 'roof'); glass = _mat('glass', None, 'glass'); door = _mat('wood', '#3f5a74', 'door'); base = _mat('concrete', '#8d8a84', 'base')
    R.box((w + 0.2, d + 0.2, 0.45), (0, 0, 0.225), base, bevel=0.02); R.box((w, d, H), (0, 0, 0.45 + H / 2 - 0.02), wm)
    R.box((w + 0.06, d + 0.06, 0.1), (0, 0, 0.5), trim, bevel=0.01)   # plinth board
    for fl in range(1, floors): R.box((w + 0.06, d + 0.06, 0.12), (0, 0, 0.45 + fl * h), trim, bevel=0.01)
    # gable roof with eaves, ridge cap, bargeboards
    rise = w * 0.28; ov = 0.45; z0 = 0.45 + H - 0.02
    _prism(R, 'roof', [(-w / 2 - ov, 0), (w / 2 + ov, 0), (0, rise + 0.28)], -d / 2 - ov, d / 2 + ov, roof)
    _prism(R, 'gable', [(-w / 2, -0.001), (w / 2, -0.001), (0, rise)], -d / 2 - 0.01, d / 2 + 0.01, wm)
    R.parts[-2].location = (0, 0, z0); R.parts[-1].location = (0, 0, z0)
    R.box((0.14, d + 2 * ov + 0.04, 0.1), (0, 0, z0 + rise + 0.30), roof, bevel=0.02)
    R.box((w + 2 * ov + 0.1, 0.1, 0.1), (0, -d / 2 - ov, z0 - 0.02), trim); R.box((w + 2 * ov + 0.1, 0.1, 0.1), (0, d / 2 + ov, z0 - 0.02), trim)
    cx = rnd.choice((-1, 1)) * w * 0.28; R.box((0.7, 0.7, rise + 0.9), (cx, d * 0.18, z0 + (rise + 0.9) / 2 - 0.1), _mat('brick', '#8a4a38', 'chimney'), bevel=0.02); R.box((0.86, 0.86, 0.1), (cx, d * 0.18, z0 + rise + 0.82), base, bevel=0.01)
    # front door (-Y face): frame, leaf, panels, handle, step, porch light
    dx = -w * 0.18 if rnd.random() < 0.5 else w * 0.18; yf = -d / 2
    R.box((1.2, 0.14, 2.2), (dx, yf - 0.02, 0.45 + 1.1), trim, bevel=0.01); R.box((0.98, 0.1, 2.08), (dx, yf - 0.06, 0.45 + 1.04), door, bevel=0.01)
    for pz in (0.7, 1.45): R.box((0.74, 0.03, 0.46), (dx, yf - 0.115, 0.45 + pz), door, bevel=0.008)
    R.sph(0.03, (dx + 0.33, yf - 0.14, 0.45 + 1.0), _mat('metal', '#c9a24a', 'handle')); R.box((1.5, 0.7, 0.18), (dx, yf - 0.45, 0.09), base, bevel=0.015)
    # windows per floor on front, back and sides
    for fl in range(floors):
        zc = 0.45 + fl * h + h * 0.55
        for wx in ((-w * 0.30, w * 0.30) if abs(dx) < w * 0.2 and fl == 0 else (-w * 0.30, w * 0.30)):
            if fl == 0 and abs(wx - dx) < 1.3: continue
            _window(R, wx, yf, zc, 1.1, 1.25, trim, glass, -1, shutters=_mat('wood', '#4c6a52', 'shutter') if seed % 2 else None)
        if fl > 0: _window(R, dx, yf, zc, 1.1, 1.25, trim, glass, -1)
        for sy in (-d * 0.2, d * 0.2): _window(R, w / 2, sy, zc, 1.0, 1.2, trim, glass, 2)
    return R.root


def shop(name='shop', w=6.0, d=7.0, floors=2, wall_col='#c9a77a', awning='#a63a30', sign='BAKERY', seed=2, lod='hi'):
    R = Rig(name); h = 3.2; H = h * floors; wm = _mat('brick', wall_col, 'wall'); trim = _mat('wood', '#3d2c22', 'trim'); glass = _mat('glass', None, 'glass'); base = _mat('concrete', None, 'base')
    R.box((w, d, H), (0, 0, H / 2), wm); R.box((w + 0.1, d + 0.1, 0.5), (0, 0, 0.25), base, bevel=0.02)
    R.box((w + 0.3, d + 0.3, 0.18), (0, 0, H + 0.09), _mat('stone', '#7a7066', 'cornice'), bevel=0.02); R.box((w - 0.2, d - 0.2, 0.5), (0, 0, H + 0.4), _mat('stone', '#6d645c', 'roof'))
    yf = -d / 2; R.box((w - 0.6, 0.1, 2.5), (0, yf - 0.03, 0.5 + 1.25), glass); R.box((w - 0.3, 0.14, 0.14), (0, yf - 0.06, 3.1), trim); R.box((0.12, 0.14, 2.7), (-w / 2 + 0.28, yf - 0.06, 1.85), trim)
    R.box((0.12, 0.14, 2.7), (w / 2 - 0.28, yf - 0.06, 1.85), trim); R.box((0.1, 0.14, 2.5), (0.0, yf - 0.06, 1.75), trim)
    R.box((1.0, 0.1, 2.2), (w * 0.22, yf - 0.1, 1.6), _mat('wood', '#35241a', 'door'), bevel=0.01)
    aw = _mat('fabric', awning, 'awning')
    for i in range(7): R.box((w / 7 + 0.005, 1.1, 0.04), (-w / 2 + (i + 0.5) * w / 7, yf - 0.62, 3.05 - 0.12 * 0 - (0.0)), aw if i % 2 == 0 else _mat('fabric', '#efe6d2', 'awning2'), rot=(math.radians(-18), 0, 0))
    R.box((w * 0.7, 0.08, 0.5), (0, yf - 0.1, 3.5), _mat('wood', '#e8dcc4', 'signboard'), bevel=0.01)
    t = sbl.text(f'{name}_sign', sign, (0, yf - 0.16, 3.5), size=0.32, color='#3a2418', rot=(math.pi / 2, 0, 0)); t.location.x -= len(sign) * 0.11; R._add(t, tuple(t.location), tuple(t.rotation_euler))
    for fl in range(1, floors):
        for wx in (-w * 0.28, 0, w * 0.28): _window(R, wx, yf, fl * h + h * 0.55, 0.95, 1.4, trim, glass, -1, shutters=_mat('wood', '#35523f', 'shutter'))
    return R.root


def warehouse(name='warehouse', w=18.0, d=10.0, h=5.5, col='#8a97a3', seed=1, lod='hi'):
    R = Rig(name); wm = _mat('painted_metal', col, 'wall'); roof = _mat('mechanical', '#6a7077', 'roof'); trim = _mat('painted_metal', '#3d4650', 'trim'); base = _mat('concrete', None, 'base')
    R.box((w + 0.2, d + 0.2, 0.4), (0, 0, 0.2), base); R.box((w, d, h), (0, 0, 0.4 + h / 2), wm)
    n = int(w / 0.6)
    for i in range(n): R.box((0.05, 0.06, h - 0.2), (-w / 2 + (i + 0.5) * w / n, -d / 2 - 0.02, 0.4 + h / 2), trim)   # corrugation ribs (front)
    rise = 1.4; _prism(R, 'roof', [(-w / 2 - 0.3, 0), (w / 2 + 0.3, 0), (0, rise)], -d / 2 - 0.3, d / 2 + 0.3, roof); R.parts[-1].location = (0, 0, 0.4 + h)
    R.box((4.2, 0.14, 4.0), (-w * 0.2, -d / 2 - 0.08, 0.4 + 2.0), _mat('painted_metal', '#c0562c', 'door'), bevel=0.01)
    for i in range(10): R.box((4.1, 0.03, 0.04), (-w * 0.2, -d / 2 - 0.17, 0.5 + i * 0.4), trim)
    R.box((1.0, 0.1, 2.1), (w * 0.3, -d / 2 - 0.06, 0.4 + 1.05), trim, bevel=0.01)
    for wx in (w * 0.05, w * 0.18, w * 0.42): R.box((1.5, 0.08, 0.7), (wx, -d / 2 - 0.05, 0.4 + h - 1.1), _mat('glass', None, 'glass'))
    for vx in (-w * 0.3, 0, w * 0.3): R.cyl(0.35, 0.5, (vx, 0, 0.4 + h + rise + 0.1), trim, axis='z', seg=16 if lod == 'hi' else 8)
    R.cyl(0.18, 4.5, (w / 2 - 0.4, d / 2 - 0.4, 0.4 + h / 2 + 2.0), trim, axis='z', seg=12)   # flue
    return R.root


def _trunk(R, base, top, r0, r1, mat, seg=10):
    bm = bmesh.new(); rings = []
    for i, (p, r) in enumerate(((base, r0), (top, r1))):
        ring = [bm.verts.new((p[0] + r * math.cos(2 * math.pi * k / seg), p[1] + r * math.sin(2 * math.pi * k / seg), p[2])) for k in range(seg)]; rings.append(ring)
    for k in range(seg): bm.faces.new((rings[0][k], rings[0][(k + 1) % seg], rings[1][(k + 1) % seg], rings[1][k]))
    me = bpy.data.meshes.new('trunk'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('trunk', me); sbl.link(ob); ob.data.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return R._add(ob, (0, 0, 0), (0, 0, 0))


def _limb(R, a, b, r0, r1, mat, seg=6):
    """tapered tube between two 3D points (branches, leaning trunks): ring frame from the direction, smooth shaded"""
    a = Vector(a); b = Vector(b); d = (b - a); L = d.length
    if L < 1e-4: return None
    d.normalize(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))).normalized(); v = d.cross(u); bm = bmesh.new(); rings = []
    for p, r in ((a, r0), (b, r1)): rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)])
    for k in range(seg): bm.faces.new((rings[0][k], rings[0][(k + 1) % seg], rings[1][(k + 1) % seg], rings[1][k]))
    me = bpy.data.meshes.new('limb'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('limb', me); sbl.link(ob); ob.data.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return R._add(ob, (0, 0, 0), (0, 0, 0))


def _shade(hexcol, lum=1.0, hue=0.0, sat=1.0):
    """colour variants for foliage: lighter on top, darker and cooler underneath, a hue jitter per tree"""
    import colorsys
    c = hexcol.lstrip('#'); c = ''.join(ch * 2 for ch in c) if len(c) == 3 else c; r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)); h, l, sa = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb((h + hue) % 1.0, max(0.0, min(1.0, l * lum)), max(0.0, min(1.0, sa * sat))); return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))


def _clump(R, c, r, mats, rnd, tier, sub=1, squash=0.8):
    """one leaf mass: faceted icosphere, rough 0.38, picks light / mid / dark by its height inside the crown (tier 0..1) so the crown has a lit top and a shaded belly"""
    m = mats[2] if tier < 0.33 else (mats[1] if tier < 0.7 else mats[0])
    if rnd.random() < 0.18: m = mats[rnd.randrange(3)]
    return R._add(_blob('leaf', c, r, rnd.randrange(10 ** 6), m, squash=squash, rough=0.38, sub=sub), (0, 0, 0), (0, 0, 0))


def _branches(R, rnd, p0, d0, length, r0, bmat, level, out, taper=0.55, spread=0.55, n_child=3, up=0.25):
    """recursive limb skeleton; returns tip points (leaf clumps hang on them)"""
    d0 = Vector(d0).normalized(); p1 = Vector(p0) + d0 * length; _limb(R, p0, p1, r0, r0 * taper, bmat, seg=6 if level < 2 else 4)
    if level == 0: out.append((p1, level)); return
    out.append((p1 * 0.5 + Vector(p0) * 0.5, level)) if level == 1 else None
    for i in range(n_child):
        ang = rnd.uniform(0, math.tau); sp = spread * rnd.uniform(0.7, 1.25); dn = (d0 + Vector((math.cos(ang) * sp, math.sin(ang) * sp, up * rnd.uniform(0.3, 1.0)))).normalized()
        f = rnd.uniform(0.35, 0.7) if i < n_child - 1 else 1.0; pb = Vector(p0) + d0 * length * f
        _branches(R, rnd, pb, dn, length * rnd.uniform(0.55, 0.78), r0 * taper * 0.8, bmat, level - 1, out, taper, spread, max(2, n_child - 1), up)


def tree(kind='oak', h=7.0, seed=1, leaf=None, lod='hi', name=None, autumn=0.0):
    """Four species, each its own build (not scaled copies): oak = flared trunk, 3 forks, 2 branch levels, 24-34 leaf masses in a lit-top / shaded-belly crown;
    pine = straight trunk, 8-10 drooping branch whorls with needle skirts; birch = white leaning trunk with black marks, thin limbs, many small light clumps;
    poplar = tall narrow column of leaf masses on a vertical leader. Foliage uses 3 shades (light/mid/dark) with a per-tree hue jitter; `autumn` 0..1 shifts toward orange.
    lod 'hi' sub=1 clumps, 'lo' fewer and coarser (scatter prototypes)."""
    rnd = random.Random(seed * 7919 + len(kind)); R = Rig(name or f'tree_{kind}_{seed}'); sub = 1 if lod == 'hi' else 0; many = 1.0 if lod == 'hi' else 0.55
    bark = {'oak': '#5e4632', 'pine': '#4d3828', 'birch': '#e8e4d8', 'poplar': '#6e5e4a'}[kind]; lc = leaf or {'oak': '#4d7a2c', 'pine': '#2d5c3a', 'birch': '#82ac3e', 'poplar': '#5f9034'}[kind]
    hue = rnd.uniform(-0.018, 0.018) - autumn * 0.07; sat = 1.0 + autumn * 0.1
    mats = (_mat('leaves', _shade(lc, 1.18, hue, sat), f'leaf_{kind}_hi'), _mat('leaves', _shade(lc, 0.95, hue, sat), f'leaf_{kind}_mid'), _mat('leaves', _shade(lc, 0.68, hue - 0.01, sat * 0.95), f'leaf_{kind}_lo'))
    bm_ = _mat('wood', bark, f'bark_{kind}')
    if kind == 'oak':
        tr = h * 0.05; lean = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 1.0)); top = Vector((0, 0, 0)) + lean * h * 0.36
        _limb(R, (0, 0, -0.05), (0, 0, 0.35), tr * 1.5, tr * 1.1, bm_, 8)   # root flare
        _limb(R, (0, 0, 0.3), top, tr * 1.1, tr * 0.8, bm_, 8); tips = []
        for i in range(3):
            ang = i * 2.1 + rnd.uniform(-0.4, 0.4); d = Vector((math.cos(ang) * 0.75, math.sin(ang) * 0.75, 0.85)); _branches(R, rnd, top, d, h * 0.30, tr * 0.62, bm_, 2, tips, n_child=3)
        tips = [t for t, _l in tips] or [top + Vector((0, 0, h * 0.3))]
        for i in range(int((26 if lod == 'hi' else 12) * 1.0)):
            t = tips[i % len(tips)] + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.8))) * h * 0.07; tier = max(0.0, min(1.0, (t.z - h * 0.4) / (h * 0.6)))
            rr = h * rnd.uniform(0.10, 0.17); _clump(R, t, (rr, rr, rr), mats, rnd, tier, sub)
        for i in range(8 if lod == 'hi' else 4):   # fill the crown's core so it reads as one dome, not a ring
            a_ = rnd.uniform(0, math.tau); r_ = h * rnd.uniform(0.0, 0.18); z_ = h * rnd.uniform(0.6, 0.9); rr = h * rnd.uniform(0.13, 0.19); _clump(R, (top.x + math.cos(a_) * r_, top.y + math.sin(a_) * r_, z_), (rr, rr, rr * 0.9), mats, rnd, (z_ - h * 0.4) / (h * 0.6), sub)
    elif kind == 'pine':
        tr = h * 0.03; _limb(R, (0, 0, -0.04), (0, 0, h * 0.96), tr * 1.25, tr * 0.18, bm_, 7); n = int(10 * many) + 2
        for i in range(n):
            t = i / max(n - 1, 1); z = h * (0.14 + 0.8 * t); rad = h * 0.24 * (1 - t) ** 0.85 + 0.10; ang0 = rnd.uniform(0, math.tau)
            for j in range(3 if lod == 'hi' else 2):
                ang = ang0 + j * 2.1; tip = Vector((math.cos(ang) * rad, math.sin(ang) * rad, z - h * 0.05 * (1 - t) - 0.1)); _limb(R, (0, 0, z), tip, tr * 0.25, tr * 0.08, bm_, 4)
                _clump(R, tip * 0.8 + Vector((0, 0, z * 0.2 * 0)), (rad * 0.6, rad * 0.6, h * 0.075), mats, rnd, 1 - t * 0.9, sub, squash=0.7)
        R._add(_blob('tip', (0, 0, h * 0.97), (h * 0.05, h * 0.05, h * 0.09), seed, mats[0], squash=1.0, rough=0.2, sub=0), (0, 0, 0), (0, 0, 0))
    elif kind == 'birch':
        tr = h * 0.022; lean = Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 1.0)).normalized(); top = lean * h * 0.62; _limb(R, (0, 0, -0.03), top, tr * 1.3, tr * 0.7, bm_, 7); tips = []
        for i in range(4):
            f = 0.45 + 0.14 * i; pb = lean * h * f; ang = i * 1.9 + rnd.uniform(-0.3, 0.3); d = Vector((math.cos(ang) * 0.9, math.sin(ang) * 0.9, 0.9)); _branches(R, rnd, pb, d, h * 0.2, tr * 0.5, bm_, 1, tips, n_child=2)
        tips = [t for t, _l in tips] + [top + Vector((0, 0, h * 0.2))]; bmk = _mat('rubber', '#1c1c1a', 'birchmark')
        for i in range(int((18 if lod == 'hi' else 8))):
            t = tips[i % len(tips)] + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.7))) * h * 0.07; tier = max(0.0, min(1.0, (t.z - h * 0.35) / (h * 0.65))); rr = h * rnd.uniform(0.07, 0.11); _clump(R, t, (rr, rr, rr * 1.15), mats, rnd, tier, sub)
        for i in range(9): z = h * (0.05 + 0.065 * i) + rnd.uniform(-0.05, 0.05); R.box((tr * 2.2, tr * 0.5, 0.035), lean * z + Vector((0, -tr * 0.9, 0)), bmk, rot=(0, 0, rnd.uniform(-0.6, 0.6)))
    else:   # poplar
        tr = h * 0.028; _limb(R, (0, 0, -0.04), (0, 0, h * 0.9), tr * 1.3, tr * 0.25, bm_, 7); n = int(11 * many) + 2
        for i in range(n):
            t = i / max(n - 1, 1); z = h * (0.2 + 0.72 * t); w = h * (0.085 + 0.05 * math.sin(math.pi * min(1, t * 1.15))); ang = rnd.uniform(0, math.tau); off = h * 0.025 * rnd.random()
            for j in range(2): _clump(R, (math.cos(ang + j * 3.1) * off, math.sin(ang + j * 3.1) * off, z + j * h * 0.03), (w, w, h * 0.07), mats, rnd, t, sub, squash=0.9)
    return R.root


def bush(name='bush', r=0.7, seed=1, color='#4a7a34', flowers=None):
    R = Rig(name); lm = _mat('leaves', color, 'bush'); rnd = random.Random(seed)
    for i in range(4): a = rnd.uniform(0, math.tau); R._add(_blob(f'b{i}', (math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, r * 0.5), (r * 0.6,) * 3, seed * 7 + i, lm, rough=0.35), (0, 0, 0), (0, 0, 0))
    if flowers:
        for i in range(12): a, rr = rnd.uniform(0, math.tau), rnd.uniform(0.2, 0.9) * r; R.sph(0.045, (math.cos(a) * rr, math.sin(a) * rr, r * rnd.uniform(0.45, 0.95)), _mat('plastic', flowers, 'flower'))
    return R.root


def flower_patch(name='flowers', r=1.0, seed=1, colors=('#e8c43a', '#d65a8a', '#f2f2ee', '#8a6ad6')):
    R = Rig(name); rnd = random.Random(seed); st = _mat('leaves', '#4f8a38', 'stem')
    for i in range(26):
        a, rr = rnd.uniform(0, math.tau), math.sqrt(rnd.random()) * r; x, y = math.cos(a) * rr, math.sin(a) * rr; hh = rnd.uniform(0.22, 0.42)
        R.cyl(0.006, hh, (x, y, hh / 2), st, axis='z', seg=4); R.sph(0.035, (x, y, hh + 0.01), _mat('plastic', rnd.choice(colors), 'flower'))
    return R.root


def table(name='table', w=1.4, d=0.8, h=0.76, wood='#a8743f', seed=1):
    R = Rig(name); top = _mat('wood', wood, 'top'); leg = _mat('wood', '#7a4e2a', 'frame')
    R.box((w, d, 0.04), (0, 0, h - 0.02), top, bevel=0.008); R.box((w - 0.16, d - 0.16, 0.07), (0, 0, h - 0.075), leg, bevel=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1): R.box((0.06, 0.06, h - 0.04), (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), (h - 0.04) / 2), leg, bevel=0.006)
    return R.root


def chair(name='chair', h=0.9, seat=0.46, wood='#7a4e2a', pad='#a8553f', seed=1):
    R = Rig(name); fr = _mat('wood', wood, 'frame'); pd = _mat('fabric', pad, 'pad')
    R.box((0.42, 0.42, 0.04), (0, 0, seat), fr, bevel=0.008); R.box((0.38, 0.38, 0.05), (0, 0, seat + 0.04), pd, bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1): R.box((0.04, 0.04, seat), (sx * 0.19, sy * 0.19, seat / 2), fr, bevel=0.005)
    for sx in (-1, 1): R.box((0.04, 0.04, h - seat - 0.04), (sx * 0.19, -0.19, seat + 0.02 + (h - seat - 0.04) / 2), fr, bevel=0.005)
    R.box((0.42, 0.03, 0.06), (0, -0.19, h - 0.05), fr, bevel=0.005); R.box((0.38, 0.03, 0.05), (0, -0.19, h - 0.2), fr, bevel=0.005); R.box((0.38, 0.03, 0.05), (0, -0.19, h - 0.3), fr, bevel=0.005)
    return R.root


def sofa(name='sofa', w=2.0, d=0.9, color='#5a6a7a', seed=1):
    R = Rig(name); f = _mat('fabric', color, 'pad'); fr = _mat('wood', '#4a3626', 'frame')
    R.box((w, d, 0.2), (0, 0, 0.2), fr, bevel=0.02); R.box((w - 0.3, d - 0.2, 0.2), (0, 0.04, 0.4), f, bevel=0.06); R.box((w, 0.25, 0.55), (0, -d / 2 + 0.12, 0.62), f, bevel=0.08)
    for sx in (-1, 1): R.box((0.22, d, 0.35), (sx * (w / 2 - 0.11), 0, 0.46), f, bevel=0.07)
    for sx in (-1, 1): R.box((0.05, 0.05, 0.1), (sx * (w / 2 - 0.1), d / 2 - 0.1, 0.05), fr)
    return R.root


def counter(name='counter', L=3.0, d=0.62, h=0.9, upper=True, body='#e8e2d4', top='#5a5a5c', seed=1):
    R = Rig(name); b = _mat('painted_metal', body, 'body'); tp = _mat('stone', top, 'top'); hd = _mat('metal', None, 'handle'); n = int(L / 0.6)
    R.box((L, d, 0.1), (0, 0, 0.05), _mat('rubber', '#2a2a2c', 'plinth')); R.box((L, d, h - 0.14), (0, 0, 0.1 + (h - 0.14) / 2), b, bevel=0.008); R.box((L + 0.04, d + 0.03, 0.04), (0, 0.01, h - 0.02), tp, bevel=0.006)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n; R.box((0.012, 0.02, h - 0.2), (x + L / n / 2, -d / 2 - 0.005, 0.1 + (h - 0.14) / 2), _mat('rubber', '#bbb5a5', 'seam')); R.box((0.12, 0.02, 0.02), (x, -d / 2 - 0.02, h - 0.28), hd)
    if upper:
        for i in range(n):
            x = -L / 2 + (i + 0.5) * L / n; R.box((L / n - 0.012, 0.32, 0.7), (x, d / 2 - 0.16 + 0.0, 1.55), b, bevel=0.008); R.box((0.1, 0.02, 0.02), (x, d / 2 - 0.34, 1.32), hd)
    return R.root


def fridge(name='fridge', w=0.7, d=0.7, h=1.8, col='#d8dde0'):
    R = Rig(name); b = _mat('painted_metal', col, 'body'); hd = _mat('metal', None, 'handle')
    R.box((w, d, h), (0, 0, h / 2), b, bevel=0.03); R.box((w - 0.02, 0.01, 0.01), (0, -d / 2 - 0.005, h * 0.62), _mat('rubber', '#555555', 'seam'))
    for z in (h * 0.8, h * 0.45): R.box((0.025, 0.03, 0.35), (w / 2 - 0.08, -d / 2 - 0.025, z), hd, bevel=0.005)
    return R.root


def stove(name='stove', w=0.6, d=0.62, h=0.9, col='#c9ccd0'):
    R = Rig(name); b = _mat('painted_metal', col, 'body'); bl = _mat('rubber', '#1c1c1f', 'black')
    R.box((w, d, h), (0, 0, h / 2), b, bevel=0.012); R.box((w - 0.06, 0.02, 0.5), (0, -d / 2 - 0.005, 0.42), bl, bevel=0.004); R.box((w - 0.14, 0.03, 0.03), (0, -d / 2 - 0.03, 0.74), _mat('metal', None, 'handle'))
    for sx in (-1, 1):
        for sy in (-1, 1): R.cyl(0.085, 0.015, (sx * 0.14, sy * 0.14, h + 0.008), bl, axis='z', seg=20)
    for i in range(4): R.cyl(0.02, 0.025, (-0.2 + i * 0.133, -d / 2 - 0.015, h - 0.07), _mat('metal', None, 'knob'), axis='y', seg=10)
    return R.root


def shelf(name='shelf', w=1.0, d=0.3, h=1.8, n=5, col='#8a5a32'):
    R = Rig(name); wd = _mat('wood', col, 'frame')
    for sx in (-1, 1): R.box((0.03, d, h), (sx * (w / 2 - 0.015), 0, h / 2), wd, bevel=0.004)
    for i in range(n): R.box((w, d, 0.025), (0, 0, 0.1 + i * (h - 0.12) / (n - 1)), wd, bevel=0.004)
    return R.root


def lamp_post(name='lamp_post', h=4.6, lit=True):
    R = Rig(name); m = _mat('painted_metal', '#2b3a32', 'post'); bm = _mat('plastic', '#fff1c8', 'light')
    R.cyl(0.16, 0.5, (0, 0, 0.25), m, axis='z', r2=0.1, seg=12); R.cyl(0.07, h - 0.4, (0, 0, 0.45 + (h - 0.4) / 2), m, axis='z', seg=12); R.sph(0.1, (0, 0, 0.55), m)
    R.box((0.7, 0.05, 0.05), (0.3, 0, h - 0.05), m, bevel=0.01); R.cyl(0.18, 0.1, (0.62, 0, h + 0.0), m, axis='z', r2=0.28, seg=12); R.sph(0.13, (0.62, 0, h - 0.12), bm)
    return R.root


def bench(name='bench', L=1.7, col='#7a4e2a'):
    R = Rig(name); w = _mat('wood', col, 'seat'); mt = _mat('metal', '#33363a', 'frame')
    for i in range(4): R.box((L, 0.1, 0.035), (0, -0.2 + i * 0.12, 0.45), w, bevel=0.006)
    for i in range(3): R.box((L, 0.035, 0.1), (0, 0.24, 0.62 + i * 0.13), w, bevel=0.006)
    for sx in (-1, 1): R.box((0.04, 0.5, 0.45), (sx * (L / 2 - 0.1), 0, 0.225), mt); R.box((0.04, 0.04, 0.55), (sx * (L / 2 - 0.1), 0.25, 0.7), mt)
    return R.root


def fence(name='fence', L=6.0, h=1.1, col='#d8d0bc'):
    R = Rig(name); w = _mat('wood', col, 'slat'); n = int(L / 0.14)
    for i in range(n): R.box((0.1, 0.02, h - (0.06 if i % 2 else 0.0)), (-L / 2 + (i + 0.5) * L / n, 0, (h - (0.06 if i % 2 else 0)) / 2), w, bevel=0.003)
    for z in (0.25, h - 0.25): R.box((L, 0.04, 0.07), (0, 0.03, z), w)
    for k in range(int(L / 2) + 1): R.box((0.09, 0.09, h + 0.1), (-L / 2 + k * min(2.0, L), 0.04, (h + 0.1) / 2), w, bevel=0.01)
    return R.root


def crate(name='crate', s=0.8, col='#8a5a32'):
    R = Rig(name); w = _mat('wood', col, 'slat')
    R.box((s, s, s - 0.04), (0, 0, s / 2), w, bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1): R.box((0.07, 0.07, s), (sx * (s / 2 - 0.035), sy * (s / 2 - 0.035), s / 2), _mat('wood', '#6a4220', 'frame'), bevel=0.006)
    for z in (0.1, s - 0.1): R.box((s + 0.01, s + 0.01, 0.05), (0, 0, z), _mat('wood', '#6a4220', 'frame'), bevel=0.006)
    return R.root


def barrel(name='barrel', r=0.3, h=0.9, col='#3a5a8a'):
    R = Rig(name); m = _mat('painted_metal', col, 'body'); R.cyl(r, h, (0, 0, h / 2), m, axis='z', seg=24)
    for z in (0.12 * h, 0.5 * h, 0.88 * h): R.cyl(r + 0.008, 0.035, (0, 0, z), _mat('metal', '#777b80', 'band'), axis='z', seg=24)
    R.cyl(r - 0.03, 0.02, (0, 0, h + 0.005), _mat('metal', '#777b80', 'band'), axis='z', seg=24)
    return R.root


def sign_post(name='sign_post', text='STOP', col='#c4262a', h=2.4):
    R = Rig(name); m = _mat('metal', '#8a8d92', 'pole'); R.cyl(0.03, h, (0, 0, h / 2), m, axis='z', seg=8)
    R.box((0.62, 0.025, 0.62), (0, -0.03, h - 0.3), _mat('painted_metal', col, 'face'), rot=(0, math.radians(45), 0), bevel=0.01)
    t = sbl.text(f'{name}_t', text, (-len(text) * 0.065, -0.05, h - 0.35), size=0.16, color='#ffffff', rot=(math.pi / 2, 0, 0)); R._add(t, tuple(t.location), tuple(t.rotation_euler))
    return R.root


def mailbox(name='mailbox', col='#2f62b0'):
    R = Rig(name); R.box((0.06, 0.06, 1.0), (0, 0, 0.5), _mat('wood', '#6a4a2a', 'post')); R.box((0.28, 0.2, 0.22), (0, 0, 1.1), _mat('painted_metal', col, 'body'), bevel=0.04); R.box((0.02, 0.1, 0.1), (0.14, 0, 1.2), _mat('painted_metal', '#c4262a', 'flag'))
    return R.root


def truck(name='truck', col='#c0562c', L=6.2, W=2.2, H=2.9, seed=1):
    """box truck, +X forward. Cab = side-profile prism (sloped windscreen, door glass), grille with bars, lamps in rims, bumper, mirrors, mudguards over every wheel, dual rear wheels with
    tyre + rim + hub, chassis rails + fuel tank + exhaust stack, cargo box with ribs, door seam, rear lamps and bumper."""
    R = Rig(name); rnd = random.Random(seed); b = _mat('painted_metal', col, 'body'); gl = _mat('glass', None, 'glass'); bk = _mat('rubber', '#1b1b1e', 'tyre'); mt = _mat('metal', '#a9adb2', 'chrome')
    cargo = _mat('painted_metal', '#dcd6c4', 'cargo'); rib = _mat('painted_metal', '#bdb7a6', 'ribs'); ch = _mat('mechanical', '#34373b', 'chassis'); lm = _mat('plastic', '#fff1c8', 'light'); rl = _mat('plastic', '#b3201a', 'taillight')
    fx = L / 2; cab0 = fx - 1.9
    for sy in (-1, 1): R.box((L - 0.4, 0.12, 0.22), (-0.1, sy * (W / 2 - 0.45), 0.7), ch)                       # chassis rails
    R.box((L - 0.6, W - 0.3, 0.05), (-0.1, 0, 0.82), ch)
    prof = [(cab0, 0.8), (fx - 0.05, 0.8), (fx, 1.35), (fx - 0.12, 1.55), (fx - 0.55, 1.62), (fx - 0.85, 2.55), (cab0 + 0.1, 2.55), (cab0, 2.3)]      # side profile (x, z)
    _prism(R, 'cab', prof, -W / 2 + 0.05, W / 2 - 0.05, b)
    R.box((0.05, W - 0.4, 0.62), (fx - 0.7, 0, 2.12), gl, rot=(0, math.radians(-17), 0))                              # windscreen
    for sy in (-1, 1):
        R.box((0.95, 0.04, 0.62), (fx - 1.35, sy * (W / 2 - 0.02), 2.1), gl); R.box((1.0, 0.03, 0.02), (fx - 1.35, sy * (W / 2 - 0.0), 1.78), mt)            # door glass + sill trim
        R.box((0.035, 0.03, 1.05), (fx - 0.85, sy * (W / 2 - 0.0), 1.55), mt); R.box((0.12, 0.02, 0.05), (fx - 1.55, sy * (W / 2 + 0.0), 1.6), mt)           # door seam + handle
        R.box((0.1, 0.22, 0.34), (fx - 0.75, sy * (W / 2 + 0.12), 2.0), _mat('plastic', '#1d1e20', 'mirror'), bevel=0.02)                                   # mirror
        R.box((0.04, 0.12, 0.05), (fx - 0.75, sy * (W / 2 + 0.03), 1.92), mt)
    R.box((0.05, W - 0.5, 0.42), (fx + 0.005, 0, 1.0), _mat('metal', '#3a3d42', 'grille'))
    for i in range(4): R.box((0.03, W - 0.55, 0.03), (fx + 0.03, 0, 0.88 + i * 0.1), mt)
    for sy in (-1, 1):
        R.cyl(0.14, 0.05, (fx + 0.01, sy * (W / 2 - 0.3), 1.2), mt, axis='x', seg=20); R.sph((0.04, 0.115, 0.115), (fx + 0.03, sy * (W / 2 - 0.3), 1.2), lm)
        R.box((0.16, 0.16, 0.08), (fx + 0.04, sy * (W / 2 - 0.12), 0.65), _mat('plastic', '#f0b840', 'indicator'))
    R.box((0.24, W + 0.05, 0.26), (fx + 0.06, 0, 0.55), mt, bevel=0.05)                                               # bumper
    R.box((L - 2.15, W, H - 0.85), (-0.95 - 0.05, 0, 0.85 + (H - 0.85) / 2), cargo, bevel=0.05)                       # cargo box
    for i in range(7):
        x = -0.95 - 0.05 - (L - 2.15) / 2 + 0.15 + i * (L - 2.15 - 0.3) / 6
        for sy in (-1, 1): R.box((0.05, 0.03, H - 1.0), (x, sy * (W / 2 + 0.005), 0.85 + (H - 0.85) / 2), rib)
    R.box((0.04, W - 0.2, 0.03), (-0.95 - (L - 2.15) / 2 - 0.06, 0, 1.3), rib); R.box((0.04, 0.03, H - 1.1), (-0.95 - (L - 2.15) / 2 - 0.06, 0, 0.85 + (H - 0.85) / 2), rib)   # rear door seams
    for sy in (-1, 1):
        R.box((0.06, 0.2, 0.12), (-L / 2 - 0.02, sy * (W / 2 - 0.2), 0.95), rl); R.box((0.07, 0.5, 0.05), (-L / 2 - 0.02, sy * (W / 2 - 0.2), 0.6), ch)
    R.box((0.14, W, 0.16), (-L / 2 - 0.05, 0, 0.55), mt, bevel=0.03)
    R.cyl(0.06, 1.1, (cab0 - 0.08, W / 2 - 0.35, 1.9), _mat('metal', '#8c8f94', 'exhaust'), axis='z', seg=12); R.cyl(0.18, 0.55, (0.5, -W / 2 + 0.38, 0.62), mt, axis='y', seg=18)   # stack + tank
    axles = [(-L / 2 + 0.95, True), (-L / 2 + 2.0, True), (fx - 0.95, False)]
    for ax, dual in axles:
        for s in (-1, 1):
            yc = s * (W / 2 - 0.12)
            for dy in ((0, 0.26) if dual else (0,)):
                y = yc + s * dy * 0.0 + (-s * dy if dual else 0)
                R.cyl(0.5, 0.26, (ax, y, 0.5), bk, axis='y', seg=28); R.cyl(0.29, 0.28, (ax, y, 0.5), mt, axis='y', seg=18)
                for k in range(6): a_ = k * math.pi / 3; R.box((0.03, 0.29, 0.2), (ax + math.cos(a_) * 0.12, y, 0.5 + math.sin(a_) * 0.12), _mat('metal', '#7b7e83', 'bolt'), rot=(0, -a_, 0))
            R.box((1.1, 0.06, 0.2), (ax, s * (W / 2 + 0.02), 0.98), b, bevel=0.02)                                    # mudguard
    return R.root


def car(name='car', color='#2f62b0', interior=True):
    import hero_assets
    r = hero_assets.car3(name, color=color, interior=interior); return getattr(r, 'root', r)


def road(name='road', L=60.0, W=7.0, kerb=True, lines=True, wet=False, seed=3, shoulder=0.9):
    """worn country / town road: crowned asphalt (two lane slabs meeting at a raised centre seam), darker tyre-wear strips in each lane, tar patches and hairline cracks at random,
    gravel shoulders both sides, worn edge + centre lines (broken, uneven length), optional kerbs and puddles when wet. All surface layers sit 3-6 mm apart (no z-fight)."""
    R = Rig(name); rnd = random.Random(seed); wetc = wet
    asp = ml.get('asphalt', '#7d7f86', region='asphalt') if not wet else ml.get('asphalt', '#3c3f46', region='wet', rough=0.25); dark = ml.get('asphalt', '#70727a' if not wet else '#34373d', region='wear')
    patch = ml.get('asphalt', '#65666d', region='tar'); grav = ml.get('gravel', '#9a9285', region='gravel'); line = _mat('plastic', '#e4e0cc', 'line')
    R.box((L, W, 0.1), (0, 0, -0.05), asp)
    for sy in (-1, 1):
        R.box((L, shoulder, 0.09), (0, sy * (W / 2 + shoulder / 2 + (0.22 if kerb else 0) - 0.02), -0.049), grav)                                   # gravel shoulder, slightly lower
        for off in (-0.6, 0.6): R.box((L, 0.5, 0.004), (0, sy * W * 0.25 + off, 0.002), dark)                             # tyre-wear strips, two per lane
    R.box((L, 0.12, 0.012), (0, 0, 0.004), asp)                                                                               # centre crown seam
    for i in range(int(L / 3.2)):                                                                                          # patches
        if rnd.random() < 0.5: R.box((rnd.uniform(0.6, 2.2), rnd.uniform(0.4, 1.3), 0.003), (-L / 2 + i * 3.2 + rnd.uniform(0, 3), rnd.uniform(-W / 2 + 0.6, W / 2 - 0.6), 0.0045), patch, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
    for i in range(int(L / 2.0)):                                                                                          # cracks
        if rnd.random() < 0.4: R.box((rnd.uniform(0.4, 1.6), 0.012, 0.0035), (-L / 2 + i * 2.0 + rnd.uniform(0, 2), rnd.uniform(-W / 2 + 0.3, W / 2 - 0.3), 0.0055), _mat('rubber', '#1c1c1f', 'crack'), rot=(0, 0, rnd.uniform(-0.7, 0.7)))
    if lines:
        x = -L / 2 + 0.5
        while x < L / 2 - 2.5:
            ln = rnd.uniform(1.6, 2.2); R.box((ln, 0.14, 0.006), (x + ln / 2, 0, 0.012), line); x += ln + rnd.uniform(1.4, 2.2)
        for s_ in (-1, 1): R.box((L, 0.1, 0.006), (0, s_ * (W / 2 - 0.22), 0.007), line)
    if kerb:
        for s_ in (-1, 1): R.box((L, 0.22, 0.16), (0, s_ * (W / 2 + 0.11), 0.03), _mat('concrete', '#a9a69f', 'kerb'), bevel=0.02)
    if wet:
        for i in range(int(L / 9)): R.box((rnd.uniform(0.8, 2.0), rnd.uniform(0.5, 1.1), 0.002), (-L / 2 + i * 9 + rnd.uniform(0, 8), rnd.uniform(-W / 2 + 0.7, W / 2 - 0.7), 0.0065), _mat('glass', '#8fa2b8', 'puddle'))
    return R.root


def cup(name='cup', r=0.04, h=0.09, col='#f2f2ee'):
    R = Rig(name); m = _mat('ceramic', col, 'body'); R.cyl(r, h, (0, 0, h / 2), m, axis='z', r2=r * 0.8, seg=24)
    return R.root


def pot(name='pot', r=0.12, h=0.14, col='#7a7f86'):
    R = Rig(name); m = _mat('mechanical', col, 'body'); R.cyl(r, h, (0, 0, h / 2), m, axis='z', seg=24); R.box((r * 1.7, 0.03, 0.025), (r + 0.06, 0, h * 0.8), m)
    return R.root


def plant(name='plant', h=0.9, seed=1):
    R = Rig(name); R.cyl(0.14, 0.28, (0, 0, 0.14), _mat('ceramic', '#b8663c', 'pot'), axis='z', r2=0.1, seg=16); rnd = random.Random(seed); lm = _mat('leaves', '#3f7a3a', 'leaf')
    for i in range(7): a = i * 0.9 + rnd.random(); R._add(_blob(f'l{i}', (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.45 + i * h * 0.07), (0.1, 0.05, 0.16), seed + i, lm, squash=1.0, rough=0.1, sub=1), (0, 0, 0), (math.radians(20), 0, a))
    return R.root


def tuft(name='tuft', h=0.28, seed=1, color='#5f8a35'):
    """one mesh of 9 thin blades: instanced thousands of times as ground cover (scatter)"""
    R = Rig(name); rnd = random.Random(seed); vs = []; fs = []
    for i in range(9):
        t = rnd.uniform(0, math.tau); r = rnd.uniform(0, 0.08); bx, by = r * math.cos(t), r * math.sin(t); hh = h * rnd.uniform(0.6, 1.1); lean = rnd.uniform(0.02, 0.10); la = rnd.uniform(0, math.tau); w = 0.02; n = len(vs)
        vs += [(bx - w * math.cos(la + 1.57), by - w * math.sin(la + 1.57), 0.0), (bx + w * math.cos(la + 1.57), by + w * math.sin(la + 1.57), 0.0), (bx + lean * math.cos(la), by + lean * math.sin(la), hh)]; fs.append([n, n + 1, n + 2])
    R._add(sbl.mesh_obj(f'{R.name}_b', vs, fs, mat=_mat('grass', color, 'blade'), smooth=False), (0, 0, 0), (0, 0, 0)); return R.root


def fern(name='fern', h=0.55, seed=1, color='#4f8a3a'):
    """arching fern: 9-12 fronds, each a bent strip of leaflet quads. Understory that hides the trunk bases and fills the ground band."""
    R = Rig(name); rnd = random.Random(seed); n = rnd.randint(9, 12)
    for i in range(n):
        a = math.tau * i / n + rnd.uniform(-0.2, 0.2); L = h * rnd.uniform(0.8, 1.3); out = rnd.uniform(0.55, 0.85); m = _mat('leaves', _shade(color, rnd.uniform(0.85, 1.15), rnd.uniform(-0.03, 0.03)), 'fern')
        ca, sa = math.cos(a), math.sin(a); seg = 5; vs = []; fs = []
        for k in range(seg + 1):
            t = k / seg; r = L * out * t; z = L * (0.25 + 0.9 * t - 0.75 * t * t) ; w = 0.07 * math.sin(math.pi * (0.12 + 0.88 * t)) * (L / h)
            vs += [(r * ca - w * sa, r * sa + w * ca, z), (r * ca + w * sa, r * sa - w * ca, z)]
        for k in range(seg): j = 2 * k; fs.append([j, j + 1, j + 3, j + 2])
        R._add(sbl.mesh_obj(f'{R.name}_f{i}', vs, fs, mat=m, smooth=False), (0, 0, 0), (0, 0, 0))
    return R.root


def log(name='log', L=2.2, r=0.17, seed=1):
    """fallen log: slightly curved tapered trunk, lighter cut ring at one end, moss cap on top, a snapped branch stub"""
    R = Rig(name); rnd = random.Random(seed); bark = _mat('wood', '#4a3626', 'bark'); moss = _mat('leaves', '#5d8a3a', 'moss'); cut = _mat('wood', '#c9a46a', 'cut')
    pts = [(-L / 2 + L * k / 4, 0.12 * math.sin(k * 0.9 + seed) * L * 0.1, r * (1.0 - 0.15 * k / 4) + 0.0) for k in range(5)]
    for k in range(4): _limb(R, pts[k], pts[k + 1], r * (1.0 - 0.15 * k / 4), r * (1.0 - 0.15 * (k + 1) / 4), bark, seg=8)
    R.cyl(r * 0.92, 0.02, (-L / 2 - 0.005, pts[0][1], r), cut, axis='x') if hasattr(R, 'cyl') else None
    for k in range(3): R._add(_blob(f'm{k}', (-L * 0.3 + k * L * 0.28 + rnd.uniform(-0.1, 0.1), pts[k + 1][1], r * 1.65), (L * 0.11, r * 0.85, r * 0.32), seed * 5 + k, moss, rough=0.3), (0, 0, 0), (0, 0, 0))
    _limb(R, (0.1, 0, r * 1.5), (0.22, r * 0.9, r * 2.6), r * 0.22, r * 0.12, bark, seg=5)
    return R.root


def stump(name='stump', r=0.32, h=0.45, seed=1):
    R = Rig(name); rnd = random.Random(seed); bark = _mat('wood', '#4d3828', 'bark'); cut = _mat('wood', '#cfa970', 'cut'); n = 9; bm = bmesh.new()
    top = [bm.verts.new((r * (0.92 + 0.08 * rnd.random()) * math.cos(math.tau * k / n), r * (0.92 + 0.08 * rnd.random()) * math.sin(math.tau * k / n), h * rnd.uniform(0.92, 1.0))) for k in range(n)]
    bot = [bm.verts.new((r * 1.25 * math.cos(math.tau * k / n), r * 1.25 * math.sin(math.tau * k / n), 0.0)) for k in range(n)]
    for k in range(n): bm.faces.new((bot[k], bot[(k + 1) % n], top[(k + 1) % n], top[k]))
    me = bpy.data.meshes.new('stump'); bm.to_mesh(me); ob = bpy.data.objects.new('stump', me); sbl.link(ob); me.materials.append(bark)
    for pl in me.polygons: pl.use_smooth = True
    bm.free(); R._add(ob, (0, 0, 0), (0, 0, 0)); cm = sbl.mesh_obj('cut', [(r * 0.9 * math.cos(math.tau * k / n), r * 0.9 * math.sin(math.tau * k / n), h * 0.99) for k in range(n)], [list(range(n))], mat=cut, smooth=False); R._add(cm, (0, 0, 0), (0, 0, 0))
    return R.root


def rock(name='rock', r=0.45, seed=1, moss=True):
    """faceted boulder: deformed icosphere, grey, with a moss cap on top"""
    R = Rig(name); rnd = random.Random(seed); R._add(_blob('r0', (0, 0, r * 0.45), (r, r * rnd.uniform(0.7, 1.0), r * 0.62), seed * 3, _mat('stone', '#8a877e', 'rock'), rough=0.3), (0, 0, 0), (0, 0, 0))
    if moss: R._add(_blob('r1', (r * 0.1, 0, r * 0.82), (r * 0.7, r * 0.6, r * 0.22), seed * 3 + 1, _mat('leaves', '#5f8c3e', 'moss'), rough=0.3), (0, 0, 0), (0, 0, 0))
    return R.root


def sapling(name='sapling', h=1.8, seed=1, leaf='#5c9440'):
    """thin young tree: slim leaning trunk and a loose spray of small leaf masses; fills the gap between ground cover and big trunks"""
    R = Rig(name); rnd = random.Random(seed); bark = _mat('wood', '#6b5238', 'bark'); mats = [_mat('leaves', _shade(leaf, l), f'leaf{i}') for i, l in enumerate((1.18, 1.0, 0.8))]
    lean = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)); top = (lean[0] * h, lean[1] * h, h); _limb(R, (0, 0, 0), top, 0.04, 0.015, bark, seg=5)
    for i in range(rnd.randint(7, 10)):
        t = rnd.uniform(0.35, 1.0); b = (lean[0] * h * t, lean[1] * h * t, h * t); e = (b[0] + rnd.uniform(-0.45, 0.45), b[1] + rnd.uniform(-0.45, 0.45), b[2] + rnd.uniform(0.0, 0.2)); _limb(R, b, e, 0.012, 0.006, bark, seg=4); _clump(R, e, (lambda q: (q, q, q))(rnd.uniform(0.14, 0.24)), mats, rnd, t, sub=1, squash=0.7)
    return R.root


def litter(name='litter', seed=1, n=7):
    """ground litter: faceted pebbles and curled dry leaves. Breaks up bare dirt / path in the near field (scatter many; used by foreground_fan)."""
    R = Rig(name); rnd = random.Random(seed); pm = [_mat('stone', c, 'pebble') for c in ('#5e564b', '#4a4238', '#6d6455')]; lm = [_mat('grass', c, 'leaf') for c in ('#8a5a26', '#6b4420', '#a07430', '#7a6a2a')]
    for i in range(n):
        x, y = rnd.uniform(-0.18, 0.18), rnd.uniform(-0.18, 0.18)
        if rnd.random() < 0.2:
            r = rnd.uniform(0.008, 0.02); R._add(sbl.mesh_obj(f'{R.name}_p{i}', [(x + r * math.cos(a) * rnd.uniform(0.8, 1.2), y + r * math.sin(a) * rnd.uniform(0.8, 1.2), 0.0) for a in (0, 1.2, 2.5, 3.7, 5.0)] + [(x, y, r * 0.8)], [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5]], mat=rnd.choice(pm), smooth=False), (0, 0, 0), (0, 0, 0))
        else:
            a = rnd.uniform(0, math.tau); l, w = rnd.uniform(0.05, 0.1), rnd.uniform(0.02, 0.035); ca, sa = math.cos(a), math.sin(a); lift = rnd.uniform(0.004, 0.015)
            R._add(sbl.mesh_obj(f'{R.name}_l{i}', [(x, y, 0.002), (x + l * ca - w * sa, y + l * sa + w * ca, lift), (x + 1.6 * l * ca, y + 1.6 * l * sa, 0.003), (x + l * ca + w * sa, y + l * sa - w * ca, lift)], [[0, 1, 2], [0, 2, 3]], mat=rnd.choice(lm), smooth=False), (0, 0, 0), (0, 0, 0))
    return R.root


def picture(name='picture', w=0.6, h=0.45, seed=1):
    R = Rig(name); rnd = random.Random(seed); fr = _mat('wood', '#4a3626', 'frame')
    R.box((w, 0.03, h), (0, 0, h / 2), fr, bevel=0.008)
    cols = ['#d8a860', '#5f8fa8', '#8fb070', '#c86a50', '#f0e6c8']
    R.box((w - 0.08, 0.034, h - 0.08), (0, -0.002, h / 2), _mat('paper', rnd.choice(cols), 'canvas'))
    for i in range(3): R.box((rnd.uniform(0.08, 0.2), 0.036, rnd.uniform(0.06, 0.18)), (rnd.uniform(-w / 3, w / 3), -0.004, h * rnd.uniform(0.3, 0.7)), _mat('paper', rnd.choice(cols), f'canvas{i}'))
    return R.root


def clock(name='clock', r=0.18):
    R = Rig(name); R.cyl(r, 0.04, (0, 0, r), _mat('ceramic', '#f4f1e8', 'face'), axis='y', seg=32); R.cyl(r + 0.02, 0.035, (0, 0.003, r), _mat('wood', '#3a2a20', 'rim'), axis='y', seg=32)
    R.box((0.012, 0.01, r * 0.7), (0, -0.03, r + r * 0.32), _mat('rubber', '#111111', 'hand'), rot=(0, 0.4, 0)); R.box((0.01, 0.01, r * 0.5), (r * 0.18, -0.03, r + 0.0), _mat('rubber', '#111111', 'hand'), rot=(0, -1.2, 0))
    return R.root


def rug(name='rug', w=2.2, d=1.6, col='#8a4a3a'):
    R = Rig(name); R.box((w, d, 0.02), (0, 0, 0.011), _mat('fabric', col, 'rug', ), bevel=0.006); R.box((w - 0.25, d - 0.25, 0.024), (0, 0, 0.012), _mat('fabric', '#d8c8a0', 'rug_inner'), bevel=0.004)
    return R.root


def tiles(name='tiles', L=3.2, h=0.45, col='#d3e0e2'):
    R = Rig(name); R.box((L, 0.02, h), (0, 0, h / 2), ml.get('ceramic', col, region='tiles', bricks=True, scale=0.15, bump=0.3)); return R.root


CATALOGUE = {
    'tuft': (tuft, (0.2, 0.2, 0.3), 'vegetation ground-cover'), 'fern': (fern, (0.9, 0.9, 0.6), 'vegetation forest understory'), 'log': (log, (2.2, 0.4, 0.5), 'forest fallen wood'), 'stump': (stump, (0.7, 0.7, 0.45), 'forest wood'), 'rock': (rock, (0.9, 0.9, 0.5), 'forest stone terrain'), 'sapling': (sapling, (0.8, 0.8, 1.8), 'vegetation forest understory'), 'litter': (litter, (0.4, 0.4, 0.05), 'ground-cover pebbles leaves path'),
    'house': (house, (8, 7, 6.5), 'building village town residential'), 'shop': (shop, (6, 7, 7.5), 'building village town street'), 'warehouse': (warehouse, (18, 10, 8), 'building industrial farm'),
    'tree_oak': (lambda **k: tree('oak', **k), (7, 7, 7), 'vegetation forest park'), 'tree_pine': (lambda **k: tree('pine', **k), (4, 4, 7), 'vegetation forest mountain'),
    'tree_birch': (lambda **k: tree('birch', **k), (3, 3, 7), 'vegetation forest park'), 'tree_poplar': (lambda **k: tree('poplar', **k), (2, 2, 8), 'vegetation road farm'),
    'bush': (bush, (1.4, 1.4, 0.9), 'vegetation'), 'flower_patch': (flower_patch, (2, 2, 0.5), 'vegetation garden'),
    'table': (table, (1.4, 0.8, 0.76), 'interior'), 'chair': (chair, (0.45, 0.45, 0.9), 'interior'), 'sofa': (sofa, (2, 0.9, 0.9), 'interior'), 'counter': (counter, (3, 0.62, 2.2), 'interior kitchen'),
    'fridge': (fridge, (0.7, 0.7, 1.8), 'interior kitchen'), 'stove': (stove, (0.6, 0.62, 0.9), 'interior kitchen'), 'shelf': (shelf, (1, 0.3, 1.8), 'interior'),
    'lamp_post': (lamp_post, (1.06, 0.56, 4.65), 'street'), 'bench': (bench, (1.7, 0.6, 0.95), 'street park'), 'fence': (fence, (6, 0.1, 1.2), 'street farm village'), 'crate': (crate, (0.8, 0.8, 0.8), 'industrial'),
    'barrel': (barrel, (0.6, 0.6, 0.9), 'industrial'), 'sign_post': (sign_post, (0.7, 0.1, 2.4), 'road'), 'mailbox': (mailbox, (0.3, 0.2, 1.3), 'street'), 'truck': (truck, (6.2, 2.2, 2.9), 'vehicle road industrial'),
    'picture': (picture, (0.6, 0.03, 0.45), 'interior decor'), 'clock': (clock, (0.4, 0.06, 0.4), 'interior decor'), 'rug': (rug, (2.2, 1.6, 0.03), 'interior'), 'tiles': (tiles, (3.2, 0.02, 0.45), 'interior kitchen'),
    'car': (car, (4.4, 1.9, 1.7), 'vehicle road'), 'road': (road, (60, 7, 0.1), 'road'), 'cup': (cup, (0.08, 0.08, 0.09), 'prop'), 'pot': (pot, (0.3, 0.24, 0.14), 'prop kitchen'), 'plant': (plant, (0.3, 0.3, 0.9), 'interior'),
}


def build(kind, **kw):
    return CATALOGUE[kind][0](**kw)


def bounds(root):
    """world bounds of root + children (min, max) from evaluated mesh vertices"""
    dg = bpy.context.evaluated_depsgraph_get(); lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in [root] + list(root.children_recursive):
        if o.type != 'MESH': continue
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        for v in me.vertices:
            p = oe.matrix_world @ v.co; lo = Vector((min(lo[i], p[i]) for i in range(3))); hi = Vector((max(hi[i], p[i]) for i in range(3)))
        oe.to_mesh_clear()
    return lo, hi


def check(root, expect=None, tol=0.5):
    """asset gate numbers: size, origin (min z ~ 0, centred in xy), material regions, mesh count, degenerate faces. Returns dict(size, min_z, regions, problems)."""
    bpy.context.view_layer.update(); lo, hi = bounds(root); size = tuple(round(hi[i] - lo[i], 3) for i in range(3)); regions = set()
    probs = []; notes = []; bad = 0
    for o in root.children_recursive:
        if o.type == 'MESH':
            for m in o.data.materials:
                if m: regions.add(m.get('ml_region') or m.name)
            bad += sum(1 for p in o.data.polygons if p.area < 1e-8)
    if abs(lo.z) > 0.08 and root.name.split('_')[0] not in ('road',): probs.append(f'underside at z={lo.z:.2f}, origin should be ground')
    if expect and any(abs(size[i] - expect[i]) > tol * max(expect[i], 0.1) for i in range(3)): probs.append(f'size {size} vs expected {expect}')
    if bad: probs.append(f'{bad} zero-area faces')
    if len(regions) < 2 and root.name.split('_')[0] not in ('road',): notes.append('single material region (ok for one-material props)')
    return dict(size=size, min_z=round(lo.z, 3), regions=sorted(regions), n_mesh=sum(o.type == 'MESH' for o in root.children_recursive), problems=probs, notes=notes)


def scatter(kinds, area, n, avoid=None, seed=1, zones=None, ground_z=lambda x, y: 0.0, scale=(0.8, 1.25), lod='lo', col=None):
    """instanced vegetation / props: builds ONE prototype per kind variant (4 seeds), then n linked duplicates (shared mesh data, parented empties).
    area=(x0,x1,y0,y1); avoid(x,y)->True means keep clear (subject paths, camera lines); zones=[(cx,cy,r,weight)] raise the density near them. Returns the list of roots."""
    rnd = random.Random(seed); protos = []
    for k in kinds:
        for v in range(3):
            kw = dict(seed=seed * 31 + v + 1)
            if k.startswith('tree'): kw['lod'] = lod
            if k == 'bush': kw.update(r=rnd.uniform(0.5, 0.9))
            p = build(k, **kw); protos.append(p)
    col = col or bpy.data.collections.new('scatter');
    try: bpy.context.scene.collection.children.link(col)
    except Exception: pass
    out = []; tries = 0
    while len(out) < n and tries < n * 30:
        tries += 1; x = rnd.uniform(area[0], area[1]); y = rnd.uniform(area[2], area[3])
        if avoid and avoid(x, y): continue
        if zones and rnd.random() > sum(w * max(0.0, 1 - math.hypot(x - cx, y - cy) / r) for cx, cy, r, w in zones) + 0.15: continue
        src = rnd.choice(protos); o = bpy.data.objects.new(src.name + '_i', None); sbl.link(o); o.location = (x, y, ground_z(x, y)); o.rotation_euler = (0, 0, rnd.uniform(0, math.tau)); s = rnd.uniform(*scale); o.scale = (s, s, s * rnd.uniform(0.9, 1.15))
        for ch in src.children_recursive:
            if ch.type != 'MESH': continue
            c = bpy.data.objects.new(ch.name + '_i', ch.data); sbl.link(c); c.parent = o; c.matrix_basis = ch.matrix_basis.copy()
        out.append(o)
    for p in protos:
        for ch in p.children_recursive: ch.hide_render = True; ch.hide_viewport = True
        p.hide_render = True
    return out
