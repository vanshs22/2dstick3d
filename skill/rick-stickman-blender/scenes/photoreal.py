"""photoreal: one frame of a shot's room drawn by Blender's path tracer, built in layers so that each can be looked at and checked (scenes/layer_check.py).
    LAYER=n <bpy python> scenes/photoreal.py <film dir> <export dir> shot_005 <out.png> [width]
    0 clay   1 flat colour   2 surface pictures   3 light   4 glass and liquid   5 depth of field
The drawn people are not in this picture (they cast their shadows, unseen): the three.js renderer draws them and they are laid over it."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H]
LAYER = int(os.environ.get('LAYER', 5))
os.environ['PHOTO'] = '1'
if LAYER < 2: os.environ['NO_TEX'] = '1'   # flat palette, no photograph textures
import bpy, scene_templates as st
from mathutils import Vector

film, x, sid, out = sys.argv[1], sys.argv[2], sys.argv[3], os.path.abspath(sys.argv[4]); W = int(sys.argv[5]) if len(sys.argv) > 5 else 540
loc = next(s['location'] for s in json.load(open(film + '/shots.json'))['shots'] if s['id'] == sid)
sp = json.load(open(f'{film}/scene_specs/{loc}.json')); sp['shots'] = [s for s in sp['shots'] if s['id'] == sid]; ctx = st.build(sp); sc = ctx.sc
st.stage_shot(sp, ctx, sp['shots'][0], ctx.cams[sid]); sc.frame_set(sc.frame_current); bpy.context.view_layer.update()

# the camera the film renderer has at the shot's still, read from the export (file axes: y up, z = -Blender y)
S = next(s for s in json.load(open(x + '/manifest.json'))['shots'] if s['id'] == sid); r = S['cam'][min(len(S['cam']) - 1, round(S['still'] * S['duration'] * 30))]
eye, aim = Vector((r[0], -r[2], r[1])), Vector((r[3], -r[5], r[4]))
cam = bpy.data.cameras.new('photo'); cam.lens = r[6]; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24.9
o = bpy.data.objects.new('photo', cam); sc.collection.objects.link(o); o.location = eye; o.rotation_euler = (aim - eye).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
if LAYER >= 5: cam.dof.use_dof = True; cam.dof.focus_distance = r[7]; cam.dof.aperture_fstop = 2.8
people = [q for q in bpy.data.objects if q.type == 'MESH' and any(m and m.name.startswith(('kc_', 'card_')) for m in q.data.materials)]
for q in people: q.visible_camera = False   # unseen, but their shadows still fall on the room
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
    """thin-walled glass: see straight through, with the glint of its surface. (Solid refraction turned a bottle round its own liquid black.) A liquid is a glossy colour"""
    out_ = output_of(m); p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); nt = m.node_tree
    hx = m.get('ml_color', '#cfe2e6').lstrip('#'); c = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
    if p.inputs['Alpha'].default_value >= .7:
        for l in list(p.inputs['Base Color'].links): nt.links.remove(l)
        p.inputs['Base Color'].default_value = c + [1]; p.inputs['Alpha'].default_value = 1.0; p.inputs['Roughness'].default_value = .12; return
    t = node(nt, 'ShaderNodeBsdfTransparent'); t.inputs['Color'].default_value = [1 - (1 - v) * .06 for v in c] + [1]   # very little per wall: twenty stacked dishes must not add up to black
    g = node(nt, 'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03
    f = node(nt, 'ShaderNodeLayerWeight'); f.inputs['Blend'].default_value = .18; mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(f.outputs['Fresnel'], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out_.inputs['Surface'])


vs = sc.view_settings; vs.look = 'None'; vs.gamma = 1.0
sc.render.engine = 'CYCLES'; c = sc.cycles; c.use_denoising = True; c.use_adaptive_sampling = True; c.transparent_max_bounces = 32
c.samples = int(os.environ.get('SAMPLES', 16 if LAYER < 3 else 160))
if LAYER == 0:
    clay = bpy.data.materials.new('clay'); clay.use_nodes = True; b = clay.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .5, .5, 1); b.inputs['Roughness'].default_value = .8
    bpy.context.view_layer.material_override = clay
if LAYER in (1, 2):
    vs.view_transform = 'Standard'; vs.exposure = 0
    for m in list(bpy.data.materials): flat(m)
else:
    if LAYER >= 4:
        for m in list(bpy.data.materials):
            if m.get('ml_kind') == 'glass' and output_of(m): glass(m)
    vs.view_transform = 'Khronos PBR Neutral'   # keeps a drawn palette's hue and strength; AgX, the builder's default, greys it
    vs.exposure += float(os.environ.get('EV', .5))
    L = bpy.data.lights.new('photofill', 'AREA'); L.size = 3.0; L.energy = float(os.environ.get('FILL', 190)); L.color = (.72, .84, 1.0)   # the open front of the room: cool daylight behind the camera, so a green wall stays green beside the warm lamp
    sc.world = bpy.data.worlds.new('room'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (.20, .23, .27, 1)   # glass needs something to mirror
    F = bpy.data.objects.new('photofill', L); sc.collection.objects.link(F); F.location = (-1.6, .7, 2.7); F.rotation_euler = (Vector((0, 4.5, .9)) - F.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, W * 16 // 9, 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = out
bpy.ops.render.render(write_still=True); print('wrote', out, flush=True); os._exit(0)
