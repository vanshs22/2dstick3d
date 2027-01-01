"""photoreal: one still of a shot's room drawn by Blender's path tracer, built in layers so that each can be looked at and checked (scenes/layer_check.py).
    LAYER=n <bpy python> scenes/photoreal.py <film dir> <export dir> shot_005 <out.png> [width]        TARGET=<three.js still> matches its brightness
    0 clay   1 flat colour   2 surface pictures   3 light   4 glass and liquid   5 depth of field   6 haze, shafts, steam   7 glow
DIRECTION=<json> gives a shot its director's card (film_spec/<film>/direction.json): key light, haze, glow, clutter, wear, a thing near the lens.
MASK=1 instead writes where the room's wall (red) and floor (green) are seen, for the colour check.
The drawn people and story effects are not in this picture (the people cast their shadows, unseen): the three.js renderer draws them and they are laid over it.
Light keeps a surface's own colour: the light falling on a surface is taken apart from what the surface is painted, and most of the light's tint is removed
before they are put together again (KEEP_COLOUR), so a sage wall stays sage under a warm lamp while glints, glows and shadows stay as they fall."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H]
LAYER = int(os.environ.get('LAYER', 7))
os.environ['PHOTO'] = '1'
if LAYER < 2: os.environ['NO_TEX'] = '1'   # flat palette, no photograph textures
import bpy, scene_templates as st
from mathutils import Vector

# per place: the soft fill (the window behind the camera: colour, watts at 3 m), the unseen rest of the room for glass to mirror, how much of the light's tint surfaces lose
LIGHT = dict(
    default=dict(fill=(.72, .84, 1.0), watts=150, world=(.20, .23, .27), keep=.8),
    lab_1928=dict(fill=(.72, .84, 1.0), watts=170, world=(.20, .23, .27), keep=.85),
    ward_1928=dict(fill=(.45, .60, 1.0), watts=55, world=(.03, .045, .09), keep=.55),        # night: the moon keeps its blue
    works_1943=dict(fill=(.80, .88, 1.0), watts=190, world=(.28, .30, .33), keep=.8),
    petri_world=dict(fill=(.90, .95, 1.0), watts=90, world=(.30, .28, .26), keep=.8),
    study_1930=dict(fill=(.68, .80, 1.0), watts=110, world=(.12, .14, .19), keep=.75),
)

film, x, sid, out = sys.argv[1], sys.argv[2], sys.argv[3], os.path.abspath(sys.argv[4]); W = int(sys.argv[5]) if len(sys.argv) > 5 else 540
loc = next(s['location'] for s in json.load(open(film + '/shots.json'))['shots'] if s['id'] == sid); K = {**LIGHT['default'], **LIGHT.get(loc, {})}
sp = json.load(open(f'{film}/scene_specs/{loc}.json')); sp['web'] = True; sp['shots'] = [s for s in sp['shots'] if s['id'] == sid]
S = next(s for s in json.load(open(x + '/manifest.json'))['shots'] if s['id'] == sid); sh = sp['shots'][0]
for a in sh.get('assets', []):   # a thing that changes during the shot (a sheet drawn up) is built as it is at the still
    for m in a.get('moves') or []:
        if m[0] <= S['still']: a['opts'] = {**a.get('opts', {}), **m[1]}
ctx = st.build(sp); sc = ctx.sc; st.stage_shot(sp, ctx, sh, ctx.cams[sid]); bpy.context.view_layer.update()

# held, carried and thrown things stand where the film has them at the still: the export's own movement, applied to this scene
import tempfile, export_shots as ex
from mathutils import Matrix
shot = next(s for s in json.load(open(film + '/shots.json'))['shots'] if s['id'] == sid); tmp = tempfile.mkdtemp(); mv = ex.moving(ctx, sh, shot, tmp)
if mv:
    n = mv['frames']; i = min(n - 1, round(S['still'] * S['duration'] * 30)); rows = np.fromfile(f'{tmp}/{sid}.move.bin', 'f4').reshape(-1, n, 12); C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    for name, row in zip(mv['names'], rows):
        q = bpy.data.objects.get(name); parts = [q] if q else [o for o in bpy.data.objects if o.name.startswith(name + '_')]
        for q in parts:
            if np.isnan(row[i]).any(): q.hide_render = True; continue
            D = Matrix([[float(row[i][c * 3 + a]) for c in range(4)] for a in range(3)] + [[0, 0, 0, 1]]); q.matrix_world = C.inverted() @ D @ C @ q.matrix_world
bpy.context.view_layer.update()

# the camera the film renderer has at the shot's still, read from the export (file axes: y up, z = -Blender y)
r = S['cam'][min(len(S['cam']) - 1, round(S['still'] * S['duration'] * 30))] if S.get('cam') else [*S['a']['eye'], *S['a']['aim'], S['a']['lens'], 3]
eye, aim = Vector((r[0], -r[2], r[1])), Vector((r[3], -r[5], r[4]))
cam = bpy.data.cameras.new('photo'); cam.lens = r[6]; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24.9
o = bpy.data.objects.new('photo', cam); sc.collection.objects.link(o); o.location = eye; o.rotation_euler = (aim - eye).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
CARD = json.load(open(os.environ['DIRECTION'])).get(sid, {}) if os.environ.get('DIRECTION') else {}
if LAYER >= 5: cam.dof.use_dof = True; cam.dof.focus_distance = r[7]; cam.dof.aperture_fstop = CARD.get('fstop', 2.8)   # these rooms are metres deep: only a very wide aperture shows it
people = [q for q in bpy.data.objects if q.type == 'MESH' and any(m and m.name.startswith(('kc_', 'card_')) for m in q.data.materials)]
for q in people: q.visible_camera = False; q.visible_glossy = False; q.visible_transmission = False   # unseen, but their shadows still fall on the room
print('OBJECTS', sum(q.type == 'MESH' and not q.hide_render for q in bpy.data.objects), 'people cards hidden', len(people))


def node(nt, kind): return nt.nodes.new(kind)


def output_of(m):
    return next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) if m and m.use_nodes else None


def flat(m):
    """the material's own colour as light: no shading, so what is seen is exactly what it is painted"""
    out_ = output_of(m); p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if out_ else None
    if not p: return
    nt = m.node_tree; e = node(nt, 'ShaderNodeEmission'); c = p.inputs['Base Color']
    if c.links: nt.links.new(c.links[0].from_socket, e.inputs['Color'])
    else: e.inputs['Color'].default_value = c.default_value
    a = p.inputs['Alpha']; last = e.outputs[0]
    if a.links or a.default_value < 1:
        t = node(nt, 'ShaderNodeBsdfTransparent'); mx = node(nt, 'ShaderNodeMixShader'); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(last, mx.inputs[2])
        if a.links: nt.links.new(a.links[0].from_socket, mx.inputs[0])
        else: mx.inputs[0].default_value = a.default_value
        last = mx.outputs[0]
    nt.links.new(last, out_.inputs['Surface'])


def glass(m):
    """thin-walled glass: see straight through with a soft glint at its edge. (Solid refraction turned a bottle round its own liquid black.) A liquid is a glossy colour"""
    out_ = output_of(m); p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); nt = m.node_tree
    hx = m.get('ml_color', '#cfe2e6').lstrip('#'); c = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
    if p.inputs['Alpha'].default_value >= .7:
        for l in list(p.inputs['Base Color'].links): nt.links.remove(l)
        p.inputs['Base Color'].default_value = c + [1]; p.inputs['Alpha'].default_value = 1.0; p.inputs['Roughness'].default_value = .12; return
    t = node(nt, 'ShaderNodeBsdfTransparent'); t.inputs['Color'].default_value = [1 - (1 - v) * .04 for v in c] + [1]   # very little per wall: twenty stacked dishes must not add up to black
    g = node(nt, 'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .06
    f = node(nt, 'ShaderNodeLayerWeight'); f.inputs['Blend'].default_value = .08; mx = node(nt, 'ShaderNodeMixShader')
    edge = node(nt, 'ShaderNodeEmission'); edge.inputs['Color'].default_value = (.85, .92, .95, 1); edge.inputs['Strength'].default_value = .09   # the light an edge gathers: a dish rim reads pale, never a black line
    add = node(nt, 'ShaderNodeAddShader'); nt.links.new(g.outputs[0], add.inputs[0]); nt.links.new(edge.outputs[0], add.inputs[1])
    nt.links.new(f.outputs['Fresnel'], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(add.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out_.inputs['Surface'])


def emit(name, colour, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; e = node(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*colour, 1); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], output_of(m).inputs['Surface']); return m


def lamp(kind, name, at, colour, watts):
    L = bpy.data.lights.new(name, kind); L.color = colour; L.energy = watts; o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = at; return o


def wear(m):
    """no real surface is evenly shiny or evenly clean: roughness and dirt drift over it, and dirt gathers near the floor"""
    out_ = output_of(m); p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if out_ else None
    if not p or m.get('ml_kind') == 'glass' or m.name.startswith(('kc_', 'card_')) or not m.get('ml_kind'): return
    nt = m.node_tree; tc = node(nt, 'ShaderNodeNewGeometry')
    def noise(scale, lo, hi):
        n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs['Position'], n.inputs['Vector'])
        r = node(nt, 'ShaderNodeMapRange'); r.inputs['From Min'].default_value = .35; r.inputs['From Max'].default_value = .65; r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi; nt.links.new(n.outputs['Fac'], r.inputs['Value']); return r.outputs[0]
    ro = p.inputs['Roughness']
    if not ro.links: nt.links.new(noise(5.0, max(.05, ro.default_value - .22), min(1, ro.default_value + .12)), ro)
    c = p.inputs['Base Color']; mx = node(nt, 'ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    if c.links: nt.links.new(c.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = c.default_value
    dirt = node(nt, 'ShaderNodeMath'); dirt.operation = 'MULTIPLY'; nt.links.new(noise(1.7, .78, 1.06), dirt.inputs[0])
    z = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Position'], z.inputs[0]); low = node(nt, 'ShaderNodeMapRange'); low.inputs['From Max'].default_value = .5; low.inputs['To Min'].default_value = .72; nt.links.new(z.outputs['Z'], low.inputs['Value']); nt.links.new(low.outputs[0], dirt.inputs[1])
    nt.links.new(dirt.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], c)


def volume(name, lo, hi, density, colour=(.9, .92, 1.0), noisy=0.0):
    """a box of air that light can be seen in; noisy: lumps, for steam"""
    me = bpy.data.meshes.new(name); (x0, y0, z0), (x1, y1, z1) = lo, hi
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]; me.from_pydata(V, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); v = node(nt, 'ShaderNodeVolumeScatter'); v.inputs['Color'].default_value = (*colour, 1); v.inputs['Anisotropy'].default_value = .45; v.inputs['Density'].default_value = density
    if noisy:
        tc = node(nt, 'ShaderNodeTexCoord'); n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 5; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        g = node(nt, 'ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; mp = node(nt, 'ShaderNodeMapping'); c = [(a + b) / 2 for a, b in zip(lo, hi)]; s = [2 / (b - a) for a, b in zip(lo, hi)]
        mp.inputs['Scale'].default_value = s; mp.inputs['Location'].default_value = [-c[i] * s[i] for i in range(3)]; nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], g.inputs['Vector'])
        r = node(nt, 'ShaderNodeMapRange'); r.inputs['From Min'].default_value = .45; r.inputs['From Max'].default_value = .68; nt.links.new(n.outputs['Fac'], r.inputs['Value'])
        k = node(nt, 'ShaderNodeMath'); k.operation = 'MULTIPLY'; nt.links.new(r.outputs[0], k.inputs[0]); nt.links.new(g.outputs['Fac'], k.inputs[1]); d = node(nt, 'ShaderNodeMath'); d.operation = 'MULTIPLY'; d.inputs[1].default_value = noisy; nt.links.new(k.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], v.inputs['Density'])
    nt.links.new(v.outputs[0], output_of(m).inputs['Surface']) if output_of(m) else nt.links.new(v.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Volume'])
    o = output_of(m); [nt.links.remove(l) for l in list(o.inputs['Surface'].links)]; nt.links.new(v.outputs[0], o.inputs['Volume'])
    me.materials.append(m); q = bpy.data.objects.new(name, me); sc.collection.objects.link(q); return q


def dress():
    """the card's objects: a lamp on the desk, and a small table of glass near the lens"""
    import random, lab_1928 as lab, sets_1928
    from rail_assets import Rig
    R = Rig('dress'); rnd = random.Random(3)
    if 'lamp_model' in CARD: lab._cc0(R, 'vintage_oil_lamp', *CARD['lamp_model']['at'], 0, height=.4)
    F = CARD.get('front'); made = []
    if F:   # a corner of a side table with glass on it, just inside the frame's lower corner: something near, soft, that the room is seen past
        before = set(bpy.data.objects); flat_ = aim - eye; d = F['dist']; fwd = Vector((flat_.x, flat_.y, 0)).normalized(); right = fwd.cross(Vector((0, 0, 1)))
        hv = d * 12.45 / r[6]; hw = hv * 9 / 16; side = 1 if F['x'] > 0 else -1; c = eye + fwd * d + right * side * hw * 1.05
        top = eye.z + flat_.z * d / flat_.length - hv * .9
        wood = sets_1928._m('wood', '#6a4426', 'frontwood', rough=.4); w = hw * 1.1
        R.box((w, w * .8, .03), (c.x, c.y, top), wood, bevel=.008); R.box((.04, .04, top - .02), (c.x + side * w * .35, c.y, top / 2), wood, bevel=.006)
        for dx, kind, k in ((-.22, 'apothecary', .55), (.16, 'erlen', .45)): lab.bottle(R, c.x + dx * w * side, c.y + rnd.uniform(-.03, .03), top + .016, rnd, kind, k)
        made = [o for o in bpy.data.objects if o not in before]
    return made


FRONT = dress() if CARD and LAYER >= 2 else []
if CARD and LAYER >= 2:
    for m in list(bpy.data.materials): wear(m)
    if CARD.get('wet_floor'):
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.startswith('floor'):
                for s in o.data.materials:
                    p = next((n for n in s.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                    if p:
                        for l in list(p.inputs['Roughness'].links): s.node_tree.links.remove(l)
                        p.inputs['Roughness'].default_value = CARD['wet_floor']


def direct():
    """layer 3 with a card: the room's even light turned down, one strong key from somewhere, small practical lamps"""
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data and o.name != 'photofill': o.data.energy *= CARD.get('rig', 1)
    back = max((Vector(c).to_3d().y for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('wall_back') for c in [o.matrix_world @ Vector(q) for q in o.bound_box]), default=99)
    for o in bpy.data.objects:   # the painted sky and town outside a window must not shade the sun coming through it
        if o.type == 'MESH' and min((o.matrix_world @ Vector(q)).y for q in o.bound_box) > back + .05: o.visible_shadow = False
    if 'sun' in CARD:
        import env_builders as eb
        w_, _, h_ = eb.ROOMS[sp['env']['kind']]['size']
        for q in bpy.data.objects:   # whatever forms the side walls and ceiling does not stop the key: it is the director's light, not the sun's real path
            if q.type != 'MESH': continue
            P_ = [q.matrix_world @ Vector(c) for c in q.bound_box]; xs, zs = [v.x for v in P_], [v.z for v in P_]
            if max(xs) < -w_ / 2 + .2 or min(xs) > w_ / 2 - .2 or min(zs) > h_ - .5: q.visible_shadow = False
        o = lamp('SUN', 'keysun', (0, 0, 5), CARD['sun']['color'], CARD['sun']['energy']); o.data.angle = .02; o.rotation_euler = (-Vector(CARD['sun']['from'])).to_track_quat('-Z', 'Y').to_euler()
    for i, s in enumerate(CARD.get('spots', [])):
        o = lamp('SPOT', f'key{i}', s['at'], s['color'], s['watts']); o.data.spot_size = math.radians(s['angle']); o.data.spot_blend = .5; o.data.shadow_soft_size = .08; o.rotation_euler = (Vector(s['aim']) - Vector(s['at'])).to_track_quat('-Z', 'Y').to_euler()
    for i, s in enumerate(CARD.get('points', [])):
        o = lamp('POINT', f'practical{i}', s['at'], s['color'], s['watts']); o.data.shadow_soft_size = .05
        if s.get('bulb'):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.028, location=s['at']); b = bpy.context.object; b.data.materials.append(emit(f'bulb{i}', s['color'], 14)); b.visible_shadow = False


def air():
    """layer 6: haze for the light to show in, dust in the shaft, steam"""
    if CARD.get('haze'): volume('haze', (-3.4, -1.2, 0), (3.4, 6.6, 3.8), CARD['haze'])
    for i, (lo, hi, d) in enumerate(CARD.get('shafts', [])): volume(f'shaft{i}', lo, hi, d)   # haze only where a shaft should show: haze everywhere greys the whole picture
    for i, (x, y, z, s) in enumerate(CARD.get('steam', [])): volume(f'steam{i}', (x - s, y - s, z - s * .8), (x + s, y + s, z + s * 1.2), 0, (1, 1, 1), noisy=9.0)
    M = CARD.get('motes')
    if M:
        import random
        rnd = random.Random(7); a, b = Vector(M['from']), Vector(M['to']); mat = emit('mote', (1.0, .86, .62), .4)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); proto = bpy.context.object; me = proto.data; me.materials.append(mat); bpy.data.objects.remove(proto)
        for _ in range(M['n']):
            o = bpy.data.objects.new('mote', me); sc.collection.objects.link(o); o.location = a.lerp(b, rnd.random()) + Vector((rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.uniform(-.25, .25))); o.scale = [rnd.uniform(.0012, .003)] * 3; o.visible_shadow = False


def keep_colour(k):
    """compositor: picture + surface colour x k x (brightness of the light on it - that light), i.e. the light's tint on surfaces is turned down by k"""
    vl = sc.view_layers[0]; vl.use_pass_diffuse_color = vl.use_pass_diffuse_direct = vl.use_pass_diffuse_indirect = True
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); R = node(nt, 'CompositorNodeRLayers'); R.scene = sc
    def mix(kind, a, b):
        q = node(nt, 'CompositorNodeMixRGB'); q.blend_type = kind; q.inputs[0].default_value = 1.0
        for i, v in ((1, a), (2, b)):
            if isinstance(v, float): q.inputs[i].default_value = (v, v, v, 1)
            else: nt.links.new(v, q.inputs[i])
        return q.outputs[0]
    D = node(nt, 'CompositorNodeDenoise'); nt.links.new(mix('ADD', R.outputs['DiffDir'], R.outputs['DiffInd']), D.inputs['Image'])
    bw = node(nt, 'CompositorNodeRGBToBW'); nt.links.new(D.outputs[0], bw.inputs[0])
    delta = mix('MULTIPLY', R.outputs['DiffCol'], mix('MULTIPLY', mix('SUBTRACT', bw.outputs[0], D.outputs[0]), float(k)))
    last = mix('ADD', R.outputs['Image'], delta)
    if LAYER >= 7 and CARD.get('bloom'):   # what is very bright bleeds a little, as through a lens
        g = node(nt, 'CompositorNodeGlare'); g.glare_type = 'FOG_GLOW'; g.quality = 'HIGH'; g.threshold = 1.1; g.size = 7; g.mix = CARD['bloom'] - 1.0; nt.links.new(last, g.inputs['Image']); last = g.outputs[0]
    C = node(nt, 'CompositorNodeComposite'); nt.links.new(last, C.inputs['Image'])


vs = sc.view_settings; vs.look = 'None'; vs.gamma = 1.0
sc.render.engine = 'CYCLES'; c = sc.cycles; c.use_denoising = True; c.use_adaptive_sampling = True; c.transparent_max_bounces = 48; c.diffuse_bounces = 6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, W * 16 // 9, 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = out
full = int(os.environ.get('SAMPLES', 16 if LAYER < 3 else 128))
if LAYER == 0:
    clay = bpy.data.materials.new('clay'); clay.use_nodes = True; b = clay.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .5, .5, 1); b.inputs['Roughness'].default_value = .8
    bpy.context.view_layer.material_override = clay
if os.environ.get('MASK') == 'front':   # where the near table is seen, so that nobody is laid over it
    vs.view_transform = 'Standard'; vs.exposure = 0; sc.use_nodes = False
    def mono(n, v):
        m = bpy.data.materials.new(n); m.use_nodes = True; e = node(m.node_tree, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (v, v, v, 1); m.node_tree.links.new(e.outputs[0], output_of(m).inputs['Surface']); return m
    white, black = mono('w', 1), mono('k', 0); mine = set(FRONT)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in people:
            o.data = o.data.copy(); n = max(1, len(o.data.materials)); o.data.materials.clear()
            for _ in range(n): o.data.materials.append(white if o in mine else black)
    c.samples = 8
elif os.environ.get('MASK'):
    import env_builders as eb
    R = eb.ROOMS.get(sp['env']['kind'], {}); vs.view_transform = 'Standard'; vs.exposure = 0; sc.use_nodes = False
    for m in list(bpy.data.materials):
        if not output_of(m) or m.get('ml_kind') == 'glass' or m.name.startswith(('kc_', 'card_')): continue
        col = next(((i == 0, i == 1, 0) for i, part in enumerate(('wall', 'floor')) if part in R and str(m.get('ml_color', '')).lower() == R[part][1].lower()), (0, 0, 0))
        e = node(m.node_tree, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*map(float, col), 1); m.node_tree.links.new(e.outputs[0], output_of(m).inputs['Surface'])
    c.samples = 8
elif LAYER in (1, 2):
    vs.view_transform = 'Standard'; vs.exposure = 0
    for m in list(bpy.data.materials): flat(m)
else:
    if LAYER >= 4:
        for m in list(bpy.data.materials):
            if m.get('ml_kind') == 'glass' and output_of(m): glass(m)
    vs.view_transform = 'Khronos PBR Neutral'   # keeps a drawn palette's hue and strength; AgX, the builder's default, greys it
    vs.exposure += CARD.get('ev', 0)
    fwd = (aim - eye).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized(); dist = max(1.2, (aim - eye).length)
    L = bpy.data.lights.new('photofill', 'AREA'); L.size = .7 * dist; L.energy = K['watts'] * (dist / 3.0) ** 2; L.color = K['fill']
    F = bpy.data.objects.new('photofill', L); sc.collection.objects.link(F); F.location = eye - right * .45 * dist + Vector((0, 0, .4 * dist)); F.rotation_euler = (aim - F.location).to_track_quat('-Z', 'Y').to_euler()
    F.visible_camera = False
    if 'fill' in CARD: L.energy = CARD['fill']['watts'] * (dist / 3.0) ** 2; L.color = CARD['fill']['color']
    sc.world = bpy.data.worlds.new('room'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (*CARD.get('world', K['world']), 1)
    if CARD: direct()
    if CARD and LAYER >= 6: air()
if LAYER >= 3 and not os.environ.get('MASK'):
    keep_colour(K['keep'] * (.6 if CARD else 1))   # a directed scene keeps more of its light's colour
    target = None if CARD else os.environ.get('TARGET')   # a card sets its own light: do not expose it back to the flat picture
    if target:   # expose so that the picture is as bright as the one the film renderer made: a night stays a night
        def lum(path):
            im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3]; bpy.data.images.remove(im); return float(np.median(a @ np.array([.2126, .7152, .0722])))
        want = lum(target); c.samples = 12; sc.render.resolution_percentage = 25; tmp = out + '.probe.png'; sc.render.filepath = tmp
        for _ in range(2):
            bpy.ops.render.render(write_still=True); got = lum(tmp); vs.exposure += max(-1.5, min(1.5, 2.2 * math.log2(max(want, .02) / max(got, .02))))
        os.remove(tmp); sc.render.resolution_percentage = 100; sc.render.filepath = out; print('EXPOSURE', round(vs.exposure, 2))
if not os.environ.get('MASK'): c.samples = full
bpy.ops.render.render(write_still=True); print('wrote', out, flush=True); os._exit(0)
