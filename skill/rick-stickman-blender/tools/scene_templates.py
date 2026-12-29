"""scene_templates: scene-independent templates. A template defines the WORKFLOW and the expected layers/outputs, never a story.

    spec = json.load(open('film_spec/validation/kitchen.json'))      # the scene design spec (same file the kit reads: spec_to_kit.py)
    ctx = scene_templates.build(spec)                                # layered scene: geography, terrain, main + supporting structures, vegetation, foreground, midground, background, atmosphere, lighting
    scene_templates.shoot(spec, ctx, out_dir)                        # per shot: camera_grammar camera, lighting rig, characters, render, qa_gates, labelled json

Templates (spec['template']): exterior, interior, roadside, village, forest, railway, industrial, vehicle_interior, vehicle_exterior, character_interaction.
Each template = (ground recipe, structure recipe, vegetation recipe, background recipe, atmosphere default). All of them take explicit placements from spec['assets']
(kind, at, yaw, opts), then add their own supporting layers seeded from spec['seed'], keeping the camera corridors and subject discs clear (camera-aware placement).
Expected outputs per scene: scene.json (resolved spec + camera numbers), shot_<id>.png, qa/<id>.json+md, contact sheet."""
import json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector
import sbl, materials_lib as ml, assets_lib as al, lighting_rigs as lr, camera_grammar as cg, qa_gates as qg
import period_assets; period_assets.register()
import env_assets, mech_assets; env_assets.register(); mech_assets.register()
import industrial_lib; industrial_lib.register()   # era families (1900s, 1940s, modern) join assets_lib.CATALOGUE

TEMPLATES = ['exterior', 'interior', 'roadside', 'village', 'forest', 'railway', 'industrial', 'vehicle_interior', 'vehicle_exterior', 'character_interaction', 'env']
LAYERS = ['geography', 'terrain', 'main_structures', 'supporting_structures', 'vegetation', 'foreground', 'midground', 'background', 'atmosphere', 'lighting']
HERE = os.path.dirname(os.path.abspath(__file__)); CAST_DIR = os.path.join(HERE, '..', 'film_spec', 'wrong_way_cast')


class Ctx:
    def __init__(self, spec, sc):
        self.spec = spec; self.sc = sc; self.rnd = random.Random(spec.get('seed', 1)); self.clear = []; self.roots = []; self.layers = {k: 0 for k in LAYERS}; self.corridors = []
        self.subjects = {k: [tuple(p) for p in v] for k, v in spec.get('subjects', {}).items()}; self.cast = None; self.cams = {}; self.excl = []   # excl: rects (x0, x1, y0, y1) of paved / built ground that vegetation and cover must not enter

    def avoid_ground(self, x, y):
        """like avoid() but ignores the camera corridors: ground litter may cross the path in front of the camera, never roads or the subject"""
        return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in self.excl) or any(math.hypot(x - cx, y - cy) < r for cx, cy, r in self.clear)

    def avoid(self, x, y):
        for x0, x1, y0, y1 in self.excl:
            if x0 <= x <= x1 and y0 <= y <= y1: return True
        for cx, cy, r in self.clear:
            if math.hypot(x - cx, y - cy) < r: return True
        for a, b, r in self.corridors:   # camera -> subject line, inflated
            ax, ay, bx, by = a[0], a[1], b[0], b[1]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1.0
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
            if math.hypot(x - (ax + t * dx), y - (ay + t * dy)) < r: return True
        return False

    def put(self, kind, at, yaw=0.0, z=0.0, layer=None, **opts):
        o = al.build(kind, **opts); o.location = (at[0], at[1], z)
        if z > 0.02: o['support_z'] = z   # sits on a table / stove: the floating gate measures against this support
        o.rotation_euler = (0, 0, math.radians(yaw)); self.roots.append(o)
        if layer: self.layers[layer] += 1
        return o


def ground(ctx, kind='grass', color=None, size=400, rough_scale=1.2, z=-0.012):
    col = color or {'grass': '#6a8f3c', 'soil': '#5a4228', 'concrete': '#8d8a84'}[kind]
    m = ml.get({'grass': 'grass', 'soil': 'soil', 'concrete': 'concrete'}[kind], col, region='ground', scale=rough_scale, variation=0.9 if kind == 'grass' else 0.5, wear=0.25 if kind == 'grass' else 0.1)
    g = sbl.plane('ground', size=(size, size), loc=(0, 0, z), mat=m); ctx.layers['terrain'] += 1; return g


def ridges(ctx, dist=150, n=3, base='#7f9a6a', far='#a9bccd', height=(14, 40), seed=3, width=500):
    """background hills as silhouette strips with atmospheric tint (nearer = darker, greener); layer: background"""
    rnd = random.Random(seed)
    for i in range(n):
        t = i / max(n - 1, 1); y = dist * (1 + 0.5 * i); h = rnd.uniform(*height) * (1 + 0.3 * i); col = tuple(base_c * (1 - t) + far_c * t for base_c, far_c in zip(sbl.hexlin(base)[:3], sbl.hexlin(far)[:3]))
        bm = bmesh.new(); N = 40; top = []; bot = []
        for k in range(N + 1):
            x = -width / 2 + width * k / N; yy = h * (0.55 + 0.45 * math.sin(k * 0.7 + i * 2 + rnd.random() * 0.6) * math.sin(k * 0.23 + i))
            top.append(bm.verts.new((x, y, max(yy, 1.0)))); bot.append(bm.verts.new((x, y, -1.0)))
        for k in range(N): bm.faces.new((bot[k], bot[k + 1], top[k + 1], top[k]))
        me = bpy.data.meshes.new(f'ridge{i}'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f'ridge{i}', me); sbl.link(o)
        mt = sbl.principled(f'ridge{i}_m', (col[0], col[1], col[2], 1), rough=1.0, spec=0.0); me.materials.append(mt); ctx.layers['background'] += 1


def vegetation_layers(ctx, spec_veg, area, ground_fn=lambda x, y: 0.0):
    for v in spec_veg:
        a = v.get('area') or area; objs = al.scatter(v['kinds'], a, v['n'], avoid=ctx.avoid, seed=v.get('seed', ctx.spec.get('seed', 1)), zones=v.get('zones'), ground_z=ground_fn, scale=tuple(v.get('scale', (0.8, 1.25))), lod=v.get('lod', 'lo'))
        ctx.layers[v.get('layer', 'vegetation')] += len(objs)


def foreground_fan(ctx, spec):
    """camera-aware foreground: for every shot camera, ground cover (tufts) and flowers in a fan 1.5-10 m ahead of it, never on paved ground (ctx.excl), never on the camera->subject corridor.
    Bare grass in the nearest third of the frame is the commonest "cheap" tell; this is the reusable fix (spec 'fg_cover': false switches it off, 'fg_n' sets the count per camera)."""
    for sid, c in ctx.cams.items():
        lx, ly, tx, ty = c['loc'][0], c['loc'][1], c['target'][0], c['target'][1]; ang = math.atan2(ty - ly, tx - lx); half = math.radians(34)
        if c['loc'][2] > 12: continue    # aerials see the whole ground, not a fan
        fan = lambda x, y, a=ang, lx=lx, ly=ly: not (1.2 < math.hypot(x - lx, y - ly) < 9.0 and abs((math.atan2(y - ly, x - lx) - a + math.pi) % math.tau - math.pi) < half)
        box = (lx - 10, lx + 10, ly - 10, ly + 10); av = lambda x, y, fan=fan: fan(x, y) or ctx.avoid(x, y)
        n = spec.get('fg_n', 1400)
        ctx.layers['foreground'] += len(al.scatter(['tuft'], box, n, avoid=av, seed=40 + len(sid), scale=(1.0, 2.4), lod='lo')) + len(al.scatter(['flower_patch', 'bush'], box, max(6, n // 18), avoid=av, seed=70 + len(sid), scale=(0.5, 1.0), lod='lo')) + len(al.scatter(['litter'], box, max(60, int(n * 0.7)), avoid=lambda x, y, fan=fan: fan(x, y) or ctx.avoid_ground(x, y), seed=90 + len(sid), scale=(0.8, 1.6), lod='lo'))


def forest_floor(ctx, spec):
    """what makes a forest read as a forest: understory in layers (ferns, saplings), deadwood (logs, stumps), rocks, leaf litter, plus soft light shafts.
    Scattered around every camera (not the whole map) so the density lands where it is seen; the subject corridor stays clear. Spec: 'forest_floor': false off, 'ff_n' scales counts, 'shafts' count (0 off)."""
    k = spec.get('ff_n', 1.0); seen = []
    for sid, c in ctx.cams.items():
        if c['loc'][2] > 12: continue
        lx, ly = c['loc'][0], c['loc'][1]; ang = math.atan2(c['target'][1] - ly, c['target'][0] - lx); half = math.radians(40)
        fan = lambda x, y, a=ang, lx=lx, ly=ly: not (1.0 < math.hypot(x - lx, y - ly) < 28.0 and abs((math.atan2(y - ly, x - lx) - a + math.pi) % math.tau - math.pi) < half)
        av = lambda x, y, fan=fan: fan(x, y) or ctx.avoid(x, y); box = (lx - 28, lx + 28, ly - 28, ly + 28); sd = len(sid)
        for kinds, n, sc, z in ((['fern'], 230, (0.8, 1.7), 'foreground'), (['sapling'], 50, (0.8, 1.5), 'vegetation'), (['log'], 6, (0.8, 1.4), 'foreground'), (['stump'], 5, (0.8, 1.3), 'foreground'), (['rock'], 22, (0.5, 1.5), 'foreground')):
            ctx.layers[z] += len(al.scatter(kinds, box, max(2, int(n * k)), avoid=av, seed=110 + sd + len(kinds[0]), scale=sc, lod='lo'))
    for i in range(spec.get('shafts', 5)):
        rnd = random.Random(spec.get('seed', 1) + 300 + i); x, y = rnd.uniform(-14, 14), rnd.uniform(6, 40); L = 16.0
        o = sbl.plane(f'shaft{i}', size=(rnd.uniform(0.7, 1.4), L / 2), loc=(x, y, L / 2 - 1), mat=None); o.rotation_euler = (math.radians(90 + rnd.uniform(-8, 8)), 0, math.radians(rnd.uniform(-25, 25))); o.rotation_euler.x = math.radians(90)
        m = bpy.data.materials.new(f'shaft{i}_m'); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.93, 0.72, 1); em.inputs['Strength'].default_value = 0.9
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.05; out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); m.surface_render_method = 'BLENDED' if hasattr(m, 'surface_render_method') else None
        o.data.materials.append(m); o.hide_render = False; o['shaft'] = True; ctx.layers['atmosphere'] += 1


def background_belt(ctx, spec):
    """distant tree belt: the horizon is the first thing a viewer reads as 'real'. A ring of tree prototypes (3 species, lo LOD, scaled 1.3-2.6x) 38-130 m out, thicker in clumps (density zones),
    never on paved ground (ctx.excl) or the camera corridors. Together with ridges() this gives middle-distance and far layers. Spec: 'bg_trees': false off, 'bg_n' count."""
    rnd = random.Random(spec.get('seed', 1) + 5); zones = [(rnd.uniform(-110, 110), rnd.uniform(-110, 110), rnd.uniform(25, 45), 1.0) for _ in range(7)]
    av = lambda x, y: math.hypot(x, y) < 38 or ctx.avoid(x, y)
    objs = al.scatter(spec.get('bg_kinds', ['tree_oak', 'tree_pine', 'tree_birch']), (-130, 130, -130, 130), spec.get('bg_n', 150), avoid=av, seed=spec.get('seed', 1) + 9, zones=zones, scale=(1.3, 2.6), lod='lo')
    ctx.layers['background'] += len(objs)


def put_any(ctx, a):
    """a story thing: a catalogue kind or a Poly Haven model ('cc0:<id>'). One that is not there stops the film"""
    import env_builders as eb; o = eb._prop(ctx, a['kind'], a['at'][0], a['at'][1], a.get('yaw', 0), a.get('z', 0.0), layer=a.get('layer', 'main_structures'), **a.get('opts', {}))
    if o is None: raise RuntimeError(f"{a['kind']} is not fetched: python3 tools/cc0.py fetch")
    return o
def place_assets(ctx):
    for a in ctx.spec.get('assets', []):
        o = put_any(ctx, a)
        if a.get('subject'): o['subject'] = True
        if a.get('clear', 0): ctx.clear.append((a['at'][0], a['at'][1], a['clear']))


def room_shell(ctx, w, d, h, floor='wood', floor_col='#a8743f', wall_col='#e6dcc4', window=None, omit=('front',), wall_mat=None):
    """room centred on x=0, y=0..d (back wall at y=d). window=(wall 'right'|'back'|'left', centre_u, sill, width, height). omit walls the camera sits behind."""
    t = 0.12; wm = ml.get(wall_mat, wall_col, region='wall') if wall_mat else ml.get('plaster', wall_col, region='wall'); fl = ml.get('floorboards' if floor == 'wood' else floor, floor_col, region='floor')
    sbl.box('floor', size=(w + 2 * t, d + 2 * t + 9.0, 0.1), loc=(0, d / 2 - 4.5, -0.05), mat=fl)   # floor runs on past the omitted front wall so the camera never sees the void; ctx.layers['geography'] += 1
    sbl.box('skirt_back', size=(w, 0.02, 0.1), loc=(0, d - 0.01, 0.05), mat=ml.get('wood', '#efe6d2', region='skirt'))
    def wall(name, c, size, win=None):
        if win is None: sbl.box(name, size=size, loc=c, mat=wm); return
        u0, sill, ww, wh, axis = win   # window cut as 4 boxes around the opening
        L = size[0] if axis == 0 else size[1]; z0, z1 = sill, sill + wh
        for (lo_u, hi_u, lo_z, hi_z) in ((-L / 2, u0 - ww / 2, 0, h), (u0 + ww / 2, L / 2, 0, h), (u0 - ww / 2, u0 + ww / 2, 0, z0), (u0 - ww / 2, u0 + ww / 2, z1, h)):
            if hi_u - lo_u < 1e-3 or hi_z - lo_z < 1e-3: continue
            cu, cz = (lo_u + hi_u) / 2, (lo_z + hi_z) / 2; s = list(size); loc = list(c)
            if axis == 0: s[0] = hi_u - lo_u; loc[0] = c[0] + cu
            else: s[1] = hi_u - lo_u; loc[1] = c[1] + cu
            s[2] = hi_z - lo_z; loc[2] = cz; sbl.box(name, size=tuple(s), loc=tuple(loc), mat=wm)
        gl = ml.get('glass', None, region='glass'); fr = ml.get('wood', '#f2eee4', region='trim'); fx = ww;
        if axis == 0: sbl.box(name + '_glass', size=(ww, 0.02, wh), loc=(c[0] + u0, c[1], (z0 + z1) / 2), mat=gl); [sbl.box(name + '_fr', size=sz, loc=(c[0] + u0 + dx, c[1], dz), mat=fr, bevel=0.005) for sz, dx, dz in (((ww + 0.1, 0.1, 0.05), 0, z0), ((ww + 0.1, 0.1, 0.05), 0, z1), ((0.05, 0.1, wh), -ww / 2, (z0 + z1) / 2), ((0.05, 0.1, wh), ww / 2, (z0 + z1) / 2), ((0.03, 0.08, wh), 0, (z0 + z1) / 2))]
        else: sbl.box(name + '_glass', size=(0.02, ww, wh), loc=(c[0], c[1] + u0, (z0 + z1) / 2), mat=gl); [sbl.box(name + '_fr', size=sz, loc=(c[0], c[1] + u0 + dx, dz), mat=fr, bevel=0.005) for sz, dx, dz in (((0.1, ww + 0.1, 0.05), 0, z0), ((0.1, ww + 0.1, 0.05), 0, z1), ((0.1, 0.05, wh), -ww / 2, (z0 + z1) / 2), ((0.1, 0.05, wh), ww / 2, (z0 + z1) / 2), ((0.08, 0.03, wh), 0, (z0 + z1) / 2))]
    win = lambda side: (window[1], window[2], window[3], window[4], 0 if side in ('back', 'front') else 1) if window and window[0] == side else None
    wall('wall_back', (0, d + t / 2, h / 2), (w + 2 * t, t, h), win('back'))
    wall('wall_left', (-w / 2 - t / 2, d / 2, h / 2), (t, d, h), win('left')); wall('wall_right', (w / 2 + t / 2, d / 2, h / 2), (t, d, h), win('right'))
    if 'front' not in omit: wall('wall_front', (0, -t / 2, h / 2), (w + 2 * t, t, h))
    if 'ceiling' not in omit: sbl.box('ceiling', size=(w + 2 * t, d + 2 * t, 0.1), loc=(0, d / 2, h + 0.05), mat=wm)
    ctx.layers['main_structures'] += 4


def exterior_backdrop(ctx, spec, kind='sky_green'):
    """what is seen through windows: a bright plane of garden + sky colour outside the window wall (kept cheap: the world sky already lights it)"""
    pass


def build(spec):
    sc = sbl.reset(res=tuple(spec.get('res', (540, 960)))); ml.reset(); ml.style(spec.get('style', 'soft')); sbl.render_settings(sc, samples=spec.get('samples', 24), gpu=spec.get('gpu', False), motion_blur=False)
    ctx = Ctx(spec, sc); T = spec['template']; assert T in TEMPLATES, T
    for sname, pts in ctx.subjects.items():   # camera-aware placement: keep subject discs and camera->subject corridors clear
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); ctx.clear.append((cx, cy, spec.get('subject_clear', 1.6)))
    for sh in spec.get('shots', []):
        c = shot_camera(spec, ctx, sh); ctx.cams[sh['id']] = c; sp = ctx.subjects.get(sh.get('subject'), [(0, 0, 0)])
        ctx.corridors.append((c['loc'], (sum(p[0] for p in sp) / len(sp), sum(p[1] for p in sp) / len(sp)), spec.get('corridor', 1.8)))
    z = lambda x, y: 0.0
    if T in ('exterior', 'roadside', 'village', 'forest', 'railway', 'industrial', 'vehicle_exterior', 'character_interaction'):
        g = spec.get('ground', {})
        if T == 'forest' and spec.get('forest'): import forest_lib as fl; fl.forest_ground(ctx, spec)
        else: ground(ctx, g.get('kind', 'grass'), g.get('color'), g.get('size', 400))
        if spec.get('ridges', True): ridges(ctx, **spec.get('ridge_opts', {}))
    if T == 'roadside':
        r = spec.get('road', {}); R = ctx.put(r.get('kind', 'road'), (0, 0), L=r.get('L', 120), W=r.get('W', 7.0), layer='terrain', wet=r.get('wet', False)); ctx.excl.append((-r.get('L', 120) / 2, r.get('L', 120) / 2, -r.get('W', 7.0) / 2 - 0.5, r.get('W', 7.0) / 2 + 0.5)); sbl.plane('verge', size=(120, 30), loc=(0, 0, -0.02), mat=ml.get('soil', '#6a5a3a', region='verge', scale=0.5)); R.name = 'road_root'
        if r.get('urban'):   # city street: raised paving to the building line on both sides, no lawn and no ground cover
            pw = r.get('pavement', 9.0); W_ = r.get('W', 7.0); ctx.excl.append((-200, 200, -W_ / 2 - pw, W_ / 2 + pw)); [sbl.box(f'pavement{s_}', size=(r.get('L', 120), pw, 0.14), loc=(0, s_ * (W_ / 2 + 0.22 + pw / 2), 0.03), mat=ml.get('paving', '#b3aca0', region='pavement')) for s_ in (-1, 1)]
    if T == 'village':
        r = spec.get('road', {}); ctx.put(r.get('kind', 'road'), (0, 0), L=r.get('L', 120), W=r.get('W', 6.0), layer='terrain', **({} if r.get('kind') == 'cobble_road' else dict(kerb=True, lines=True))); ctx.excl.append((-r.get('L', 120) / 2, r.get('L', 120) / 2, -r.get('W', 6.0) / 2 - 3.6, r.get('W', 6.0) / 2 + 3.6))
        for s in (-1, 1): sbl.box(f'pavement{s}', size=(120, 2.2, 0.14), loc=(0, s * (r.get('W', 6.0) / 2 + 1.3), 0.0), mat=ml.get('paving', '#a49c90', region='pavement'))
    if T == 'industrial': sbl.plane('yard', size=(120, 90), loc=(0, 8, 0.002), mat=ml.get('concrete', '#7e7c76', region='yard'))
    if T == 'env': import env_builders as eb; ctx.env = eb.build(ctx, spec['env']['kind'], **spec['env'].get('opts', {}))
    for n in (spec.get('env') or {}).get('clear', []):   # loose pieces that crowd a thing of the story (studio/auto_direct.py, Place.clear)
        o = bpy.data.objects.get(n); print('CLEAR', n, 'not found') if o is None else bpy.data.objects.remove(o)
    if T == 'interior' and spec.get('shell'):
        sh = dict(spec['shell']); typ = sh.pop('type', 'factory_hall'); assert typ == 'factory_hall', typ; ctx.hall = industrial_lib.factory_hall(ctx, **sh)
    elif T == 'interior':
        rm = spec['room']; room_shell(ctx, rm[0], rm[1], rm[2], floor=spec.get('floor', 'wood'), floor_col=spec.get('floor_col', '#a8743f'), wall_col=spec.get('wall_col', '#e6dcc4'), wall_mat=spec.get('wall_mat'), window=spec.get('window'), omit=tuple(spec.get('omit', ('front',))))
        if spec.get('window'):   # outside the window: sky + a hedge row so the glass is not a white hole
            u = spec['window']; side = u[0]; xo = rm[0] / 2 + 3.0 if side == 'right' else -rm[0] / 2 - 3.0
            if side in ('right', 'left'):
                sbl.plane('garden', size=(40, 60), loc=((rm[0] / 2 + 0.3 + 20) * (1 if side == 'right' else -1), rm[1] / 2, -0.03), mat=ml.get('grass', '#6a8f3c', region='garden', scale=1.0)); [ctx.put('tree_oak', (xo + (10 if side == 'right' else -10), y), seed=i + 2, h=6.5, layer='background') for i, y in enumerate((0.5, rm[1] * 0.5, rm[1] * 0.95))]
    if T in ('vehicle_interior',):
        g = spec.get('ground', {}); ground(ctx, g.get('kind', 'concrete'), g.get('color', '#44464a'), 200); ridges(ctx, **spec.get('ridge_opts', {}))
    if T == 'railway':
        import rail_assets as ra, hero_assets as ha
        ra.track(160.0); xing = ra.crossing('crossing', road_w=7.0); ctx.layers['main_structures'] += 2; ctx.excl += [(-80, 80, -2.4, 2.4), (-3.8, 3.8, -21.0, 21.0)]; sbl.box('ballast', size=(160, 4.2, 0.2), loc=(0, 0, 0.1), mat=ml.get('gravel', '#6a6a66', region='ballast'))
        sbl.box('roadbed', size=(7.0, 42, 0.2), loc=(0, 0, 0.106), mat=ml.get('asphalt', '#5c5e64', region='asphalt'))
        for it in (xing, bpy.data.objects.get('ballast'), bpy.data.objects.get('roadbed')):
            for o in (it if isinstance(it, (list, tuple)) else [getattr(it, 'root', it)]):
                if o is not None and hasattr(o, 'children_recursive'): ctx.roots.append(o)   # so fix_zfight / gates see them
    place_assets(ctx)
    if spec.get('surroundings') == 'industrial': industrial_lib.yard_surroundings(ctx, spec.get('seed', 5), **spec.get('yard_opts', {}))
    if spec.get('zfight_fix', True): ctx.zfight_left = qg.fix_zfight(None)   # whole scene: shell walls, ballast, props   # offsets coplanar overlapping faces 3 mm (reusable fix, see qa_gates)
    area = tuple(spec.get('veg_area', (-60, 60, -50, 70)))
    NEWF = T == 'forest' and bool(spec.get('forest'))   # organic forest generator (forest_lib) replaces the old scatter / cover / fan / belt path
    if NEWF: import forest_lib as fl; fl.build_forest(ctx, spec)
    elif T not in ('interior', 'vehicle_interior', 'env') or spec.get('veg'): vegetation_layers(ctx, spec.get('veg', []), area)
    for cv in ([] if NEWF else spec.get('cover', [])):   # ground cover: thousands of instanced blade tufts keep flat ground from reading as empty
        objs = al.scatter(['tuft'], cv['area'], cv['n'], avoid=ctx.avoid, seed=cv.get('seed', 5), scale=(0.7, 1.6), lod='lo'); ctx.layers['foreground'] += len(objs)
    if T in ('exterior', 'roadside', 'village', 'railway', 'industrial', 'vehicle_exterior', 'character_interaction') and spec.get('bg_trees', True) and not NEWF: background_belt(ctx, spec)
    if T not in ('interior', 'vehicle_interior', 'env') and spec.get('fg_cover', True) and not NEWF and spec.get('ground', {}).get('kind', 'grass') in ('grass', 'soil'): foreground_fan(ctx, spec)
    if T == 'forest' and spec.get('forest_floor', True) and not NEWF: forest_floor(ctx, spec)
    if T == 'vehicle_interior':   # the roof blocks sky light: a soft cabin fill (the car's own dome light is only a practical)
        ld = bpy.data.lights.new('cab_fill', 'AREA'); ld.energy = spec.get('cab_energy', 260.0); ld.size = 1.4; lo = bpy.data.objects.new('cab_fill', ld); sbl.link(lo); lo.location = (0.0, 0.1, 1.55); lo.rotation_euler = (0, 0, 0)
    ctx.layers['lighting'] += 1; ctx.layers['atmosphere'] += 1; ctx.layers['geography'] += 1
    return ctx


def _theme(spec):
    if spec.get('theme'): return spec['theme']
    if spec.get('env'): import env_builders as eb; return eb.layout(spec['env']['kind'])['theme']
    if spec.get('template') == 'forest' and spec.get('forest'):
        import forest_lib as fl; return fl._ftype(spec)['theme']
    return 'bright_day'


def shot_camera(spec, ctx, sh):
    pts = ctx.subjects[sh['subject']]; asp = spec.get('res', (540, 960))[0] / spec.get('res', (540, 960))[1]
    if sh.get('camera'):   # explicit camera (from the film spec): loc/target/lens/fstop/focus
        c = dict(sh['camera']); c.setdefault('shot', sh['shot']); c.setdefault('purpose', sh.get('purpose', '')); c.setdefault('aspect', asp); c.setdefault('fstop', cg.SHOTS[sh['shot']]['dof'])
        c.setdefault('focus', math.dist(c['loc'], c['target'])); return c
    return cg.place(sh['shot'], pts, az=sh.get('az', 0), el=sh.get('el', 2), aspect=asp, purpose=sh.get('purpose', ''), screen=tuple(sh.get('screen', (0.5, 0.5))), lens=sh.get('lens'), fstop=sh.get('fstop'))


def _blocked(ctx, loc, pts, right):
    """true when real geometry (not glass / emitters, not the ground) sits between the camera and the subject, or the camera is inside a solid. Casts from the camera (and 0.3 m either side) to 5 subject sample points."""
    sc = ctx.sc; dg = bpy.context.evaluated_depsgraph_get(); (x0, y0, z0), (x1, y1, z1) = cg._bounds(pts); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    samples = [(cx, cy, (z0 + z1) / 2), (cx, cy, z0 + (z1 - z0) * 0.88), (cx, cy, z0 + (z1 - z0) * 0.25), (x0, cy, (z0 + z1) / 2), (x1, cy, (z0 + z1) / 2)]
    size = max(x1 - x0, y1 - y0, z1 - z0); nb = 0; n = 0; cen = False
    for dv in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):   # camera inside / against a solid (column, crate, wall): short rays all round
        ok, hl, hn, hi, ob, mw = sc.ray_cast(dg, Vector(loc), Vector(dv), distance=0.3)
        if ok and not (ob.get('no_occlude') or ob.hide_render) and not (dv == (0, 0, -1) and ob.name in ('ground', 'floor')): return True
    for off in (0.0, 0.3, -0.3):
        o = Vector(loc) + Vector(right) * off
        for k, sp in enumerate(samples):
            d = Vector(sp) - o; dist = d.length
            if dist < 0.3: continue
            d.normalize(); org = o.copy(); left = dist - 0.12; hit = False; n += 1
            for _ in range(8):
                ok, hl, hn, hi, ob, mw = sc.ray_cast(dg, org, d, distance=left)
                if not ok: break
                inside = x0 - 0.3 <= hl.x <= x1 + 0.3 and y0 - 0.3 <= hl.y <= y1 + 0.3 and z0 - 0.3 <= hl.z <= z1 + 0.3   # the subject cannot occlude itself
                if inside or ob.get('no_occlude') or ob.name.startswith('cam_') or ob.hide_render or (hl.z < 0.03 and ob.name in ('ground', 'floor')): org = hl + d * 0.02; left = (Vector(sp) - org).length - 0.12; continue
                hit = True; break
            if hit:
                nb += 1
                if k == 0 and off == 0.0: cen = True
    if n == 0: return False
    return cen or (nb > 0 if size < 2.5 else nb / n > 0.4)   # small subject: any blocked sample fails; a large one (a whole hall, a street) only fails when its middle or most of it is hidden


def clear_view(ctx, cam, pts, bounds=None):
    """camera collision + foreground-occlusion fix (reusable, geometry-based): if the solved camera is inside a column / crate or a solid blocks the line to the subject, search nearby cameras
    (orbit +-60 deg about the subject, dolly 0.65-1.3x, small lift) and take the first clear one; lens re-fitted. Returns (cam, note)."""
    c = dict(cam); bpy.context.view_layer.update(); ctr = Vector([sum(p[i] for p in pts) / len(pts) for i in range(3)]); loc0 = Vector(c['loc']); v0 = loc0 - ctr
    def right_of(l): f = (Vector(c['target']) - Vector(l)).normalized(); r = f.cross(Vector((0, 0, 1))); return r.normalized() if r.length > 1e-6 else Vector((1, 0, 0))
    if not _blocked(ctx, c['loc'], pts, right_of(c['loc'])): return c, ''
    for sc_ in (1.0, 0.8, 1.25, 0.65, 1.0):
        for da in (10, -10, 20, -20, 32, -32, 45, -45, 60, -60):
            for dz in (0.0, 0.5):
                a = math.radians(da); v = Vector((v0.x * math.cos(a) - v0.y * math.sin(a), v0.x * math.sin(a) + v0.y * math.cos(a), v0.z)) * sc_; l = ctr + v; l.z = max(0.5, loc0.z + dz) if v0.z < 3 else l.z
                cc = dict(c); cc['loc'] = (l.x, l.y, l.z); cc['target'] = tuple(c['target'])
                if bounds: cc, _ = cg.fit_in_bounds(cc, pts, bounds)
                if not _blocked(ctx, cc['loc'], pts, right_of(cc['loc'])):
                    cc['lens'] = round(max(14.0, c['lens'] * max(0.5, sc_)), 1); cc, _ = cg.fit_in_bounds(cc, pts, (-1e9, 1e9, -1e9, 1e9, -1e9, 1e9), margin=0.04); cc['focus'] = round(math.dist(cc['loc'], tuple(ctr)), 3)
                    return cc, f'camera moved to clear {"column/prop"} (orbit {da} deg, dolly {sc_:.2f}, lift {dz})'
    return c, 'WARNING: view stays partly occluded (no clear camera found)'


def clear_rig(sc):
    for o in [o for o in sc.objects if o.name.startswith('rig_')]: bpy.data.objects.remove(o, do_unlink=True)


def place_characters(ctx, cam, chars=None):
    """kit cards (kit_cast.Cast): act/expr in the film vocabulary (stand, walk, sit_drive, point, phone, recoil, run / neutral, worried, fearful, ...), pos=(x,y,z) of the feet (z = seat height when sit)"""
    ch = chars if chars is not None else ctx.spec.get('characters', [])   # per-shot override (film spec shots carry their own staging)
    if ctx.cast is not None and chars is not None: ctx.cast.clear()
    if not ch: return
    import kit_cast
    if ctx.cast is None: ctx.cast = kit_cast.Cast(ctx.spec.get('cast_dir', CAST_DIR))
    for c in ch:
        pos = tuple(c['pos']) if len(c['pos']) == 3 else (c['pos'][0], c['pos'][1], 0.0); f = c.get('face'); yaw = math.atan2(f[0] - pos[0], -(f[1] - pos[1])) if f else math.radians(c.get('yaw', 0))
        d = dict(act=c.get('act', 'stand'), expr=c.get('expr', 'neutral'), t=c.get('t', 0.0)); d['seat'] = 'seat' if c.get('sit') else None
        d.update({k: c[k] for k in ('hands', 'grip', 'roll', 'view', 'dir', 'held', 'held2', 'pose_mode') if k in c}); sc_ = c.get('scale', ctx.spec.get('char_scale', 1.2 if ctx.spec.get('env') else 1.0))
        if ctx.spec.get('env') and not c.get('sit'):   # natural ground is never flat: stand on it, not in it
            hit, at, _, _, ob, _ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), (pos[0], pos[1], pos[2] + 1.4), (0, 0, -1), distance=2.6)
            if hit and ob.name.startswith(('land', 'path')) and abs(at.z - pos[2]) > .015: pos = (pos[0], pos[1], at.z); c['pos'] = list(pos)
        if c.get('dz'): pos = (pos[0], pos[1], pos[2] + c['dz'])
        try: ctx.cast.place(c['id'], d, pos, yaw, tuple(cam['loc']), scale=c.get('scale', ctx.spec.get('char_scale', 1.2 if ctx.spec.get('env') else 1.0)))
        except KeyError as e: print('cast', e); continue
        for h_ in [c[k] for k in ('held', 'held2') if c.get(k)]:
            import props_held; v, dr = kit_cast.view_of(pos, yaw, cam['loc']); props_held.attach(ctx.cast, c['id'], h_, tuple(cam['loc']), sc_, c.get('dir', dr))
    import contacts; ctx.contacts = contacts.check(ctx.cast, ch, tuple(cam['loc'])); [print('CONTACT_FAIL', r) for r in ctx.contacts if not r['ok']]


def stage_shot(spec, ctx, sh, cam):
    """camera, light, machine states and people of one shot. Both renderers start from the scene this leaves: Blender renders it, export_shots.py writes it for three.js. Returns the camera object"""
    sc = ctx.sc
    clear_rig(sc)
    for o in [o for o in sc.objects if o.name.startswith('cam_')]: bpy.data.objects.remove(o, do_unlink=True)
    co = cg.to_blender(cam, 'cam_' + sh['id'], sc); sc.camera = co; sp = ctx.subjects[sh['subject']]; c = [sum(p[i] for p in sp) / len(sp) for i in range(3)]
    lm = sh.get('light_mod') or {}; th = lm.get('theme') or _theme(spec); gr = {**spec.get('grade', {}), **lm.get('grade', {})}   # craft light terms change one shot, not the place
    rig = lr.apply(sc, th, subject=tuple(c), cam=cam['loc'], room=spec.get('room'), key_scale=spec.get('key_scale', getattr(ctx, 'env', {}).get('key_scale', 1.0)) * lm.get('key_scale', 1.0))
    lr.grade(sc, th, **{k: v for k, v in gr.items() if k in ('haze_scale', 'sat_mul', 'warm_shift')})
    if sh.get('see_through'): ml.tune_glass(**(sh['see_through'] if isinstance(sh['see_through'], dict) else {}))   # shooting through glass: reflections must not hide what is behind
    for o in getattr(ctx, 'shot_objs', []): bpy.data.objects.remove(o, do_unlink=True)
    ctx.shot_objs = []; before = set(bpy.data.objects); nr = len(ctx.roots)
    ctx.shot_assets = {}
    for a in sh.get('assets', []):   # the state of a machine in THIS shot (rope whole / cut, doors open / shut)
        had = set(bpy.data.objects); put_any(ctx, a); ctx.shot_assets[a['id']] = [o for o in bpy.data.objects if o not in had]
    ctx.shot_objs = [o for o in bpy.data.objects if o not in before]; del ctx.roots[nr:]
    place_characters(ctx, cam, sh.get('chars'))
    return co


def shoot(spec, ctx, out_dir):
    os.makedirs(out_dir, exist_ok=True); sc = ctx.sc; res = {}; cams = []
    for sh in spec['shots']:
        cam = ctx.cams[sh['id']]
        if spec.get('clear_view', True):
            bd = spec.get('bounds') or ((lambda H: (-H['w'] / 2 + 0.8, H['w'] / 2 - 0.8, 0.9, H['d'] - 1.0, 0.9, H['h'] - 1.0))(ctx.hall) if getattr(ctx, 'hall', None) else None)
            cam, note = clear_view(ctx, cam, ctx.subjects[sh['subject']], bd)
            if note: cam['clear_note'] = note; ctx.cams[sh['id']] = cam; print('CLEAR_VIEW', sh['id'], note)
        cams.append(cam); co = stage_shot(spec, ctx, sh, cam)
        sc.render.filepath = os.path.join(out_dir, f"shot_{sh['id']}.png"); bpy.ops.render.render(write_still=True)
        G = qg.Gate(sc, f"{spec['id']}_{sh['id']}")
        faces = tuple(n for n in ctx.subjects if n in sh.get('faces', []))
        G.camera(cam, co, {n: ctx.subjects[n] for n in [sh['subject']] + list(sh.get('also', [])) + list(faces)}, faces=faces, props=tuple(sh.get('props', ())))
        G.light(co, [tuple(p) for p in ctx.spec.get('face_pts', {}).get(sh['subject'], [])])
        meas = G.image(sc.render.filepath, expect=dict(sky_top=spec['template'] not in ('interior', 'vehicle_interior'), empty_max=0.55 if spec['template'] in ('interior', 'vehicle_interior') else 0.30, **spec.get('expect', {})))
        G.report(os.path.join(out_dir, 'qa'), sh['id']); res[sh['id']] = dict(summary=G.summary(), cam=cam, measured=meas, contacts=getattr(ctx, 'contacts', []) if sh.get('chars') else [])
    if not spec.get('scene_gate', True): res['_scene'] = dict(summary=dict(name='scene', n=0, fails=0, warns=0, passed=True, skipped='scene_gate false: thousands of instanced plants, shots are still gated'), layers=ctx.layers); json.dump(dict(spec=spec, result=res), open(os.path.join(out_dir, 'scene.json'), 'w'), indent=1, default=str); return res
    G = qg.Gate(sc, spec['id'] + '_scene'); G.environment(roots=ctx.roots[:60], check_zfight=spec.get('zfight', True)); G.camera(cams[0], None, {}, shot_list=cams); G.report(os.path.join(out_dir, 'qa'), 'scene')
    res['_scene'] = dict(summary=G.summary(), layers=ctx.layers); json.dump(dict(spec=spec, result=res), open(os.path.join(out_dir, 'scene.json'), 'w'), indent=1, default=str)
    return res
