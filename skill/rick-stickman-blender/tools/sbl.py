"""sbl: a small Blender (bpy 4.2) library for the stickman-in-a-3D-world look, used by every scene script in ../scenes.
Layers it builds (see ../references/LAYERS.md): sky + sun + air (mist/haze), terrain, flora with wind (geometry-nodes grass, swaying trees), set props (glTF from the kit),
characters (procedural stickman, inverted-hull ink outline, keyframed every frame), floating air specks, camera with real depth of field, and a compositor stack.
Nothing here needs a display: `blender -b -P scene.py` or `import bpy` in a venv. Units: metres, +Y away from the camera, +Z up, characters face -Y.
"""
import bpy, bmesh, math, os, json, random, addon_utils
from mathutils import Vector, Matrix, Euler, Quaternion

TAU = math.tau


def hexlin(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)


# ------------------------------------------------------------------ scene, render, colour management
def reset(fps=30, frames=300, res=(720, 1280)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = fps; sc.frame_start = 1; sc.frame_end = frames
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
    for a in ('io_scene_gltf2',):
        try: addon_utils.enable(a)
        except Exception: pass
    return sc


def render_settings(sc, samples=64, gpu=False, motion_blur=True, denoise=True, max_bounces=6):
    sc.render.engine = 'CYCLES'; cy = sc.cycles
    cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
    cy.use_denoising = denoise
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.max_bounces = max_bounces; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 4; cy.transparent_max_bounces = 16
    cy.volume_bounces = 1; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 8
    sc.render.use_motion_blur = motion_blur
    if motion_blur: sc.render.motion_blur_shutter = 0.4
    cy.device = 'CPU'
    if gpu:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = kind; prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == kind]
                if devs:
                    for d in prefs.devices: d.use = d.type == kind
                    cy.device = 'GPU'; print('cycles device', kind, [d.name for d in devs]); break
            except Exception as e: print('device', kind, e)
    # colour: AgX with a punchy look keeps saturated cartoon colours from clipping to white
    vs = sc.view_settings; vs.view_transform = 'AgX'
    try: vs.look = 'AgX - Punchy'
    except Exception: pass
    vs.exposure = 0.0; sc.display_settings.display_device = 'sRGB'


# ------------------------------------------------------------------ materials
def principled(name, color, rough=0.7, metal=0.0, emit=None, emit_strength=0.0, spec=0.35, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexlin(color) if isinstance(color, str) else color
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs: b.inputs[k].default_value = spec; break
    if emit:
        b.inputs['Emission Color'].default_value = hexlin(emit) if isinstance(emit, str) else emit; b.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m


def flat_ink(name='ink', color='#160c0e'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = hexlin(color); e.inputs['Strength'].default_value = 1.0
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m


def outline_material(name='outline', color='#160c0e'):
    """inverted-hull ink: the shell is drawn only where its (flipped) normal faces the camera, i.e. beyond the silhouette; the near side is transparent"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs['Color'].default_value = hexlin(color)
    nt.links.new(g.outputs['Backfacing'], mix.inputs['Fac']); nt.links.new(e.outputs[0], mix.inputs[1]); nt.links.new(t.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs[0])
    return m


_OUTLINE = {}


def ink(obj, thickness=0.009, color='#160c0e'):
    """add the outline shell as a child object that shares the mesh (follows every transform)"""
    if 'o' not in _OUTLINE: _OUTLINE['o'] = outline_material()
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.normal_update()
    for v in bm.verts: v.co += v.normal * thickness          # push every vertex out along its normal
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])             # flipped: only the far side of the shell faces the camera, so only the rim beyond the silhouette is drawn
    me = bpy.data.meshes.new(obj.name + '_inkmesh'); bm.to_mesh(me); bm.free(); me.materials.append(_OUTLINE['o'])
    sh = bpy.data.objects.new(obj.name + '_ink', me); bpy.context.scene.collection.objects.link(sh)
    sh.parent = obj; sh.matrix_parent_inverse = Matrix.Identity(4)
    sh.visible_shadow = False
    return sh


# ------------------------------------------------------------------ primitives
def collection(name, parent=None):
    c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c


def link(obj, col=None):
    (col or bpy.context.scene.collection).objects.link(obj); return obj


def mesh_obj(name, verts, faces, mat=None, col=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); link(o, col)
    if mat: o.data.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def sphere(name, r=(0.1, 0.1, 0.1), loc=(0, 0, 0), mat=None, col=None, seg=32, rings=16):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; link(o, col)
    for p in me.polygons: p.use_smooth = True
    if mat: o.data.materials.append(mat)
    return o


def cylinder(name, r=0.05, h=1.0, loc=(0, 0, 0), mat=None, col=None, seg=24, r2=None, cap=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; link(o, col)
    for p in me.polygons: p.use_smooth = True
    if mat: o.data.materials.append(mat)
    return o


def box(name, size=(1, 1, 1), loc=(0, 0, 0), mat=None, col=None, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; link(o, col)
    if bevel:
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 3
    if mat: o.data.materials.append(mat)
    return o


def plane(name, size=(10, 10), loc=(0, 0, 0), mat=None, col=None, subdiv=0):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=max(1, subdiv), y_segments=max(1, subdiv), size=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * 2 * size[0], v.co.y * 2 * size[1], 0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; link(o, col)
    if mat: o.data.materials.append(mat)
    return o


def text(name, s, loc, size=0.1, color='#1a1a1a', font=None, extrude=0.004, rot=(math.pi / 2, 0, 0), col=None, align='CENTER'):
    c = bpy.data.curves.new(name, 'FONT'); c.body = s; c.size = size; c.extrude = extrude; c.align_x = align; c.align_y = 'CENTER'
    if font and os.path.exists(font): c.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new(name, c); o.location = loc; o.rotation_euler = rot; link(o, col)
    o.data.materials.append(principled(name + '_m', color, rough=0.6)); return o


def import_glb(path, name, loc=(0, 0, 0), scale=1.0, rot_z=0.0, col=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); link(root, col)
    for o in new:
        if o.parent is None or o.parent in new:
            pass
        bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None
        for c in list(o.users_collection): c.objects.unlink(o)
        (col or bpy.context.scene.collection).objects.link(o)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc; root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rot_z)
    return root


# ------------------------------------------------------------------ sky, sun, air
def sky_and_sun(sc, sun_az_deg=35, sun_el_deg=32, sun_strength=4.2, sun_color='#fff1d6', sky_strength=0.9, haze_color='#bcd4ee', haze_start=6.0, haze_depth=70.0):
    """Nishita sky for the ambient light + a separate Sun lamp for shadows (soft: angle 1.2 deg); mist pass settings for the air in the compositor"""
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; sk.sun_elevation = math.radians(sun_el_deg); sk.sun_rotation = math.radians(180 - sun_az_deg)
    sk.sun_disc = False; sk.air_density = 1.3; sk.dust_density = 1.8; sk.ozone_density = 1.0
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = sky_strength
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(sk.outputs[0], bg.inputs['Color']); nt.links.new(bg.outputs[0], out.inputs[0])
    az, el = math.radians(sun_az_deg), math.radians(sun_el_deg)
    S = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))   # direction to the sun
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = sun_strength; ld.angle = math.radians(1.2); ld.color = hexlin(sun_color)[:3]
    so = bpy.data.objects.new('sun', ld); link(so); so.rotation_euler = (-S).to_track_quat('-Z', 'Y').to_euler()
    w.mist_settings.use_mist = True; w.mist_settings.start = haze_start; w.mist_settings.depth = haze_depth; w.mist_settings.falloff = 'QUADRATIC'
    sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True
    return so, S


# ------------------------------------------------------------------ flora with wind
def blade_mesh(name='blade', h=0.34, w=0.011):
    verts = [(-w, 0, 0), (w, 0, 0), (-w * 0.7, 0, h * 0.5), (w * 0.7, 0, h * 0.5), (0, 0, h)]
    o = mesh_obj(name, verts, [(0, 1, 3, 2), (2, 3, 4)], smooth=False)
    m = bpy.data.materials.new('grass'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.6
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); oi = nt.nodes.new('ShaderNodeObjectInfo'); mx = nt.nodes.new('ShaderNodeMix')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].color = hexlin('#6f7a2e'); cr.color_ramp.elements[1].color = hexlin('#c4b24c')
    mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.inputs[0].default_value = 0.0
    nt.links.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hexlin('#d4b85a')
    f = nt.nodes.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; f.inputs[1].default_value = 0.35; nt.links.new(oi.outputs['Random'], f.inputs[0]); nt.links.new(f.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    o.data.materials.append(m); return o


def grass_on(ground, blade, density=300.0, wind=0.55, wind_speed=0.9, seed=3):
    """geometry-nodes grass: blades scattered on `ground`, each tilted by a noise field that travels with time (the wind), plus a random spin and size"""
    ng = bpy.data.node_groups.new('Grass', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    ds = N.new('GeometryNodeDistributePointsOnFaces'); ds.distribute_method = 'RANDOM'; ds.inputs['Density'].default_value = density; ds.inputs['Seed'].default_value = seed
    oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = blade; oi.transform_space = 'ORIGINAL'
    try: oi.inputs['As Instance'].default_value = True
    except Exception: pass
    ins = N.new('GeometryNodeInstanceOnPoints'); pos = N.new('GeometryNodeInputPosition'); tm = N.new('GeometryNodeInputSceneTime')
    sc_t = N.new('ShaderNodeMath'); sc_t.operation = 'MULTIPLY'; sc_t.inputs[1].default_value = wind_speed; L.new(tm.outputs['Seconds'], sc_t.inputs[0])
    nx = N.new('ShaderNodeTexNoise'); nx.noise_dimensions = '4D'; nx.inputs['Scale'].default_value = 0.35; nx.inputs['Detail'].default_value = 1.0
    ny = N.new('ShaderNodeTexNoise'); ny.noise_dimensions = '4D'; ny.inputs['Scale'].default_value = 0.35; ny.inputs['Detail'].default_value = 1.0
    off = N.new('ShaderNodeVectorMath'); off.operation = 'ADD'; off.inputs[1].default_value = (7.3, 2.1, 5.9)
    L.new(pos.outputs[0], nx.inputs['Vector']); L.new(sc_t.outputs[0], nx.inputs['W']); L.new(pos.outputs[0], off.inputs[0]); L.new(off.outputs[0], ny.inputs['Vector']); L.new(sc_t.outputs[0], ny.inputs['W'])
    def centred(src):
        m = N.new('ShaderNodeMath'); m.operation = 'SUBTRACT'; m.inputs[1].default_value = 0.5; L.new(src, m.inputs[0])
        k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = wind * 2.0; L.new(m.outputs[0], k.inputs[0]); return k.outputs[0]
    cx = N.new('ShaderNodeCombineXYZ'); rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT'; rv.inputs['Min'].default_value = 0.0; rv.inputs['Max'].default_value = TAU
    L.new(centred(nx.outputs['Fac']), cx.inputs['X']); L.new(centred(ny.outputs['Fac']), cx.inputs['Y']); L.new(rv.outputs[1] if len(rv.outputs) > 1 else rv.outputs[0], cx.inputs['Z'])
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rs.inputs['Min'].default_value = 0.6; rs.inputs['Max'].default_value = 1.5; rs.inputs['Seed'].default_value = 5
    sv = N.new('ShaderNodeCombineXYZ')
    for s in ('X', 'Y', 'Z'): L.new(rs.outputs[1] if len(rs.outputs) > 1 else rs.outputs[0], sv.inputs[s])
    L.new(gi.outputs[0], ds.inputs['Mesh']); L.new(ds.outputs['Points'], ins.inputs['Points']); L.new(oi.outputs['Geometry'], ins.inputs['Instance'])
    L.new(cx.outputs[0], ins.inputs['Rotation']); L.new(sv.outputs[0], ins.inputs['Scale']); L.new(ins.outputs[0], go.inputs[0])
    md = ground.modifiers.new('grass', 'NODES'); md.node_group = ng
    return ng


def sway(obj, amp_deg=2.5, period=3.2, seed=0, axis=(0, 1)):
    """tree or plant sway: noise on two rotation channels, keyframed for the whole range so every render sees the same wind"""
    sc = bpy.context.scene; r = random.Random(seed); base = obj.rotation_euler.copy(); ph = [r.uniform(0, TAU) for _ in range(3)]
    for f in range(sc.frame_start, sc.frame_end + 1, 3):
        t = f / sc.render.fps; e = base.copy()
        for k, ax in enumerate(axis): e[ax] = base[ax] + math.radians(amp_deg) * (math.sin(TAU * t / period + ph[k]) + 0.5 * math.sin(TAU * t / (period * 0.37) + ph[k + 1]))
        obj.rotation_euler = e; obj.keyframe_insert('rotation_euler', frame=f)


def lollipop_tree(name, loc, h=2.6, crown=0.95, col=None, seed=0, leaf='#3f8f78'):
    r = random.Random(seed); root = bpy.data.objects.new(name, None); link(root, col); root.location = loc
    tr = cylinder(name + '_trunk', r=0.07, h=h * 0.55, loc=(0, 0, h * 0.275), mat=principled('bark', '#6b4a2e', rough=0.9), col=col); tr.parent = root
    cr = sphere(name + '_crown', r=(crown, crown * r.uniform(0.85, 1.0), crown * r.uniform(0.9, 1.15)), loc=(0, 0, h * 0.55 + crown * 0.7), mat=principled('leaf', leaf, rough=0.8), col=col); cr.parent = root
    for i in range(3):   # a few lumps so the crown is not a ball
        lump = sphere(f'{name}_l{i}', r=(crown * 0.6,) * 3, loc=(r.uniform(-0.6, 0.6) * crown, r.uniform(-0.5, 0.5) * crown, h * 0.55 + crown * r.uniform(0.5, 1.2)), mat=cr.active_material, col=col); lump.parent = root
    sway(root, amp_deg=1.6, period=r.uniform(3.0, 4.4), seed=seed)
    return root


def air_specks(sc, region=((-6, 6), (0, 9), (0.2, 3.2)), count=260, size=0.012, strength=18.0, wind=(0.25, 0.1, 0.04), seed=1):
    """pollen / dust drifting in the sun: tiny emissive spheres on a particle system with a wind force; they catch the light and are depth-blurred"""
    (x0, x1), (y0, y1), (z0, z1) = region
    em = box('speck_emitter', size=(x1 - x0, y1 - y0, z1 - z0), loc=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); em.hide_render = True
    sp = sphere('speck', r=(size,) * 3, seg=8, rings=6, mat=principled('speck', '#fff4d0', rough=1, emit='#fff4d0', emit_strength=strength)); sp.hide_render = True
    ps = em.modifiers.new('specks', 'PARTICLE_SYSTEM').particle_system; s = ps.settings
    s.count = count; s.frame_start = sc.frame_start - 120; s.frame_end = sc.frame_end; s.lifetime = 9999; s.emit_from = 'VOLUME'; s.render_type = 'OBJECT'; s.instance_object = sp
    s.particle_size = 1.0; s.size_random = 0.6; s.normal_factor = 0.0; s.physics_type = 'NEWTON'; s.effector_weights.gravity = 0.0; s.brownian_factor = 0.06; s.damping = 0.4
    s.use_modifier_stack = False; ps.seed = seed
    bpy.ops.object.effector_add(type='WIND', location=(0, -4, 1.5), rotation=(math.pi / 2, 0, math.atan2(-wind[0], wind[1])))
    ob = bpy.context.active_object; ob.name = 'wind'; ob.field.strength = 1.6; ob.field.noise = 0.6; ob.field.seed = 4
    return em


# ------------------------------------------------------------------ camera with depth of field
def make_camera(name, loc, target, focal=35, fstop=8.0, focus=None, sc=None):
    sc = sc or bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = focal; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.9; cd.clip_end = 400
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd); link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length
    return co


def aim(cam_obj, loc, target, frame, roll=0.0):
    cam_obj.location = loc; q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y'); e = q.to_euler(); e.rotate_axis('Z', 0); cam_obj.rotation_euler = e
    if roll: cam_obj.rotation_euler.rotate(Euler((0, 0, 0))) ; cam_obj.rotation_euler = (e.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
    cam_obj.keyframe_insert('location', frame=frame); cam_obj.keyframe_insert('rotation_euler', frame=frame)


def key_focus(cam_obj, dist, frame):
    cam_obj.data.dof.focus_distance = dist; cam_obj.data.dof.keyframe_insert('focus_distance', frame=frame)


def ease_all(obj, interp='BEZIER'):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = interp


def cut_to(sc, cam_obj, frame, name=None):
    m = sc.timeline_markers.new(name or cam_obj.name, frame=frame); m.camera = cam_obj


# ------------------------------------------------------------------ compositor: depth haze, colour grade, sun glow
def compositor(sc, haze='#bcd4ee', haze_amount=0.62, lift=(0.985, 0.99, 1.03), gain=(1.04, 1.0, 0.95), sat=1.12, glare=True):
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    rl = N.new('CompositorNodeRLayers'); comp = N.new('CompositorNodeComposite')
    hz = N.new('CompositorNodeRGB'); hz.outputs[0].default_value = hexlin(haze)
    ms = N.new('CompositorNodeMath'); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = haze_amount; ms.use_clamp = True
    L.new(rl.outputs['Mist'], ms.inputs[0])
    mx = N.new('CompositorNodeMixRGB'); mx.blend_type = 'MIX'; L.new(ms.outputs[0], mx.inputs[0]); L.new(rl.outputs['Image'], mx.inputs[1]); L.new(hz.outputs[0], mx.inputs[2])
    last = mx.outputs[0]
    if glare:
        gl = N.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.threshold = 1.4; gl.size = 7; gl.mix = -0.7
        L.new(last, gl.inputs[0]); last = gl.outputs[0]
    cb = N.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'; cb.lift = lift; cb.gain = gain
    L.new(last, cb.inputs[1]); last = cb.outputs[0]
    hs = N.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = sat; L.new(last, hs.inputs['Image']); last = hs.outputs[0]
    L.new(last, comp.inputs['Image'])
    return nt


# ------------------------------------------------------------------ stickman
# canonical proportions: shared/character-specs/goldman.json (kit units). Falls back to these numbers when the file is missing.
CANON = {'head_r': (0.258, 0.245, 0.252), 'hip_h': 0.395, 'torso_h': 0.49, 'torso_r': (0.135, 0.1, 0.245), 'sh_x': 0.135, 'sh_z': 0.375, 'hip_x': 0.06, 'ua': 0.215, 'fa': 0.2, 'ul': 0.2, 'fl': 0.195, 'limb_r': 0.021, 'hand_r': 0.05, 'foot_r': (0.062, 0.1, 0.036)}
def load_canon(path=None):
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'shared', 'character-specs', 'goldman.json')
    try:
        CANON.update({k: (tuple(v) if isinstance(v, list) else v) for k, v in json.load(open(path)).items() if k in CANON})
    except OSError: pass
    return CANON
class Stick:
    """one stickman: head (a bean), brimmed hat, round glasses, face marks, narrow body, noodle arms and legs, mitten hands. Every part is an object whose transform is keyframed
    each frame from a pose function, so nothing needs an armature. The head is about 38 % of the height; faces change on single frames."""
    def __init__(self, name, col, hat=True, glasses=True, body='#1d3557', apron='#e8d9b0', tie='#d62828', hat_color='#5a3320', hair='#1a0d0b', head_r=None, spec=None):
        sp = dict(CANON); sp.update(spec or {}); self.sp = sp; head_r = tuple(head_r or sp['head_r'])
        self.name = name; self.col = col; self.hr = head_r; hk = head_r[0] / 0.185   # head-local details (hat, face marks) were drawn for a 0.185 head: scale them with it
        skin = principled(name + '_skin', '#f6efe4', rough=0.85, emit='#fbf7ef', emit_strength=0.8, spec=0.05)
        blk = flat_ink(name + '_ink')
        self.head = sphere(name + '_head', r=head_r, mat=skin, col=col); self.parts = {'head': self.head}
        ink(self.head, 0.010)
        hh = 0.5 if hat else 1.0   # a hat covers the hair: keep it inside the head (kit Goldman shows a bare white head under the fedora)
        self.hair = sphere(name + '_hair', r=(head_r[0] * 1.02 * hh, head_r[1] * 0.93 * hh, head_r[2] * 0.86 * hh), loc=(0, head_r[1] * 0.14, head_r[2] * 0.16), mat=principled(name + '_hair', hair, rough=0.8), col=col); self.hair.parent = self.head
        if hat:
            crown = cylinder(name + '_crown', r=0.115 * hk, r2=0.1 * hk, h=0.1 * hk, loc=(0, 0.005 * hk, head_r[2] * 0.95 + 0.035 * hk), mat=principled(name + '_hat', hat_color, rough=0.7), col=col)
            brim = cylinder(name + '_brim', r=0.205 * hk, h=0.012 * hk, loc=(0, -0.012 * hk, head_r[2] * 0.95 - 0.008 * hk), mat=crown.active_material, col=col)
            band = cylinder(name + '_band', r=0.118 * hk, r2=0.115 * hk, h=0.022 * hk, loc=(0, 0.005 * hk, head_r[2] * 0.95), mat=principled(name + '_band', '#1b1210', rough=0.6), col=col)
            for p in (crown, brim, band): p.parent = self.head; ink(p, 0.007)
        self.faces = {}
        self._face_marks(blk, glasses)
        self.torso = sphere(name + '_torso', r=sp['torso_r'], mat=principled(name + '_jacket', body, rough=0.7, spec=0.2), col=col); ink(self.torso, 0.009)
        tr = sp['torso_r']; self.apron = sphere(name + '_apron', r=(tr[0] * 0.8, 0.02, tr[2] * 0.8), loc=(0, -tr[1] * 0.96, -tr[2] * 0.16), mat=principled(name + '_apron', apron, rough=0.8), col=col); self.apron.parent = self.torso
        self.tie = cylinder(name + '_tie', r=0.014, r2=0.03, h=0.12, loc=(0, -tr[1] * 1.0, tr[2] * 0.62), mat=principled(name + '_tie', tie, rough=0.5), col=col); self.tie.parent = self.torso; self.tie.rotation_euler = (math.radians(180), 0, 0)
        ink_m = flat_ink(name + '_limb')
        self.limb = {k: cylinder(f'{name}_{k}', r=sp['limb_r'], h=1.0, mat=ink_m, col=col, seg=10) for k in ('uaL', 'faL', 'uaR', 'faR', 'ulL', 'flL', 'ulR', 'flR')}
        self.hand = {k: sphere(f'{name}_h{k}', r=(sp['hand_r'],) * 3, mat=ink_m, col=col, seg=14, rings=8) for k in 'LR'}
        self.foot = {k: sphere(f'{name}_f{k}', r=sp['foot_r'], mat=ink_m, col=col, seg=14, rings=8) for k in 'LR'}
        self.L = {'ua': sp['ua'], 'fa': sp['fa'], 'ul': sp['ul'], 'fl': sp['fl']}
        self.height_torso = sp['torso_h']

    # 12 expressions + blink variants. Everything is a flat mark on the head ellipsoid; one expression is visible per frame (show_face).
    # eye kinds: ring (white ring + pupil), half (flat top, tired or angry), arc_up (happy ^), arc_down (tired), line (closed), dot.
    # mouth kinds: smile, frown, flat, smirk, o, grin, wavy. brow = (height, tilt, asym): tilt > 0 raises the inner end (sad, worried), tilt < 0 lowers it (angry).
    EXPR = {
        'neutral':   dict(eye='ring', er=1.0, brow=(0.0, 0.0, 0.0), mouth='flat', mw=0.7, mc=0.0),
        'happy':     dict(eye='ring', er=1.0, brow=(0.2, 0.0, 0.0), mouth='smile', mw=1.0, mc=0.5),
        'sad':       dict(eye='ring', er=0.95, brow=(0.0, 0.9, 0.0), mouth='frown', mw=0.8, mc=0.5, pupil=(0, -0.25)),
        'angry':     dict(eye='half', er=1.0, brow=(-0.1, -1.0, 0.0), mouth='frown', mw=0.9, mc=0.25),
        'confused':  dict(eye='ring', er=1.0, brow=(0.2, 0.0, 0.8), mouth='wavy', mw=0.7, mc=0.35, pupil=(0.3, 0.1)),
        'surprised': dict(eye='ring', er=1.35, brow=(0.9, 0.0, 0.0), mouth='o', mw=0.55, mc=1.0, pupil=(0, 0), pr=0.55),
        'worried':   dict(eye='ring', er=1.05, brow=(0.3, 1.2, 0.0), mouth='wavy', mw=0.8, mc=0.5),
        'excited':   dict(eye='ring', er=1.3, brow=(0.7, 0.0, 0.0), mouth='grin', mw=1.2, mc=1.0),
        'fearful':   dict(eye='ring', er=1.4, brow=(0.8, 1.0, 0.0), mouth='o', mw=0.7, mc=1.0, pupil=(0, 0), pr=0.4),
        'thinking':  dict(eye='half', er=1.0, brow=(0.2, 0.0, 0.7), mouth='flat', mw=0.6, mc=0.0, pupil=(0.4, 0.35)),
        'tired':     dict(eye='arc_down', er=1.0, brow=(-0.15, 0.4, 0.0), mouth='frown', mw=0.55, mc=0.2),
        'disgusted': dict(eye='half', er=0.95, brow=(-0.1, -0.7, 0.0), mouth='wavy', mw=0.9, mc=0.6),
        'proud':     dict(eye='half', er=1.0, brow=(0.25, 0.0, 0.0), mouth='smirk', mw=0.9, mc=0.45),
        'smug':      dict(eye='half', er=1.0, brow=(0.15, -0.3, 0.3), mouth='smirk', mw=1.0, mc=0.6),
    }
    ALIAS = {'smirk': 'smug', 'grin': 'excited', 'wide': 'surprised', 'calm': 'neutral', 'none': 'neutral', 'smile': 'happy', 'cry': 'sad', 'shock': 'surprised', 'scared': 'fearful', 'think': 'thinking', 'bored': 'tired', 'doubt': 'confused', 'tense': 'worried', 'mad': 'angry', 'gross': 'disgusted'}

    def _face_marks(self, blk, glasses):
        hx, hy, hz = self.hr; hk = hx / 0.185
        def on_head(x, z, off=0.003):   # point on the front of the ellipsoid
            y = -hy * math.sqrt(max(0.0, 1 - (x / hx) ** 2 - (z / hz) ** 2)); return Vector((x, y - off, z))
        white = principled(self.name + '_eyewhite', '#ffffff', rough=0.6, emit='#ffffff', emit_strength=0.25, spec=0.1)
        def poly(name, pts2, mat=blk, off=0.003):
            vs = [on_head(x, z, off) for x, z in pts2]; o = mesh_obj(name, vs, [tuple(range(len(vs)))], mat=mat, smooth=False); o.parent = self.head; return o
        def stroke(name, pts, w, mat=blk, off=0.003):   # ribbon along a polyline
            L, R = [], []
            for i, (x, z) in enumerate(pts):
                x0, z0 = pts[max(0, i - 1)]; x1, z1 = pts[min(len(pts) - 1, i + 1)]; dx, dz = x1 - x0, z1 - z0; n = math.hypot(dx, dz) or 1.0; nx, nz = -dz / n, dx / n
                L.append((x + nx * w / 2, z + nz * w / 2)); R.append((x - nx * w / 2, z - nz * w / 2))
            vs = [on_head(x, z, off) for x, z in L + R[::-1]]; o = mesh_obj(name, vs, [tuple(range(len(vs)))], mat=mat, smooth=False); o.parent = self.head; return o
        def disc(name, cx, cz, r, mat=blk, n=18, off=0.003, sq=1.0):
            return poly(name, [(cx + r * math.cos(TAU * i / n), cz + r * sq * math.sin(TAU * i / n)) for i in range(n)], mat, off)
        sx = hx * 0.40; ez = hz * 0.12; R0 = 0.041 * hk   # eye ring radius at er = 1
        def eyes(e, nm, blink):
            out = []; k = e['er']; r = R0 * k; px, pz = (e.get('pupil') or (0, 0)); pr = r * e.get('pr', 0.42)
            for sg in (-1, 1):
                cx = sg * sx
                if blink or e['eye'] == 'line':
                    out.append(stroke(f'{nm}_e{sg}', [(cx - r, ez), (cx, ez - r * 0.12), (cx + r, ez)], 0.012 * hk)); continue
                if e['eye'] == 'ring':
                    out.append(disc(f'{nm}_eo{sg}', cx, ez, r * 1.18, blk, off=0.003)); out.append(disc(f'{nm}_ei{sg}', cx, ez, r * 0.9, white, off=0.0045))
                    out.append(disc(f'{nm}_ep{sg}', cx + px * r * 0.45, ez + pz * r * 0.45, pr, blk, n=12, off=0.006))
                elif e['eye'] == 'half':   # flat top: lid half down
                    top = ez + r * 0.1; pts = [(cx - r * 1.1, top), (cx + r * 1.1, top)] + [(cx + r * 1.1 * math.cos(math.pi * i / 10), top - r * 1.1 * math.sin(math.pi * i / 10)) for i in range(1, 10)][::-1][::-1]
                    outer = [(cx + r * 1.15 * math.cos(math.pi * i / 10), top - r * 1.0 * math.sin(math.pi * i / 10)) for i in range(0, 11)]
                    out.append(poly(f'{nm}_eo{sg}', outer, blk, 0.003)); inner = [(cx + r * 0.9 * math.cos(math.pi * i / 10), top - r * 0.12 - r * 0.72 * math.sin(math.pi * i / 10)) for i in range(0, 11)]
                    out.append(poly(f'{nm}_ei{sg}', inner, white, 0.0045)); out.append(disc(f'{nm}_ep{sg}', cx + px * r * 0.4, top - r * 0.38, pr * 0.9, blk, n=12, off=0.006))
                elif e['eye'] == 'arc_up':
                    out.append(stroke(f'{nm}_e{sg}', [(cx - r, ez - r * 0.3), (cx, ez + r * 0.45), (cx + r, ez - r * 0.3)], 0.016 * hk))
                elif e['eye'] == 'arc_down':
                    out.append(stroke(f'{nm}_e{sg}', [(cx - r, ez + r * 0.15), (cx, ez - r * 0.45), (cx + r, ez + r * 0.15)], 0.016 * hk))
                else: out.append(disc(f'{nm}_e{sg}', cx, ez, r * 0.4, blk))
            return out
        def brows(e, nm):
            h, t, asym = e['brow']; out = []; bz = min(hz * 0.62, ez + R0 * e['er'] * 1.45 + h * 0.022 * hk)
            for sg in (-1, 1):
                cx = sg * sx; w = 0.052 * hk; a = asym * (1 if sg > 0 else 0)   # asym lifts the right brow
                inner = bz + t * 0.026 * hk + a * 0.03 * hk; outer = bz - t * 0.022 * hk + a * 0.012 * hk
                out.append(stroke(f'{nm}_b{sg}', [(cx - sg * w, inner), (cx, (inner + outer) / 2 + 0.006 * hk), (cx + sg * w, outer)], 0.014 * hk))
            return out
        def mouth(e, nm):
            m = e['mouth']; mw = e['mw'] * 0.075 * hk; mz = -hz * 0.40; c = e['mc'] * 0.04 * hk; N = 12; xs = [(-1 + 2 * i / N) for i in range(N + 1)]
            if m == 'smile': return [stroke(f'{nm}_m', [(x * mw, mz + c * (x * x) - c * 0.5 + 0.012 * hk) for x in xs], 0.013 * hk)]
            if m == 'frown': return [stroke(f'{nm}_m', [(x * mw, mz - c * (x * x) + c * 0.5 - 0.02 * hk) for x in xs], 0.013 * hk)]
            if m == 'flat': return [stroke(f'{nm}_m', [(x * mw, mz) for x in xs], 0.013 * hk)]
            if m == 'smirk': return [stroke(f'{nm}_m', [(x * mw + 0.01 * hk, mz + (c * (max(0, x) ** 1.5) * 1.2 - c * 0.1)) for x in xs], 0.013 * hk)]
            if m == 'wavy': return [stroke(f'{nm}_m', [(x * mw, mz + c * 0.45 * math.sin(x * 3.6)) for x in xs], 0.013 * hk)]
            if m == 'o': return [disc(f'{nm}_m', 0, mz, mw * 0.55, blk, sq=1.2, n=16)]
            if m == 'grin':
                pts = [(x * mw, mz + 0.012 * hk) for x in xs] + [(x * mw * 0.78, mz - c * 1.3 * (1 - x * x) - 0.012 * hk) for x in xs[::-1]]
                return [poly(f'{nm}_m', pts, blk), poly(f'{nm}_mt', [(x * mw * 0.55, mz - c * 0.9 * (1 - x * x) * 0.9 - 0.014 * hk) for x in xs] + [(x * mw * 0.55, mz - c * 0.35 - 0.02 * hk) for x in xs[::-1]], principled(self.name + '_tongue', '#d9566b', rough=0.6), off=0.0045)]
            return []
        for k, e in self.EXPR.items():
            self.faces[k] = eyes(e, f'{self.name}_{k}', False) + brows(e, f'{self.name}_{k}') + mouth(e, f'{self.name}_{k}')
            self.faces[k + '_blink'] = eyes(e, f'{self.name}_{k}_bl', True) + brows(e, f'{self.name}_{k}_bl') + mouth(e, f'{self.name}_{k}_bl')
        if glasses:
            gm = flat_ink(self.name + '_glass')
            for sg in (-1, 1):
                bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=R0 * 1.72)
                me = bpy.data.meshes.new(f'{self.name}_gl{sg}'); bm.to_mesh(me); bm.free()
                o = bpy.data.objects.new(f'{self.name}_gl{sg}', me); link(o, self.col); o.parent = self.head
                o.location = on_head(sg * sx, ez, 0.016 * hk); o.rotation_euler = (math.pi / 2, 0, 0)
                wf = o.modifiers.new('wire', 'WIREFRAME'); wf.thickness = 0.007 * hk; wf.use_even_offset = True; wf.use_replace = True
                o.data.materials.append(gm)
            stroke(self.name + '_bridge', [(-sx + R0 * 1.72, ez), (sx - R0 * 1.72, ez)], 0.008 * hk, gm, 0.016 * hk)
        self.show_face('neutral', 1)

    def show_face(self, which, frame, blink=False):
        which = self.ALIAS.get(which, which); which = which if which in self.EXPR else 'neutral'; which = which + '_blink' if blink else which
        for k, objs in self.faces.items():
            for o in objs:
                o.hide_render = (k != which); o.keyframe_insert('hide_render', frame=frame)
                for fc in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []):
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

    # -- IK and placing
    @staticmethod
    def _two_bone(a, t, l1, l2, bend):
        d = t - a; dist = max(1e-4, min(d.length, l1 + l2 - 1e-4)); dirn = d.normalized(); x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, l1 * l1 - x * x))
        side = dirn.cross(bend); side = side.normalized() if side.length > 1e-5 else Vector((1, 0, 0))
        perp = side.cross(dirn).normalized(); return a + dirn * x + perp * h, a + dirn * dist

    @staticmethod
    def _seg(o, a, b, frame):
        d = b - a; L = max(1e-5, d.length); o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, L)
        o.keyframe_insert('location', frame=frame); o.keyframe_insert('rotation_quaternion', frame=frame); o.keyframe_insert('scale', frame=frame)

    def pose(self, frame, pos, yaw=0.0, lean=0.0, roll=0.0, head_roll=0.0, head_pitch=0.0, hand_l=None, hand_r=None, foot_l=None, foot_r=None, bob=0.0, squash=1.0):
        """place everything for one frame. pos = foot-centre on the ground (x, y, 0); hand_* are targets in WORLD space or None for a relaxed arm; lean tips the torso forward (rad)"""
        R = Matrix.Rotation(yaw, 3, 'Z'); SP = self.sp; hip = Vector(pos) + Vector((0, 0, SP['hip_h'] + bob))
        tq = R @ Matrix.Rotation(-lean, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')
        tc = hip + tq @ Vector((0, 0, SP['torso_h'] / 2 * squash)); self.torso.location = tc; self.torso.rotation_euler = tq.to_euler(); self.torso.scale = (1, 1, squash)
        self.torso.keyframe_insert('location', frame=frame); self.torso.keyframe_insert('rotation_euler', frame=frame); self.torso.keyframe_insert('scale', frame=frame)
        top = hip + tq @ Vector((0, 0, SP['torso_h'] * squash)); hq = tq @ Matrix.Rotation(head_roll, 3, 'Y') @ Matrix.Rotation(head_pitch, 3, 'X')
        self.head.location = top + hq @ Vector((0, 0, self.hr[2] * 0.93)); self.head.rotation_euler = hq.to_euler(); self.head.keyframe_insert('location', frame=frame); self.head.keyframe_insert('rotation_euler', frame=frame)
        out = {}
        for s, sg in (('L', 1), ('R', -1)):
            sh = hip + tq @ Vector((sg * SP['sh_x'], 0, SP['sh_z'] * squash)); tgt = hand_l if s == 'L' else hand_r
            if tgt is None: tgt = sh + R @ Vector((sg * 0.07, -0.02, -(SP['ua'] + SP['fa']) * 0.9))
            tgt = Vector(tgt); el, hd = self._two_bone(sh, tgt, self.L['ua'], self.L['fa'], R @ Vector((sg * 0.3, 0.9, 0.2)))
            self._seg(self.limb['ua' + s], sh, el, frame); self._seg(self.limb['fa' + s], el, hd, frame); self.hand[s].location = hd; self.hand[s].keyframe_insert('location', frame=frame); out['hand' + s] = hd
            hp = hip + R @ Vector((sg * SP['hip_x'], 0, -0.01)); ft = foot_l if s == 'L' else foot_r
            ft = Vector(ft) if ft is not None else Vector(pos) + R @ Vector((sg * (SP['hip_x'] + 0.025), 0.0, 0.036)); kn, an = self._two_bone(hp, ft + Vector((0, 0, 0.0)), self.L['ul'], self.L['fl'], R @ Vector((0, -1, 0)))
            self._seg(self.limb['ul' + s], hp, kn, frame); self._seg(self.limb['fl' + s], kn, an, frame)
            self.foot[s].location = an + R @ Vector((0, -SP['foot_r'][1] * 0.45, 0.0)); self.foot[s].rotation_euler = (0, 0, yaw); self.foot[s].keyframe_insert('location', frame=frame); self.foot[s].keyframe_insert('rotation_euler', frame=frame)
        return out
