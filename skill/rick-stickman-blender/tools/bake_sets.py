"""bake_sets: the light that bounces round a room, traced once by Cycles into one picture, so corners, undersides and contact shadows are as sharp as the picture is, not as coarse as the mesh.
The main light is left out except for what bounces: the renderer draws it live, so people cast real shadows. Called by scenes/export_shots.py for the sets of interiors."""
import math, re, time
import bpy

MOST = 2000   # faces: beyond this a part is a dense model or a plant. Its corners are already close enough together for the light stored on them, and unwrapped it would crowd the walls out of the picture
BIG = .25   # square metres of its two longest sides: walls, floors, beams, table tops. A tile or a bottle has less picture than one texel an edge and comes out black
PLANT = re.compile(r'leaf|leaves|foliage|frond|grass|needle|bark|glass', re.I)


def takes_picture(o):
    a, b = sorted(o.dimensions)[1:]
    return a * b >= BIG and len(o.data.polygons) <= MOST and not o.name.startswith('x_town') and not any(m and PLANT.search(m.name) for m in o.data.materials)


def _cycles(sc, samples):
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3
    sc.render.bake.margin = 3; sc.render.bake.use_clear = True; sc.render.bake.use_selected_to_active = False


def _key(lamps):
    """the light that draws the shadows, as film3d/bake.py key_of picks it: the sun, or indoors the strongest panel"""
    size = lambda o: o.data.energy if o.data.type == 'SUN' else o.data.energy / math.pi
    return max([o for o in lamps if o.data.type == 'SUN'] or [o for o in lamps if o.data.type == 'AREA'] or [None], key=lambda o: size(o) if o else 0)


def _unwrap(objs):
    """one shared second layout ('lm') over every mesh of the set; 'uv' stays the first layout, which the textures use"""
    for o in objs:
        if o.data.users > 1: o.data = o.data.copy()   # two copies of one chair stand in different light
        L = o.data.uv_layers
        while len(L) > 1: L.remove(L[-1])   # the light layout must come second in the file, whatever a downloaded model brought
        if not L: L.new(name='uv')
        L[0].name = 'uv'; L.active = L.new(name='lm')
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.002, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')


def _one(scene, objs):
    """the whole set as one temporary thing, for the bake only: part by part, Cycles loads the room again for every part (N parts cost N x N)"""
    dup = []
    for o in objs:
        q = o.copy(); q.data = o.data.copy(); scene.collection.objects.link(q); q.parent = None; q.matrix_world = o.matrix_world.copy(); dup.append(q); o.hide_render = True; o.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in dup]; bpy.context.view_layer.objects.active = dup[0]; bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active; j.data.uv_layers.active = j.data.uv_layers['lm']; return j


def _denoise(path):
    """a few samples a texel leave grain: Blender's compositor cleans the picture in seconds"""
    sc = bpy.data.scenes.new('dn'); sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); img = bpy.data.images.load(path)
    a = nt.nodes.new('CompositorNodeImage'); a.image = img; d = nt.nodes.new('CompositorNodeDenoise'); d.prefilter = 'NONE'; c = nt.nodes.new('CompositorNodeComposite'); nt.links.new(a.outputs[0], d.inputs['Image']); nt.links.new(d.outputs[0], c.inputs[0])
    sc.render.resolution_x, sc.render.resolution_y = img.size; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'HDR'; sc.render.filepath = path
    o = bpy.data.objects.new('dn', bpy.data.cameras.new('dn')); sc.collection.objects.link(o); sc.camera = o; bpy.ops.render.render(write_still=True, scene=sc.name)
    bpy.data.objects.remove(o); bpy.data.images.remove(img); bpy.data.scenes.remove(sc)


def _bake(img, passes):
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=passes, use_clear=True)
    px = [0.0] * len(img.pixels); img.pixels.foreach_get(px); return px


def lightmap(scene, source, path, px=2048, samples=32, front=None):
    """scene: the export copy holding only the set's meshes. source: the scene with its lamps and sky. front = (width, height) of a room: the wall the builder left out for the camera stands there while the light is traced,
    or the sky floods in and no corner is ever dark. Writes a linear .hdr of the light (irradiance / pi)"""
    import numpy as np
    t = time.time(); win = bpy.context.window; was = win.scene; win.scene = scene
    lamps = [o for o in source.objects if o.type == 'LIGHT' and not o.hide_render]; [scene.collection.objects.link(o) for o in lamps if o.name not in scene.collection.objects]; scene.world = source.world; _cycles(scene, samples)
    solid = [o for o in scene.collection.objects if o.type == 'MESH' and len(o.data.polygons)]; objs = [o for o in solid if takes_picture(o)]; _unwrap(objs)   # the rest still stands in the room while it is lit
    img = bpy.data.images.new('lm', px, px, alpha=False, float_buffer=True); added = []
    for m in {m for o in objs for m in o.data.materials if m and m.use_nodes}:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n; added.append((m, n))
    for o in objs:
        if not o.data.materials or any(m is None for m in o.data.materials): raise RuntimeError(f'{o.name}: a set part without a material cannot hold light')
    key = _key(lamps)
    if key: key.hide_render = True
    joined = _one(scene, objs); wall = None
    if front:
        w, h = front; me = bpy.data.meshes.new('front'); me.from_pydata([(-w / 2 - .2, -3.0, 0), (w / 2 + .2, -3.0, 0), (w / 2 + .2, -3.0, h), (-w / 2 - .2, -3.0, h)], [], [(0, 1, 2, 3)]); mt = bpy.data.materials.new('front'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .3, .24, 1); me.materials.append(mt); wall = bpy.data.objects.new('front', me); scene.collection.objects.link(wall)
    a = np.asarray(_bake(img, {'DIRECT', 'INDIRECT'}), 'f4')
    if key:   # the key light's bounce only
        key.hide_render = False; rest = [o for o in lamps if o is not key]; [setattr(o, 'hide_render', True) for o in rest]; world, scene.world = scene.world, None
        a = a + np.asarray(_bake(img, {'INDIRECT'}), 'f4'); scene.world = world; [setattr(o, 'hide_render', False) for o in rest]
    a[3::4] = 1.0; img.pixels.foreach_set(a); img.filepath_raw = path; img.file_format = 'HDR'; img.save(); _denoise(path)
    if wall: bpy.data.objects.remove(wall)
    for m, n in added: m.node_tree.nodes.remove(n)
    bpy.data.objects.remove(joined)
    for o in objs: o.hide_render = False; o.hide_set(False); o.data.uv_layers.active = o.data.uv_layers[0]
    [scene.collection.objects.unlink(o) for o in lamps]; bpy.data.images.remove(img); win.scene = was
    print(f'LIGHTMAP {path} {len(objs)} parts {px}px {time.time() - t:.0f} s', flush=True)
