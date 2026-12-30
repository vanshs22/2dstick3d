"""photoreal: one frame of a shot drawn by Blender's path tracer instead of the three.js renderer.
    REAL_TEX=1 <bpy python> scenes/photoreal.py <film dir> shot_005 <out.png> [samples] [width]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H]
import bpy, scene_templates as st
from mathutils import Vector

film, sid, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]); spp = int(sys.argv[4]) if len(sys.argv) > 4 else 128; W = int(sys.argv[5]) if len(sys.argv) > 5 else 540
loc = next(s['location'] for s in json.load(open(film + '/shots.json'))['shots'] if s['id'] == sid)
sp = json.load(open(f'{film}/scene_specs/{loc}.json')); sp['shots'] = [s for s in sp['shots'] if s['id'] == sid]; ctx = st.build(sp); sc = ctx.sc
st.stage_shot(sp, ctx, sp['shots'][0], ctx.cams[sid])
q = next(x for x in json.load(open(film + '/shots.json'))['shots'] if x['id'] == sid)['camera']   # the framing the three.js film starts from
cam = bpy.data.cameras.new('photo'); cam.lens = q['lens']; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24.9; cam.dof.use_dof = True; cam.dof.focus_distance = q['focus']; cam.dof.aperture_fstop = q.get('fstop', 2.0) * 1.4
o = bpy.data.objects.new('photo', cam); sc.collection.objects.link(o); o.location = q['loc']; o.rotation_euler = (Vector(q['tgt']) - Vector(q['loc'])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
for m in bpy.data.materials:   # the three.js film fakes glass with see-through paint; a path tracer can bend light through it
    if m.get('ml_kind') == 'glass':
        b = m.node_tree.nodes['Principled BSDF']; col = b.inputs['Base Color']
        for l in list(col.links): m.node_tree.links.remove(l)
        hx = m.get('ml_color', '#cfe2e6').lstrip('#'); thin = b.inputs['Alpha'].default_value < .7   # a vessel is near clear, a liquid keeps its colour
        col.default_value = [1 - (1 - (int(hx[i:i + 2], 16) / 255) ** 2.2) * (.2 if thin else .8) for i in (0, 2, 4)] + [1]
        b.inputs['Alpha'].default_value = .18 if thin else .92; b.inputs['Roughness'].default_value = .03; b.inputs['IOR'].default_value = 1.46   # see straight through with a sharp glint: true refraction turned nested bottles black
sc.view_settings.exposure += .7
L = bpy.data.lights.new('photofill', 'AREA'); L.size = 3.0; L.energy = 220; L.color = (1.0, .95, .88)   # the open front of the room: a soft window behind the camera
F = bpy.data.objects.new('photofill', L); sc.collection.objects.link(F); F.location = (-2.0, .6, 2.8); F.rotation_euler = (Vector((0, 4.5, 1.0)) - F.location).to_track_quat('-Z', 'Y').to_euler()
sc.world = bpy.data.worlds.new('room'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.42, .36, .30, 1)   # the rest of the room, behind the camera: without it glass mirrors a black void
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.transparent_max_bounces = 32; c.use_denoising = True; c.use_adaptive_sampling = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, W * 16 // 9, 100; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = out
bpy.ops.render.render(write_still=True); print('wrote', out)
