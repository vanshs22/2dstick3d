"""export_shots: a staged film written for the three.js film renderer (skill/rick-stickman-3d/film3d). No Blender picture is used: bpy is the modelling library here. The one thing it renders is the empty sky, a small panorama that lights outdoor sets.
    <bpy python> scenes/export_shots.py film/<id> all|shot_001,shot_013 <out dir>
Per place: set_<place>.glb (what never changes) and sky_<place>.hdr. Per shot: <shot>.glb (machine states, held things, people). manifest.json has cameras, lamps, times. glTF cannot hold our node shaders, so each material gets a twin: the same CC0 texture tinted to the same colour, a normal map made from its height map, and box UVs in metres."""
import bpy, json, math, os, re, sys
import numpy as np
from PIL import Image
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H]
import scene_templates as st, lighting_rigs as lr
PX = 512


def _lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def _srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
GROUND = re.compile(r'sand|soil|grass|snow|gravel|cobble|rock|platform|paving|asphalt|field|alp|stone_top|counter|agar|table', re.I)   # seen from a low camera right in front of the lens: twice the pixels
def _open(im, px=PX): return Image.open(bpy.path.abspath(im.filepath)).convert('RGB').resize((px, px), Image.LANCZOS)


def twin(m, tmp, done={}):
    """(glTF-safe material, tile size in m or None). A material whose textures use its own UVs keeps those UVs"""
    if m.name in done: return done[m.name]
    t = bpy.data.materials.new('x_' + m.name); t.use_nodes = True; nt = t.node_tree; b = nt.nodes['Principled BSDF']; N = m.node_tree.nodes; size = None
    p = next((n for n in N if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None); ims = [n for n in N if n.bl_idname == 'ShaderNodeTexImage' and n.image]; box = [n for n in ims if n.projection == 'BOX']
    if p:
        for k in ('Base Color', 'Roughness', 'Metallic', 'Alpha', 'Emission Color', 'Emission Strength', 'Coat Weight'):
            if k in p.inputs: b.inputs[k].default_value = p.inputs[k].default_value
        if p.inputs['Base Color'].is_linked: b.inputs['Base Color'].default_value = st.sbl.hexlin(m['ml_color']) if m.get('ml_color') else next((n.outputs[0].default_value for n in N if n.bl_idname == 'ShaderNodeRGB'), (.5, .5, .5, 1))
    em = next((n for n in N if n.bl_idname == 'ShaderNodeEmission'), None)
    if em and not ims: b.inputs['Emission Color'].default_value = em.inputs['Color'].default_value; b.inputs['Emission Strength'].default_value = min(4, em.inputs['Strength'].default_value)
    def tex(im, sock, data=False):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; im.colorspace_settings.name = 'Non-Color' if data else im.colorspace_settings.name; nt.links.new(n.outputs[0], sock); return n
    if box:
        PX = 1024 if GROUND.search(m.name) else globals()['PX']; sc = next(n for n in N if n.bl_idname == 'ShaderNodeMapping').inputs['Scale'].default_value[0]; size = 1 / sc; key = lambda w: next((n.image for n in box if w in os.path.basename(n.image.filepath)), None)
        sat = next(n.inputs['Saturation'].default_value for n in N if n.bl_idname == 'ShaderNodeHueSaturation'); gain = np.array(next(n.inputs[1].default_value for n in N if n.bl_idname == 'ShaderNodeVectorMath' and n.operation == 'MULTIPLY'))
        a = _lin(np.asarray(_open(key('Diffuse'), PX)) / 255.0); g = a.mean(2, keepdims=True); a = (g + (a - g) * sat) * gain; f = os.path.join(tmp, t.name + '_c.jpg'); Image.fromarray((_srgb(a) * 255).astype('uint8')).save(f, quality=88); tex(bpy.data.images.load(f), b.inputs['Base Color'])
        rm = next((n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == 'MULTIPLY_ADD'), None)
        if rm and key('Rough'):   # the sheen varies across the surface as on the real thing (materials_lib._image_detail: half the picture plus a base)
            v = np.clip(np.asarray(_open(key('Rough'), PX).convert('L')) / 255.0 * .5 + rm.inputs[2].default_value, 0, 1); f = os.path.join(tmp, t.name + '_r.png'); Image.fromarray((v * 255).astype('uint8')).save(f); tex(bpy.data.images.load(f), b.inputs['Roughness'], True)
        bu = next((n for n in N if n.bl_idname == 'ShaderNodeBump' and n.inputs['Height'].is_linked), None)
        if bu and key('Displacement'):
            h = np.asarray(_open(key('Displacement'), PX).convert('L')) / 255.0 * bu.inputs['Distance'].default_value * .8 / (size / PX); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2
            n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); f = os.path.join(tmp, t.name + '_n.png'); Image.fromarray(((n * .5 + .5) * 255).astype('uint8')).save(f); nm = nt.nodes.new('ShaderNodeNormalMap'); tex(bpy.data.images.load(f), nm.inputs['Color'], True); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    elif ims and em and m.name.startswith('sky_'):   # a photograph that shines by itself: the sky behind a window
        tex(ims[0].image, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = min(4, em.inputs['Strength'].default_value); b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    elif ims:
        im = next((n for n in ims if n.image.colorspace_settings.name == 'sRGB'), ims[0]); n = tex(im.image, b.inputs['Base Color'])
        if any(l.from_node == im and l.from_socket.name == 'Alpha' for l in m.node_tree.links): nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
        if m.name.startswith('kc_'): t.name = f"card_{m.get('part', 'body')}_{m.name[3:]}"   # film3d lights them by kind: relief.py
    done[m.name] = (t, size); return done[m.name]


def box_uv(me, sizes, grain=(), seed=0):
    """UVs in tiles from object-space position, projected along each face's main axis. grain: per material, True for wood: the grain follows the length of the piece. seed: every piece is cut from another place of the board"""
    n = len(me.polygons)
    if not n: return
    co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', vi); no = np.empty(n * 3, 'f'); me.polygons.foreach_get('normal', no); ax = np.abs(no.reshape(-1, 3)).argmax(1)
    tot = np.empty(n, 'i'); me.polygons.foreach_get('loop_total', tot); mi = np.empty(n, 'i'); me.polygons.foreach_get('material_index', mi); ax = np.repeat(ax, tot); s = np.repeat(np.array([z or 0 for z in sizes] + [0])[np.minimum(mi, len(sizes))], tot); P = co[vi]
    uv = np.where((ax == 0)[:, None], P[:, [1, 2]], np.where((ax == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]])); keep = s == 0; ext = np.ptp(co, axis=0); lg = int(ext.argmax())
    if any(grain) and ext[lg] > 1.6 * np.sort(ext)[1]: turn = np.repeat(np.array(list(grain) + [False])[np.minimum(mi, len(grain))], tot) & (ax != lg) & np.where(ax == 0, lg == 1, np.where(ax == 1, lg == 0, lg == 0)); uv = np.where(turn[:, None], uv[:, ::-1], uv)   # in the picture the grain runs along v
    if any(grain): uv = uv + np.repeat(np.array(list(grain) + [False])[np.minimum(mi, len(grain))], tot)[:, None] * np.array([seed * .377 % 1, seed * .619 % 1]) * 3
    uv = uv / np.where(keep, 1, s)[:, None]; L = me.uv_layers.active or me.uv_layers.new(name='uv'); old = np.empty(len(me.loops) * 2, 'f'); L.data.foreach_get('uv', old); uv[keep] = old.reshape(-1, 2)[keep]; L.data.foreach_set('uv', uv.astype('f').ravel())


def thin(me, most=9000):
    """scanned plants and ropes carry far more triangles than a shot shows, and three.js draws every one of them for every sub-frame"""
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    if n <= most or any(m and m.name.startswith('card_') for m in me.materials): return
    import bmesh; o = bpy.data.objects.new('thin', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = most / n; dg = bpy.context.evaluated_depsgraph_get(); q = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); b = bmesh.new(); b.from_mesh(q); b.to_mesh(me); b.free(); bpy.data.objects.remove(o); bpy.data.meshes.remove(q)


def tidy(items, eyes):
    """what no real object has: faces turned inside out, curves made of flats, edges with no radius. items: [(mesh, world matrix)]. Edges are rounded only where a camera comes close"""
    import bmesh; tmp = bpy.data.scenes.new('tidy'); todo = []
    for me, mw in items:
        if not len(me.polygons) or len(me.polygons) > 9000 or any(m and m.name.startswith('card_') for m in me.materials): continue
        b = bmesh.new(); b.from_mesh(me); shut = all(e.is_manifold for e in b.edges); n = len(b.faces)
        if shut: bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me)
        b.free(); me.polygons.foreach_set('use_smooth', [True] * n); me.set_sharp_from_angle(angle=math.radians(46)); d = [abs(a - z) for a, z in zip(*[[f(v.co[i] for v in me.vertices) * abs(mw.to_scale()[i]) for i in range(3)] for f in (min, max)])]; near = min([(mw @ (sum((v.co for v in me.vertices), Vector()) / len(me.vertices)) - e).length - max(d) / 2 for e in eyes] or [99])
        if shut and len(me.vertices) <= 48 and near < 8 and min(d) > .008: o = bpy.data.objects.new('t', me); tmp.collection.objects.link(o); v = o.modifiers.new('b', 'BEVEL'); v.width = min(.007, .16 * min(d)) / max(1e-3, abs(mw.to_scale()[0])); v.segments = 2; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(47); v.harden_normals = True; todo.append((me, o))
    new = {}
    if todo:
        with bpy.context.temp_override(scene=tmp, view_layer=tmp.view_layers[0]): dg = bpy.context.evaluated_depsgraph_get(); dg.update(); new = {me: bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for me, o in todo}
    bpy.data.batch_remove([o for _, o in todo]); bpy.data.scenes.remove(tmp); return new


def write_glb(sc, path, tmp, keep, eyes=(), light=None, front=None):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); new = []; cache = {}; sizes = {}; at = {}; out = bpy.data.scenes.new('export')
    for i in dg.object_instances:
        o = i.object
        if not keep((i.parent if i.is_instance else o).original.name) or o.type != 'MESH' or o.hide_render or o.original.hide_render or not (i.show_self or i.is_instance): continue
        k = o.original.name if not i.is_instance else 'i_' + o.name
        if k not in cache:
            me = bpy.data.meshes.new_from_object(o, depsgraph=dg); tw = [twin(m, tmp) if m and m.node_tree else (m, None) for m in me.materials]
            for j, (t, _) in enumerate(tw): me.materials[j] = t
            cache[k] = me; sizes[k] = [z for _, z in tw]; at[k] = i.matrix_world.copy()
        new.append((k, cache[k], i.matrix_world.copy()))
    soft = tidy([(me, at[k]) for k, me in cache.items()], eyes)
    for n, (k, me) in enumerate(list(cache.items())):
        cache[k] = q = soft.get(me, me)
        if q is not me: bpy.data.meshes.remove(me)
        if any(sizes[k]): box_uv(q, sizes[k], [bool(m and '_wood_' in m.name) for m in q.materials], n)
        thin(q)
    new = [(k, cache[k], mw) for k, _, mw in new]
    for k, me, mw in new:
        if len(me.polygons): q = bpy.data.objects.new('x_' + k, me); q.matrix_world = mw; out.collection.objects.link(q)
    if light: import bake_sets; bake_sets.lightmap(out, sc, light, px=int(os.environ.get('LIGHTMAP_PX', 2048)), samples=int(os.environ.get('LIGHTMAP_SAMPLES', 32)), front=front)
    bpy.context.window.scene = out; bpy.ops.export_scene.gltf(filepath=path, use_active_scene=True, export_yup=True, export_apply=False, export_animations=False, export_image_format='AUTO')
    bpy.context.window.scene = sc; bpy.data.batch_remove(list(out.objects)); bpy.data.scenes.remove(out); bpy.data.batch_remove(list(cache.values())); return len(new)


def write_sky(sc, path):
    s = bpy.data.scenes.new('sky'); s.world = sc.world; s.render.engine = 'CYCLES'; s.cycles.samples = 4; s.cycles.device = 'CPU'; s.render.resolution_x, s.render.resolution_y = 1024, 512
    c = bpy.data.cameras.new('pano'); c.type = 'PANO'
    try: c.panorama_type = 'EQUIRECTANGULAR'
    except AttributeError: c.cycles.panorama_type = 'EQUIRECTANGULAR'
    o = bpy.data.objects.new('pano', c); o.rotation_euler = (math.pi / 2, 0, -math.pi / 2); o.location = (0, 0, 1.5); s.collection.objects.link(o); s.camera = o; s.render.image_settings.file_format = 'HDR'; s.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=s.name); bpy.data.objects.remove(o); bpy.data.scenes.remove(s)   # looks along +X so three.js needs no turn


def kit(p): return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]
def lamps(sc):
    L = []
    for o in sc.objects:
        if o.type != 'LIGHT' or o.hide_render: continue
        d = o.data; z = o.matrix_world.to_quaternion() @ Vector((0, 0, -1)); e = d.energy
        L.append(dict(type=d.type, pos=kit(o.matrix_world.translation), dir=kit(z), color=[round(c, 4) for c in d.color], intensity=round(e if d.type == 'SUN' else e / math.pi if d.type == 'AREA' else e / (4 * math.pi), 3), size=round(getattr(d, 'size', getattr(d, 'shadow_soft_size', 0)), 3)))
    return sorted(L, key=lambda l: -l['intensity'])


def moving(ctx, sh, s, out):
    """people and what they hold, frame by frame (studio/motion.py planned it, the kit drew it): every part anybody shows in the shot becomes one object, standing as it does nearest the still, and <shot>.move.bin says where it is on each frame.
    Rows of 12 floats [part][frame], three.js axes, relative to where the part stands in the file; NaN = not seen. Returns the header"""
    import kit_cast, props_held, cards_blender as cb
    from mathutils import Matrix
    T = (ctx.cast.tracks if ctx.cast else {}).get(s['id'], {}); C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); Ci = C.inverted(); names, rows, feet, hidden, HELD = [], [], {}, [], {}
    for cid, t in T.items():
        if cid not in ctx.cast.live: continue
        d = next(c for c in sh['chars'] if c['id'] == cid); live = ctx.cast.live[cid]; R0 = live[0].matrix_world.copy(); p0 = R0.translation.copy(); sc = R0.to_scale()[0]; b = kit_cast.bill_of(p0, s['camera']['loc']); held = d.get('held'); mid, n = t['mid'], len(t['e']); q0 = Vector((list(d['pos']) + [0])[:3] if any('pos' in m[1] for m in d.get('moves') or []) else t['pos'][mid]) + Vector((0, 0, t['dz'][mid]))   # a scripted walk says where, absolutely
        root = [Matrix.Translation(p0 + Vector(t['pos'][i]) + Vector((0, 0, t['dz'][i])) - q0) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Scale(sc, 4) @ Matrix.Rotation(math.radians(t['roll'][i]), 4, 'Y') for i in range(n)]
        F = [{k: root[i] @ cb.P @ m @ cb.PI for k, m in ctx.cast.frame(e).items()} for i, e in enumerate(t['e'])]; empty = [i for i, f in enumerate(F) if not f]; assert not empty, f'{s["id"]} {cid}: frames {empty[:5]} were not drawn: studio.py cast again'
        props = [o for o in live if o.get('held_by') == cid]; wants = {h['kind']: h for h in (held, d.get('held2')) if h}; G = {}
        for prop in props:
            held = wants[prop.name.split(f'KCP_{cid}_', 1)[1].split('.')[0]]; G_, mine = [], []
            for i, f in enumerate(F):
                hk = [k for k in f if k[0].startswith('hand')]; ix, M, front = props_held.grip([f[k].translation for k in hk], root[i].inverted(), b, {**held, 'deg': t['deg'][i]}, sc, t['dr'], t['H'][i] or None); G_.append(M); mine.append(props_held.close_over(f, hk, ix, front))
            if (held.get('pick') or held.get('drop')):   # not in the hand all shot: the fist closes only while it is
                G_ = props_held.handover(G_, held); away = lambda i: i < round((held.get('pick') or {}).get('t', 0) * (n - 1)) or bool(held.get('drop')) and i > round(held['drop']['t'] * (n - 1))
                F = [{k: m for k, m in f.items() if not (away(i) and k in mine[i])} for i, f in enumerate(F)]; prop.matrix_world = G_[mid]
            else:
                off = max(abs(x - y) for a, z in zip(G_[mid], prop.matrix_world) for x, y in zip(a, z)); off < .02 or print('WARN', s['id'], cid, f'the still holds its {held["kind"]} {off:.2f} away from where the track does')
            G[prop.name] = G_
        for o in [o for o in live[1:] if o.get('pk')]: live.remove(o); bpy.data.objects.remove(o, do_unlink=True)
        for j, k in enumerate(dict.fromkeys(k for f in F for k in f)):
            on = [i for i in range(n) if k in F[i]]; r = min(on, key=lambda i: abs(i - mid)); nm = f'KC_{cid}_s{j:03d}'; pk = k[0].lstrip('='); o = bpy.data.objects.new(nm, ctx.cast.mesh(pk)); bpy.context.scene.collection.objects.link(o); o.matrix_world = F[r][k]; o['pk'] = pk; live.append(o); inv = F[r][k].inverted(); names.append(nm); rows.append([F[i].get(k) and C @ F[i][k] @ inv @ Ci for i in range(n)]); r == mid or hidden.append(nm)
        for prop in props: T_ = G[prop.name]; prop.matrix_world = T_[mid]; inv = T_[mid].inverted(); names.append(prop.name); HELD[prop.name] = cid; rows.append([C @ M @ inv @ Ci for M in T_])
        feet[cid] = [[round(x, 4) for x in (*kit(root[i].translation - Vector((0, 0, t['dz'][i]))), t['dz'][i])] for i in range(n)]
    loose = []
    for a in sh.get('assets', []):   # things Jolt moves: they fall, break or fly (tools/physics.py)
        if not a.get('physics'): continue
        import physics
        n_ = len(rows[0]) if rows else int(round(s['duration'] * 30)) + 1
        for j, (o, Ms) in enumerate(physics.drive(getattr(ctx, 'shot_assets', {}).get(a['id'], []), n_, a['physics'], s['duration'])):
            o.name = f"KCP_{a['id']}{j:03d}_0"; name = o.name[:-2]; inv = o.matrix_world.inverted(); names.append(name); rows.append([C @ M @ inv @ Ci for M in Ms]); loose.append(name)
    bpy.context.view_layer.update()
    if rows: np.array([[[np.nan] * 12 if M is None else [M[a][c] for c in range(4) for a in range(3)] for M in r] for r in rows], 'f4').tofile(os.path.join(out, s['id'] + '.move.bin'))
    return dict(names=names, who=[n[3:].rsplit('_s', 1)[0] if n.startswith('KC_') else HELD.get(n) for n in names], touch=[c['id'] for c in sh['chars'] if any(not isinstance(v, dict) for v in (c.get('hands') or {}).values())], flat=[c['id'] for c in sh['chars'] if abs(c.get('roll') or 0) > 45], frames=len(rows[0]) if rows else 0, feet=feet, hidden=hidden, physics=loose) if rows else None


def states(sc, ctx, sh, s, out, tmp, eyes):
    """machines that change inside the shot: an asset's moves = [[at, opts, lasts, ease]], times as fractions of the shot, opts laid over the staged ones ({} = as staged). <shot>.s1.glb ... hold the asset once per row"""
    A = [a for a in sh.get('assets', []) if a.get('moves')]
    if not A: return {}
    assert len(A) == 1, f'{s["id"]}: one machine moves at a time'; a = A[0]; made = []
    for k, m in enumerate(a['moves'], 1):
        old = set(bpy.data.objects); nr = len(ctx.roots); [o.__setattr__('name', 'was_' + o.name) for o in ctx.shot_objs]
        for q in sh['assets']: st.put_any(ctx, {**q, 'opts': {**q.get('opts', {}), **(m[1] if q is a else {})}})
        new = [o for o in bpy.data.objects if o not in old]; nm = {o.name for o in new}; del ctx.roots[nr:]; bpy.context.view_layer.update(); write_glb(sc, os.path.join(out, f"{s['id']}.s{k}.glb"), tmp, lambda o: o in nm, eyes); bpy.data.batch_remove(new); [o.__setattr__('name', o.name[4:]) for o in ctx.shot_objs]
    return dict(states=dict(rows=[[m[0], m[2] if len(m) > 2 else 0, m[3] if len(m) > 3 else 'both'] for m in a['moves']]))


def free(sc, a, q):
    """nothing stands between the still's camera and this one, nor within .25 m in front of its glass"""
    dg = bpy.context.evaluated_depsgraph_get(); back = lambda p: Vector((p[0], -p[2], p[1])); A, Q = back(a['eye']), back(q['eye']); f = (back(q['aim']) - Q).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    def hit(o, d, L):
        while L > 0:
            ok, h, _, _, ob, _ = sc.ray_cast(dg, o, d, distance=L)
            if not ok: return False
            if not ob.hide_render: return True
            L -= (h - o).length + .002; o = h + d * .002
        return False
    v = Q - A; t = 12.45 / q['lens']
    return not hit(A, v.normalized(), v.length) and not any(hit(Q, (f + r * t * x * .5625 + u * t * y).normalized(), .25) for x in (-1, -.5, 0, .5, 1) for y in (-1, -.5, 0, .5, 1))


def in_sight(sc, eye, pos, size):
    """how much of a walker is not covered: of face, chest and hip, seen from eye. His own card does not count"""
    dg = bpy.context.evaluated_depsgraph_get(); O = Vector(eye); n = 0
    for z in (1.27, .8, .55):
        P = Vector((pos[0], pos[1], pos[2] + z * size / 1.2)); d = (P - O).normalized(); o, L = O, (P - O).length - .3; ok = True
        while L > 0 and ok:
            hit, h, _, _, ob, _ = sc.ray_cast(dg, o, d, distance=L)
            if not hit: break
            ok = ob.hide_render or ob.name.startswith('KC'); L -= (h - o).length + .002; o = h + d * .002
        n += ok
    return n / 3


def travel(sc, s, a):
    """a camera with several framings (studio/camera_path.py), creeping less where something is in the way. Returns the manifest fields"""
    sys.path.insert(0, os.path.join(H, '..', 'studio')); import camera_path as cp; q = s['camera']; K = s.get('camera_path') or ([dict(t=0, **{k: q[k] for k in ('loc', 'tgt', 'lens', 'focus')})] if s.get('movement') == 'none' and not s.get('camera_end') and not s.get('still') else None)   # one framing creeps like the others
    if not K: return {}
    if s.get('beat_intent'):
        rows = [[*kit(k['loc']), *kit(k['tgt']), k['lens'], k['focus']] for k in K]; cam = lambda r: dict(eye=r[:3], aim=r[3:6], lens=r[6], roll=0)
        return dict(a=cam(rows[0]), b=cam(rows[-1]), cam=rows, keys=[cam(rows[0]), cam(rows[-1])], ref=a['eye'], **({'legs': s['legs']} if s.get('legs') else {}))
    import motion; who = str(s.get('subject')).split('#')[0]; d = s['characters'].get(who); off = None
    if d and d.get('act') in motion.WALK and not d.get('seat'): off = [[a - b for a, b in zip(q['pos'][:2], d['pos'])] for q in motion.track(s, who, d, d.get('scale', s.get('char_scale', 1.0)))[0]]   # the camera walks with somebody who walks, a little behind
    K = [dict(k, go=k.get('on') in (None, who)) for k in K]   # a framing of a thing stays with the thing when the walker leaves
    best = None
    for c, go in ((None, .85), (.06, .8), (.04, .75), (.015, .6), (.006, .35), (0, .15), (.04, .35), (.04, 0)):
        R = cp.table(K, s['duration'], s.get('settle'), s.get('energy', 3), 1 if int(s['id'][-3:]) % 2 else -1, c)
        if off: R = [[r[0] + go * r[8] * o[0], r[1] + go * r[8] * o[1], r[2], r[3] + .94 * r[8] * o[0], r[4] + .94 * r[8] * o[1], *r[5:]] for r, o in zip(R, off + off[-1:] * len(R))]
        rows = [[*kit(r[:3]), *kit(r[3:6]), r[6], r[7]] for r in R]; cam = lambda r: dict(eye=r[:3], aim=r[3:6], lens=r[6], roll=0)
        bad = [i for i in range(0, len(rows), 6) if not free(sc, cam(rows[max(0, i - 6)]), cam(rows[i])) or off and R[i][8] > .5 and in_sight(sc, R[i][:3], [d['pos'][0] + (o := off[min(i, len(off) - 1)])[0], d['pos'][1] + o[1], (list(d['pos']) + [0])[2]], d.get('scale', s.get('char_scale', 1.0))) < .9]   # a walker stays in sight all the way
        if best is None or len(bad) < len(best[0]): best = (bad, R, rows)
        if not bad: break
    bad, R, rows = best
    if bad: print('WARN', s['id'], f'the camera path runs into something, or loses who walks, at {bad[0] / 30:.1f} s', flush=True)
    return dict(a=cam(rows[0]), b=cam(rows[-1]), cam=rows, keys=[cam(rows[min(len(rows) - 1, round(k['t'] * 30))]) for k in K], ref=a['eye'])


def shown(f, s):
    """a glint on "hit" sits on the thing somebody holds up, not on his face"""
    H = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('KCP_')] if f['kind'] == 'glint' and f.get('on') == 'hit' else []
    if not H: return f['pos']
    P = [H[0].matrix_world @ Vector(q) for q in H[0].bound_box]; return [sum(p[i] for p in P) / 8 for i in (0, 1)] + [max(p[2] for p in P) * .7 + min(p[2] for p in P) * .3]


def drift(sc, s, a, b):
    """a camera nobody moves still lives: 6 % closer each second and a slow arc of 2.5 % to one side, half before the still and half after, at most 16 %, and less where something is in the way: the director cleared the still's place only. Not for a shot that asks to be locked off"""
    if a != b or 'locked_off' in (s.get('craft') or []): return a, b
    K = min(.16, .06 * s['duration']) / 2; side = 1 if int(s['id'][-3:]) % 2 else -1; f = [t - e for e, t in zip(a['eye'], a['aim'])]
    go = lambda k: {**a, 'eye': [round(e + v * k + w * k * .42 * side, 4) for e, v, w in zip(a['eye'], f, (-f[2], 0, f[0]))]}; ok = lambda K: next((q for q in (go(K), go(K / 2), go(K / 4)) if free(sc, a, q)), a); return ok(-K), ok(K)


if __name__ == '__main__':
    film, ids, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]); shots = json.load(open(os.path.join(film, 'shots.json')))['shots']; ids = [s['id'] for s in shots] if ids == 'all' else ids.split(',')
    tmp = os.path.join(out, 'tmp'); os.makedirs(tmp, exist_ok=True); mf = os.path.join(out, 'manifest.json'); locs = list(dict.fromkeys(s['location'] for s in shots if s['id'] in ids))
    if len(locs) > 1:   # one process per place: bpy 4.2 crashes when a scene is rebuilt after an export
        import subprocess; from concurrent.futures import ThreadPoolExecutor   # two at a time: one place can need 5 GB
        with ThreadPoolExecutor(int(os.environ.get('PLACES_AT_ONCE', 2))) as X: sys.exit(max(X.map(lambda l: abs(subprocess.call([sys.executable, __file__, film, ','.join(s['id'] for s in shots if s['id'] in ids and s['location'] == l), out])), locs)))
    loc = locs[0]; sp = json.load(open(os.path.join(film, 'scene_specs', loc + '.json'))); sp['web'] = True; sp['shots'] = [s for s in sp['shots'] if s['id'] in ids]; ctx = st.build(sp); sc = ctx.sc; fixed = {o.name for o in bpy.data.objects}; at = {}; eyes = [Vector(q['loc']) for s in shots if s['location'] == loc for q in (s['camera'], s.get('camera_end') or {}, *(s.get('camera_path') or [])) if q.get('loc')]
    import fcntl; tmp = os.path.join(tmp, loc); os.makedirs(tmp, exist_ok=True); read = lambda: json.load(open(mf)) if os.path.exists(mf) else dict(film=os.path.basename(film.rstrip('/')), places={}, shots=[])
    M = read()
    for n, sh in enumerate(sp['shots']):
        s = next(x for x in shots if x['id'] == sh['id']); ctx.contacts = []; st.stage_shot(sp, ctx, sh, ctx.cams[sh['id']]); bpy.context.view_layer.update(); th = (sh.get('light_mod') or {}).get('theme') or st._theme(sp); R = lr.RIGS[th]
        for o in bpy.data.objects:   # the set is written once, so nothing in it may move between shots
            if o.name in fixed and o.type == 'MESH': k = (tuple(round(x, 4) for r in o.matrix_world for x in r), o.hide_render); assert at.setdefault(o.name, k) == k, f'{o.name} belongs to the set but changes in {sh["id"]}: build it in the shot'
        M['places'].get(loc, {}).get('theme', th) == th or print('WARN', sh['id'], 'asks for light', th, 'but its place is lit as', M['places'][loc]['theme'], flush=True)
        if n == 0:   # one light for the whole place: shots of one place must agree
            keep = os.environ.get('KEEP_SETS') and os.path.exists(os.path.join(out, f'sky_{loc}.hdr')) and os.path.exists(os.path.join(out, f'set_{loc}.glb'))   # KEEP_SETS=1: only the shots changed, the place and its light stay
            import env_builders as eb; kind = (sp.get('env') or {}).get('kind'); front = (eb.ROOMS[kind]['size'][0], eb.ROOMS[kind]['size'][2]) if kind in eb.ROOMS else None
            lm = os.path.join(out, f'set_{loc}.lm.hdr') if R['kind'] == 'int' and not os.environ.get('NO_LIGHTMAP') else None
            if not keep:
                if not lm and os.path.exists(os.path.join(out, f'set_{loc}.lm.hdr')): os.remove(os.path.join(out, f'set_{loc}.lm.hdr'))   # a picture of another geometry
                k = write_glb(sc, os.path.join(out, f'set_{loc}.glb'), tmp, lambda o: o in fixed, eyes, lm, front); write_sky(sc, os.path.join(out, f'sky_{loc}.hdr')); print('SET', loc, k, 'objects', flush=True)
            k = (sh.get('light_mod') or {}).get('key_scale', 1); M['places'][loc] = dict(theme=th, tint=R['grade'][1], sat=R['grade'][2] * eb.ROOMS.get(kind, {}).get('sat', 1), lamps=[{**l, 'intensity': l['intensity'] / k} if l['type'] == 'SUN' else l for l in lamps(sc)], exposure=2 ** sc.view_settings.exposure * eb.ROOMS.get(kind, {}).get('lift', 1), interior=R['kind'] == 'int', lightmap=os.path.exists(os.path.join(out, f'set_{loc}.lm.hdr')), own_sun=bool(R.get('env_sun')), dof=eb.ROOMS.get(kind, {}).get('dof'), tall=any(c.get('tall') for c in json.load(open(os.path.join(film, 'cast.json'))).values()) if os.path.exists(os.path.join(film, 'cast.json')) else False)
        mv = moving(ctx, sh, s, out); write_glb(sc, os.path.join(out, s['id'] + '.glb'), tmp, lambda o: o not in fixed, eyes); sts = states(sc, ctx, sh, s, out, tmp, eyes); c, e = s['camera'], {**s['camera'], **(s.get('camera_end') or {})}; cam = lambda q: dict(eye=kit(q['loc']), aim=kit(q['tgt']), lens=q['lens'], roll=q.get('roll', 0)); lm = sh.get('light_mod') or {}; ca, cb_ = drift(sc, s, cam(c), cam(e)) if ctx.cast is None or ctx.cast.tracks else (cam(c), cam(e))
        lock = open(mf + '.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX); mine = M['places'][loc]; M = read(); M['places'][loc] = mine   # another place may have written meanwhile
        M['shots'] = sorted([x for x in M['shots'] if x['id'] != s['id']] + [dict(id=s['id'], place=loc, start=s['start'], duration=s['duration'], join=s.get('join'), **{**dict(a=ca, b=cb_), **travel(sc, s, cam(c))}, fx=[{**f, 'pos': kit(shown(f, s))} for f in s.get('fx', [])], still=s.get('still') or .5, main=list(dict.fromkeys([str(s.get('subject')).split('#')[0], *list(s['characters'])[:1]])), move=mv, contacts=[r for r in ctx.contacts if not r['ok']], inside=s.get('inside'), look=s.get('look'), dark=s.get('dark'), dim=s.get('dim'), covered=s.get('covered'), push_into=s.get('push_into'), closeup=s.get('closeup'), shake=s.get('shake'), clip=s.get('clip'), abed=s.get('abed'), beat_intent=s.get('beat_intent'), tone=s.get('tone'), ots=s.get('ots'), changed=s.get('changed'), furniture=s.get('furniture'), hero_prop=s.get('hero_prop'), poses={c: d['pose_mode'] for c, d in s['characters'].items() if d.get('pose_mode')}, **sts, fstop=c['fstop'], focus=c['focus'], sat=(lm.get('grade') or {}).get('sat_mul', 1), haze=(lm.get('grade') or {}).get('haze_scale', 1), key=lm.get('key_scale', 1), curve=s.get('time_curve'))], key=lambda x: x['start'])
        json.dump(M, open(mf + '.new', 'w'), indent=1); os.replace(mf + '.new', mf); lock.close(); print('SHOT', s['id'], flush=True)
    sys.stdout.flush(); os._exit(0)
