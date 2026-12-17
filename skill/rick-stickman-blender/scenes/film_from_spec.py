"""Build and render a film from the shared film spec (kit `check/spec_export.ts` output) in Blender: same cameras, places, props, people, expressions and timing as the Remotion renderer.
  python film_from_spec.py --spec film_spec.json --out /tmp/frames [--frames 1-90] [--res 360x640] [--samples 24] [--gpu] [--nomb]     (bpy venv or blender -b -P ... -- ...)
Spec units are kit units; kit (x, y up, z toward camera) maps to Blender (x, -z, y). 1 kit unit = 1 Blender unit. Models come from $MODELS (kit public/models layout).
Sections: world (ground, kit pieces, models), light per place, people (pose per frame from act), camera (per frame, cuts are constant keys)."""
import sys, os, math, json, random, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix
import sbl, bcompat
from sbl import hexlin, TAU
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
SPEC = json.load(open(arg('--spec', os.path.join(HERE, '..', 'film_spec', '25_toaster.json'))))
OUT = arg('--out', '/tmp/film_frames'); RES = [int(v) for v in arg('--res', '360x640').split('x')]; SAMPLES = int(arg('--samples', '24'))
FR = [int(v) for v in arg('--frames', '1-%d' % SPEC['total']).split('-')]; LIST = [int(v) for v in arg('--list', '').split(',') if v]; MODELS = os.environ.get('MODELS', os.path.join(HERE, '..', 'assets'))
FPS = SPEC['fps']; N = SPEC['total']; SENSOR = 24.9
import time; _T0 = time.time()
def T(m): print(f'[t {time.time() - _T0:6.1f}s] {m}', flush=True)
B = lambda p: Vector((p[0], -p[2], p[1]))                 # kit -> Blender
sc = sbl.reset(fps=FPS, frames=N, res=(RES[0], RES[1])); sbl.render_settings(sc, samples=SAMPLES, gpu='--gpu' in argv, motion_blur='--nomb' not in argv)
sc.frame_start, sc.frame_end = FR[0], FR[1]
vs = sc.view_settings; vs.view_transform = 'Filmic'; vs.look = 'High Contrast'; vs.exposure = -0.55   # Filmic keeps the kit's saturated colours; AgX greyed them
C = {k: sbl.collection(k) for k in ('SKY', 'TERRAIN', 'FLORA', 'SET', 'CHARACTER', 'FX', 'CAMERA')}
sbl.load_canon()
sun, S = sbl.sky_and_sun(sc, sun_az_deg=-145, sun_el_deg=38, sun_strength=2.5, sky_strength=0.55, sun_color='#ffe6c0', haze_start=14, haze_depth=160)
for _n in bpy.context.scene.world.node_tree.nodes:
    if _n.type == 'TEX_SKY': _n.air_density = 2.2; setattr(_n, 'aerosol_density' if bcompat.V5 else 'dust_density', 0.4); _n.sun_size = math.radians(2.5)
def sky_dome(top='#2a64cf', mid='#5f9be6', hor='#bcd3ee', r=900.0, strength=1.0):
    """the kit's sky dome (look/scene.ts sunny_day): a gradient the camera sees; the Nishita world still lights the scene. Ray visibility off for everything but the camera."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24, location=(30, 0, 0)); o = bpy.context.object; o.name = 'sky_dome'
    bpy.ops.object.shade_smooth(); me = o.data
    m = bpy.data.materials.new('sky_dome'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    rp = N.new('ShaderNodeMapRange'); rp.inputs['From Min'].default_value = 0.5; rp.inputs['From Max'].default_value = 1.0; rp.clamp = True; L.new(sp.outputs['Z'], rp.inputs['Value'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = hexlin(hor); cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = hexlin(top)
    e = cr.color_ramp.elements.new(0.28); e.color = hexlin(mid); L.new(rp.outputs[0], cr.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; L.new(cr.outputs[0], em.inputs['Color']); out = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], out.inputs['Surface'])
    me.materials.append(m)
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(o, a, False)
    o.display_type = 'WIRE'; return o
DOME = sky_dome()
FRAMES = SPEC['frames']; WORLD = SPEC['world']['places']
place_at = [f['place'] for f in FRAMES]

# ---------------------------------------------------------------- materials by name (a small PBR table: colour ramp + bump, no image files)
PBRDIR = next((d for d in (os.environ.get('PBR'), '/w/pbr', '/tmp/rk/animated-shorts-kit/code/public/pbr') if d and os.path.exists(os.path.join(d, 'walk_Diffuse.jpg'))), None)
_PM = {}
def pbr_img(kind, tint=None, rep=1.0, sat=1.0, val=1.0):
    """real Poly Haven PBR set (the kit's own public/pbr: diffuse, roughness, GL normal, AO), box-projected in object space so any mesh gets it without UVs"""
    key = (kind, tint, round(rep, 2), sat, val)
    if key in _PM: return _PM[key]
    m = bpy.data.materials.new(f'pbr_{kind}'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); k = max(0.25, rep) * 0.55; mp.inputs['Scale'].default_value = (k, k, k); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(suffix, srgb):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(PBRDIR, f'{kind}_{suffix}.jpg'), check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.25
        t.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; L.new(mp.outputs[0], t.inputs['Vector']); return t
    d = tex('Diffuse', True); a = tex('AO', False); r = tex('Rough', False); n = tex('nor_gl', False)
    ao = nt.nodes.new('ShaderNodeMix'); ao.data_type = 'RGBA'; ao.blend_type = 'MULTIPLY'; ao.inputs[0].default_value = 0.6; L.new(d.outputs['Color'], ao.inputs[6]); L.new(a.outputs['Color'], ao.inputs[7]); last = ao.outputs[2]
    if tint:
        tm = nt.nodes.new('ShaderNodeMix'); tm.data_type = 'RGBA'; tm.blend_type = 'MULTIPLY'; tm.inputs[0].default_value = 0.95; L.new(last, tm.inputs[6]); tm.inputs[7].default_value = hexlin(tint); last = tm.outputs[2]
    if sat != 1.0 or val != 1.0:
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val; L.new(last, hs.inputs['Color']); last = hs.outputs[0]
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.9; L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs[0], bs.inputs['Normal'])
    L.new(last, bs.inputs['Base Color']); L.new(r.outputs['Color'], bs.inputs['Roughness']); _PM[key] = m; return m
SATK = {'meadow': (2.0, 1.0), 'beach': (1.8, 0.95), 'wood': (1.3, 1.0), 'planks': (1.3, 1.0)}   # the kit grades its ground richer than the raw photo sets
DEFTINT = {'walk': '#ead6b0'}
def pbr_mat(kind, tint=None, rep=1.0):
    tint = tint or DEFTINT.get(kind)
    if PBRDIR and os.path.exists(os.path.join(PBRDIR, f'{kind}_Diffuse.jpg')): return pbr_img(kind, tint, rep, *SATK.get(kind, (1.0, 1.0)))
    P = {'planks': ('#a8744a', '#c8935f', 22, 0.55), 'walk': ('#b9ad94', '#cdc2a9', 6, 0.8), 'beach': ('#b8a283', '#d4c4a2', 12, 0.95), 'brick': ('#a2573f', '#c47a5a', 10, 0.8),
         'plaster': ('#e4dccb', '#f0e8d6', 3, 0.9), 'turf': ('#2c6a17', '#5c9a26', 1.4, 0.9), 'dirt': ('#7a4a28', '#b9794a', 9, 0.95), 'wood': ('#8a5a35', '#b27a4c', 14, 0.6)}
    a, b, sc_, rough = P.get(kind, P['plaster']); m = bpy.data.materials.new(f'pbr_{kind}'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = sc_ / max(0.3, rep * 0.5 + 0.5); nz.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = hexlin(a); cr.color_ramp.elements[1].color = hexlin(b); nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); last = cr.outputs[0]
    if kind in ('planks', 'brick', 'walk'):
        br = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(tc.outputs['Object'], br.inputs['Vector']); br.inputs['Scale'].default_value = 1.6 if kind == 'walk' else (7.0 if kind == 'brick' else 3.2); br.inputs['Mortar Size'].default_value = 0.012
        br.inputs['Brick Width'].default_value = 1.0 if kind != 'planks' else 3.0; br.inputs['Row Height'].default_value = 0.5 if kind != 'brick' else 0.25; br.inputs['Color1'].default_value = hexlin(a); br.inputs['Color2'].default_value = hexlin(b); br.inputs['Mortar'].default_value = hexlin('#6b5a48')
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = 0.4; nt.links.new(br.outputs['Color'], mx.inputs[6]); nt.links.new(cr.outputs[0], mx.inputs[7]); last = mx.outputs[2]
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal'])
    if tint:
        tm = nt.nodes.new('ShaderNodeMix'); tm.data_type = 'RGBA'; tm.blend_type = 'MULTIPLY'; tm.inputs[0].default_value = 0.55; nt.links.new(last, tm.inputs[6]); tm.inputs[7].default_value = hexlin(tint); last = tm.outputs[2]
    nt.links.new(last, bs.inputs['Base Color']); return m
def flat_mat(name, col, rough=0.7): return sbl.principled(name, col, rough=rough)

# ---------------------------------------------------------------- models
CACHE = {}
def model_path(name):
    for ext in ('.glb', '.gltf'):
        p = os.path.join(MODELS, name, name + ext)
        if os.path.exists(p): return p
    g = glob.glob(os.path.join(MODELS, name, '*.gl*')); return g[0] if g else None
HEAVY = ('island_tree', 'tree_small', 'pine_sapling', 'searsia', 'shrub_01', 'fern_02', 'wild_rooibos')   # huge or foliage: the lollipop trees and tufts stand in
def place_model(o, org):
    name = o['model']; mp = model_path(name)
    if mp is None or name.startswith(HEAVY): return None
    root = sbl.import_glb(mp, o['id'], col=C['SET']); meshes = [c for c in root.children_recursive if c.type == 'MESH']
    if not meshes: return root
    bpy.context.view_layer.update()
    pts = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]; lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    h = max(1e-4, hi.z - lo.z); k = o.get('hkit', h) / h; ctr = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    root.scale = (k, k, k); root.rotation_euler = (0, 0, o.get('ry', 0.0))
    # centre x,y and put the base on z=0, then move to the kit position (rotation about the base centre)
    off = Matrix.Rotation(o.get('ry', 0.0), 3, 'Z') @ (-ctr * k)
    root.location = B((o['p'][0] + org[0], o['p'][1], o['p'][2] + org[1])) + off
    return root
def tint_model(root, col):
    m = sbl.principled(root.name + '_tint', col, rough=0.5)
    for c in [root] + list(root.children_recursive):
        if c.type == 'MESH' and c.data.materials:
            for i, mat in enumerate(c.data.materials):
                if mat and mat.use_nodes:
                    bs = mat.node_tree.nodes.get('Principled BSDF')
                    if bs and not bs.inputs['Base Color'].is_linked:
                        bs.inputs['Base Color'].default_value = hexlin(col)
                    elif bs: mixn = mat.node_tree.nodes.new('ShaderNodeMix'); mixn.data_type = 'RGBA'; mixn.blend_type = 'MULTIPLY'; mixn.inputs[0].default_value = 0.6; src = bs.inputs['Base Color'].links[0].from_socket; mat.node_tree.links.new(src, mixn.inputs[6]); mixn.inputs[7].default_value = hexlin(col); mat.node_tree.links.new(mixn.outputs[2], bs.inputs['Base Color'])

# ---------------------------------------------------------------- the world: ground, kit pieces, models
def vis_keys(obj, windows, fps=FPS):
    """vis: [[t0, t1], ...] seconds when the object is on screen"""
    def on(f): t = (f - 1) / fps; return any(a <= t <= b for a, b in windows)
    prev = None
    for f in range(1, N + 1):
        v = on(f)
        if v != prev: 
            for o in [obj] + list(obj.children_recursive): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f); o.hide_viewport = not v
            prev = v
def path_keys(obj, o, org, base_z):
    pts = o['path']   # [[t, x, z], ...] in kit units
    for t, x, z in pts:
        obj.location = B((x + org[0], o['p'][1], z + org[1])) + Vector((0, 0, 0)); obj.keyframe_insert('location', frame=int(round(1 + t * FPS)))
LIGHTS = {}   # place -> list of lights (to key by place)
import bmesh
def scatter(o, org):
    """the kit's Scatter piece: n grass tufts or pebbles over a w x d patch (one merged mesh per colour, so 900 blades are cheap)"""
    pr = o['props']; rnd = random.Random(pr.get('seed', 1)); cols = pr['cols']; sz = pr['size']; n = pr['n']; w, d = pr['w'], pr['d']; p = o['p']
    for ci, c in enumerate(cols):
        bm = bmesh.new()
        for i in range(n // len(cols)):
            x = p[0] + rnd.uniform(-w / 2, w / 2) + org[0]; zk = p[2] + rnd.uniform(-d / 2, d / 2) + org[1]; q = Vector((x, -zk, 0.0))
            if pr['kind'] == 'pebble':
                r = sz * rnd.uniform(0.6, 1.5); m = Matrix.Translation(q + Vector((0, 0, r * 0.3))) @ Matrix.Diagonal((r, r * rnd.uniform(0.7, 1.2), r * 0.55, 1.0)); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m)
            else:
                h = sz * rnd.uniform(1.2, 3.0); lean = Matrix.Rotation(rnd.uniform(-0.35, 0.35), 4, 'X') @ Matrix.Rotation(rnd.uniform(-0.35, 0.35), 4, 'Y')
                for k in range(3):
                    off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * sz * 0.3
                    bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=sz * 0.10, radius2=0.0, depth=h, matrix=Matrix.Translation(q + off + Vector((0, 0, h / 2))) @ lean)
        me = bpy.data.meshes.new(f"{o['id']}_{ci}"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(f"{o['id']}_{ci}", me); ob.data.materials.append(sbl.principled(f"{o['id']}_{ci}", c, rough=0.9)); C['FLORA'].objects.link(ob)
        ob.visible_shadow = False
def build_place(name, pl):
    org = pl['origin']; col = C['SET']; made = []; windows = []
    for o in pl['objects']:
        kind = o['kind']; p = o['p']; ob = None
        if kind == 'ground':
            sz = o['s']; ob = sbl.plane(o['id'], size=(sz[0], sz[1]), loc=tuple(B((p[0] + org[0], p[1], p[2] + org[1]))), mat=pbr_mat(o['pbr'], o.get('tint'), o.get('rep', 1)), col=C['TERRAIN'])
        elif kind == 'model':
            ob = place_model(o, org)
            if ob is not None and o.get('tint'): tint_model(ob, o['tint'])
            if ob is not None and o.get('path'): path_keys(ob, o, org, 0)
            if ob is None and o['model'].startswith(('island_tree', 'tree_small', 'pine_sapling', 'searsia')):
                h = o.get('hkit', 2.5); lp = B((p[0] + org[0], p[1], p[2] + org[1])); sbl.lollipop_tree(o['id'], tuple(lp), h=h, crown=h * 0.36, col=C['FLORA'], seed=hash(o['id']) % 97)
        elif kind == 'kit':
            kit = o['kit']; pr = o.get('props', {}); lp = B((p[0] + org[0], p[1], p[2] + org[1]))
            if kit == 'Bx':
                s = pr['s']; pb = pr.get('pbr'); mat = pbr_mat(pb[0], pr.get('c'), pb[1]) if pb else flat_mat(o['id'], pr.get('c', '#cccccc'))
                ob = sbl.box(o['id'], size=(s[0], s[2], s[1]), loc=tuple(lp), mat=mat, col=col, bevel=0.01)
                if o.get('ry'): ob.rotation_euler = (0, 0, o['ry'])
            elif kit == 'Sign':
                s = pr['s']; ob = sbl.box(o['id'], size=(s[0], 0.02, s[1]), loc=tuple(lp), mat=flat_mat(o['id'] + '_bg', pr.get('bg', '#f3ead2'), 0.5), col=col, bevel=0.004)
                if o.get('ry'): ob.rotation_euler = (0, 0, o['ry'])
                tx = sbl.text(o['id'] + '_t', pr.get('text', ''), (lp.x, lp.y - 0.014, lp.z - s[1] * 0.1), size=min(s[1] * 0.5, s[0] / (max(4, len(pr.get('text', ''))) * 0.62)), color=pr.get('fg', '#1a1a1a'), font=FONT if os.path.exists(FONT) else None, col=col)
                if o.get('ry'): tx.rotation_euler = (math.pi / 2, 0, o['ry'])
            elif kit == 'Fire':
                li = bpy.data.lights.new(o['id'], 'POINT'); li.energy = pr.get('i', 20) * 30; li.color = hexlin(pr.get('c', '#ff9a3c'))[:3]; li.shadow_soft_size = 0.2
                ob = bpy.data.objects.new(o['id'], li); ob.location = lp; sc.collection.objects.link(ob)
                gl = sbl.sphere(o['id'] + '_flame', r=(pr.get('size', 0.3) * 0.35,) * 3, loc=tuple(lp), mat=sbl.principled('flame', pr.get('c', '#ff9a3c'), emit=pr.get('c', '#ff9a3c'), emit_strength=18.0), col=C['FX'])
                made.append(gl)
            elif kit == 'Practical':
                li = bpy.data.lights.new(o['id'], 'AREA'); li.energy = pr.get('i', 10) * 80; li.color = hexlin(pr.get('c', '#eaf2ff'))[:3]; li.size = 1.6
                ob = bpy.data.objects.new(o['id'], li); ob.location = lp; ob.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(ob); LIGHTS.setdefault(name, []).append(ob)
            elif kit == 'Land':
                build_land(pr, org)
            elif kit == 'Scatter': scatter(o, org)
            # Burst, Glint: not rebuilt yet (listed in docs/MASTER_AUDIT.md)
        if ob is not None:
            made.append(ob)
            if o.get('vis'): vis_keys(ob, o['vis'])
    return made
FONT = os.path.join(HERE, '..', '..', '..', '.claude', 'skills', 'rick-clips-shorts', 'templates', 'public', 'fonts', 'Poppins-ExtraBold.ttf')
def build_land(pr, org):
    """lawn to the horizon, soft hills, a belt of lollipop trees: the Land kit piece"""
    tm = pbr_mat('turf'); g = sbl.plane('lawn', size=(pr.get('flat', 40) * 1.6, pr.get('far', 200)), loc=(org[0], pr.get('far', 200) / 2 - 30, -0.002), mat=tm, col=C['TERRAIN'])
    rnd = random.Random(pr.get('seed', 3)); hills = [('#8aa070', 0), ('#9aa878', 1), ('#7fa0a0', 2)]
    for i in range(14):
        a = rnd.uniform(-1.3, 1.3); d = rnd.uniform(150, 230); r = rnd.uniform(25, 55); hc = hills[i % 3][0]
        h = sbl.sphere(f'hill{i}', r=(r * 1.5, r * 1.1, r * 0.34), loc=(org[0] + math.sin(a) * d, math.cos(a) * d + 10, -r * 0.08), mat=sbl.principled(f'hill{i}', hc, rough=1.0), col=C['TERRAIN'], seg=24, rings=12)
    for i in range(pr.get('trees', 420) // 4):
        a = rnd.uniform(-1.4, 1.4); d = rnd.uniform(pr.get('treeIn', 44), pr.get('treeOut', 200)) * 0.6; hh = rnd.uniform(3.0, 6.5)
        sbl.lollipop_tree(f'ft{i}', (org[0] + math.sin(a) * d * 1.3, math.cos(a) * d + 4, 0), h=hh, crown=hh * 0.33, col=C['FLORA'], seed=i, leaf=['#3f8f78', '#58a58a', '#2f7a6a'][i % 3])
for pname, pl in WORLD.items(): build_place(pname, pl); T('place ' + pname)

# ---------------------------------------------------------------- light per place: sun only outside; kitchen lit by its window and lamps
interior = {n for n, pl in WORLD.items() if any(o['id'].endswith('wall_right') for o in pl['objects'])}
def key_light(f):
    p = place_at[f - 1]
    sun.data.energy = 0.0 if p in interior else 2.5; sun.data.keyframe_insert('energy', frame=f)
    for n, ls in LIGHTS.items():
        for l in ls: l.data.energy = (l.data.energy if l.data.energy else 800) if False else 800 * (1 if p == n else 0); l.data.keyframe_insert('energy', frame=f)
last = None
for f in range(FR[0], FR[1] + 1):
    p = place_at[f - 1]
    if p != last: key_light(f); last = p
if interior:   # a soft interior fill so the room is not black outside the window's cone
    fl = bpy.data.lights.new('room_fill', 'AREA'); fl.energy = 500; fl.size = 6; fl.color = hexlin('#fff0de')[:3]
    for n in interior:
        org = WORLD[n]['origin']; fo = bpy.data.objects.new('room_fill_' + n, fl); fo.location = B((org[0], 3.9, org[1] + 5)); fo.rotation_euler = (0, 0, 0); sc.collection.objects.link(fo)
T('lights')

# ---------------------------------------------------------------- people
CHARS = {}
LOOKS = {'goldman': dict(), 'grandma': dict(hat=False, body='#8a4f9a', apron='#d9c7e6', tie='#c9a24a', hair='#d8d8d8'), 'woman': dict(hat=False, body='#d4542f', apron='#f1e1c8', tie='#2a6f5a', hair='#5a3320', glasses=False)}
def char(who):
    if who not in CHARS: CHARS[who] = sbl.Stick(who, C['CHARACTER'], **LOOKS.get(who, {})); CHARS[who]._ever = False
    return CHARS[who]
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def person_frame(P, f, camp):
    G = char(P['who']); t = (f - 1) / FPS; pos = B(P['p']); act = P.get('act') or 'idle'; lf = P.get('lf') or 0
    # facing: side view = profile along +/- x; front = toward the camera on the ground plane
    if P.get('view') == 'side': yaw = (math.pi / 2) * (1 if (P.get('dir') or 1) > 0 else -1)
    else:
        d = camp - pos; yaw = math.atan2(d.x, -d.y) if d.length > 1e-3 else 0.0
    ph = TAU * (lf / 30.0)
    breathe = 0.004 * math.sin(TAU * t / 3.1); lean = 0.0; roll = 0.0; hl = hr = fl = fr = None; hp = 0.0; hroll = 0.0; bob = breathe
    R = Matrix.Rotation(yaw, 3, 'Z'); fwd = R @ Vector((0, -1, 0)); rgt = R @ Vector((1, 0, 0)); SP = G.sp
    shL = pos + Vector((0, 0, SP['hip_h'] + SP['sh_z'])) - rgt * SP['sh_x']; shR = pos + Vector((0, 0, SP['hip_h'] + SP['sh_z'])) + rgt * SP['sh_x']
    if act in ('walk', 'run', 'carry'):
        sp = 1.0 if act != 'run' else 1.6; s1 = math.sin(ph * 1.6 * sp); s2 = -s1
        fl = pos + rgt * -0.07 + fwd * (0.16 * s1) + Vector((0, 0, max(0.0, 0.07 * math.cos(ph * 1.6 * sp)))); fr = pos + rgt * 0.07 + fwd * (0.16 * s2) + Vector((0, 0, max(0.0, -0.07 * math.cos(ph * 1.6 * sp))))
        hl = shL - Vector((0, 0, 0.36)) + fwd * (0.12 * s2) - rgt * 0.03; hr = shR - Vector((0, 0, 0.36)) + fwd * (0.12 * s1) + rgt * 0.03; bob = 0.012 * abs(math.sin(ph * 1.6 * sp)); lean = 0.07
    elif act in ('dig',):
        k = math.sin(ph * 1.2); hl = pos + fwd * (0.25 + 0.08 * k) + Vector((0, 0, 0.55 - 0.25 * max(0, k))) - rgt * 0.05; hr = pos + fwd * (0.3 + 0.1 * k) + Vector((0, 0, 0.3 - 0.2 * max(0, k))) + rgt * 0.05; lean = 0.25 + 0.12 * k; bob = -0.03 * max(0, k)
    elif act in ('present', 'proud', 'talk', 'point', 'wave'):
        k = sm(lf / 14.0)
        if act == 'point': hr = shR + fwd * 0.38 * k + Vector((0, 0, 0.05)) + rgt * 0.12 * k
        elif act == 'wave': hr = shR + rgt * 0.12 + Vector((0, 0, 0.22 + 0.04 * math.sin(ph * 3))) + fwd * 0.05
        elif act == 'present': hr = shR + fwd * 0.28 * k + rgt * 0.18 * k - Vector((0, 0, 0.1 * (1 - k) + 0.12))
        elif act == 'talk': hr = shR + fwd * 0.2 + Vector((0, 0, -0.18 + 0.05 * math.sin(ph * 2.5))) + rgt * 0.1
        else: hl = shL - Vector((0, 0, 0.3)) - rgt * 0.07 + fwd * 0.08; hr = shR - Vector((0, 0, 0.3)) + rgt * 0.07 + fwd * 0.08
        hroll = 0.04 * math.sin(ph * 0.8); roll = 0.015 * math.sin(ph * 0.6)
    if P.get('reach'):
        rc = P['reach']; tgt = B(rc['p']); w = rc.get('k', 1.0)
        base = hr if hr is not None else shR + rgt * 0.07 - Vector((0, 0, 0.36)); hr = base.lerp(tgt, w) if (rc.get('hand', 'R') == 'R') else hr
        if rc.get('hand') == 'L': hl = (hl if hl is not None else shL - Vector((0, 0, 0.36))).lerp(tgt, w)
    sit = P.get('sit')
    if sit: sy = sit['y'] if isinstance(sit, dict) else 0.5; bob = -(SP['hip_h'] - sy * 0.8) * (sit.get('k', 1) if isinstance(sit, dict) else 1)
    hp = 0.05 * math.sin(TAU * t / 2.7) if act in ('idle', 'proud', 'present') else 0.0
    # attention: head turns slightly toward the camera
    G.pose(f, tuple(pos), yaw=yaw, lean=lean, roll=roll, head_roll=hroll, head_pitch=hp, hand_l=hl, hand_r=hr, foot_l=fl, foot_r=fr, bob=bob)
    blink = ((f + hash(P['who']) % 37) % 96) in (0, 1, 2)
    G.show_face(P.get('expr') or 'neutral', f, blink=blink)
_cd = arg('--cards', os.path.join(HERE, '..', 'film_spec', os.path.basename(arg('--spec', '25_toaster')).replace('.json', '') + '_cards'))
CARDS = '--nocards' not in argv and os.path.exists(os.path.join(_cd, 'cards.json.gz'))
if CARDS:
    import cards_blender; T('cards: %d' % cards_blender.build_cards(_cd, FR))
camobj = sbl.make_camera('film_cam', (0, -8, 2), (0, 0, 1), focal=35, fstop=8.0, sc=sc); sc.camera = camobj
cd = camobj.data; cd.clip_end = 2500; cd.dof.use_dof = '--nodof' not in argv
for fi in range(FR[0], FR[1] + 1):
    F = FRAMES[fi - 1]; cp = B(F['cam']['p']); cl = B(F['cam']['l'])
    if not CARDS:
        for P in F['people']: person_frame(P, fi, cp)
    q = (cl - cp).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(F['cam'].get('roll', 0.0), 3, 'Z')
    camobj.location = cp; camobj.rotation_euler = q.to_euler(); cd.lens = SENSOR / (2 * math.tan(math.radians(F['cam']['fov']) / 2)); cd.dof.focus_distance = max(0.3, F['cam'].get('fd', 6.0))
    for pth in ('location', 'rotation_euler'): camobj.keyframe_insert(pth, frame=fi)
    cd.keyframe_insert('lens', frame=fi); cd.dof.keyframe_insert('focus_distance', frame=fi)
# contact shadows: the kit's blob under every person (cards cast no shadow in Blender, so without this they float)
def blob_mat():
    m = bpy.data.materials.new('blob'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; L.new(tc.outputs['Object'], gr.inputs['Vector'])
    ra = N.new('ShaderNodeMapRange'); ra.inputs['From Min'].default_value = 0.5; ra.inputs['From Max'].default_value = 1.0; ra.inputs['To Min'].default_value = 0.0; ra.inputs['To Max'].default_value = 0.8; ra.clamp = True; L.new(gr.outputs['Fac'], ra.inputs['Value'])
    iv = N.new('ShaderNodeMath'); iv.operation = 'POWER'; iv.inputs[1].default_value = 1.6; L.new(ra.outputs[0], iv.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); dk = N.new('ShaderNodeBsdfDiffuse'); dk.inputs['Color'].default_value = hexlin('#1a1410'); mx = N.new('ShaderNodeMixShader'); L.new(iv.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(dk.outputs[0], mx.inputs[2])
    out = N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0], out.inputs['Surface']); return m
BLOBS = {}
_bm = blob_mat()
for fi in range(FR[0], FR[1] + 1):
    seen = set()
    for P in FRAMES[fi - 1]['people']:
        if P.get('bg') or P.get('sit'): continue
        who = P['who']; seen.add(who)
        if who not in BLOBS:
            ob = sbl.plane('blob_' + who, size=(1.0, 1.0), loc=(0, 0, 0.004), mat=_bm, col=C['CHARACTER']); ob.scale = (0.78 * 0.6, 0.42 * 0.6, 1); ob.visible_shadow = False; BLOBS[who] = [ob, None]
        ob, pv = BLOBS[who]; q = B(P['p']); ob.location = (q.x, q.y, 0.006); ob.keyframe_insert('location', frame=fi)
        if pv is not True: ob.hide_render = False; ob.keyframe_insert('hide_render', frame=fi); BLOBS[who][1] = True
    for who, (ob, pv) in BLOBS.items():
        if who not in seen and pv is True: ob.hide_render = True; ob.keyframe_insert('hide_render', frame=fi); BLOBS[who][1] = False
for ob, _ in BLOBS.values():
    if ob.animation_data:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# people absent in a frame: hide every part and face mark (hide_render is per object, not inherited)
who_in = [{P['who'] for P in FRAMES[i]['people']} for i in range(N)]
for who, G in CHARS.items():
    faces = {o for v in G.faces.values() for o in v}
    parts = [o for o in [G.head, G.torso, *G.limb.values(), *G.hand.values(), *G.foot.values()] + list(G.head.children_recursive) + list(G.torso.children_recursive) if o not in faces]
    prev = None
    for fi in range(FR[0], FR[1] + 1):
        v = who in who_in[fi - 1]
        if v != prev:
            for o in parts + ([] if v else list(faces)): o.hide_render = not v; o.keyframe_insert('hide_render', frame=fi)
            prev = v
# constant interpolation on cuts and on the hide keys; linear elsewhere
for o in list(camobj.animation_data.action.fcurves) if camobj.animation_data else []:
    for kp in o.keyframe_points: kp.interpolation = 'CONSTANT'
if cd.animation_data:
    for fc in cd.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
T('animated')
sbl.compositor(sc, haze='#b8d2ee', haze_amount=0.1, sat=1.12, lift=(0.97, 0.98, 1.02), gain=(1.06, 1.0, 0.94))
os.makedirs(OUT, exist_ok=True); sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, 'f_')
if LIST:
    for fi in LIST: sc.frame_set(fi); sc.render.filepath = os.path.join(OUT, 'f_%04d' % fi); bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)
T('render done')
