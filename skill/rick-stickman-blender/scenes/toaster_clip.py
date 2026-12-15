"""12 s clip of the 25_toaster story (the same words, shots and props as the kit render) built in Blender: sky, sun, air, wind, depth of field, ink-outlined stickman.
  blender -b -P toaster_clip.py -- --out /path/frames --res 270x480 --samples 24 [--frames 1-60] [--gpu]
or  python (bpy venv) toaster_clip.py --out ...   (arguments after `--` are optional)
Shots (30 fps, frame = 1 + seconds * 30): s1 WS push 0-3.33 s, s2 macro slide on the shop toaster 3.33-4.95, s2b the other side 4.95-6.96, s3 bench slide 6.96-9.95, s4 digging 9.95-12.
"""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import bpy
from mathutils import Vector, Matrix
import sbl
from sbl import hexlin, TAU

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out', '/tmp/toaster_frames'); RES = [int(v) for v in arg('--res', '720x1280').split('x')]; SAMPLES = int(arg('--samples', '48')); GPU = '--gpu' in argv
FR = [int(v) for v in arg('--frames', '1-360').split('-')]
KIT = os.environ.get('KIT', os.path.abspath(os.path.join(HERE, '..', '..', '..', 'experimental', 'mromi_style', 'kit')))
MODELS = os.environ.get('MODELS') or os.path.join(KIT, 'public', 'models'); FONT = os.path.join(KIT, '..', '..', '..', '.claude', 'skills', 'rick-clips-shorts', 'templates', 'public', 'fonts', 'Poppins-ExtraBold.ttf')
import time; _T0 = time.time()
def T(m): print(f'[t {time.time() - _T0:6.1f}s] {m}', flush=True)
GRASS = float(arg('--grass', '1.0'))
FPS = 30; N = 360; fr = lambda s: int(round(1 + s * FPS))

sc = sbl.reset(fps=FPS, frames=N, res=(RES[0], RES[1])); sbl.render_settings(sc, samples=SAMPLES, gpu=GPU, motion_blur='--nomb' not in argv)
sc.frame_start, sc.frame_end = FR[0], FR[1]
C = {k: sbl.collection(k) for k in ('SKY', 'TERRAIN', 'FLORA', 'SET', 'CHARACTER', 'FX', 'CAMERA')}

T('start')
# ---------------------------------------------------------------- sky, sun, air
sun, S = sbl.sky_and_sun(sc, sun_az_deg=-145, sun_el_deg=36, sun_strength=2.7, sky_strength=0.75, haze_start=5, haze_depth=90)

# ---------------------------------------------------------------- terrain
def tiles_mat():
    m = bpy.data.materials.new('tiles'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.75
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(tc.outputs['Object'], br.inputs['Vector']); br.offset = 0.5; br.inputs['Scale'].default_value = 1.7; br.inputs['Mortar Size'].default_value = 0.015; br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = hexlin('#e6d6b6'); br.inputs['Color2'].default_value = hexlin('#d8c7a2'); br.inputs['Mortar'].default_value = hexlin('#a89878')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 3.0; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = 0.12
    nt.links.new(br.outputs['Color'], mx.inputs[6]); nt.links.new(nz.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def dirt_mat():
    m = bpy.data.materials.new('dirt'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.95
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 8; cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = hexlin('#7a4a28'); cr.color_ramp.elements[1].color = hexlin('#b9794a')
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
def grass_ground_mat():
    m = bpy.data.materials.new('turf'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 5; cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = hexlin('#4f8a2c'); cr.color_ramp.elements[1].color = hexlin('#9cc94a'); nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs[0], b.inputs['Base Color']); return m

tm, dm, gm = tiles_mat(), dirt_mat(), grass_ground_mat()
sbl.plane('plaza', size=(7.0, 3.6), loc=(0, 3.4, 0.0), mat=tm, col=C['TERRAIN'])
sbl.plane('dirt_a', size=(3.0, 2.6), loc=(4.4, 3.2, 0.004), mat=dm, col=C['TERRAIN'])
sbl.plane('dirt_b', size=(1.4, 1.0), loc=(-5.0, 1.2, 0.003), mat=dm, col=C['TERRAIN'])
field_front = sbl.plane('field_front', size=(30, 2.0), loc=(0, -0.2, -0.002), mat=gm, col=C['TERRAIN'], subdiv=1)
field_back = sbl.plane('field_back', size=(40, 20), loc=(0, 27.0, -0.002), mat=gm, col=C['TERRAIN'], subdiv=1)
field_l = sbl.plane('field_l', size=(12, 3.6), loc=(-19, 3.4, -0.002), mat=gm, col=C['TERRAIN'], subdiv=1)
field_r = sbl.plane('field_r', size=(12, 3.6), loc=(19, 3.4, -0.002), mat=gm, col=C['TERRAIN'], subdiv=1)
hill_m = sbl.principled('hill', '#7fae6a', rough=1.0)
for i, (x, y, sx, sz, c) in enumerate([(-40, 95, 70, 20, '#8dbb78'), (30, 105, 80, 28, '#79a8a0'), (0, 120, 110, 36, '#7d9fc0')]):
    h = sbl.sphere(f'hill{i}', r=(sx, 40, sz), loc=(x, y, -sz * 0.35), mat=sbl.principled(f'hill{i}', c, rough=1.0), col=C['TERRAIN'])
blade = sbl.blade_mesh(); blade.location = (0, 0, -50); blade.hide_render = True; sbl.link  # blade source object (kept in the scene, hidden)
for g, d in ((field_back, 260), (field_front, 420), (field_l, 300), (field_r, 300)): sbl.grass_on(g, blade, density=d * GRASS, wind=0.5, wind_speed=0.8, seed=int(abs(g.location.x)) + 1)

# trees (lollipop, swaying) and two foreground plants
rr = random.Random(5)
for i in range(16):
    x = rr.uniform(-16, 16); y = rr.uniform(10, 34); sbl.lollipop_tree(f'tree{i}', (x, y, 0), h=rr.uniform(2.4, 3.6), crown=rr.uniform(0.9, 1.4), col=C['FLORA'], seed=i, leaf=rr.choice(['#5fae3a', '#7cc245', '#4f9a35']))
for i in range(6):
    sbl.lollipop_tree(f'tree_near{i}', (rr.uniform(-9, 9) if i % 2 else rr.choice([-7.5, 7.5]), rr.uniform(7.5, 9.5), 0), h=3.0, crown=1.1, col=C['FLORA'], seed=40 + i)

T('terrain+flora')
# ---------------------------------------------------------------- set (kit models) and signs
def glb(rel, name, loc, scale=1.0, rz=0.0, col=None):
    return sbl.import_glb(os.path.join(MODELS, rel), name, loc=loc, scale=scale, rot_z=rz, col=col or C['SET'])
def tint(root, color, rough=0.5, metal=0.0):
    """recolour only the body (the glTF material called steel); knobs and trim keep the model's own materials"""
    m = sbl.principled(root.name + '_tint', color, rough=rough, metal=metal)
    def walk(o):
        for ch in o.children: walk(ch)
        if o.type == 'MESH':
            for k, mat in enumerate(o.data.materials):
                if mat and mat.name.startswith('steel'): o.data.materials[k] = m
    walk(root)

table = glb('WoodenTable_01/WoodenTable_01.gltf', 'work_table', (-1.2, 3.0, 0), scale=1.35, rz=0.0)
TOP = 0.549 * 1.35
shop = glb('toaster/toaster.glb', 'shop_toaster', (-1.75, 3.0, TOP), scale=1.5, rz=math.radians(10)); tint(shop, '#c9ccd0', rough=0.35, metal=0.6)
home = glb('toaster/toaster.glb', 'home_toaster', (-0.55, 3.0, TOP), scale=1.5, rz=math.radians(-12)); tint(home, '#8a6f55', rough=0.7)
home.scale = (1.5, 1.5, 1.75)
def sign(name, s, loc, w, h, bg, fg, size, rot=(0, 0, 0), standing=False):
    b = sbl.box(name + '_board', size=(w, 0.025, h), loc=loc, mat=sbl.principled(name + '_bg', bg, rough=0.6), col=C['SET'], bevel=0.008); b.rotation_euler = rot
    t = sbl.text(name + '_txt', s, (loc[0], loc[1] - 0.016, loc[2]), size=size, color=fg, font=FONT, extrude=0.003, rot=(math.pi / 2, 0, rot[2]), col=C['SET']); t.data.align_x = 'CENTER'
    return b
sign('tag_shop', '4 POUNDS', (-1.75, 2.72, TOP + 0.52), 0.52, 0.17, '#f3ead2', '#1a1a1a', 0.062)
sign('tag_home', '1000+ POUNDS', (-0.55, 2.72, TOP + 0.62), 0.62, 0.17, '#e63b2e', '#fff6df', 0.058)
board = sign('project_sign', 'THE TOASTER PROJECT', (-1.2, 4.2, 1.35), 1.9, 0.34, '#241c14', '#f3d98a', 0.135)
for sx in (-2.0, -0.4): sbl.cylinder('sign_post', r=0.03, h=1.2, loc=(sx, 4.2, 0.6), mat=sbl.principled('post2', '#4a3a2a'), col=C['SET'])

bench = glb('WoodenTable_01/WoodenTable_01.gltf', 'parts_bench', (-5.0, 3.1, 0), scale=1.35, rz=0.0)
cloth_m = bpy.data.materials.new('cloth'); cloth_m.use_nodes = True; nt = cloth_m.node_tree; ck = nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 18
ck.inputs['Color1'].default_value = hexlin('#f2ece0'); ck.inputs['Color2'].default_value = hexlin('#7a7cb8'); nt.links.new(ck.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.95
sbl.plane('cloth', size=(1.3, 0.62), loc=(-5.0, 3.1, TOP + 0.004), mat=cloth_m, col=C['SET'])
parts = glb('toaster_parts/toaster_parts.glb', 'toaster_parts', (-5.25, 3.1, TOP + 0.005), scale=1.5, rz=0.4)
tray = sbl.box('tray', size=(0.62, 0.16, 0.035), loc=(-4.78, 2.82, TOP + 0.02), mat=sbl.principled('tray', '#d98a30', rough=0.5), col=C['SET'], bevel=0.006)
for i, c in enumerate(['#8a8f99', '#c46a2c', '#6fa0c8', '#e8c64a', '#f4f4f0']):
    sbl.sphere(f'mat{i}', r=(0.045, 0.045, 0.03), loc=(-4.78 - 0.24 + i * 0.12, 2.82, TOP + 0.05), mat=sbl.principled(f'mat{i}', c, rough=0.45, metal=0.5 if i < 3 else 0.0), col=C['SET'])
sign('sign_parts', '400 PARTS', (-5.0, 3.55, TOP + 0.5), 0.62, 0.17, '#f1efe8', '#3a3a3a', 0.07)
sign('sign_mats', '5 MATERIALS', (-5.0, 2.52, TOP + 0.07), 0.5, 0.09, '#e8604a', '#fff6df', 0.05, rot=(-0.35, 0, 0))

pit = glb('dirt_pit/dirt_pit.glb', 'ore_pit', (3.9, 2.2, 0), scale=1.2, rz=0.5)
furn = glb('crucible_furnace/crucible_furnace.glb', 'furnace', (5.9, 4.4, 0), scale=1.5)
fire = sbl.cylinder('furnace_glow', r=0.22, h=0.01, loc=(5.9, 4.4, 0.6 * 1.5 - 0.02), mat=sbl.principled('glow', '#ff7a1c', emit='#ff6a10', emit_strength=14.0), col=C['SET'])
fl = bpy.data.lights.new('furnace_light', 'POINT'); fl.energy = 450; fl.color = hexlin('#ff8a3c')[:3]; fl.shadow_soft_size = 0.25; flo = bpy.data.objects.new('furnace_light', fl); sbl.link(flo, C['SET']); flo.location = (5.9, 4.1, 1.2)
for i, (x, y) in enumerate([(3.0, 2.9), (4.9, 2.3), (5.2, 3.2)]): sbl.sphere(f'mound{i}', r=(0.5, 0.4, 0.2), loc=(x, y, 0.02), mat=dm, col=C['SET'])
glb('planter_box_01/planter_box_01.gltf', 'planter', (-3.9, 0.6, 0), scale=1.2, rz=0.3, col=C['SET'])
glb('potted_plant_01/potted_plant_01.gltf', 'plant_fg', (3.3, 0.9, 0), scale=1.1, col=C['SET'])
glb('wooden_crate_02/wooden_crate_02.gltf', 'crate', (-2.6, 1.0, 0), scale=1.1, rz=0.5, col=C['SET'])
shovel = glb('shovel/shovel.glb', 'shovel', (3.2, 3.0, 0), scale=1.3, col=C['SET'])
glb('shovel/shovel.glb', 'shovel_stuck', (-3.2, 1.6, 0), scale=1.3, rz=0.0, col=C['SET']).rotation_euler = (math.radians(12), 0, 0.4)

# air: pollen and dust in the sun, with a wind field (the same wind drives the grass and the trees)
sbl.air_specks(sc, region=((-6, 6), (0, 9), (0.2, 3.0)), count=320, size=0.011, strength=22)
for o in bpy.data.objects: pass

T('set')
# ---------------------------------------------------------------- the stickman and his acting
G = sbl.Stick('goldman', C['CHARACTER'])
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
for f in range(1, N + 1):
    t = (f - 1) / FPS
    r1, r2, r3 = math.sin(TAU * t / 1.3), math.sin(TAU * t / 1.9 + 1), math.sin(TAU * t / 0.9 + 2)      # restless idle: mismatched periods, never settled
    shovel_pose = None
    if t < 3.33:       # s1: the proud host at his table, presenting the toaster
        pos = Vector((0.15, 2.55, 0)); yaw = -0.35 + 0.02 * r2
        k = sm((t - 0.3) / 0.5) * (1 - sm((t - 2.4) / 0.6)); hr = pos + Vector((-0.52, -0.12, 0.88 + 0.03 * math.sin(TAU * t * 1.4))) * 1.0
        out = G.pose(f, pos + Vector((0.01 * r1, 0, 0)), yaw=yaw, lean=0.03 * r2, roll=0.02 * r1, head_roll=0.04 * r3, head_pitch=-0.03, hand_r=(pos + Vector((-0.14, -0.1, 0.62))).lerp(hr, k), bob=0.004 * r3)
        face = 'proud' if t < 1.6 else 'smug'
    elif t < 4.95:     # s2: he is out of this shot (macro on the shop toaster)
        pos = Vector((0.15, 2.55, 0)); out = G.pose(f, pos, yaw=-0.35, lean=0.0, head_roll=0.03 * r3); face = 'smug'
    elif t < 6.96:     # s2b: smug, hand pointing at the 1000+ POUNDS tag
        pos = Vector((0.25, 2.5, 0)); k = sm((t - 5.1) / 0.5)
        out = G.pose(f, pos, yaw=-0.5 + 0.02 * r2, lean=0.04 + 0.02 * r1, head_roll=0.05 * r3, hand_r=(pos + Vector((-0.12, -0.1, 0.6))).lerp(Vector((-0.55, 2.4, 1.3)), k), hand_l=pos + Vector((0.2, -0.1, 0.5)), bob=0.004 * r3)
        face = 'smug' if t < 6.2 else 'grin'
    elif t < 9.95:     # s3: nobody in the bench shot
        pos = Vector((0.25, 2.5, 0)); out = G.pose(f, pos, yaw=-0.5); face = 'proud'
    else:              # s4: digging the ore pit
        ph = ((t - 9.95) % 1.7) / 1.7; push = sm(ph / 0.45) * (1 - sm((ph - 0.5) / 0.4)); pos = Vector((3.25, 2.9, 0)); yaw = 0.85
        R = Matrix.Rotation(yaw, 3, 'Z'); fwd = R @ Vector((0, -1, 0)); lean = 0.18 + 0.22 * push
        Gh = pos + Vector((0, 0, 0.95 - 0.12 * push)) + fwd * (0.30 + 0.05 * push); phi = math.radians(22 + 22 * (1 - push)); tip = Gh + fwd * (1.3 * math.sin(phi)) - Vector((0, 0, 1.3 * math.cos(phi)))
        out = G.pose(f, pos, yaw=yaw, lean=lean, head_roll=0.03 * r3, head_pitch=-0.18 * push, hand_r=Gh, hand_l=Gh - (Gh - tip).normalized() * 0.32 + Vector((0, 0, 0)), bob=-0.05 * push)
        shovel_pose = (tip, Gh); face = 'grin' if t > 11.0 else 'proud'
    G.show_face(face, f) if (f == 1 or face != getattr(G, '_last', None)) else None; G._last = face
    if shovel_pose:
        tip, Gh = shovel_pose; d = (Gh - tip).normalized(); shovel.rotation_mode = 'QUATERNION'; shovel.rotation_quaternion = d.to_track_quat('Z', 'Y'); shovel.location = tip
    else:
        shovel.rotation_mode = 'QUATERNION'; shovel.location = (3.2, 3.0, 0); shovel.rotation_quaternion = Vector((0, 0.15, 0.05)).normalized().to_track_quat('Z', 'Y') if False else (1, 0, 0, 0)
    shovel.keyframe_insert('location', frame=f); shovel.keyframe_insert('rotation_quaternion', frame=f)
for o in list(G.limb.values()) + list(G.hand.values()) + list(G.foot.values()) + [G.head, G.torso]: sbl.ease_all(o, 'LINEAR')
sbl.ease_all(shovel, 'LINEAR')

T('character')
# ---------------------------------------------------------------- cameras (one per shot, bound to timeline markers)
def shot(name, f0, f1, a, b, ta, tb, focal, fstop, foc_a=None, foc_b=None):
    cam = sbl.make_camera(name, a, ta, focal=focal, fstop=fstop, focus=(Vector(ta) - Vector(a)).length)
    sbl.aim(cam, a, ta, f0); sbl.aim(cam, b, tb, f1 - 1)
    sbl.key_focus(cam, foc_a or (Vector(ta) - Vector(a)).length, f0); sbl.key_focus(cam, foc_b or (Vector(tb) - Vector(b)).length, f1 - 1)
    C['CAMERA'].objects.link(cam) if cam.name not in C['CAMERA'].objects else None; sc.collection.objects.unlink(cam) if cam.name in sc.collection.objects else None
    sbl.ease_all(cam, 'BEZIER'); sbl.cut_to(sc, cam, f0); return cam
c1 = shot('s1', fr(0), fr(3.33), (1.6, -2.6, 1.2), (0.65, 0.3, 1.0), (-0.3, 3.0, 0.8), (-0.05, 2.6, 0.85), 35, 8.0)
c2 = shot('s2', fr(3.33), fr(4.95), (-1.6, 0.1, 1.15), (-0.9, 0.1, 1.15), (-1.55, 3.0, 0.98), (-0.85, 3.0, 0.98), 24, 4.0)
c2b = shot('s2b', fr(4.95), fr(6.96), (4.4, -1.6, 1.3), (4.1, -1.5, 1.3), (-0.45, 3.0, 0.85), (-0.35, 3.0, 0.85), 35, 8.0)
c3 = shot('s3', fr(6.96), fr(9.95), (-5.7, 1.2, 1.5), (-4.7, 1.2, 1.35), (-5.15, 3.1, 0.85), (-4.8, 2.85, 0.8), 28, 2.8)
c4 = shot('s4', fr(9.95), fr(12.0) + 1, (2.3, -1.0, 1.25), (3.0, -0.7, 1.2), (3.75, 3.0, 0.7), (4.05, 3.2, 0.75), 35, 5.6)
sc.camera = c1
T('cameras')

sbl.compositor(sc, haze='#c4d8ee', haze_amount=0.7, lift=(0.98, 0.99, 1.03), gain=(1.05, 1.0, 0.94), sat=1.14)
sc.render.filepath = os.path.join(OUT, 'f_'); os.makedirs(OUT, exist_ok=True)
if arg('--only'):   # a list of single frames (a contact sheet): --only 60,120,180
    for f in [int(v) for v in arg('--only').split(',')]:
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'f_{f:04d}.png'); bpy.ops.render.render(write_still=True)
elif '--no-render' not in argv:
    bpy.ops.render.render(animation=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'scene.blend'))
print('done', OUT)
