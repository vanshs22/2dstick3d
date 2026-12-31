"""photoreal: one still of a shot's room drawn by Blender's path tracer, built in layers so that each can be looked at and checked (scenes/layer_check.py).
    LAYER=n <bpy python> scenes/photoreal.py <film dir> <export dir> shot_005 <out.png> [width]        TARGET=<three.js still> matches its brightness
    0 clay   1 flat colour   2 surface pictures   3 light   4 glass and liquid   5 depth of field
MASK=1 instead writes where the room's wall (red) and floor (green) are seen, for the colour check.
The drawn people and story effects are not in this picture (the people cast their shadows, unseen): the three.js renderer draws them and they are laid over it.
Light keeps a surface's own colour: the light falling on a surface is taken apart from what the surface is painted, and most of the light's tint is removed
before they are put together again (KEEP_COLOUR), so a sage wall stays sage under a warm lamp while glints, glows and shadows stay as they fall."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H]
LAYER = int(os.environ.get('LAYER', 5))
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
if LAYER >= 5: cam.dof.use_dof = True; cam.dof.focus_distance = r[7]; cam.dof.aperture_fstop = 2.8   # one aperture everywhere: the closer the framing, the softer the far wall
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
    C = node(nt, 'CompositorNodeComposite'); nt.links.new(mix('ADD', R.outputs['Image'], delta), C.inputs['Image'])


vs = sc.view_settings; vs.look = 'None'; vs.gamma = 1.0
sc.render.engine = 'CYCLES'; c = sc.cycles; c.use_denoising = True; c.use_adaptive_sampling = True; c.transparent_max_bounces = 48; c.diffuse_bounces = 6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, W * 16 // 9, 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = out
full = int(os.environ.get('SAMPLES', 16 if LAYER < 3 else 128))
if LAYER == 0:
    clay = bpy.data.materials.new('clay'); clay.use_nodes = True; b = clay.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .5, .5, 1); b.inputs['Roughness'].default_value = .8
    bpy.context.view_layer.material_override = clay
if os.environ.get('MASK'):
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
    fwd = (aim - eye).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized(); dist = max(1.2, (aim - eye).length)
    L = bpy.data.lights.new('photofill', 'AREA'); L.size = .7 * dist; L.energy = K['watts'] * (dist / 3.0) ** 2; L.color = K['fill']
    F = bpy.data.objects.new('photofill', L); sc.collection.objects.link(F); F.location = eye - right * .45 * dist + Vector((0, 0, .4 * dist)); F.rotation_euler = (aim - F.location).to_track_quat('-Z', 'Y').to_euler()
    F.visible_camera = False
    sc.world = bpy.data.worlds.new('room'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (*K['world'], 1)
if LAYER >= 3 and not os.environ.get('MASK'):
    keep_colour(K['keep'])
    target = os.environ.get('TARGET')
    if target:   # expose so that the picture is as bright as the one the film renderer made: a night stays a night
        def lum(path):
            im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3]; bpy.data.images.remove(im); return float(np.median(a @ np.array([.2126, .7152, .0722])))
        want = lum(target); c.samples = 12; sc.render.resolution_percentage = 25; tmp = out + '.probe.png'; sc.render.filepath = tmp
        for _ in range(2):
            bpy.ops.render.render(write_still=True); got = lum(tmp); vs.exposure += max(-1.5, min(1.5, 2.2 * math.log2(max(want, .02) / max(got, .02))))
        os.remove(tmp); sc.render.resolution_percentage = 100; sc.render.filepath = out; print('EXPOSURE', round(vs.exposure, 2))
if not os.environ.get('MASK'): c.samples = full
bpy.ops.render.render(write_still=True); print('wrote', out, flush=True); os._exit(0)
