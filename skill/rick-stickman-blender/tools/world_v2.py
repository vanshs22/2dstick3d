"""World v2: the staged outdoor set (docs/BLENDER_BUILD_GUIDE.md is the manual for this file).

Stages run in a fixed order. Each one is a function, and build(sc, stage=N) stops after stage N so every stage has a check render:
  1 MODEL     terrain (analytic height), tree / bush / grass / flower prototypes, Geometry Nodes scatter (thousands of instances)
  2 MATERIAL  layered ground (grass tones, dry patches, dirt shoulders, wheat fields), per-instance leaf colour, blade gradients
  3 LIGHT     low warm sun with sharp shadows + Nishita sky fill
  4 DEPTH     mist pass haze (aerial perspective), far ridges in blue, per-shot DOF (depth(cam, focus, fstop))
  5 GRADE     AgX Punchy, warm colour balance, saturation, bloom, vignette
Stage < 2 renders with a clay override (geometry only); stage < 3 renders under a flat grey world; stage < 4 has no haze; stage < 5 is ungraded.
Everything dense is instanced (GN Instance on Points): real objects are why v1 looked sparse."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import sbl, bcompat, rail_assets as ra

PALETTE = {
    'autumn': dict(leaves=['#b0341a', '#d2581e', '#ec8424', '#f2b230', '#c8a432', '#7c9a2c', '#4f7a26'],
                   conifer='#2c4a26', grass=['#4f7a22', '#6a8e2a', '#8a9a34', '#a8a040'], dry='#b89a48', dirt='#7a5a3a', wheat='#d6aa48',
                   blade_base='#2f5a18', blade_tip='#9cc048', flowers=['#d8281c', '#f4f0e4', '#f2c230'],
                   sun='#ffcf8a', sun_e=4.6, sun_el=24, sun_az=-120, haze='#cfd6e6', ridge_near='#5f7a5a', ridge_far='#8c9cc8'),
    'summer': dict(leaves=['#2f6a22', '#3f7a2a', '#4f8a2e', '#6a9a34', '#2a5a20'], conifer='#24442a',
                   grass=['#3c7a20', '#4f8a26', '#6a9a2e', '#7aa034'], dry='#a8a04a', dirt='#7a5a3a', wheat='#d8b450',
                   blade_base='#2a5a18', blade_tip='#a8c050', flowers=['#d8281c', '#f4f0e4', '#f2c230'],
                   sun='#ffe0b0', sun_e=4.4, sun_el=40, sun_az=-120, haze='#c8d8ec', ridge_near='#6a8a5a', ridge_far='#8aa0c8'),
}
# Look themes (Part 13): light + grade per location/time, chosen per film or per shot. Palette (what grows) is separate from theme (how it is lit and graded).
#   sun_el/az/e/col, sun_ang (shadow softness, deg), sky (fill strength), exp (AgX exposure), look, lift/gamma/gain, sat, haze (mist share), glare (bloom share), vig (vignette darkening)
THEMES = {
    'warm_autumn':   dict(sun_el=24, sun_az=-120, sun_e=8.0, sun_col='#ffcf8a', sun_ang=1.5, sky=0.5, exp=0.30, look='AgX - Punchy',
                          lift=(1.0, 0.985, 1.02), gamma=(1.03, 1.0, 0.95), gain=(1.07, 1.01, 0.92), sat=1.18, haze=0.45, glare=0.12, vig=0.40),
    'bright_summer': dict(sun_el=45, sun_az=-120, sun_e=5.0, sun_col='#fff0d8', sun_ang=1.5, sky=0.9, exp=0.30, look='AgX - Punchy',
                          lift=(1.0, 1.0, 1.02), gamma=(1.0, 1.0, 0.98), gain=(1.03, 1.02, 0.98), sat=1.12, haze=0.35, glare=0.08, vig=0.30),
    'neutral_day':   dict(sun_el=38, sun_az=-120, sun_e=4.4, sun_col='#fff4e4', sun_ang=2.0, sky=0.9, exp=0.30, look='None',
                          lift=(1, 1, 1), gamma=(1, 1, 1), gain=(1, 1, 1), sat=1.05, haze=0.35, glare=0.05, vig=0.20),
    'warm_interior': dict(sun_el=18, sun_az=-120, sun_e=3.2, sun_col='#ffc27a', sun_ang=3.0, sky=0.5, exp=0.55, look='AgX - Medium High Contrast',
                          lift=(1.0, 0.98, 0.98), gamma=(1.04, 1.0, 0.94), gain=(1.08, 1.0, 0.9), sat=1.12, haze=0.0, glare=0.15, vig=0.45),
    'cool_overcast': dict(sun_el=50, sun_az=-120, sun_e=1.3, sun_col='#e8eef8', sun_ang=20.0, sky=1.4, exp=0.35, look='AgX - Medium High Contrast',
                          lift=(0.99, 1.0, 1.03), gamma=(0.98, 1.0, 1.03), gain=(0.97, 1.0, 1.04), sat=0.98, haze=0.55, glare=0.0, vig=0.30),
    'sunset':        dict(sun_el=7, sun_az=-100, sun_e=5.2, sun_col='#ff9c58', sun_ang=1.0, sky=0.55, exp=0.45, look='AgX - Punchy',
                          lift=(1.0, 0.97, 1.03), gamma=(1.05, 0.99, 0.94), gain=(1.10, 1.0, 0.88), sat=1.2, haze=0.5, glare=0.22, vig=0.50),
}
CARD_INDEX = 7   # object pass index of kit character cards (kit_cast, cards_blender)
DEFAULT_THEME = {'autumn': 'warm_autumn', 'summer': 'bright_summer'}

ROAD_HALF, TRACK_HALF, ROAD_LEN = 3.6, 2.6, 22.0

# ======================================================================== stage 1: MODEL
def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def height(x, y):
    """analytic ground height: flat valley floor along the track (x), road corridor along y, hills rising from |y| 26 m.
    Analytic so actors and props can sit on it without ray casts."""
    d = abs(y)
    hills = smooth(26, 110, d) * (14 + 16 * smooth(60, 200, d))
    n = (math.sin(x * 0.021 + 1.3) * math.cos(y * 0.017 + 0.4) + 0.55 * math.sin(x * 0.047 + y * 0.031 + 2.1) + 0.3 * math.sin(x * 0.11 + 0.7) * math.cos(y * 0.09 + 1.9))
    bumps = 0.22 * (math.sin(x * 0.31 + y * 0.17) + math.cos(x * 0.13 - y * 0.29)) * smooth(TRACK_HALF + 1, TRACK_HALF + 5, d) * (1 - (abs(x) < ROAD_HALF + 2 and d < ROAD_LEN + 2))
    ends = smooth(165, 250, abs(x)) * smooth(9, 30, d) * 34   # the valley closes past both ends of the line; the track runs on through a cutting
    return max(hills, ends) * (0.75 + 0.45 * n) + bumps

def ground_z(terr, x, y): return height(x, y)   # v1 signature kept for callers

def terrain(size=520, res=300):
    """grid displaced by height(); vertex groups `forest`, `grass`, `bush`, `flower` are the scatter densities (0..1)."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2)
    for v in bm.verts: v.co.z = height(v.co.x, v.co.y)
    me = bpy.data.meshes.new('terrain'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('terrain', me); sbl.link(o)
    for p in me.polygons: p.use_smooth = True
    rnd = random.Random(4); clear = [(rnd.uniform(-200, 200), rnd.choice((-1, 1)) * rnd.uniform(40, 160), rnd.uniform(12, 30)) for _ in range(14)]   # clearings: the forest is patchy, not a carpet
    G = {k: o.vertex_groups.new(name=k) for k in ('forest', 'grass', 'bush', 'flower')}
    for v in me.vertices:
        x, y = v.co.x, v.co.y; d = abs(y); r = math.hypot(x, y)
        on_road = abs(x) < ROAD_HALF + 0.6 and d < ROAD_LEN + 1; on_track = d < TRACK_HALF + 0.4
        cl = min([1.0] + [smooth(c[2] * 0.6, c[2], math.hypot(x - c[0], y - c[1])) for c in clear])
        forest = max(smooth(27, 36, d), smooth(170, 185, abs(x)) * smooth(11, 16, d)) * cl * (1 - smooth(240, 258, max(abs(x), d)))
        hedge = 0.12 * smooth(13, 16, d) * (1 - smooth(22, 26, d)) * (1 - (abs(x) < 9))   # a few trees nearer the line
        grass = 0.0 if (on_road or on_track) else (1 - smooth(30, 80, r)) * 0.9 + 0.1 * (1 - smooth(80, 140, r))
        bush = 0.0 if (on_road or on_track or abs(x) < 6 and d < 26) else smooth(22, 27, d) * (1 - smooth(30, 40, d)) * 0.7 + 0.3 * forest   # forest edge only: nearer bushes sit in front of the cameras
        flower = grass * 0.35 * (1 - smooth(20, 40, r))
        for k, w in (('forest', max(forest, hedge)), ('grass', grass), ('bush', bush), ('flower', flower)):
            if w > 0.001: G[k].add([v.index], w, 'REPLACE')
    for k in ('mask_low', 'mask_tall'): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', [1.0] * len(me.vertices))   # per-shot masks (shot_mask)
    return o

def shot_mask(terr, cam_loc=None, cam_target=None, subjects=(), r_low=2.5, r_tall=4.0, fg=7.0):   # radii >= the terrain grid (1.7 m): the masks are per vertex
    """shot-aware vegetation (Part 5): multiply the scatter densities so grass, flowers, bushes and trees never hide the subjects or fill the lens.
    subjects: (x, y) points (actors, wheels, props); within r_low grass/flowers thin to 25 %, within r_tall no bushes or trees.
    camera: within fg metres in front of the lens (a 70 deg cone) no bushes/trees and grass at 35 %. Call per shot; shot_mask(terr) resets."""
    import numpy as np
    me = terr.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); xy = co.reshape(-1, 3)[:, :2]
    low = np.ones(n, np.float32); tall = np.ones(n, np.float32)
    def ramp(d, r): return np.clip((d - r * 0.6) / (r * 0.4), 0, 1)
    for p in subjects:
        d = np.hypot(xy[:, 0] - p[0], xy[:, 1] - p[1]); low = np.minimum(low, 0.25 + 0.75 * ramp(d, r_low)); tall = np.minimum(tall, ramp(d, r_tall))
    if cam_loc is not None and cam_target is not None:
        c = np.array(cam_loc[:2], np.float32); f = np.array(cam_target[:2], np.float32) - c; f /= max(np.linalg.norm(f), 1e-6)
        v = xy - c; d = np.linalg.norm(v, axis=1); cos = (v @ f) / np.maximum(d, 1e-6)
        front = (cos > math.cos(math.radians(35))) | (d < 1.5); k = ramp(d, fg)
        low = np.where(front, np.minimum(low, 0.35 + 0.65 * k), low); tall = np.where(front, np.minimum(tall, k), tall)
    me.attributes['mask_low'].data.foreach_set('value', low); me.attributes['mask_tall'].data.foreach_set('value', tall); me.update()
    return float(low.mean()), float(tall.mean())

def _noisy_blob(bm, c, r, seed, squash=0.82):
    """leaf cluster: icosphere with low-frequency lumps (reads as a painted canopy clump, not a ball)"""
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in g['verts']:
        n = v.co.normalized(); k = 1 + 0.16 * math.sin(n.x * 3.1 + ph[0]) * math.cos(n.y * 2.7 + ph[1]) + 0.1 * math.sin(n.z * 5.3 + ph[2]) + rnd.uniform(-0.04, 0.04)
        v.co = Vector((v.co.x * k, v.co.y * k, v.co.z * k * squash)) + Vector(c); v.tag = True   # tag = foliage (wrapper lists go stale across bmesh ops)
    return g['verts']

def _cone(bm, base, r0, r1, h, seg=8):
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=h)
    for v in g['verts']: v.co += Vector(base) + Vector((0, 0, h / 2)); v.tag = True
    return g['verts']

def _limb(bm, a, b, r0, r1):
    """tapered cylinder from point a to b"""
    a, b = Vector(a), Vector(b); d = b - a; g = bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=r0, radius2=r1, depth=d.length)
    M = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for v in g['verts']: v.co = M @ v.co

def _tree_mesh(name, kind, seed, bark, leaf):
    """one object per tree: material 0 = bark, 1 = leaves. kind: broad (oak-like crown of 14-22 clumps), tall (poplar), conifer, birch"""
    rnd = random.Random(seed); bm = bmesh.new(); leaves = []
    if kind == 'conifer':
        _limb(bm, (0, 0, 0), (0, 0, 2.2), 0.22, 0.16); H = rnd.uniform(9, 12)
        for i in range(6):
            z = 1.6 + i * (H - 2) / 6; r = (1 - i / 6) * 2.4 + 0.4; leaves += _cone(bm, (0, 0, z), r, r * 0.25, (H - 2) / 6 * 1.6, seg=9)
    else:
        H = {'broad': rnd.uniform(5.5, 7.0), 'tall': rnd.uniform(8, 10), 'birch': rnd.uniform(6.5, 8)}[kind]
        rb = 0.12 if kind == 'birch' else 0.3; _limb(bm, (0, 0, -0.2), (0, 0, H * 0.62), rb, rb * 0.55)
        crown_r = {'broad': 3.2, 'tall': 1.7, 'birch': 2.0}[kind]; crown_h = {'broad': 3.4, 'tall': 6.5, 'birch': 4.0}[kind]; cz = H * 0.62 + crown_h * 0.35
        for i in range(rnd.randint(3, 5)):   # branches carry the crown out
            a = rnd.uniform(0, 6.28); tip = (math.cos(a) * crown_r * 0.7, math.sin(a) * crown_r * 0.7, cz + rnd.uniform(-0.6, 1.0)); _limb(bm, (0, 0, H * 0.5), tip, rb * 0.45, rb * 0.15)
        n = {'broad': 20, 'tall': 16, 'birch': 14}[kind]
        for i in range(n):
            u = rnd.uniform(0, 1); a = rnd.uniform(0, 6.28); rr = crown_r * math.sqrt(rnd.uniform(0.05, 1.0)); z = cz + (u - 0.45) * crown_h
            taper = 1 - abs(u - 0.45) * 0.9; s = rnd.uniform(0.8, 1.35) * (crown_r * 0.42) * max(0.45, taper)
            leaves += _noisy_blob(bm, (math.cos(a) * rr * taper, math.sin(a) * rr * taper, z), s, seed * 31 + i)
    for f in bm.faces: f.material_index = 1 if all(v.tag for v in f.verts) else 0; f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    bm.free(); me.materials.append(bark); me.materials.append(leaf)
    o = bpy.data.objects.new(name, me); return o

def _clump_mesh(name, seed, n=14, h=(0.25, 0.7), spread=0.12):
    """grass tuft: n curved, tapered blades (4 segments) fanning out from one root"""
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.28); bh = rnd.uniform(*h); lean = rnd.uniform(0.15, 0.55); w = rnd.uniform(0.012, 0.022); ox, oy = rnd.uniform(-spread, spread), rnd.uniform(-spread, spread)
        dx, dy = math.cos(a), math.sin(a); px, py = -dy, dx; prev = None
        for k in range(5):
            t = k / 4; z = bh * t; off = lean * bh * t * t; ww = w * (1 - t * 0.92)
            c = Vector((ox + dx * off, oy + dy * off, z)); l, r = bm.verts.new(c - Vector((px, py, 0)) * ww), bm.verts.new(c + Vector((px, py, 0)) * ww)
            if prev: bm.faces.new((prev[0], prev[1], r, l))
            prev = (l, r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return bpy.data.objects.new(name, me)

def _flower_mesh(name, seed):
    rnd = random.Random(seed); bm = bmesh.new(); h = rnd.uniform(0.3, 0.55)
    _limb(bm, (0, 0, 0), (0, 0, h), 0.006, 0.005)
    g = bmesh.ops.create_circle(bm, cap_ends=True, segments=10, radius=rnd.uniform(0.035, 0.06))
    for v in g['verts']: v.co.z += h
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    for p in me.polygons: p.material_index = 1 if p.center.z > h - 0.01 else 0
    bm.free(); return bpy.data.objects.new(name, me)

def prototypes(P):
    """hidden library collections the scatter picks from. Prototypes sit 1 km below ground (Reset Children puts them back at the points)."""
    lib = {}
    def coll(name, objs):
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
        for o in objs: c.objects.link(o); o.location = (0, 0, -1000)
        lib[name] = c
    bark = ra.M('bark_v2', '#4a3626', rough=0.95); birch = ra.M('birch_v2', '#d8d2c4', rough=0.9)
    leaf = leaf_material(P); con = leaf_material(P, conifer=True); blade = blade_material(P)
    trees = [_tree_mesh(f'tp_broad{i}', 'broad', 10 + i, bark, leaf) for i in range(4)] + [_tree_mesh(f'tp_tall{i}', 'tall', 20 + i, bark, leaf) for i in range(2)]
    trees += [_tree_mesh(f'tp_birch{i}', 'birch', 30 + i, birch, leaf) for i in range(2)] + [_tree_mesh(f'tp_con{i}', 'conifer', 40 + i, bark, con) for i in range(2)]
    coll('lib_trees', trees)
    bushes = []
    for i in range(4):
        bm = bmesh.new(); rnd = random.Random(60 + i)
        for k in range(rnd.randint(4, 7)): _noisy_blob(bm, (rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(0.4, 0.9)), rnd.uniform(0.5, 0.85), 600 + i * 10 + k, squash=0.7)
        me = bpy.data.meshes.new(f'tp_bush{i}'); bm.to_mesh(me); bm.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(leaf); bushes.append(bpy.data.objects.new(f'tp_bush{i}', me))
    coll('lib_bushes', bushes)
    clumps = [_clump_mesh(f'tp_grass{i}', 70 + i, n=random.Random(i).randint(10, 18), h=(0.18, 0.5)) for i in range(5)]
    for o in clumps: o.data.materials.append(blade)
    coll('lib_grass', clumps)
    stem = ra.M('stem_v2', '#4a6a22', rough=0.8); fl = []
    for i, c in enumerate(P['flowers']):
        o = _flower_mesh(f'tp_flower{i}', 80 + i); o.data.materials.append(stem); o.data.materials.append(ra.M('petal_' + c[1:], c, rough=0.6)); fl.append(o)
    coll('lib_flowers', fl)
    return lib

def _gn_scatter(name, coll, group, density, dist_min, scale, seed, tilt=0.0, align=False, mask=None):
    """Geometry Nodes: Distribute Points on Faces (Poisson, density from a vertex group) -> Instance on Points (random pick, yaw, scale) -> join with the input"""
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree'); I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'POISSON'
    dp.inputs['Distance Min'].default_value = dist_min; dp.inputs['Density Max'].default_value = density; dp.inputs['Seed'].default_value = seed
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = group
    L.new(gi.outputs[0], dp.inputs['Mesh']); dens_out = na.outputs['Attribute']
    if mask:   # density x per-shot mask attribute (shot_mask)
        mk = N.new('GeometryNodeInputNamedAttribute'); mk.data_type = 'FLOAT'; mk.inputs['Name'].default_value = mask
        mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(dens_out, mul.inputs[0]); L.new(mk.outputs['Attribute'], mul.inputs[1]); dens_out = mul.outputs[0]
    L.new(dens_out, dp.inputs['Density Factor'])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ip = N.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
    ri = N.new('FunctionNodeRandomValue'); ri.data_type = 'INT'; ri.inputs[4].default_value = 0; ri.inputs[5].default_value = 997; ri.inputs['Seed'].default_value = seed + 1
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'; rr.inputs[0].default_value = (-tilt, -tilt, 0); rr.inputs[1].default_value = (tilt, tilt, 6.283); rr.inputs['Seed'].default_value = seed + 2
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rs.inputs[2].default_value = scale[0]; rs.inputs[3].default_value = scale[1]; rs.inputs['Seed'].default_value = seed + 3
    e2r = N.new('FunctionNodeEulerToRotation'); L.new(rr.outputs[0], e2r.inputs[0])
    L.new(dp.outputs['Points'], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); L.new(ri.outputs[2], ip.inputs['Instance Index'])
    L.new(e2r.outputs[0], ip.inputs['Rotation']); L.new(rs.outputs[1], ip.inputs['Scale'])
    j = N.new('GeometryNodeJoinGeometry'); L.new(gi.outputs[0], j.inputs[0]); L.new(ip.outputs[0], j.inputs[0]); L.new(j.outputs[0], go.inputs[0])
    return ng

def scatter(terr, lib, dens=1.0):
    """forest, bushes, grass, flowers as GN modifiers on the terrain (each modifier only distributes on the mesh part, so the stack is independent)"""
    for nm, c, g, d, dm, s, sd, tilt in (('gn_forest', 'lib_trees', 'forest', 0.030, 3.6, (0.75, 1.45), 11, 0.05),
                                          ('gn_bush', 'lib_bushes', 'bush', 0.10, 1.6, (0.6, 1.4), 21, 0.1),
                                          ('gn_grass', 'lib_grass', 'grass', 14.0, 0.12, (0.6, 1.1), 31, 0.25),
                                          ('gn_flower', 'lib_flowers', 'flower', 1.2, 0.3, (0.8, 1.3), 41, 0.2)):
        m = terr.modifiers.new(nm, 'NODES'); m.node_group = _gn_scatter(nm, lib[c], g, d * dens, dm, s, sd, tilt, mask='mask_tall' if g in ('forest', 'bush') else 'mask_low')

def hills_far(P, layers=4, seed=1):
    """ridges past the terrain edge: each farther ridge lighter and bluer (aerial perspective baked into the colour as well as the mist)"""
    out = []; rnd = random.Random(seed); cn = sbl.hexlin(P['ridge_near'])[:3]; cf = sbl.hexlin(P['ridge_far'])[:3]
    for ax, side in (('y', 1), ('y', -1), ('x', 1), ('x', -1)):   # both sides of the valley and across both ends of the line
        for i in range(layers):
            t = i / max(1, layers - 1); d = side * (290 + i * 160); col = tuple(cn[k] * (1 - t) + cf[k] * t for k in range(3))
            m = bpy.data.materials.new(f'ridge{side}{i}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1
            vo = _n(nt, 'ShaderNodeTexVoronoi', Scale=0.08 / (1 + i)); tc = _n(nt, 'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])   # tree-crown speckle reads as forest at distance
            mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*[c * 0.62 for c in col], 1); mx.inputs[7].default_value = (*col, 1); nt.links.new(vo.outputs['Distance'], mx.inputs[0])
            nt.links.new(mx.outputs[2], b.inputs['Base Color']); bp = _n(nt, 'ShaderNodeBump', Strength=0.5); nt.links.new(vo.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
            bm = bmesh.new(); xs = 90; hh = 45 + i * 28; vs = []
            for j in range(xs + 1):
                x = -900 + j * 1800 / xs; z = (math.sin(j * 0.31 + i * 1.7 + side) * 0.45 + math.sin(j * 0.11 + i) * 0.4 + math.sin(j * 0.83 + i * 3) * 0.15 + 1) * hh * rnd.uniform(0.9, 1.1)
                q0, q1 = ((x, d, -10), (x, d + side * 30, z)) if ax == 'y' else ((d + side * 420, x, -10), (d + side * 450, x, z * 0.8))
                vs.append((bm.verts.new(q0), bm.verts.new(q1)))
            for j in range(xs): bm.faces.new((vs[j][0], vs[j + 1][0], vs[j + 1][1], vs[j][1]))
            me = bpy.data.meshes.new(f'ridge{ax}{side}{i}'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f'ridge{ax}{side}{i}', me); sbl.link(o); me.materials.append(m); out.append(o)
    return out

# ======================================================================== stage 2: MATERIAL
def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n

def _ramp(nt, cols, interp='LINEAR'):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; r.color_ramp.interpolation = interp
    while len(e) < len(cols): e.new(0.5)
    for i, c in enumerate(cols): e[i].position = i / max(1, len(cols) - 1); e[i].color = sbl.hexlin(c)
    return r

def ground_material(P):
    """grass tones (two noise scales) + dry patches + dirt shoulders by the track and road + wheat fields in stripes on the hills"""
    m = bpy.data.materials.new('ground_v2'); m.use_nodes = True; nt = m.node_tree; L = nt.links; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.95
    tc = _n(nt, 'ShaderNodeTexCoord'); sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    n1 = _n(nt, 'ShaderNodeTexNoise', Scale=0.08, Detail=6.0); n2 = _n(nt, 'ShaderNodeTexNoise', Scale=0.9, Detail=4.0); n3 = _n(nt, 'ShaderNodeTexNoise', Scale=0.012, Detail=2.0)
    for n in (n1, n2, n3): L.new(tc.outputs['Object'], n.inputs['Vector'])
    mix = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(n1.outputs['Fac'], mix.inputs[0]); mix.inputs[1].default_value = 0.7; L.new(n2.outputs['Fac'], mix.inputs[2])
    sc_ = _n(nt, 'ShaderNodeMath', operation='MULTIPLY'); sc_.inputs[1].default_value = 0.62; L.new(mix.outputs[0], sc_.inputs[0])   # keeps the dry tone to patches
    g = _ramp(nt, P['grass'] + [P['dry']]); L.new(sc_.outputs[0], g.inputs['Fac'])
    # wheat fields: big noise mask far from the line, wave stripes inside
    ay = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L.new(sep.outputs['Y'], ay.inputs[0])
    far = _n(nt, 'ShaderNodeMapRange'); far.inputs['From Min'].default_value = 30; far.inputs['From Max'].default_value = 45; L.new(ay.outputs[0], far.inputs['Value'])
    fm = _n(nt, 'ShaderNodeMapRange'); fm.inputs['From Min'].default_value = 0.52; fm.inputs['From Max'].default_value = 0.56; L.new(n3.outputs['Fac'], fm.inputs['Value'])
    fk = _n(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(far.outputs[0], fk.inputs[0]); L.new(fm.outputs[0], fk.inputs[1])
    wv = _n(nt, 'ShaderNodeTexWave', Scale=0.6, Distortion=1.5); L.new(tc.outputs['Object'], wv.inputs['Vector'])
    wcol = _n(nt, 'ShaderNodeMix', data_type='RGBA'); wcol.inputs[6].default_value = sbl.hexlin(P['wheat']); wcol.inputs[7].default_value = sbl.hexlin('#b8862e'); L.new(wv.outputs['Fac'], wcol.inputs[0])
    c1 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); L.new(fk.outputs[0], c1.inputs[0]); L.new(g.outputs[0], c1.inputs[6]); L.new(wcol.outputs[2], c1.inputs[7])
    # dirt shoulders: 2.6-5 m from the track, 3.6-5 m from the road, broken by noise
    dt = _n(nt, 'ShaderNodeMapRange'); dt.inputs['From Min'].default_value = 5.2; dt.inputs['From Max'].default_value = 2.8; L.new(ay.outputs[0], dt.inputs['Value'])
    ax = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L.new(sep.outputs['X'], ax.inputs[0])
    dr = _n(nt, 'ShaderNodeMapRange'); dr.inputs['From Min'].default_value = 5.4; dr.inputs['From Max'].default_value = 3.8; L.new(ax.outputs[0], dr.inputs['Value'])
    dmax = _n(nt, 'ShaderNodeMath', operation='MAXIMUM'); L.new(dt.outputs[0], dmax.inputs[0]); L.new(dr.outputs[0], dmax.inputs[1])
    dn = _n(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(dmax.outputs[0], dn.inputs[0]); L.new(n2.outputs['Fac'], dn.inputs[1])
    dk = _n(nt, 'ShaderNodeMath', operation='MULTIPLY', use_clamp=True); L.new(dn.outputs[0], dk.inputs[0]); dk.inputs[1].default_value = 2.2
    c2 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); L.new(dk.outputs[0], c2.inputs[0]); L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = sbl.hexlin(P['dirt'])
    L.new(c2.outputs[2], b.inputs['Base Color'])
    bp = _n(nt, 'ShaderNodeBump', Strength=0.35); L.new(n2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

def leaf_material(P, conifer=False):
    """per-tree colour: Object Info Random (one value per instance) through the autumn ramp, plus world-space noise so neighbours drift;
    crowns darken toward the bottom (Generated Z) and let light through (translucent mix) so backlit trees glow"""
    m = bpy.data.materials.new('leaf_v2' + ('_con' if conifer else '')); m.use_nodes = True; nt = m.node_tree; L = nt.links; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.8; out = nt.nodes['Material Output']
    oi = _n(nt, 'ShaderNodeObjectInfo'); tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise', Scale=0.04, Detail=2.0); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    if conifer: col = _ramp(nt, [P['conifer'], '#3a5a2a'])
    else: col = _ramp(nt, P['leaves'])
    ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.18; L.new(oi.outputs['Random'], ad.inputs[2])
    L.new(ad.outputs[0], col.inputs['Fac'])
    sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    sh = _n(nt, 'ShaderNodeMapRange'); sh.inputs['From Min'].default_value = 0.3; sh.inputs['From Max'].default_value = 0.95; sh.inputs['To Min'].default_value = 0.72; L.new(sep.outputs['Z'], sh.inputs['Value'])
    dk = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); dk.inputs[0].default_value = 1.0; L.new(col.outputs[0], dk.inputs[6])
    cv = _n(nt, 'ShaderNodeCombineColor'); [L.new(sh.outputs[0], cv.inputs[i]) for i in range(3)]; L.new(cv.outputs[0], dk.inputs[7])
    L.new(dk.outputs[2], b.inputs['Base Color'])
    tr = _n(nt, 'ShaderNodeBsdfTranslucent'); L.new(col.outputs[0], tr.inputs['Color'])
    ms = _n(nt, 'ShaderNodeMixShader'); ms.inputs[0].default_value = 0.22; L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs['Surface'])
    bp = _n(nt, 'ShaderNodeBump', Strength=0.6); n2 = _n(nt, 'ShaderNodeTexNoise', Scale=6.0, Detail=3.0); L.new(n2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

def blade_material(P):
    """dark base -> bright tip (Generated Z), per-clump tint (Object Info Random) between fresh green and dry straw"""
    m = bpy.data.materials.new('blade_v2'); m.use_nodes = True; nt = m.node_tree; L = nt.links; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.6
    tc = _n(nt, 'ShaderNodeTexCoord'); sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    g = _ramp(nt, [P['blade_base'], P['blade_tip']]); L.new(sep.outputs['Z'], g.inputs['Fac'])
    oi = _n(nt, 'ShaderNodeObjectInfo'); t = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); L.new(g.outputs[0], t.inputs[6])
    tint = _ramp(nt, ['#d8f0b0', '#ffffff', '#ffe0a0']); L.new(oi.outputs['Random'], tint.inputs['Fac']); L.new(tint.outputs[0], t.inputs[7]); t.inputs[0].default_value = 1.0
    L.new(t.outputs[2], b.inputs['Base Color'])
    tr = _n(nt, 'ShaderNodeBsdfTranslucent'); L.new(g.outputs[0], tr.inputs['Color']); ms = _n(nt, 'ShaderNodeMixShader'); ms.inputs[0].default_value = 0.25
    L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

# ======================================================================== stage 3: LIGHT / SHADOW
def light(sc, P, T):
    """theme sun (direction, colour, strength, softness) + physical sky as fill. Warm themes: low sun, 1-1.5 deg angle for the crisp cartoon shadow edge."""
    so, S = sbl.sky_and_sun(sc, sun_az_deg=T['sun_az'], sun_el_deg=T['sun_el'], sun_strength=T['sun_e'], sun_color=T['sun_col'], sky_strength=T['sky'], haze_color=P['haze'], haze_start=25, haze_depth=320)
    so.data.angle = math.radians(T['sun_ang'])
    return so

def clouds(seed=5, n=22):
    """painted cumulus: clusters of lumpy blobs, flat bottoms, far out (800-1500 m) so they sit in the sky band of every lens"""
    rnd = random.Random(seed); m = bpy.data.materials.new('cloud_v2'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = sbl.hexlin('#ffffff'); b.inputs['Roughness'].default_value = 1.0
    b.inputs['Emission Color'].default_value = sbl.hexlin('#fff6ea'); b.inputs['Emission Strength'].default_value = 0.7
    bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.283); R = rnd.uniform(800, 1500); cx, cy, cz = math.cos(a) * R, math.sin(a) * R, rnd.uniform(160, 330); s = rnd.uniform(35, 70)
        for k in range(rnd.randint(5, 9)):
            vs = _noisy_blob(bm, (cx + rnd.uniform(-2.2, 2.2) * s, cy + rnd.uniform(-1, 1) * s, cz + rnd.uniform(0, 0.6) * s), s * rnd.uniform(0.6, 1.1), seed * 97 + i * 13 + k, squash=0.6)
            for v in vs: v.co.z = max(v.co.z, cz - s * 0.15)   # flat base
    me = bpy.data.meshes.new('clouds'); bm.to_mesh(me); bm.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m)
    o = bpy.data.objects.new('clouds', me); sbl.link(o); o.visible_shadow = False; return o

def flat_light(sc):
    w = bpy.data.worlds.new('flat'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.6, 0.6, 0.6, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0

# ======================================================================== stage 4: DEPTH
def depth(cam, focus, fstop=4.0):
    """per shot: focus on the subject (point or object), real f-stop. Wide/EWS f/8-16, MS f/4, CU f/2-2.8.
    The distance is measured from the EVALUATED camera (depsgraph updated first): matrix_world of a camera just moved by script is stale,
    which once gave focus 0 and a fully blurred frame. Raises on a non-finite or near-zero distance instead of rendering blur. Returns the distance."""
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    cpos = bcompat.eval_location(cam)
    tgt = Vector(focus) if isinstance(focus, (Vector, tuple, list)) else bcompat.eval_location(focus)
    d = (tgt - cpos).length
    if not math.isfinite(d) or d < 0.05: raise ValueError(f'DOF focus distance {d!r} invalid (camera {tuple(cpos)}, target {tuple(tgt)})')
    cam.data.dof.focus_object = None; cam.data.dof.focus_distance = d   # a distance, not focus_object: same rule for points and objects, and QA can read it back
    return d

# ======================================================================== stage 5: GRADE
def grade(sc, P, T, haze_amount=None, graded=True):
    """compositor: mist haze on geometry only (the sky keeps its colour), bloom, lift/gamma/gain, saturation, vignette, all from theme T. AgX view."""
    sc.view_settings.view_transform = 'AgX'   # AgX from the first lit stage: Standard clips the sky and hides what the light does
    if graded:
        try: sc.view_settings.look = T['look']
        except TypeError: sc.view_settings.look = 'None'
    sc.view_settings.exposure = T['exp'] if graded else 0.25
    haze_amount = T['haze'] if haze_amount is None else haze_amount
    nt, comp = bcompat.comp_tree(sc); N = nt.nodes; L = nt.links
    rl = N.new('CompositorNodeRLayers')
    sky = bcompat.math(nt, 'LESS_THAN', 5000); L.new(rl.outputs['Depth'], sky.inputs[0])   # 1 on geometry, 0 on the sky
    mm = bcompat.math(nt, 'MULTIPLY'); L.new(rl.outputs['Mist'], mm.inputs[0]); L.new(sky.outputs[0], mm.inputs[1])
    ms = bcompat.math(nt, 'MULTIPLY', haze_amount, clamp=True); L.new(mm.outputs[0], ms.inputs[0])
    hz = N.new('CompositorNodeRGB'); hz.outputs[0].default_value = sbl.hexlin(P['haze'])
    mx = bcompat.Mix(nt); L.new(ms.outputs[0], mx.fac); L.new(rl.outputs['Image'], mx.a); L.new(hz.outputs[0], mx.b); last = mx.out
    pre = last   # hazed, ungraded: the kit cards take this branch (see CARD_INDEX below)
    if graded:
        if T['glare'] > 0: _, gi, go = bcompat.glare_fog(nt, threshold=1.6, amount=T['glare'])   # el4cteo compositing rule: threshold above ordinary diffuse highlights, only lamps and the sun side glow; L.new(last, gi); last = go
        _, ci, co = bcompat.color_balance(nt, T['lift'], T['gamma'], T['gain']); L.new(last, ci); last = co
        _, hi, ho = bcompat.hue_sat(nt, T['sat']); L.new(last, hi); last = ho
        if T['vig'] > 0:
            inv = bcompat.Mix(nt); inv.a.default_value = (1 - T['vig'], 1 - T['vig'] * 1.1, 1 - T['vig'] * 1.05, 1); inv.b.default_value = (1, 1, 1, 1)
            L.new(bcompat.vignette_mask(nt), inv.fac); vm = bcompat.Mix(nt, 'MULTIPLY', 1.0); L.new(last, vm.a); L.new(inv.out, vm.b); last = vm.out
        # kit cards (pass_index CARD_INDEX) skip colour balance, saturation and bloom and cancel the view exposure, so the flat art keeps its own colours
        # (the white head stays white under warm, sunset or interior themes; tests/test_render_bpy.py FaceWhite)
        sc.view_layers[0].use_pass_object_index = True
        k = bcompat.math(nt, 'MULTIPLY', 2.0 ** -sc.view_settings.exposure); cm = bcompat.Mix(nt, 'MULTIPLY', 1.0); L.new(pre, cm.a); cm.b.default_value = (2.0 ** -sc.view_settings.exposure,) * 3 + (1,)
        mi, mo = bcompat.id_mask(nt, CARD_INDEX); L.new(rl.outputs['Object Index' if bcompat.V5 else 'IndexOB'], mi)
        sel = bcompat.Mix(nt); L.new(mo, sel.fac); L.new(last, sel.a); L.new(cm.out, sel.b); last = sel.out
        nt.nodes.remove(k)
    L.new(last, comp.inputs[0])

# ======================================================================== runner
def build(sc, preset='autumn', stage=5, dens=1.0, theme=None):
    """stage 1..5 (see module doc); theme = THEMES key (default per palette). Returns dict(terrain, lib, ridges, sun, P, T)."""
    P = PALETTE[preset]; T = THEMES[theme or DEFAULT_THEME[preset]]; sc.render.use_compositing = True
    terr = terrain(); lib = prototypes(P); scatter(terr, lib, dens); ridges = hills_far(P)
    terr.data.materials.append(ground_material(P))
    if stage < 2:
        clay = bpy.data.materials.new('clay'); clay.use_nodes = True; clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.55, 0.55, 1)
        sc.view_layers[0].material_override = clay
    sun = light(sc, P, T) if stage >= 3 else flat_light(sc)
    sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True
    if stage >= 3: clouds()
    grade(sc, P, T, haze_amount=None if stage >= 4 else 0.0, graded=stage >= 5)
    return dict(terrain=terr, lib=lib, ridges=ridges, sun=sun, P=P, T=T)
