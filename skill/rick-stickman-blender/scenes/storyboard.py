"""Storyboard renderer: builds the film's location ONCE from the shared film spec, then for every shot (and every keyframe of an action shot)
sets prop states, poses the cast, places the camera, runs the gates (el4cteo camera_frame framing, head occlusion ray test, facing lint) and
renders a full-frame 9:16 still. Writes frames/, keyframes/, metadata/render_log.json.
Usage: python3 storyboard.py --film <film dir with shots.json> --out <storyboard dir> [--res 720x1280] [--samples 24] [--only shot_001,shot_014] [--dry]"""
import sys, os, json, argparse, math, random, time, shutil, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'tools'), os.path.join(HERE, '..', 'vendor', 'el4cteo')]
import sbl, rail_assets as ra, hero_assets as ha, world_v2 as wr, kit_cast as kc, camera_frame
from mathutils import Vector

ap = argparse.ArgumentParser(); ap.add_argument('--film', required=True); ap.add_argument('--out', required=True); ap.add_argument('--res', default='720x1280')
ap.add_argument('--samples', type=int, default=24); ap.add_argument('--only', default=''); ap.add_argument('--dry', action='store_true')
ap.add_argument('--theme', default='warm_autumn', help='world_v2.THEMES key')
ap.add_argument('--ladder', action='store_true', help='render each shot as the 8-layer ladder (tools/layers.py) instead of one frame')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
W, H = map(int, a.res.split('x')); SPEC = json.load(open(os.path.join(a.film, 'shots.json')))
for d in ('frames', 'keyframes', 'metadata'): os.makedirs(os.path.join(a.out, d), exist_ok=True)

# ---------- location (built once) ----------
t0 = time.time()
sc = sbl.reset(fps=30, frames=1, res=(W, H)); sbl.render_settings(sc, samples=a.samples, gpu=False, motion_blur=False)
world = wr.build(sc, 'autumn', stage=5, theme=a.theme); terr = world['terrain']   # staged world: docs/BLENDER_BUILD_GUIDE.md
ra.track(300); ROAD_Z = 0.395
sbl.box('road', size=(7.0, 44, 0.1), loc=(0, 0, ROAD_Z - 0.05), mat=ra.M('asphalt', '#3d3d41', rough=0.9))
for i in range(10):
    y = -21 + i * 4.6
    if abs(y) > 3.0: sbl.box(f'dash{i}', size=(0.14, 2.2, 0.012), loc=(0, y, ROAD_Z + 0.004), mat=ra.M('roadpaint', '#ece6d2', rough=0.6))
xing = ra.crossing(ens_side=-1)
car = ha.car3('car'); CAR_HOME = ((0.0, 0.2, ROAD_Z), (0, 0, math.pi / 2)); PAINT = bpy.data.materials['ra_paint3_2f62b0']   # closed story car with interior (hero_assets)
L = ra.locomotive(); ra.loco_details(L); C1 = ha.carriage2('carriage1', passengers=0.5, seed=3); C2 = ha.carriage2('carriage2', passengers=0.5, seed=4)
def train_at(x):
    L.root.location = (x, 0, 0.38); C1.root.location = (x - 16.0, 0, 0.38); C2.root.location = (x - 29.4, 0, 0.38)
    ha.loco_motion(L, x + 400.0)   # wheels and rods follow the distance run (deterministic per shot)
SMK = sbl.principled('steam', '#e9e9e9', rough=1.0, emit='#e9e9e9', emit_strength=0.35, alpha=0.75); rnd = random.Random(11)   # kept for the zone/shard look
def plume_objs(root): return [root] + list(root.children)
sp = ha.steam_plume('steam', (5.4, 0, 5.0), direction=(-1, 0, 0.35), length=16, n=14, r0=0.45, r1=2.6, seed=7); sp.parent = L.root; sp.location = (5.4, 0, 5.0)   # volume puffs ride with the loco
steam = plume_objs(sp)
bp = ha.steam_plume('bonnet', (0.0, 2.15, 1.25), direction=(0, 0.25, 1), length=2.6, n=6, r0=0.18, r1=0.7, seed=3, density=1.4); bonnet = plume_objs(bp)
# geography markers (shot 017): real site furniture instead of flat colour blocks. Orange cones line the corridor the train sweeps (danger), a trodden path of white chevrons leads off the line (safe).
CONE = ra.M('cone_orange', '#e8590c', rough=0.55); CBAND = ra.M('cone_band', '#f1efe6', rough=0.6); CHEV = ra.M('chevron_paint', '#f1efe6', rough=0.85)
zones = []
def _gz(x, y): return wr.ground_z(terr, x, y)
for side in (-1, 1):
    for x in range(6, 60, 5):
        y = side * 3.6; z = _gz(x, y)
        zones.append(sbl.cylinder('cone', r=0.36, h=1.3, loc=(x, y, z + 0.65), mat=CONE, seg=16, r2=0.08)); zones.append(sbl.cylinder('coneband', r=0.23, h=0.2, loc=(x, y, z + 0.75), mat=CBAND, seg=16, r2=0.2))
SAFE_FROM, SAFE_TO = Vector((-6.0, -6.5)), Vector((-17.0, -14.0)); _d = (SAFE_TO - SAFE_FROM); _ang = math.atan2(_d.y, _d.x)
for k in range(1, 7):
    c = SAFE_FROM + _d * (k / 7.0); z = _gz(c.x, c.y) + 0.02
    for sgn in (-1, 1):
        b = sbl.box('chev', size=(2.6, 0.5, 0.03), loc=(c.x - math.cos(_ang) * 0.5, c.y - math.sin(_ang) * 0.5 + 0, z + 0.015), mat=CHEV, bevel=0.01); b.rotation_euler = (0, 0, _ang + sgn * 0.62); zones.append(b)
SH_MATS = [PAINT, ra.BLACK(), bpy.data.materials['ra_car3_glass'], ra.M('trim_black', '#1b1c1f')]
shards = []
for i in range(34):
    sz = (rnd.uniform(0.12, 0.6), rnd.uniform(0.08, 0.5), rnd.uniform(0.03, 0.12)); shards.append(sbl.box(f'shard{i}', size=sz, loc=(0, 0, -20), mat=SH_MATS[i % 4], bevel=0.01))
SHARD_POS = [(rnd.uniform(3, 34), max(-4.5, min(4.5, rnd.gauss(0.6, 1.8))), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)) for _ in shards]
# the cast are the kit's own characters (skill/rick-stickman-3d): card art dumped from the kit rig, one pose per shot (tools/kit_cast.py)
KC = kc.Cast(os.path.join(HERE, '..', 'film_spec', 'wrong_way_cast')); cast = ('dad', 'maya', 'driver')
SCALE = {'dad': 1.25, 'maya': 1.25, 'driver': 1.25}   # kit metres -> this set's metres (kit adult ~1.3 m; the set's car is 1.45 m tall)
cam_d = bpy.data.cameras.new('cam'); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24.9; cam_d.clip_end = 3000; cam_d.dof.use_dof = True
cam = bpy.data.objects.new('cam', cam_d); sbl.link(cam); sc.camera = cam
FILL = bpy.data.objects.new('shot_fill', bpy.data.lights.new('shot_fill', 'AREA')); FILL.data.size = 2.5; FILL.data.color = (1.0, 0.93, 0.82); FILL.data.energy = 0; sbl.link(FILL); FILL_E = {'shot_004': 550.0}
print(f'location built in {time.time() - t0:.0f}s', flush=True)

# ---------- helpers ----------
def ground(x, y):
    if abs(x) < 3.5 and abs(y) < 22: return ROAD_Z
    return wr.ground_z(terr, x, y)
def yaw_to(pos, face): return math.atan2(face[0] - pos[0], -(face[1] - pos[1]))
def set_hidden(objs, h):
    for o in objs: o.hide_render = h; o.hide_viewport = h
def rig_meshes(R): return [o for o in R.root.children_recursive if o.type == 'MESH']
def apply_state(st):
    train_at(st.get('train_x', -400))
    ra.barrier_state(xing, st.get('barrier', 'up')); ra.lamps(bool(st.get('lamps')))
    set_hidden(steam, not st.get('steam')); set_hidden(bonnet, not st.get('bonnet_smoke')); set_hidden(zones, not st.get('zones'))
    deb = st.get('car') == 'debris'
    if deb:   # the car is thrown forward along the line and rolled; shards strewn the way the train travels
        car.root.location = (24.0, 2.6, 0.95); car.root.rotation_euler = (1.45, 0.25, 2.5)
        for o, (x, y, r1, r2) in zip(shards, SHARD_POS): o.location = (x, y, ground(x, y) + 0.06); o.rotation_euler = (r1 * 0.2, r2 * 0.2, r1)
    else:
        car.root.location, car.root.rotation_euler = CAR_HOME
    set_hidden(shards, not deb)
    bpy.context.view_layer.update()
def place(cid, d):
    act = d.get('act', 'stand'); tgt = d.get('target')
    if d.get('seat'):
        loc = car.root.matrix_world @ Vector(ha.CAR3_SEATS[d['seat']]); fwd = car.root.matrix_world.to_3x3() @ Vector((1, 0, 0))   # cushion top; place() drops the root by SEAT_TOP
        pos = tuple(loc); yaw = math.atan2(fwd.x, -fwd.y)
    elif d.get('cab'):
        loc = L.root.matrix_world @ Vector((-2.6, -0.62, 1.98)); pos = tuple(loc); yaw = math.pi / 2
    else:
        x, y = d['pos']; pos = (x, y, ground(x, y)); yaw = yaw_to(pos, d['face']) if d.get('face') else 0.0
        if tgt is not None: tgt = (tgt[0], tgt[1], tgt[2] + pos[2])
    KC.place(cid, d, pos, yaw, tuple(cam.location), ha.CAR_CAST_SCALE if d.get('seat') else SCALE[cid])   # car_fit-checked scale inside car3
    lint = None
    if tgt is not None and act in ('point', 'reach', 'hold_hand'):
        fwd = Vector((math.sin(yaw), -math.cos(yaw), 0)); v = Vector(tgt) - Vector(pos); v.z = 0
        if v.length > 0.05 and fwd.dot(v.normalized()) < -0.2: lint = f'{cid}: {act} target behind the body'
    return lint
def subjects(name):
    if name in cast: return [o.name for o in KC.live.get(name, [])[1:] if o.get('pk', '').startswith(('head', 'eyes', 'mouth'))]
    if name == 'car': return [max(rig_meshes(car), key=lambda o: o.dimensions.length).name]
    if name == 'train': return [max((o for o in rig_meshes(L) if o not in steam), key=lambda o: o.dimensions.x).name]
    if name == 'signal': return [o.name for o in rig_meshes(next(R for R in xing if R.root.name.startswith('crossing_signal-1'))) if o.matrix_world.translation.z > 2.2]
    if name == 'barrier': return [o.name for o in rig_meshes(next(R for R in xing if R.root.name.startswith('crossing_arm1')))][:1]
    if name == 'ens': return [o.name for o in rig_meshes(next(R for R in xing if R.root.name.startswith('crossing_ens'))) if o.matrix_world.translation.z > 1.5]
    if name == 'debris': return [o.name for o in shards if o.location.x > cam.location.x + 3]
    return []
def occluded(cid):
    """ray from the camera to the head: anything solid first (glass is skipped) = occluded"""
    hc = [o for o in KC.live.get(cid, [])[1:] if o.get('pk', '').startswith('head')]
    if not hc: return None
    tgt = hc[0].matrix_world @ (sum((Vector(c) for c in hc[0].bound_box), Vector()) / 8); org = cam.matrix_world.translation.copy(); dg = bpy.context.evaluated_depsgraph_get()   # head card centre, not its pivot
    for _ in range(6):
        d = tgt - org; dist = d.length
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, org, d.normalized(), distance=dist - 0.05)
        if not hit: return None
        if ob.name.startswith('KC_' + cid): return None
        mats = [s.material.name for s in ob.material_slots if s.material]
        if not any('glass' in m for m in mats): return ob.name
        org = loc + d.normalized() * 0.02
    return None

# ---------- per shot ----------
log = []; only = set(x for x in a.only.split(',') if x)
for shot in SPEC['shots']:
    if only and shot['id'] not in only: continue
    keys = shot['keys'] or [dict(name='main')]
    main = next((k['name'] for k in keys if k['name'] in ('action', 'contact', 'phone')), keys[len(keys) // 2]['name'])
    for k in keys:
        st = dict(shot['state']); st.update(k.get('state', {})); apply_state(st)
        chars = {c: dict(d) for c, d in shot['characters'].items()}
        for c, over in k.get('characters', {}).items(): chars.setdefault(c, {}).update(over)
        KC.clear()   # cards are rebuilt per shot: an absent actor simply has none
        cm = k.get('camera', shot['camera']); cam.location = cm['loc']; cam.rotation_euler = cm['euler'] if 'euler' in cm else (Vector(cm['tgt']) - Vector(cm['loc'])).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()   # the cards face the camera: place it first
        lints = [l for c, d in chars.items() for l in [place(c, d)] if l]
        FILL.location = (Vector(cm['loc']) + (Vector(cm['tgt']) - Vector(cm['loc'])).normalized() * 0.4 + Vector((0, 0, 0.6))); FILL.rotation_euler = (Vector(cm['tgt']) - FILL.location).to_track_quat('-Z', 'Y').to_euler()
        FILL.data.energy = FILL_E.get(shot['id'], 0.0)   # per-shot soft fill from the camera side (keeps contrast, opens the shadow side of the subject)
        cam_d.lens = cm['lens']; wr.depth(cam, cm['tgt'], cm.get('fstop', 8.0))   # focus from the evaluated camera to the target
        subj = [tuple(d['pos']) for d in chars.values() if d.get('pos')] + ([tuple(car.root.location[:2])] if 'car' in shot['must_see'] or any(d.get('seat') for d in chars.values()) else [])
        wr.shot_mask(terr, cm['loc'], cm['tgt'], subj)   # no grass or trees over the subjects or in the lens
        for o in bpy.data.objects: o.visible_camera = not any(o.name.startswith(p) for p in shot.get('cutaway', []))
        bpy.context.view_layer.update()
        gate = []
        for m in shot['must_see']:
            names = subjects(m)
            if not names: gate.append(dict(subject=m, ok=False, why='no subject objects')); continue
            r = camera_frame.run(objects=names, camera='cam', safe=[0.02, 0.02, 0.98, 0.98])
            occ = occluded(m) if m in cast else None
            vis = 0.0   # share of the subject's screen box that lands inside the frame: big subjects only need to read, not fit
            if r['bounds']:
                l, bt, rt, tp = r['bounds']; area = max(1e-9, (rt - l) * (tp - bt)); vis = max(0, min(rt, 1) - max(l, 0)) * max(0, min(tp, 1) - max(bt, 0)) / area
            need = 0.85 if m in cast or m == 'ens' else 0.3   # a face / the sign text must be (almost) whole; vehicles and props only need to read
            ok = (bool(r['pass']) or vis >= need) and not occ
            gate.append(dict(subject=m, ok=bool(ok), in_frame=bool(r['pass']), visible=round(float(vis), 2), fill=r['fill'], occluded_by=occ, bounds=r['bounds']))
        nm = shot['id'] if len(keys) == 1 else f"{shot['id']}_{k['name']}"
        path = os.path.join(a.out, 'keyframes' if len(keys) > 1 else 'frames', nm + '.png'); t1 = time.time()
        if not a.dry and a.ladder:
            import layers; os.makedirs(os.path.join(a.out, 'layers'), exist_ok=True); layers.Ladder(sc, world, cam).render_all(os.path.join(a.out, 'layers'), nm); layers.Ladder(sc, world, cam).apply(8)
        elif not a.dry:
            sc.render.filepath = path; bpy.ops.render.render(write_still=True)
            if len(keys) > 1 and k['name'] == main: shutil.copy(path, os.path.join(a.out, 'frames', shot['id'] + '.png'))
        rec = dict(shot=shot['id'], key=k['name'], file=os.path.relpath(path, a.out), main=(k['name'] == main), gate=gate, lint=lints, seconds=round(time.time() - t1, 1))
        log.append(rec); print('FRAME', json.dumps(rec), flush=True)
prev = os.path.join(a.out, 'metadata', 'render_log.json')
old = [r for r in (json.load(open(prev)) if os.path.exists(prev) and only else []) if r['shot'] not in only]
json.dump(sorted(old + log, key=lambda r: (r['shot'], r['file'])), open(prev, 'w'), indent=1)
print('done', len(log), 'frames', f'{time.time() - t0:.0f}s')
