"""Staged real-world generator. Order follows the brief: 1 set (geometry) -> 2 colour/materials -> 3 depth+shadow -> 4 sky/sun/haze/wind/air.
Each stage is a function; `build(sc, preset)` runs them in order so a stage can be skipped or tested alone."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import sbl, rail_assets as ra

PRESETS = {
  'autumn': dict(grass=('#4a7a22', '#8a9a30'), leaves=['#a8461c', '#bf7620', '#962c1c', '#76842a'], sky_top='#2f6fd0', sky_hor='#cfe0f0', haze='#d8c8b0', sun='#ffd9a0', sun_e=3.2),
  'summer': dict(grass=('#2c6a17', '#5c9a26'), leaves=['#2f7a2a', '#4a9a2e', '#3a8a30'], sky_top='#2a64cf', sky_hor='#bcd3ee', haze='#c8dcf0', sun='#ffe6c0', sun_e=3.0),
}

def N(*a): return bpy.data.node_groups

# ---- stage 1: SET (geometry) ----
def terrain(size=400, seed=3, flat_r=14, h=14, res=160):
    """displaced grid: flat corridor along x (|y|<flat_r) for track/road, rolling hills beyond"""
    me = bpy.data.meshes.new('terrain'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2)
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        x, y = v.co.x, v.co.y; d = abs(y)
        w = min(1.0, max(0.0, (d - flat_r) / 60.0)); w = w * w * (3 - 2 * w)
        n = (math.sin(x * 0.011 + ph[0]) * math.cos(y * 0.013 + ph[1]) + 0.5 * math.sin(x * 0.027 + y * 0.021 + ph[2]) + 0.25 * math.sin(x * 0.06 + ph[3]) * math.cos(y * 0.055 + ph[4]))
        v.co.z = (n * 0.5 + 0.4) * h * w * (0.6 + d / size)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('terrain', me); sbl.link(o)
    for p in me.polygons: p.use_smooth = True
    return o

def tree_proto(name, leaves, seed):
    """multi-lump broadleaf: trunk + branches + 7 jittered foliage blobs with two tones"""
    rnd = random.Random(seed); rig = ra.Rig(name)
    bark = ra.M('bark', '#4a3626', rough=0.95)
    rig.cyl(0.22, 3.0, (0, 0, 1.5), bark, 'z', r2=0.14, seg=10)
    for i in range(3):
        a = i * 2.1 + rnd.uniform(0, 1); rig.cyl(0.07, 1.6, (math.cos(a) * 0.5, math.sin(a) * 0.5, 3.1), bark, 'z', seg=6).rotation_euler = (math.sin(a) * 0.7, -math.cos(a) * 0.7, 0)
    for i in range(8):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.2, 1.1); s = rnd.uniform(0.75, 1.25)
        c = leaves[rnd.randrange(len(leaves))]
        m = ra.M('leaf_' + c[1:], c, rough=0.85); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.2 if 'Subsurface Weight' in m.node_tree.nodes['Principled BSDF'].inputs else 0
        rig.sph(s, (math.cos(a) * r, math.sin(a) * r, 3.6 + rnd.uniform(-0.3, 1.4)), m)
    return rig

def trees(count, area, leaves, seed=7, avoid=lambda x, y: False, scale=(0.6, 1.15), terr=None):
    """instance prototypes as linked-collection copies; area=(x0,x1,y0,y1)"""
    rnd = random.Random(seed); protos = [tree_proto(f'tproto{i}', leaves, seed + i) for i in range(4)]
    for p in protos:
        for c in [p.root] + list(p.root.children_recursive): c.hide_render = True
    out = []
    for i in range(count):
        for _ in range(8):
            x = rnd.uniform(area[0], area[1]); y = rnd.uniform(area[2], area[3])
            if not avoid(x, y): break
        else: continue
        z = ground_z(terr, x, y) if terr else 0
        sc = rnd.uniform(*scale); p = protos[rnd.randrange(4)]
        r = ra.Rig(f'tree{i}'); r.root.location = (x, y, z); r.root.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); r.root.scale = (sc, sc, sc * rnd.uniform(0.9, 1.2))
        # shared mesh data, per-instance object copies
        for c in p.root.children_recursive:
            o = bpy.data.objects.new(c.name + f'_{i}', c.data); o.parent = r.root; o.location = c.location; o.rotation_euler = c.rotation_euler; o.scale = c.scale; sbl.link(o)
        out.append(r)
    return out

def ground_z(terr, x, y):
    if terr is None: return 0.0
    dg = bpy.context.evaluated_depsgraph_get(); ok, loc, nrm, idx = terr.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1)))
    return loc.z if ok else 0.0

# ---- stage 2: COLOUR / MATERIAL ----
def ground_material(preset):
    P = PRESETS[preset]; m = bpy.data.materials.new('ground_real'); m.use_nodes = True; t = m.node_tree; n = t.nodes; l = t.links; n.clear()
    out = n.new('ShaderNodeOutputMaterial'); b = n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.95; l.new(b.outputs[0], out.inputs[0])
    tc = n.new('ShaderNodeTexCoord'); ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 0.35; ns.inputs['Detail'].default_value = 8; l.new(tc.outputs['Object'], ns.inputs['Vector'])
    ns2 = n.new('ShaderNodeTexNoise'); ns2.inputs['Scale'].default_value = 0.012; l.new(tc.outputs['Object'], ns2.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*sbl.hexlin(P["grass"][0])[:3], 1); ramp.color_ramp.elements[1].color = (*sbl.hexlin(P["grass"][1])[:3], 1)
    mx = n.new('ShaderNodeMath'); mx.operation = 'ADD'; l.new(ns.outputs['Fac'], mx.inputs[0]); l.new(ns2.outputs['Fac'], mx.inputs[1]); l.new(mx.outputs[0], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; l.new(ns.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m

def grass_scatter(terr, count, area, colors, seed=2, avoid=lambda x, y: False):
    """merged blade clusters (3 crossed quads per tuft) - one mesh per colour"""
    rnd = random.Random(seed); bms = [bmesh.new() for _ in colors]
    for i in range(count):
        x = rnd.uniform(area[0], area[1]); y = rnd.uniform(area[2], area[3])
        if avoid(x, y): continue
        z = ground_z(terr, x, y); h = rnd.uniform(0.25, 0.6); w = 0.05; bm = bms[rnd.randrange(len(bms))]
        for k in range(3):
            a = rnd.uniform(0, 3.14); dx, dy = math.cos(a) * w, math.sin(a) * w; lean = rnd.uniform(-0.1, 0.1)
            vs = [bm.verts.new((x - dx, y - dy, z)), bm.verts.new((x + dx, y + dy, z)), bm.verts.new((x + dx * 0.1 + lean, y + dy * 0.1, z + h))]
            bm.faces.new(vs)
    objs = []
    for bm, c in zip(bms, colors):
        me = bpy.data.meshes.new('grass'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('grass', me); sbl.link(o); o.data.materials.append(ra.M('blade_' + c[1:], c, rough=0.8)); objs.append(o)
    return objs

# ---- stage 3: DEPTH + SHADOW ----
def depth_rig(sc, cam, focus_obj_or_pt, fstop=4.0):
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    if isinstance(focus_obj_or_pt, Vector): cam.data.dof.focus_distance = (focus_obj_or_pt - cam.location).length
    else: cam.data.dof.focus_object = focus_obj_or_pt
    sc.cycles.use_denoising = True
    ws = sc.world
    if ws and ws.use_nodes: pass

def hills_far(color_near='#6a8a3a', color_far='#8aa0b8', layers=4, seed=1):
    """layered silhouette ridges with aerial perspective: each farther ridge bluer/lighter"""
    out = []; rnd = random.Random(seed); cn = sbl.hexlin(color_near)[:3]; cf = sbl.hexlin(color_far)[:3]
    for i in range(layers):
        t = i / max(1, layers - 1); d = 220 + i * 140; m = sbl.principled(f'ridge{i}', '#000000', rough=1)
        col = tuple(cn[k] * (1 - t) + cf[k] * t for k in range(3)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1)
        bm = bmesh.new(); xs = 60; hh = 20 + i * 10
        for j in range(xs + 1):
            x = -700 + j * 1400 / xs; z = (math.sin(j * 0.45 + i * 1.7) * 0.5 + math.sin(j * 0.17 + i) * 0.5 + 1) * hh * rnd.uniform(0.85, 1.1)
            bm.verts.new((x, d, -5)); bm.verts.new((x, d, z))
        bm.verts.ensure_lookup_table()
        for j in range(xs): bm.faces.new((bm.verts[2 * j], bm.verts[2 * j + 2], bm.verts[2 * j + 3], bm.verts[2 * j + 1]))
        me = bpy.data.meshes.new(f'ridge{i}'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f'ridge{i}', me); sbl.link(o); o.data.materials.append(m); out.append(o)
    return out

# ---- stage 4: SKY / SUN / HAZE / WIND / AIR ----
def sky_clouds(sc, preset, seed=5, n=26):
    """volume-free cheap clouds: flattened clustered spheres, white emissive-diffuse, high in the dome, drifting with frame"""
    P = PRESETS[preset]; rnd = random.Random(seed); m = sbl.principled('cloud', '#f4f6fa', rough=1, emit='#eef2fa', emit_strength=0.5); cl = []
    for i in range(n):
        cx, cy, cz = rnd.uniform(-500, 500), rnd.uniform(250, 700), rnd.uniform(110, 220); rig = ra.Rig(f'cloud{i}'); rig.root.location = (cx, cy, cz)
        for k in range(rnd.randint(5, 9)):
            rig.sph(rnd.uniform(12, 26), (rnd.uniform(-45, 45), rnd.uniform(-8, 8), rnd.uniform(-3, 8)), m).scale = (1.4, 0.8, 0.3)
        cl.append(rig)
    return cl

def sun_haze(sc, preset, az=-130, el=32):
    P = PRESETS[preset]; sbl.sky_and_sun(sc, sun_az_deg=az, sun_el_deg=el, sun_strength=P['sun_e'] * 1.3, sun_color=P['sun'], sky_strength=0.55, haze_color=P['haze'])
    sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'High Contrast'; sc.view_settings.exposure = -0.75
    sbl.compositor(sc, haze=P['haze_c'] if 'haze_c' in P else P['sky_hor'], haze_amount=0.1, sat=1.1, glare=True)

def wind(objs, strength=0.05, speed=1.0, frames=120):
    """sway: sine-driven rotation keyed every 6 frames, phase per object (leaves/grass read as moving)"""
    rnd = random.Random(9)
    for o in objs:
        ph = rnd.uniform(0, 6.28)
        for f in range(1, frames + 1, 6):
            t = f / 30 * speed * 2.0 + ph; o.rotation_euler[0] = math.sin(t) * strength; o.rotation_euler[1] = math.cos(t * 0.8) * strength; o.keyframe_insert('rotation_euler', frame=f)

def air_motes(sc, count=250, area=(-30, 30, -30, 30, 0.5, 8), seed=3, frames=120):
    rnd = random.Random(seed); m = sbl.principled('mote', '#fff2c8', rough=1, emit='#fff2c8', emit_strength=3.0); out = []
    for i in range(count):
        o = sbl.sphere(f'mote{i}', r=(0.025, 0.025, 0.025), loc=(rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3]), rnd.uniform(area[4], area[5])), mat=m)
        for f, dx in ((1, 0), (frames, rnd.uniform(-3, 3))):
            o.location = (o.location[0] if f == 1 else o.location[0] + dx, o.location[1] + (0 if f == 1 else rnd.uniform(-2, 2)), o.location[2] + (0 if f == 1 else rnd.uniform(0.2, 1.5))); o.keyframe_insert('location', frame=f)
        out.append(o)
    return out

def smoke(sc, loc, count=14, seed=6, frames=120):
    """steam/smoke plume: soft grey spheres growing + rising + drifting, keyed per frame range"""
    rnd = random.Random(seed); m = sbl.principled('smoke', '#d8d8d8', rough=1, emit='#d8d8d8', emit_strength=0.25, alpha=0.7); out = []
    for i in range(count):
        o = sbl.sphere(f'puff{i}', r=(1, 1, 1), loc=loc, mat=m); t0 = i * frames / count
        for k, f in enumerate((1, frames)):
            age = (f - 1 + (frames * 0.0)) / frames
            o.location = (loc[0] - 1 - i * 0.9, loc[1] + rnd.uniform(-0.3, 0.3), loc[2] + 1.5 + i * 1.0); s = 0.3 + i * 0.22; o.scale = (s, s, s); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        out.append(o)
    return out

def build(sc, preset='autumn', area=(-120, 120, -90, 90), n_trees=90, n_grass=9000, track_y=0.0, avoid_y=7.0):
    P = PRESETS[preset]
    terr = terrain(); terr.data.materials.append(ground_material(preset))
    av = lambda x, y: abs(y - track_y) < avoid_y or any((x - cx) ** 2 + (y - cy) ** 2 < 100 for cx, cy in ((14, -17), (6.4, -16), (-4, -26), (-60, -75)))
    tr = trees(n_trees, area, P['leaves'], avoid=av, terr=terr)
    gr = grass_scatter(terr, n_grass, (-40, 40, -30, 30), [P['grass'][0], P['grass'][1], '#a0a640'], avoid=av)
    ridges = hills_far(); cl = sky_clouds(sc, preset); sun_haze(sc, preset)
    return dict(terrain=terr, trees=tr, grass=gr, ridges=ridges, clouds=cl)
