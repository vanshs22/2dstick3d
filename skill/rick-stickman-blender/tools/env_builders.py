"""env_builders: complete places, not props on a plane. One registry, used by the film spec (plain python) and by Blender.

    env_builders.ENVS                                   # the kinds
    L = env_builders.layout('exhibition_hall', d=40)    # no bpy: marks, line (near -> far), bounds, theme, stage. Shot design uses these numbers
    env_builders.build(ctx, 'exhibition_hall', d=40)    # bpy: builds it into the scene_templates Ctx
A scene spec uses it as  {"template": "env", "env": {"kind": "laboratory", "opts": {...}}, "assets": [story props], "shots": [...]}.

Every environment has: a dressed foreground edge, a clear action zone (`stage`), side structure that leads the eye along `line`, a closed far end, practical light where the place has it, and
at least three depth layers. Units metres, +Y away from the default camera, characters stand on `marks`. Add a place: a ROOMS row (rooms) or a builder function + a LAYOUT row, then `python3 tests/test_env.py`."""
import math, random

# ---------------------------------------------------------------------------------------------------------------- plain data
_R = lambda **k: k
# rooms: size, surfaces, windows (wall, centre along the wall, sill, width, height), dressing rows (kind, x, y, yaw, options)
ROOMS = {
    'parlour': _R(era='1940s', theme='warm_interior', size=(5.2, 5.4, 2.8), floor=('parquet', '#8a5a34'), wall=('plaster', '#b9a878'), dado=('wood', '#6a4428', 0.95), beams=0, win=[('right', 2.4, 0.9, 1.5, 1.4)], curtain='#7a2f2c', lamp='pendant_lamp', stage=(0.0, 2.6),
        dress=[('sideboard', -1.2, 5.1, 0, {}), ('bakelite_radio', -1.5, 5.1, 0, dict(z=.86)), ('table_lamp_tungsten', -.7, 5.1, 0, dict(z=.86)), ('picture', -1.2, 5.34, 0, dict(z=1.5)), ('cc0:mantel_clock_01', -1.1, 5.1, 0, dict(z=.86, height=.3)), ('armchair_1940s', 1.6, 3.9, -35, {}), ('cc0:ClassicNightstand_01', 2.1, 4.8, 180, dict(height=.6)), ('rotary_phone', 2.1, 4.8, 0, dict(z=.6)),
               ('rug', 0, 2.8, 0, dict(w=3.0, d=2.2, col='#7a2f2c')), ('cc0:wooden_bookshelf_worn', -2.25, 3.5, 90, dict(height=1.9)), ('cc0:potted_plant_01', 2.2, .7, 0, dict(height=1.0)), ('cc0:WoodenChair_01', -1.9, 1.2, 130, dict(height=.95)), ('cc0:Chandelier_01', 0, 2.7, 0, dict(z=1.95, height=.7))]),
    'living_room': _R(era='today', theme='warm_interior', size=(5.6, 5.4, 2.7), floor=('floorboards', '#a87c4f'), wall=('plaster', '#7fa3a0'), dado=None, beams=0, win=[('right', 2.6, 0.5, 2.2, 1.8)], curtain='#e8e0cf', lamp=None, stage=(0.0, 2.4),
        dress=[('sofa', -1.0, 4.7, 180, dict(color='#c0673f')), ('cc0:modern_arm_chair_01', 1.9, 4.2, 215, dict(height=.85)), ('cc0:modern_coffee_table_01', -.3, 3.3, 0, dict(length=1.1)), ('rug', -.2, 3.2, 0, dict(w=3.2, d=2.2, col='#d8cdb4')), ('picture', -1.0, 5.33, 0, dict(z=1.6, w=1.3, h=.8)), ('cc0:potted_plant_02', 2.3, 5.0, 0, dict(height=1.3)), ('cc0:steel_frame_shelves_01', -2.5, 2.7, 90, dict(height=1.9)), ('cc0:potted_plant_01', -2.3, .7, 0, dict(height=1.0))]),
    'office_modern': _R(era='today', theme='cool_interior', size=(9.0, 11.0, 3.0), floor=('carpet', '#4b5f78'), wall=('plaster', '#d9dde0'), dado=None, beams=0, win=[('right', 2.5, .5, 2.6, 2.0), ('right', 6.0, .5, 2.6, 2.0), ('right', 9.2, .5, 2.2, 2.0)], curtain=None, lamp='panel', stage=(0.0, 3.5),
        dress=[r for i, y in enumerate((3.2, 5.8, 8.4)) for sx in (-1, 1) for r in (('cc0:metal_office_desk', sx * 2.7, y, 90 * sx, dict(length=1.5)), ('cc0:classic_laptop', sx * 2.7, y, 90 * sx, dict(z=.76, length=.36)), ('cc0:desk_lamp_arm_01', sx * 2.8, y + .5, 90 * sx, dict(z=.76, height=.45)), ('cc0:modern_arm_chair_01', sx * 1.75, y, -90 * sx, dict(height=.95)))] +
              [('cc0:drawer_cabinet', -4.1, 1.8, 90, dict(height=1.2)), ('cc0:potted_plant_02', 3.9, 1.3, 0, dict(height=1.4)), ('cc0:potted_plant_01', -3.9, 10.2, 0, dict(height=1.3)), ('cc0:steel_frame_shelves_01', 0, 10.6, 0, dict(height=2.0)), ('clock', 1.8, 10.92, 0, dict(z=2.1))]),
    'laboratory': _R(era='1900s', theme='cool_interior', size=(7.0, 8.5, 3.6), floor=('floor_tile', '#c9c4b4'), wall=('plaster', '#8fa89a'), dado=('floor_tile', '#e4e2d8', 1.3), beams=0, win=[('right', 2.4, 1.2, 1.7, 1.9), ('right', 5.6, 1.2, 1.7, 1.9)], curtain=None, lamp='pendant_lamp', stage=(0.0, 3.0),
        dress=[('bench_lab', -2.6, 3.0, 90, dict(L=3.6)), ('bench_lab', 1.7, 6.2, 0, dict(L=3.0)), ('cc0:chemistry_set', -2.6, 2.5, 90, dict(z=.92, height=.55)), ('cc0:vintage_microscope', -2.5, 4.1, 60, dict(z=.92, height=.42)), ('cc0:bunsen_burner', 1.0, 6.1, 0, dict(z=.92, height=.2)), ('flasks', 1.9, 6.2, 0, dict(z=.92, seed=3)), ('flasks', -2.6, 1.7, 90, dict(z=.92, seed=5)), ('cc0:wooden_bookshelf_worn', -1.6, 8.2, 0, dict(height=2.2)), ('blackboard', 1.4, 8.42, 0, dict(z=1.3, legs=0)), ('cc0:WoodenChair_01', .6, 5.2, 170, dict(height=.95)), ('flasks', 3.0, 1.2, 0, dict(z=.92, seed=8)), ('bench_lab', 2.9, 1.0, 90, dict(L=1.6))]),
    'lab_1928': _R(lift=1.15, sat=0.86, era='1900s', theme='warm_afternoon_int', size=(4.8, 5.6, 3.4), floor=('floorboards', '#a3734a'), wall=('plaster', '#b3c8ae'), dado=None, beams=3, win=[('right', 3.0, 1.15, 1.3, 1.6)], curtain=None, lamp=None, stage=(0.0, 3.6), back=[(-1.62, -.18, 1.55, 2.95), (.8, 1.8, 0, 2.16)],
        dress=[('lab_shell', 0, 0, 0, {}), ('cc0:vintage_microscope', -1.55, 5.0, 30, dict(z=.92, height=.46))]),
    'ward_1928': _R(lift=1.3, sat=0.9, era='1900s', theme='dramatic_interior', size=(5.4, 7.0, 3.6), floor=('floorboards', '#565a72'), wall=('plaster', '#4c5c8c'), dado=None, beams=0, win=[], curtain=None, lamp=None, stage=(0.0, 3.6), dress=[('ward_shell', 0, 0, 0, {})]),
    'petri_world': _R(era='1900s', theme='warm_afternoon_int', size=(9.0, 9.0, 4.0), floor=('planks', '#241a14'), wall=('plaster', '#1a1614'), dado=None, beams=0, win=[], dof=34, curtain=None, lamp=None, stage=(0.0, 3.6), dress=[('agar_world', 0, 4.0, 0, {})]),
    'oxford_1940': _R(lift=1.2, sat=0.85, era='1900s', theme='warm_interior', size=(5.4, 5.6, 3.4), floor=('floorboards', '#6a4c34'), wall=('plaster', '#8f9a86'), dado=None, beams=0, win=[], curtain=None, lamp=None, stage=(0.0, 3.6), dress=[('oxford_lab', 0, 0, 0, {})]),
    'works_1943': _R(lift=1.12, sat=0.9, era='1900s', theme='factory_daylight', size=(6.4, 8.0, 4.0), floor=('floor_tile', '#9a9ca4'), wall=('brick', '#b4694a'), dado=None, beams=4, win=[], curtain=None, lamp=None, stage=(0.0, 3.6), dress=[('works', 0, 0, 0, {})]),
    'cutaway_1928': _R(era='1900s', theme='warm_interior', size=(5.0, 5.8, 3.8), floor=('planks', '#241a14'), wall=('plaster', '#1c1614'), dado=None, beams=0, win=[], curtain=None, lamp=None, stage=(0.0, 3.6), dress=[('cutaway', 0, 0, 0, {})]),
    'study_1930': _R(lift=1.2, sat=0.85, era='1900s', theme='warm_interior', size=(4.2, 5.6, 3.0), floor=('floorboards', '#6a4a30'), wall=('plaster', '#5f6a78'), dado=None, beams=0, win=[], curtain=None, lamp=None, stage=(0.0, 3.6), dress=[('study_shelf', 0, 0, 0, {})]),
    'sink_room': _R(era='1900s', theme='warm_afternoon_int', size=(4.6, 5.2, 3.2), floor=('floor_tile', '#c9b896'), wall=('plaster', '#86a596'), dado=('floor_tile', '#e4e2d8', 1.25), beams=0, win=[('right', 3.3, 1.15, 1.6, 1.6)], curtain=None, lamp='pendant_lamp', stage=(0.0, 3.6),
        dress=[('sink_counter', -.75, 4.82, 0, dict(L=3.0)), ('cc0:wooden_crate_01', -2.0, 3.2, 14, dict(height=.45)), ('cc0:vintage_microscope', -1.6, 4.82, 30, dict(z=.92, height=.46)), ('flasks', -2.05, 4.9, 0, dict(z=.92, seed=4))]),
    'workshop': _R(era='1900s', theme='warm_afternoon_int', size=(7.0, 8.5, 3.7), floor=('planks', '#8a6a48'), wall=('brick', '#93583f'), dado=None, beams=4, win=[('right', 2.6, 1.2, 1.9, 1.6), ('right', 5.8, 1.2, 1.9, 1.6)], curtain=None, lamp='pendant_lamp', stage=(0.0, 3.0),
        dress=[('workbench', -2.7, 3.2, 90, dict(L=2.8)), ('cc0:bench_vice_01', -2.45, 2.2, 90, dict(z=.92, height=.28)), ('cc0:hand_plane_no4', -2.6, 3.5, 40, dict(z=.92, length=.28)), ('cc0:handsaw_wood', -2.6, 4.1, 70, dict(z=.93, length=.6)), ('tool_rack', -1.9, 8.3, 0, {}), ('cc0:old_drill_press', 1.4, 7.6, 0, dict(height=1.9)), ('cc0:spinning_wheel_01', 2.6, 6.6, 220, dict(height=1.1)), ('cc0:ladder_sectioned_01', 3.2, 4.2, 90, dict(height=2.6)),
               ('cc0:wine_barrel_01', 2.8, 1.5, 0, dict(height=.95)), ('cc0:wooden_crate_01', -2.6, .9, 12, dict(height=.55)), ('cc0:metal_tool_chest', -.2, 7.9, 0, dict(height=.8)), ('crate_stack', 2.5, 7.9, 8, {}), ('shavings', -1.6, 3.0, 0, {})]),
    'office_period': _R(era='1900s', theme='warm_interior', size=(5.6, 6.0, 3.1), floor=('floorboards', '#6e482c'), wall=('plaster', '#5f7a62'), dado=('wood', '#5a3820', 1.1), beams=0, win=[('right', 2.8, 1.0, 1.5, 1.7)], curtain='#5a2a24', lamp='pendant_lamp', stage=(0.0, 2.5),
        dress=[('cc0:WoodenTable_01', .1, 4.2, 0, dict(length=1.8)), ('cc0:vintage_oil_lamp', .7, 4.2, 0, dict(z=.78, height=.42)), ('cc0:book_encyclopedia_set_01', -.5, 4.3, 0, dict(z=.78, height=.25)), ('cc0:WoodenChair_01', .1, 5.0, 0, dict(height=1.0)), ('cc0:wooden_bookshelf_worn', -2.0, 5.7, 0, dict(height=2.2)), ('cc0:drawer_cabinet', 2.3, 5.5, 200, dict(height=1.2)), ('picture', .3, 5.93, 0, dict(z=1.75, w=.9, h=.7)), ('rug', 0, 2.7, 0, dict(w=2.8, d=2.2, col='#6a2a2a')), ('cc0:mantel_clock_01', 2.3, 5.5, 200, dict(z=1.2, height=.35)), ('cc0:marble_bust_01', -2.4, 3.2, 100, dict(z=.0, height=.9))]),
}
# A 9:16 frame sees only ~3.5 m across at 6 m: rooms are built narrow and tall, so the walls and their dressing stay in the picture
FIT = dict(parlour=(4.0, 4.5), living_room=(4.2, 4.6), office_modern=(5.4, 9.0), laboratory=(4.6, 6.4), workshop=(4.8, 6.8), office_period=(4.2, 4.9))
EXTRA = dict(parlour=[('bookcase', 1.45, 4.3, 0, dict(w=.9, h=2.1, seed=2)), ('table', -1.45, .2, 0, dict(w=.7, d=.6, h=.7)), ('cc0:brass_vase_01', -1.45, .2, 0, dict(z=.7, height=.34))],
    living_room=[('bookcase', 1.45, 4.4, 0, dict(w=1.0, h=2.2, seed=5)), ('cc0:brass_vase_02', -.25, 2.85, 0, dict(z=.42, height=.25))],
    office_modern=[('bookcase', -1.6, 8.8, 0, dict(w=1.3, h=2.1, seed=7)), ('bookcase', 1.6, 8.8, 0, dict(w=1.3, h=2.1, seed=8)), ('picture', 0, 8.94, 0, dict(z=1.6, w=1.1, h=.8))],
    laboratory=[('bookcase', -1.3, 6.2, 0, dict(w=1.3, h=2.3, seed=3, jars=True)), ('picture', .1, 6.34, 0, dict(z=2.5, w=.5, h=.6)), ('flasks', -1.7, 3.4, 90, dict(z=.92, seed=11))],
    workshop=[('bookcase', .3, 6.6, 0, dict(w=1.4, h=2.0, seed=4, jars=True)), ('cc0:wooden_bucket_01', -.9, 1.2, 0, dict(height=.35)), ('hay_bale', 9, 99, 0, {})][:2],
    office_period=[('bookcase', -1.45, 4.75, 0, dict(w=1.2, h=2.2, seed=6)), ('bookcase', 1.45, 4.75, 0, dict(w=1.1, h=2.2, seed=9)), ('letters', -.2, 3.3, 0, dict(z=.79))])
for _k, (_w, _d) in FIT.items():
    _r = ROOMS[_k]; _a, _b, _c = _r['size']; _r['size'] = (_w, _d, _c); _r['stage'] = (_r['stage'][0], round(_r['stage'][1] * _d / _b, 2)); _r['win'] = [(q[0], round(q[1] * _d / _b, 2), q[2], round(min(q[3], 1.5), 2), q[4]) for q in _r['win']]
    _r['dress'] = [(k, round(x * _w / _a, 2), round(y * _d / _b, 2), yw, o) for k, x, y, yw, o in _r['dress'] if 'bookshelf' not in k and not (k.startswith('cc0:steel_frame'))] + EXTRA[_k]
# exteriors and big halls: line near -> far, stage centre, camera bounds, theme
LAYOUT = {
    'street_1900s': _R(era='1900s', theme='bright_day', line=((0, 0), (0, 36)), stage=(0.6, 9.0), bounds=(-4.4, 4.4, -9, 34, .3, 8), ext=True),
    'street_modern': _R(era='today', theme='bright_day', line=((0, 0), (0, 42)), stage=(7.2, 9.0), bounds=(-9.5, 9.5, -12, 40, .3, 14), ext=True),
    'station': _R(era='1900s', theme='bright_day', z=.95, line=((1.2, 0), (0.4, 34)), stage=(2.2, 8.0), bounds=(-1.0, 6.4, -8, 32, .3, 9), ext=True),
    'forest': _R(era='any', theme='bright_day', line=((0, 0), (0, 40)), stage=(0, 8.0), bounds=(-12, 12, -8, 34, .3, 12), ext=True, template='forest'),
    'mountain': _R(era='any', theme='bright_day', line=((0, 0), (6, 60)), stage=(0.5, 9.0), bounds=(-14, 14, -10, 40, .3, 16), ext=True),
    'beach': _R(era='any', theme='bright_day', line=((0, 0), (-3, 50)), stage=(0.5, 8.0), bounds=(-12, 12, -9, 22, .3, 12), ext=True),
    'farm': _R(era='any', theme='warm_afternoon', line=((0, 0), (0, 40)), stage=(0.6, 9.0), bounds=(-9, 9, -9, 26, .3, 12), ext=True),
    'desert': _R(era='any', theme='bright_day', line=((0, 0), (0, 50)), stage=(0.5, 8.0), bounds=(-12, 12, -9, 30, .3, 16), ext=True),
    'drop_tower': _R(era='today', theme='bright_day', line=((0, 0), (0, 40)), stage=(0.0, 8.0), bounds=(-12, 12, -14, 30, .3, 22), ext=True),
    'factory': _R(era='1900s', theme='factory_daylight', key_scale=.5, line=((0, 2), (0, 32)), stage=(0, 9.0), bounds=(-6.0, 6.0, 1.2, 33, .3, 5.8), ext=False),
    'exhibition_hall': _R(era='1850s', theme='hall_daylight', line=((0, 0), (0, 40)), stage=(0, 14.0), bounds=(-9.0, 9.0, -7, 38, .3, 13), ext=False),
    'venice_canal': _R(era='any', theme='golden_hour', line=((5.6, 0), (0, 60)), stage=(5.6, 6.0), bounds=(-4.0, 7.2, -14, 60, -.2, 30), ext=True),
    'lagoon': _R(era='any', theme='dawn', line=((0, 0), (0, 150)), stage=(0, 6.0), bounds=(-30, 30, -14, 40, .2, 40), ext=True),
    'section_yard': _R(era='any', theme='golden_hour', line=((0, -10), (0, 60)), stage=(0, 0.0), bounds=(-14, 14, -30, 3, -8, 24), ext=True),
    'timber_valley': _R(era='any', theme='bright_day', line=((0, 0), (0, 80)), stage=(-4.0, 6.0), bounds=(-30, 30, -14, 60, .2, 40), ext=True),
}
ENVS = list(LAYOUT) + list(ROOMS)


def layout(kind, **o):
    """numbers for shot design, no bpy. marks: A centre, B / C left and right of it (0.9 m), D behind, E foreground edge, F far."""
    if kind in ROOMS:
        r = ROOMS[kind]; w, d, h = r['size']; sx, sy = r['stage']; m = dict(theme=r['theme'], era=r['era'], ext=False, line=((0, .4), (0, d - .5)), stage=(sx, sy), key_scale=.17, z=0.0, bounds=(-w / 2 + .25, w / 2 - .25, -4.2, d - .3, .25, h - .3), size=r['size'])
    else: m = dict(z=0.0, key_scale=1.0); m.update(LAYOUT[kind])
    m.update({k: v for k, v in o.items() if k in ('theme', 'stage', 'bounds', 'line')}); x, y = m['stage']
    m['marks'] = dict(A=(x, y), B=(x - .9, y + .1), C=(x + .9, y + .1), D=(x - .4, y + 1.6), E=(x + .8, y - 2.6), F=(x, y + 6.0)); m['kind'] = kind; return m


# ---------------------------------------------------------------------------------------------------------------- Blender side
def _prop(ctx, kind, x, y, yaw=0, z=0.0, layer='supporting_structures', **o):
    """any catalogue kind, or 'cc0:<id>' for a Poly Haven model (height= / length= in metres). A model that is not fetched leaves a note, not a crash."""
    if not kind.startswith('cc0:'): return ctx.put(kind, (x, y), yaw, z, layer=layer, **o)
    import cc0
    try: r = cc0.model(kind[4:], height=o.get('height'), length=o.get('length'))
    except FileNotFoundError as e: print('ENV', e); ctx.missing = getattr(ctx, 'missing', []) + [kind]; return None
    r.location = (x, y, z); r.rotation_euler = (0, 0, math.radians(yaw)); ctx.roots.append(r); ctx.layers[layer] += 1
    if z > .02: r['support_z'] = z
    return r


def _area(name, loc, target, energy, col, sx, sy):
    import bpy, sbl; from mathutils import Vector
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = sbl.hexlin(col)[:3]; l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; o = bpy.data.objects.new(name, l); sbl.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o


def _sun(ctx, d, energy=4.0, col='#fff0d8', soft=1.2):
    """sun through windows / a glass roof: light pools and long shadows on the floor (interiors without them look like a box with a lamp in it)"""
    import bpy, sbl; from mathutils import Vector
    l = bpy.data.lights.new('env_sun', 'SUN'); l.energy = energy; l.angle = math.radians(soft); l.color = sbl.hexlin(col)[:3]; o = bpy.data.objects.new('env_sun', l); sbl.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); return o


def room(ctx, R):
    """a room with construction: skirting, dado panelling or tiles, real window openings with frames, curtains and a bright outside, ceiling with cornice or beams, lamps, sun pools, dressing. The front wall is left out for the camera."""
    import sbl, materials_lib as ml
    m = lambda k, c, r, **o: ml.get(k, c, region=r, **o); w, d, h = R['size']; t = .16; wm = m(R['wall'][0], R['wall'][1], 'wall'); wood = m('wood', '#efe4cc', 'trim'); B = lambda n, s, l, mt, bv=0.0: sbl.box(n, size=s, loc=l, mat=mt, bevel=bv)
    B('floor', (w + 2 * t, d + 6, .1), (0, d / 2 - 3, -.05), m(R['floor'][0], R['floor'][1], 'floor')); B('ceiling', (w + 2 * t, d + 5, .1), (0, d / 2 - 2.5, h + .05), m('plaster', '#efe9dc', 'ceiling'))
    if R.get('era') == 'today' and R.get('lamp') == 'panel':   # offices and lobbies, not homes: a suspended ceiling: tiles between thin rails, flat light panels let into it
        tr, gl = m('metal', '#d7dade', 'ceil_rail'), sbl.principled('ceil_light', '#fffaf0', emit='#fff4e2', emit_strength=2.6); [B('crail', (.024, d + 1, .012), (-w / 2 + (k + .5) * .6, d / 2 - .5, h - .006), tr) for k in range(int(w / .6) + 1)]; [B('crail', (w, .024, .012), (0, .6 * k - .6, h - .006), tr) for k in range(int(d / .6) + 2)]
        nx = max(1, round(w / 2.4)); [B('cpanel', (.56, 1.16, .014), (-w / 2 + (int((i + .5) * w / nx / .6) + 1) * .6, 1.2 + 2.4 * j, h - .008), gl) for i in range(nx) for j in range(int(d / 2.4))]
    at_ = -w / 2 - t
    for x0, x1, z0, z1 in sorted(R.get('back', [])) + [(w / 2 + t, w / 2 + t, 0, h)]:
        if x0 > at_: B('wall_back', (x0 - at_, t, h), ((at_ + x0) / 2, d + t / 2, h / 2), wm)
        if x1 > x0 and z0 > 0: B('wall_back', (x1 - x0, t, z0), ((x0 + x1) / 2, d + t / 2, z0 / 2), wm)
        if x1 > x0 and h > z1: B('wall_back', (x1 - x0, t, h - z1), ((x0 + x1) / 2, d + t / 2, (h + z1) / 2), wm)
        at_ = x1
    B('wall_left', (t, d + 5, h), (-w / 2 - t / 2, d / 2 - 2.5, h / 2), wm)
    y0 = -5.0; cuts = sorted((c - ww / 2, c + ww / 2, sill, sill + hh) for side, c, sill, ww, hh in R['win'])   # right wall with openings
    X = w / 2 + t / 2; at = y0
    for a, b, z0, z1 in cuts:
        B('wall_right', (t, a - at, h), (X, (a + at) / 2, h / 2), wm); B('wall_right', (t, b - a, z0), (X, (a + b) / 2, z0 / 2), wm); B('wall_right', (t, b - a, h - z1), (X, (a + b) / 2, (h + z1) / 2), wm); at = b
        for yy in (a, (a + b) / 2, b): B('win_fr', (t + .06, .06, z1 - z0 + .06), (X, yy, (z0 + z1) / 2), wood, .006)
        for zz in (z0, z0 + (z1 - z0) * .62, z1): B('win_fr', (t + .06, b - a + .06, .06), (X, (a + b) / 2, zz), wood, .006)
        B('win_sill', (.34, b - a + .3, .05), (w / 2 - .08, (a + b) / 2, z0 - .03), wood, .01); _area('win_light', (X + .5, (a + b) / 2, (z0 + z1) / 2), (0, (a + b) / 2, .6), 26 * (b - a) * (z1 - z0), '#eaf2ff', b - a, z1 - z0)
        if R.get('curtain'):
            cm = m('fabric', R['curtain'], 'curtain'); B('rail', (.03, b - a + .9, .03), (w / 2 - .1, (a + b) / 2, z1 + .16), m('metal', '#8a6a34', 'rail'))
            for s in (a - .16, b + .16):
                for k in range(5): o = sbl.cylinder('curtain', r=.06, h=z1 - max(.1, z0 - .7) + .15, loc=(w / 2 - .1, s + (k - 2) * .085, (z1 + max(.1, z0 - .7)) / 2 + .06), mat=cm, seg=12)
    B('wall_right', (t, d - at, h), (X, (d + at) / 2, h / 2), wm)
    if R.get('dado'):
        dk, dc, dh = R['dado']; dm = m(dk, dc, 'dado'); cap = m('wood', '#4a2e1a' if dk == 'wood' else '#efe4cc', 'dadocap')
        B('dado', (w, .03, dh), (0, d - .015, dh / 2), dm); B('dado', (.03, d + 5, dh), (-w / 2 + .015, d / 2 - 2.5, dh / 2), dm); B('dadocap', (w, .06, .05), (0, d - .03, dh), cap, .008); B('dadocap', (.06, d + 5, .05), (-w / 2 + .03, d / 2 - 2.5, dh), cap, .008)
        lo = min([z for _, _, z, _ in cuts] + [dh]); B('dado', (.03, d + 5, min(dh, lo - .06)), (w / 2 - .015, d / 2 - 2.5, min(dh, lo - .06) / 2), dm)
        if dk == 'wood':
            for i in range(int(w / .55) + 1): B('stile', (.06, .05, dh), (-w / 2 + .05 + i * (w - .1) / int(w / .55), d - .03, dh / 2), cap, .006)
            for i in range(int(d / .55) + 1): B('stile', (.05, .06, dh), (-w / 2 + .03, i * d / int(d / .55), dh / 2), cap, .006)
    sk = m('wood', '#4a2e1a' if R.get('dado') and R['dado'][0] == 'wood' else '#efe4cc', 'skirt'); at_ = -w / 2
    for x0, x1, z0, _z in sorted(R.get('back', [])) + [(w / 2, w / 2, 0, 0)]:   # not across a doorway: somebody walks through it
        if z0 == 0:
            if x0 - at_ > .02: B('skirt', (x0 - at_, .05, .13), ((at_ + x0) / 2, d - .025, .065), sk, .008)
            at_ = x1
    B('skirt', (.05, d + 5, .13), (-w / 2 + .025, d / 2 - 2.5, .065), sk, .008); B('skirt', (.05, d + 5, .13), (w / 2 - .025, d / 2 - 2.5, .065), sk, .008)
    if R.get('beams'):
        bm = m('planks', '#4e341f', 'beam'); [B('beam', (w, .24, .28), (0, (i + .5) * d / R['beams'], h - .14), bm, .015) for i in range(R['beams'])]
        for x in (-w * .22, w * .22): B('joist', (.12, d + 5, .12), (x, d / 2 - 2.5, h - .34), bm, .01)
    else: B('cornice', (w, .1, .1), (0, d - .05, h - .05), wood, .02); B('cornice', (.1, d + 5, .1), (-w / 2 + .05, d / 2 - 2.5, h - .05), wood, .02)
    if R.get('lamp') == 'panel':
        for i in range(3):
            for sx in (-1, 1): sbl.box('panel', size=(1.2, .6, .03), loc=(sx * 1.9, (i + .5) * d / 3, h - .02), mat=sbl.principled('panel_e', '#ffffff', emit='#f4f8ff', emit_strength=5.0))
        _area('panel_light', (0, d / 2, h - .06), (0, d / 2, 0), 190, '#f4f8ff', w * .6, d * .7)
    elif R.get('lamp'):
        if not any('handelier' in k for k, *_ in R['dress']):   # one kind of ceiling lamp per room
          for y in ([d * .45] if d < 6.5 else [d * .3, d * .7]): _prop(ctx, R['lamp'], 0 if d >= 6.5 else 1.0, y, 0, h - .0, layer='lighting')
        import bpy
        for y in ([d * .45] if d < 6.5 else [d * .3, d * .7]):
            l = bpy.data.lights.new('env_lamp', 'POINT'); l.energy = 28; l.color = (1, .85, .66); l.shadow_soft_size = .12; o = bpy.data.objects.new('env_lamp', l); sbl.link(o); o.location = (0 if d >= 6.5 else 1.0, y, h - .95)
    _sun(ctx, (-.80, .25, -.62), 6.0)
    sbl.plane('outside', size=(12, 30), loc=(w / 2 + 14, d / 2, -.4), mat=ml.get('grass', '#6f8f4a', region='garden')); [ctx.put('tree_oak', (w / 2 + 9 + i % 2 * 4, y), seed=i + 2, h=6.5, layer='background') for i, y in enumerate((-2, 3, 8, 12))]
    for k, x, y, yaw, o in R['dress']: _prop(ctx, k, x, y, yaw, **o)
    ctx.layers['main_structures'] += 4; ctx.layers['midground'] += 1; ctx.layers['foreground'] += 1


def terrain(name, x0, x1, y0, y1, fn, mats, pick, step=1.0):
    """height-field ground: z = fn(x, y); pick(x, y, z, slope) -> index into mats. Smooth shaded."""
    import bpy, bmesh, sbl
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1; bm = bmesh.new(); V = [[bm.verts.new((x0 + i * (x1 - x0) / (nx - 1), y0 + j * (y1 - y0) / (ny - 1), 0)) for i in range(nx)] for j in range(ny)]
    for r in V:
        for v in r: v.co.z = fn(v.co.x, v.co.y)
    for j in range(ny - 1):
        for i in range(nx - 1): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    bm.normal_update(); me = bpy.data.meshes.new(name)
    for f in bm.faces: c = f.calc_center_median(); f.material_index = pick(c.x, c.y, c.z, 1 - f.normal.z); f.smooth = True
    bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(name, me); sbl.link(o); return o


def ribbon(name, pts, w, fn, mat, lift=.03, step=.6, jitter=.12):
    """a path laid on the terrain: smooth edges with a little wander, never the staircase of coloured terrain faces"""
    import bpy, bmesh, sbl
    bm = bmesh.new(); prev = None; d = 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(1, int(L / step)); ux, uy = (bx - ax) / L, (by - ay) / L
        for i in range(n):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n; row = []
            for k in (-1, -.5, 0, .5, 1): q = w / 2 * k + (jitter * _n2(x + k * 9, y, .5) if abs(k) == 1 else 0); X, Y = x - uy * q, y + ux * q; row.append(bm.verts.new((X, Y, fn(X, Y) + lift - (.05 if abs(k) == 1 else 0))))
            if prev: [bm.faces.new((prev[j], prev[j + 1], row[j + 1], row[j])) for j in range(4)]
            prev = row
    for f in bm.faces: f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); sbl.link(o); return o


def _n2(x, y, f=1.0, s=0.0):
    from mathutils import noise, Vector
    return noise.fractal(Vector((x * f + s, y * f - s, s)), 1.0, 2.1, 4)


def _shops(ctx, x, yaw, ys, seed, kinds=None):
    cols = [('#93503a', '#1f3a2c', 'HOLLOWAY  GROCER', '#2f6a4a'), ('#a98a5c', '#5a1f1f', 'E. PRICE  DRAPER', '#a63a30'), ('#7d4232', '#1f2f4a', 'BELL  CHEMIST', '#2f5a8a'), ('#b4785a', '#3a2a1a', 'J. COLE  BAKER', '#c98a2a'), ('#8a8272', '#2a3a3a', 'HART  TOOLS', '#5a6a3a'), ('#9c5a44', '#4a2a10', 'WARD  TOBACCO', '#7a3a5a')]
    for i, y in enumerate(ys): c = cols[(i + seed) % 6]; ctx.put('period_shopfront', (x, y), yaw, w=6.5, wall_col=c[0], fascia=c[1], sign=c[2], awning=c[3], floors=2 + (i + seed) % 2, seed=seed * 7 + i, layer='main_structures')


def street_1900s(ctx):
    """a shopping street running away from the camera: both building lines, awnings, lamps, goods on the pavement, traffic, church closing the end"""
    import materials_lib as ml, sbl
    r = ctx.put('cobble_road', (0, 24), 90, L=84, W=6.4, layer='terrain'); G = lambda k, c, s, l, reg: sbl.box(reg, size=s, loc=l, mat=ml.get(k, c, region=reg))
    for s in (-1, 1): G('paving', '#a8a094', (2.6, 84, .16), (s * 4.7, 24, .0), 'pavement'); sbl.plane('yard', size=(20, 60), loc=(s * 26, 24, -.02), mat=ml.get('soil', '#7a6a52', region='yard'))
    _shops(ctx, -10.4, 90, (-9.6, -3, 3.6, 10.2, 16.8, 23.4, 30, 36.6), 1); _shops(ctx, 10.4, -90, (-9.6, -3, 3.6, 10.2, 16.8, 23.4, 30, 36.6), 4)
    ctx.put('cobble_road', (0, 50), 0, L=60, W=8, layer='terrain'); ctx.put('church', (0, 66), 0, layer='background'); [ctx.put('house', (x, 60), 0, wall='brick', wall_col=c, floors=2, seed=i, layer='background') for i, (x, c) in enumerate(((-24, '#a08a6a'), (-14, '#93583f'), (14, '#a0563e'), (24, '#b09a78')))]
    for y in (1, 13, 25): _prop(ctx, 'gas_lamp', -3.75, y); _prop(ctx, 'gas_lamp', 3.75, y + 6, 180)
    _prop(ctx, 'horse_carriage', -1.5, 21, -90, layer='midground'); _prop(ctx, 'hand_cart', 2.4, 15.5, 80, layer='midground'); _prop(ctx, 'horse_carriage', 1.5, 34, 90, layer='background')
    for k, x, y, yw, o in (('cc0:wine_barrel_01', -5.3, 2.2, 0, dict(height=.95)), ('cc0:wooden_crate_01', -5.2, 3.3, 14, dict(height=.5)), ('cc0:wooden_crate_02', -5.3, 4.2, -8, dict(height=.45)), ('milk_churn', 4.6, 3.6, 0, {}), ('milk_churn', 5.1, 3.9, 0, {}), ('cc0:wine_barrel_01', 5.2, 11.4, 0, dict(height=.95)), ('cc0:wooden_crate_02', 5.2, 12.5, 20, dict(height=.45)),
                           ('cc0:wicker_basket_01', -5.0, 9.2, 0, dict(height=.4)), ('cc0:wooden_crate_01', -5.3, 10.1, 0, dict(height=.5)), ('cc0:potted_plant_01', 5.3, 7.8, 0, dict(height=.9)), ('cc0:wooden_crate_01', 4.9, -3.4, 30, dict(height=.55))): _prop(ctx, k, x, y, yw, .08, layer='foreground', **o)


def street_modern(ctx):
    """a city street running away: asphalt with lane marks, wide paving, shop units under flats, trees in pits, parked and moving cars, signals, towers behind"""
    import materials_lib as ml, sbl
    ctx.put('road', (0, 30), 90, L=100, W=8.0, kerb=True, lines=True, layer='terrain')
    for i in range(8): sbl.box('crossing', size=(.5, 2.6, .008), loc=(-3.5 + i, .6, .022), mat=ml.get('painted_metal', '#e9e6dc', region='roadpaint', rough=.7))   # a zebra crossing: people cross where people may
    for s in (-1, 1): sbl.box('pavement', size=(6.0, 100, .16), loc=(s * 7.2, 30, 0), mat=ml.get('paving', '#b9b3a8', region='pavement'))
    P = [('#c9b79a', '#2f6f73', 'CAFE LUNA', '#c0563c'), ('#8f4a38', '#26282c', 'BOOKS', '#2f5a8a'), ('#dcd6c8', '#a63a30', 'PIZZA', '#a63a30'), ('#6f7f86', '#2a3a5a', 'CYCLES', '#d0a030'), ('#b06a4a', '#1f3a2c', 'FLOWERS', '#3f7a4a')]
    for s in (-1, 1):
        for i in range(7): c = P[(i + (s > 0) * 2) % 5]; ctx.put('shop_modern', (s * 14.2, -9 + i * 8.0), -90 * s, wall_col=c[0], fascia=c[1], sign=c[2], awning=c[3], floors=3 + (i * 2 + (s > 0)) % 3, layer='main_structures')
        for i in range(4): _prop(ctx, 'tree_birch' if i % 2 else 'tree_oak', s * 5.1, 4 + i * 11.0 + (s > 0) * 5, 0, .08, h=5.2, seed=i + 3 + s, layer='midground')
        for i in range(3): _prop(ctx, 'street_light_led', s * 4.7, -1 + i * 15 + (s > 0) * 7, 0 if s < 0 else 180, h=6.5)
    for x, y, z in ((-20, 74, 30), (2, 86, 60), (22, 78, 10)): ctx.put('glass_tower', (x, y), 0, seed=int(z), layer='background')
    for k, x, y, yw, o in (('modern_sedan', -2.0, 11, -90, dict(color='#b3342a')), ('modern_sedan', 2.0, 21, 90, dict(color='#2f5f8f')), ('modern_sedan', -2.0, 32, -90, dict(color='#e0b23a')), ('traffic_light', 4.6, 27, 90, {}), ('bin_street', 5.0, 6.4, 0, {}), ('cafe_table', 8.6, 7.2, 0, {}), ('cafe_table', 8.8, 9.4, 0, {}), ('cc0:outdoor_table_chair_set_01', -8.4, 6.0, 90, dict(length=1.8)), ('bus_stop', -5.6, 18, 90, {}), ('cc0:planter_box_01', 5.2, 1.0, 90, dict(length=1.3)), ('cc0:fire_hydrant', -4.9, 1.6, 0, dict(height=.75)), ('mailbox', 5.0, 13.5, -90, {})): _prop(ctx, k, x, y, yw, .0 if 'sedan' in k else .08, layer='midground', **o)


def station(ctx):
    """a country railway station seen along its platform: train at the platform edge, canopy with posts, station house, luggage, signal and water tower, line running to the hills"""
    import materials_lib as ml, sbl, rail_assets as ra
    # rail_assets.track runs along X; the station uses its own straight track along Y
    b = sbl.box('ballast', size=(4.4, 150, .22), loc=(-3.2, 40, .06), mat=ml.get('gravel', '#77716a', region='ballast')); st = ml.get('metal', '#8a8078', region='rail'); wd = ml.get('planks', '#4a3526', region='sleeper'); b['no_occlude'] = True
    for i in range(110): sbl.box('sleeper', size=(2.5, .24, .14), loc=(-3.2, -20 + i * .75, .2), mat=wd)
    for s in (-1, 1): sbl.box('rail', size=(.07, 150, .15), loc=(-3.2 + s * .7175, 40, .34), mat=st)
    sbl.box('platform', size=(8.6, 62, .9), loc=(3.6, 20, .45), mat=ml.get('brick', '#8a5a46', region='platform')); sbl.box('platform_top', size=(8.6, 62, .06), loc=(3.6, 20, .92), mat=ml.get('paving', '#b0a798', region='paving')); sbl.box('platform_edge', size=(.45, 62, .065), loc=(-.5, 20, .925), mat=ml.get('stone', '#e2dccb', region='edge'))
    z = .95; lo = ctx.put('steam_loco', (-3.2, 20), 90, .41, layer='main_structures'); ctx.put('carriage', (-3.2, 7.0), 90, .41, layer='main_structures')
    ctx.put('station_canopy', (4.4, 16), 90, .06, L=26, layer='main_structures'); ctx.put('period_shopfront', (12.2, 9), -90, z, w=8, d=8, floors=2, wall_col='#a5644a', fascia='#5a1f1f', sign='STATION  MASTER', layer='main_structures'); ctx.put('period_shopfront', (12.2, 18), -90, z, w=8, d=8, floors=2, wall_col='#a5644a', fascia='#5a1f1f', sign='WAITING  ROOM', layer='main_structures')
    for k, x, y, yw, o in (('bench', 5.6, 5.2, -90, {}), ('bench', 5.6, 12.8, -90, {}), ('luggage', 4.9, 2.6, 15, dict(seed=1)), ('luggage', 1.0, 13.4, -20, dict(seed=4)), ('milk_churn', 1.0, 3.6, 0, {}), ('milk_churn', 1.5, 3.9, 0, {}), ('hand_cart', 5.0, 20.5, 80, {}), ('gas_lamp', .8, 1.2, 90, {}), ('gas_lamp', .8, 30, 90, {}), ('cc0:wine_barrel_01', 5.6, 24, 0, dict(height=.95)), ('cc0:wooden_crate_01', 5.4, 25.2, 12, dict(height=.6))): _prop(ctx, k, x, y, yw, z, layer='midground', **o)
    ctx.put('semaphore_signal', (-6.4, 36), 90, layer='background'); ctx.put('water_tower', (-10, 46), 0, layer='background')
    _countryside(ctx, y0=-20, clear=lambda x, y: -7.5 < x < 18 and -16 < y < 54 or -6 < x < 0)


def _countryside(ctx, y0=-20, clear=lambda x, y: False, hills=True, grass='#7f9a4e', trees=('tree_oak', 'tree_poplar', 'tree_birch'), n=70, tufts=900, flat=26):
    """rolling land behind any exterior set: height-field hills with fields, hedgerow trees, tufts near the camera. `clear` keeps it off the built ground."""
    import materials_lib as ml, assets_lib as al
    fn = lambda x, y: 0.0 if clear(x, y) else -.04 + (max(0, abs(x) - flat) ** 1.25 * .05 + max(0, y - 62) ** 1.15 * .055) * (1 + .5 * _n2(x, y, .02)) + .1 * _n2(x, y, .11)
    m = [ml.get('grass', grass, region='field', tsize=5.0), ml.get('grass', '#a9a552', region='field2', tsize=5.0), ml.get('soil', '#8a6a44', region='field3', tsize=4.0), ml.get('grass', '#5f8444', region='field4', tsize=5.0)]
    if hills: terrain('land', -190, 190, y0, 300, fn, m, lambda x, y, z, s: 0 if abs(x) < 24 and y < 60 else [0, 1, 3, 2, 0, 3][int(((x + 400) // 34) * 7 + ((y + 200) // 40) * 3) % 6], step=4.0); ctx.layers['background'] += 1; ctx.layers['terrain'] += 1
    av = lambda x, y: clear(x, y) or ctx.avoid(x, y); near = lambda x, y: y < 52 and abs(x) < 42; tv = lambda x, y: av(x, y) or abs(x) < 9 and y < 60   # a scaled-up tree has scaled-up leaves: near ones are full trees at life size
    ctx.layers['vegetation'] += len(al.scatter(list(trees), (-40, 40, 6, 50), n // 4, avoid=tv, seed=6, scale=(.9, 1.2), lod='mid', ground_z=fn)) + len(al.scatter(list(trees), (-95, 95, 6, 170), n - n // 4, avoid=lambda x, y: tv(x, y) or near(x, y), seed=5, scale=(1.0, 1.5), lod='lo', ground_z=fn))
    if tufts: ctx.layers['foreground'] += len(al.scatter(['tuft'], (-16, 16, -9, 22), tufts, avoid=av, seed=8, scale=(.8, 1.7), ground_z=fn)) + len(al.scatter(['flower_patch', 'bush'], (-18, 18, -8, 30), 26, avoid=av, seed=9, scale=(.5, 1.0), ground_z=fn))
    return fn


def mountain(ctx):
    """alpine valley: a path climbing past a cabin, boulders and pines, a stream, snow peaks closing the frame"""
    import materials_lib as ml, assets_lib as al, sbl
    px = lambda y: 6 * math.sin(y * .05) * min(1, max(0, y - 6) / 20)
    def fn(x, y):
        base = max(0, y - 8) * .035 + max(0, abs(x - px(y)) - 7) ** 1.2 * .16 * (.7 + .5 * _n2(x, y, .03)); r = math.hypot(x * .8, y - 190) ; pk = max(0, 96 - abs(y - 175) * .9) * (.55 + .75 * abs(_n2(x, 0, .012, 3.1))) if y > 70 else 0
        return base + pk * min(1, (y - 70) / 60 if y > 70 else 0) + .25 * _n2(x, y, .12) * min(1, abs(x - px(y)) / 5)
    m = [ml.get('grass', '#7c9a4a', region='alp', tsize=4.0), ml.get('rock', '#8a8580', region='rock', tsize=9.0), ml.get('snow', '#eef4fb', region='snow', tsize=8.0), ml.get('gravel', '#b3a183', region='path')]
    terrain('land', -150, 150, -16, 230, fn, m, lambda x, y, z, s: 2 if z > 38 + 9 * _n2(x, y, .06) and s < .5 else 1 if s > .24 or z > 30 else 0, step=1.6); ribbon('path', [(px(y), y) for y in range(-12, 84, 2)], 2.3, fn, m[3], lift=.09); ctx.layers['terrain'] += 1; ctx.layers['background'] += 1
    av = lambda x, y: abs(x - px(y)) < 3.2 or ctx.avoid(x, y) or 3.2 < x < 14 and 16 < y < 30
    ctx.layers['vegetation'] += len(al.scatter(['tree_pine'], (-70, 70, 6, 92), 150, avoid=lambda x, y: av(x, y) or abs(x - px(y)) < 7, seed=4, scale=(.8, 1.7), ground_z=fn, lod='lo')); ctx.layers['foreground'] += len(al.scatter(['rock'], (-14, 14, -7, 40), 46, avoid=av, seed=6, scale=(.6, 2.6), ground_z=fn)) + len(al.scatter(['tuft'], (-14, 14, -8, 24), 900, avoid=lambda x, y: abs(x - px(y)) < 1.5, seed=7, scale=(.7, 1.5), ground_z=fn)) + len(al.scatter(['flower_patch'], (-10, 10, -5, 20), 22, avoid=av, seed=2, scale=(.5, .9), ground_z=fn))
    ctx.put('cabin', (8.6, 23), -60, fn(8.6, 23) - .1, layer='main_structures'); ctx.put('sign_post', (2.4, 5.2), 0, fn(2.4, 5.2), text='SUMMIT', col='#7a5a34', layer='foreground'); [ctx.put('fence', (-4.6, 2 + i * 6.0), 90, fn(-4.6, 2 + i * 6.0) - .05, layer='foreground', col='#8a6a48') for i in range(3)]
    ctx.ground_fn = fn


def beach(ctx):
    """a bay: dry sand, wet band, foam lines, sea to the horizon, palms, headland, boat, parasol and towels"""
    import materials_lib as ml, assets_lib as al, sbl
    shore = lambda x: 17 + 2.2 * math.sin(x * .09) - .12 * x
    def fn(x, y): d = shore(x) - y; hl = max(0, 26 - math.hypot((x - 62) * .7, (y - 80) * .5)) * (.8 + .5 * _n2(x, y, .05)); return (d * .045 if d < 10 else .45 + (d - 10) * .06) + .06 * _n2(x, y, .25) * (d > 3) + hl
    m = [ml.get('sand', '#ecd6a4', region='sand'), ml.get('wet_sand', '#b99c70', region='wetsand'), ml.get('rock', '#8a7d6c', region='rock', tsize=7.0), ml.get('grass', '#7a9a4c', region='dune')]
    terrain('land', -90, 120, -14, 130, fn, m, lambda x, y, z, s: 2 if z > 1.7 and s > .12 and y > 30 else 3 if z > 2 and y > 30 else 1 if y > shore(x) - 3.0 else 0, step=1.0)
    sbl.plane('sea_far', size=(700, 500), loc=(0, 520, -.12), mat=ml.get('water', '#1f86ad', region='sea')); sbl.plane('sea_near', size=(110, 9), loc=(0, 27, -.05), mat=ml.get('water', '#5fc4c4', region='shallow')); foam = ml.get('snow', '#ffffff', region='foam')
    import bpy, bmesh
    for k, (off, wd) in enumerate(((.3, .55), (3.0, .4), (6.6, .5), (12, .6))):
        bm = bmesh.new(); prev = None
        for i in range(141):
            x = -70 + i; y = shore(x) + off + .5 * math.sin(x * .5 + k * 2) + .3 * _n2(x, k, .4); w_ = wd * (.5 + .7 * abs(_n2(x, k * 9, .3))); a = bm.verts.new((x, y, .02 + .015 * k)); b = bm.verts.new((x, y + w_, .02 + .015 * k))
            if prev: bm.faces.new((prev[0], a, b, prev[1]))
            prev = (a, b)
        me = bpy.data.meshes.new('foam'); bm.to_mesh(me); bm.free(); me.materials.append(foam); sbl.link(bpy.data.objects.new('foam', me))
    for x, y, h in ((-5.6, 2.0, 6.5), (-7.4, 6.5, 7.6), (6.6, 4.5, 7.0), (9.5, 1.0, 6.0), (-11, 1, 7.0)): ctx.put('palm', (x, y), x * 20, fn(x, y) - .1, h=h, seed=int(x * 7) % 9, layer='vegetation')
    for k, x, y, yw, o in (('parasol', -2.4, 9.0, 0, {}), ('towel', -2.2, 7.6, 12, {}), ('towel', 3.2, 6.2, -20, dict(col='#2f7fae')), ('rowboat', 5.4, 13.4, 62, {}), ('cc0:wooden_crate_02', 3.9, 2.0, 25, dict(height=.45)), ('lighthouse', 58, 78, 0, {})): _prop(ctx, k, x, y, yw, fn(x, y) - .02, layer='midground', **o)
    ctx.layers['foreground'] += len(al.scatter(['rock'], (-10, 10, -6, 12), 14, avoid=lambda x, y: abs(x) < 2.6, seed=3, scale=(.25, .7), ground_z=fn)) + len(al.scatter(['tuft'], (-14, 14, -9, 3), 260, avoid=lambda x, y: abs(x) < 3, seed=4, scale=(1, 2), ground_z=fn)); ctx.layers['terrain'] += 1; ctx.layers['background'] += 2; ctx.ground_fn = fn


def cart_track(name, y0, y1, soil, wet, step=.35):
    """an earth road worn by wheels: one piece of ground with a crown and two shallow ruts whose edges wander, not dark planks laid on a slab"""
    import sbl
    X = [(-1.75, -.02), (-1.45, .05), (-1.02, .055), (-.86, .03), (-.64, .03), (-.48, .055), (0, .07), (.48, .055), (.64, .03), (.86, .03), (1.02, .055), (1.45, .05), (1.75, -.02)]; n = int((y1 - y0) / step) + 1; k = len(X)
    V = [(x + .16 * _n2(x * 3, y0 + j * step, .9, 3.0) + .1 * _n2(0, y0 + j * step, .22), y0 + j * step, z + .012 * _n2(x, y0 + j * step, 1.7)) for j in range(n) for x, z in X]; F = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n - 1) for i in range(k - 1)]
    o = sbl.mesh_obj(name, V, F, mat=soil); o.data.materials.append(wet)
    for q, f in zip(o.data.polygons, F): q.material_index = int(f[0] % k in (3, 8))
    return o


def farm(ctx):
    """farmyard: track running to a red barn, farmhouse, windpump, crop rows, haystacks, fences, trough and churns"""
    import materials_lib as ml, assets_lib as al, sbl
    clear = lambda x, y: abs(x) < 1.9 and y < 34 or 4 < x < 20 and 14 < y < 32 or -20 < x < -4.5 and 12 < y < 52
    fn = _countryside(ctx, clear=clear, tufts=1300); cart_track('track', -16, 36, ml.get('soil', '#a58258', region='track'), ml.get('soil', '#7d5d3c', region='rut'))
    sbl.box('yard', size=(30, 16, .05), loc=(6, 31, .0), mat=ml.get('soil', '#9a7a54', region='yard')); ctx.put('barn', (0.5, 40), 0, layer='main_structures'); ctx.put('house', (12.5, 25), -70, wall='brick', wall_col='#e4d8bf', roof_col='#8a4634', floors=2, seed=2, layer='main_structures'); ctx.put('windpump', (-7.5, 33), 20, layer='background')
    crop = ml.get('grass', '#c9a83e', region='crop', tsize=1.2)
    for i in range(14): sbl.box('row', size=(.75, 30, .55), loc=(-6.0 - i * 1.15, 14, .2), mat=crop, bevel=.16)
    for s, xs in ((1, 3.2), (-1, -3.2)): [ctx.put('fence', (xs, -3 + i * 6.0), 90, layer='foreground', col='#b79a72') for i in range(4)]
    for k, x, y, yw, o in (('hay_bale', 4.6, 12.2, 20, {}), ('hay_bale', 5.9, 13.4, 80, {}), ('hay_bale', -3.4, 31, 0, {}), ('milk_churn', 2.4, 20.6, 0, {}), ('milk_churn', 2.9, 20.9, 0, {}), ('hand_cart', -2.6, 25.5, 60, {}), ('cc0:wine_barrel_01', 4.0, 21, 0, dict(height=.95)), ('cc0:wooden_bucket_01', 1.7, 6.2, 0, dict(height=.35))): _prop(ctx, k, x, y, yw, layer='midground', **o)
    ctx.ground_fn = fn


def factory(ctx, d=36, variant='brick_mill', night=False):
    import industrial_lib as il
    ctx.hall = il.factory_hall(ctx, w=14, d=d, h=7.0, variant=variant, seed=21, night=night)
    for s in (-1, 1): [ctx.put('belt_machine', (s * 4.9, y), -90 * s, layer='main_structures') for y in range(5, int(d) - 6, 5)]
    ctx.put('boiler', (0, d - 3), 90, layer='background')
    for k, x, y, yw, o in (('workbench', -2.4, 15, 90, {}), ('cc0:old_drill_press', 2.5, 13, 180, dict(height=1.9)), ('parts_bin', 2.2, 6.2, 0, {}), ('crate_stack', -2.6, 5.0, 8, {}), ('cc0:hand_truck', 2.0, 19, 40, dict(height=1.2)), ('cc0:wine_barrel_01', -2.3, 20, 0, dict(height=.95)), ('cc0:Barrel_01', 2.4, 24, 0, dict(height=.9)), ('tool_rack', -2.6, 25, 90, {})): _prop(ctx, k, x, y, yw, layer='midground', **o)


def exhibition_hall(ctx, d=42.0, w=20.0, trim='#b5483a', iron='#e9dcb8', accent='#3f6f8f'):
    """iron-and-glass exhibition hall (1850s type): two rows of cast-iron columns, galleries with pierced railings, arched ribs and glazing bars open to a real sky, plank floor, banners, exhibits on plinths, a grand screen at the end"""
    import bpy, sbl, materials_lib as ml
    from rail_assets import Rig
    R = Rig('exhibition_hall'); I = ml.get('painted_metal', iron, region='iron', rough=.45); T = ml.get('painted_metal', trim, region='trim'); A = ml.get('painted_metal', accent, region='accent'); G = ml.get('metal', '#c79a3e', region='gilt'); nave = 5.6; gz = 4.6; top = 8.8; bay = 4.2; n = int(d / bay); y0 = -8.4
    sbl.box('floor', size=(w + 2, d + 22, .1), loc=(0, d / 2 - 5, -.05), mat=ml.get('floorboards', '#a47a50', region='floor')); sbl.box('carpet', size=(3.0, d + 10, .02), loc=(0, d / 2 - 3, .012), mat=ml.get('carpet', '#8a2f2c', region='runner'))
    def arc(r, y, z, th, mat, a0=0, a1=180, seg=18, dp=.14):
        for k in range(seg): a = math.radians(a0 + (a1 - a0) * (k + .5) / seg); R.box((r * math.radians((a1 - a0) / seg) * 1.05, dp, th), (r * math.cos(a), y, z + r * math.sin(a)), mat, rot=(0, -a + math.pi / 2, 0))
    ys = [y0 + i * bay for i in range(n + 3)]
    for i, y in enumerate(ys):
        for s in (-1, 1):
            x = s * nave; R.cyl(.17, .5, (x, y, .25), T, 'z', r2=.13, seg=16); R.cyl(.105, top - .5, (x, y, .5 + (top - .5) / 2), I, 'z', seg=16); R.cyl(.12, .16, (x, y, gz - .5), G, 'z', r2=.24, seg=16); R.cyl(.12, .2, (x, y, top - .1), G, 'z', r2=.26, seg=16)
            R.cyl(.09, gz, (s * w / 2, y, gz / 2), I, 'z', seg=12); R.box((w / 2 - nave, .12, .28), (s * (nave + w / 2) / 2, y, gz - .22), A)
            for q in (0, 1):   # curved spandrel brackets carrying the gallery and the vault
                zb = (gz - .36, top - .2)[q]
                for k in range(5): a = math.radians(9 + 18 * k); R.box((.06, .34, .05), (x, y + (1.15 - 1.15 * math.sin(a)) * 1, zb - 1.15 + 1.15 * math.cos(a) - .02), T, rot=(a, 0, 0)); R.box((.06, .34, .05), (x, y - (1.15 - 1.15 * math.sin(a)), zb - 1.15 + 1.15 * math.cos(a) - .02), T, rot=(-a, 0, 0))
        arc(nave, y, top, .13, I, dp=.16); arc(nave - .3, y, top, .05, T, dp=.08)
        if i < len(ys) - 1:
            ym = y + bay / 2
            for s in (-1, 1):
                x = s * nave; R.box((.16, bay, .3), (x, ym, gz - .2), A); R.box((.18, bay, .1), (x, ym, gz - .02), G); R.box((.16, bay, .3), (x, ym, top - .05), A); R.box((w / 2 - nave, bay, .1), (s * (nave + w / 2) / 2, ym, gz - .05), ml.get('planks', '#8a6a48', region='gallery'))
                R.box((.05, bay, .06), (x, ym, gz + 1.0), G); R.box((.04, bay, .04), (x, ym, gz + .16), T)
                for k in range(10): R.box((.025, .025, .85), (x, y + (k + .5) * bay / 10, gz + .58), T)   # gallery railing
                for k in range(5):   # outer wall glazing: slim bars, sky beyond
                    R.box((.05, .05, 8.0), (s * w / 2, y + k * bay / 5, 4.6), I)
                for z in (1.0, 2.2, 3.4, 5.6, 6.8, 8.4): R.box((.06, bay, .05), (s * w / 2, ym, z), I)
                R.box((.1, bay, 1.0), (s * w / 2, ym, .5), T); R.box((w / 2 - nave, .05, .05), (s * (nave + w / 2) / 2, ym, 8.5), I); R.box((w / 2 - nave, .07, .07), (s * (nave + w / 2) / 2, y, 8.5), I)
            for k in range(1, 12): a = math.radians(180 * k / 12); R.box((.045, bay, .045), (nave * math.cos(a), ym, top + nave * math.sin(a)), I)   # purlins
            for q in range(1, 4): arc(nave, y + q * bay / 4, top, .035, I, seg=12, dp=.035)   # glazing bars
    from env_assets import mesh; rn = random.Random(11); gl = ml.get('glass', '#cfe2e6', region='pane');
    def panes(name, quads):   # each pane sits a little out of true in its frame, so the hall and the sky break up in it as in old glass
        V = []
        for c, u, v in quads: n = u.cross(v).normalized(); t0, t1 = rn.gauss(0, .012), rn.gauss(0, .012); V += [tuple(c + u * a + v * b_ + n * (a * t0 * u.length * 2 + b_ * t1 * v.length * 2)) for a, b_ in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        mesh(R, V, [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))], gl)
    from mathutils import Vector as Ve
    for y in ys[:-1]:
        q = [(Ve((nave * math.cos(a), y + (j + .5) * bay / 4, top + nave * math.sin(a))), Ve((-math.sin(a), 0, math.cos(a))) * (nave * math.pi / 12), Ve((0, bay / 4, 0))) for i in range(12) for a in [math.pi * (i + .5) / 12] for j in range(4)]; panes('vault', q)
        zz = (1.0, 2.2, 3.4, 5.6, 6.8, 8.4); q = [(Ve((s * w / 2, y + (j + .5) * bay / 5, (z0 + z1) / 2)), Ve((0, bay / 5, 0)), Ve((0, 0, z1 - z0))) for s in (-1, 1) for z0, z1 in zip(zz, zz[1:]) for j in range(5)]; panes('side', q)
    for ye, sg in ((ys[-1], 1), (ys[0] - .1, -1)):   # both ends closed: a fan window over a balcony, a panelled screen and doors below
        for k in range(-5, 6): zt = top + math.sqrt(max(0, nave ** 2 - (k * nave / 5.5) ** 2)); R.box((.07, .07, zt - gz), (k * nave / 5.5, ye, (zt + gz) / 2), I)
        for r in (nave * .35, nave * .68): arc(r, ye, top, .07, T, dp=.09)
        R.box((2 * nave, .3, .5), (0, ye, gz - .1), A); sc = ml.get('wood', '#7a3a30', region='screen'); dr = ml.get('wood', '#4a2e1c', region='door'); cr = ml.get('painted_metal', iron, region='iron', rough=.45); yf = ye - sg * .05; f = lambda z: yf - sg * z
        R.box((2 * nave, .14, gz - .4), (0, ye + sg * .3, (gz - .4) / 2), sc); R.box((2 * nave, .3, .3), (0, ye + sg * .15, .15), dr, bevel=.02); R.box((2 * nave, .34, .16), (0, ye + sg * .1, gz - .48), cr, bevel=.02); R.box((2 * nave, .2, .07), (0, ye + sg * .16, 3.42), G, bevel=.01)
        for k in range(-3, 4):   # pilasters with caps, framed panels between them, a double door in the middle with a clock over it
            x = k * nave / 3.5
            for q in (-1, 1): X = x + q * .74 if k else q * 1.78; R.box((.2, .16, gz - .8), (X, ye + sg * .16, (gz - .5) / 2), cr, bevel=.012); R.box((.3, .22, .14), (X, ye + sg * .14, gz - .66), G, bevel=.015)
            if k == 0: continue
            for z, h in ((.98, 1.05), (2.45, 1.6), (3.82, .5)): R.box((1.1, .05, h), (x, ye + sg * .21, z), cr, bevel=.012); R.box((.96, .06, h - .14), (x, ye + sg * .195, z), sc, bevel=.02); R.box((.74, .06, h - .36), (x, ye + sg * .175, z), ml.get('fabric', '#2f5a86' if k % 2 else '#8a2f2c', region='panel'), bevel=.012)
        for q in (-1, 1):
            R.box((1.5, .08, 3.0), (q * .77, ye + sg * .16, 1.5), dr, bevel=.012)
            for z, h in ((.6, .8), (1.55, .8), (2.45, .7)): R.box((1.1, .05, h), (q * .77, ye + sg * .115, z), sc, bevel=.02); R.box((.9, .05, h - .2), (q * .77, ye + sg * .1, z), dr, bevel=.02)
            R.cyl(.02, .4, (q * .12, ye + sg * .06, 1.35), G, 'z', seg=12)
        R.cyl(.5, .1, (0, ye + sg * .05, gz + .2), G, 'y', seg=40); R.cyl(.43, .12, (0, ye + sg * .045, gz + .2), ml.get('ceramic', '#f1ead8', region='dial'), 'y', seg=40); [R.box((.03, .02, .09), (.35 * math.sin(k * math.pi / 6), ye - sg * .02, gz + .2 + .35 * math.cos(k * math.pi / 6)), dr, rot=(0, k * math.pi / 6, 0)) for k in range(12)]
        [R.box((w0, .015, L0), (L0 / 2 * math.sin(a), ye - sg * .03, gz + .2 + L0 / 2 * math.cos(a)), dr, rot=(0, a, 0)) for a, L0, w0 in ((5.4, .24, .035), (1.1, .34, .022))]
    cols = ('#a63a30', '#e6dcc0', '#2f5a86')
    for i, y in enumerate(ys[1:-1]):
        for s in (-1, 1):
            c = cols[(i + (s > 0)) % 3]; R.box((.03, .95, 1.9), (s * (nave - .2), y, gz + 2.7), ml.get('fabric', c, region='banner')); R.box((.05, 1.1, .05), (s * (nave - .2), y, gz + 3.67), G); R.box((.035, .95, .12), (s * (nave - .2), y, gz + 1.8), G)
    for i, y in enumerate(ys[1:-1]):   # bunting swags between the columns
        for s in (-1, 1):
            for k in range(9): u = (k + .5) / 9; R.box((.02, .22, .24), (s * (nave - .12), y + u * bay, gz - .5 - .55 * math.sin(math.pi * u)), ml.get('fabric', cols[k % 3], region='bunting'), rot=(math.radians(45), 0, 0))
    ex = [('cc0:horse_statue_01', dict(height=1.5)), ('belt_machine', {}), ('cc0:marble_bust_01', dict(height=1.0)), ('cc0:spinning_wheel_01', dict(height=1.15)), ('boiler', {}), ('cc0:antique_ceramic_vase_01', dict(height=1.1)), ('cc0:gothic_statue', dict(height=1.9)), ('cc0:brass_vase_01', dict(height=.9)), ('cc0:chemistry_set', dict(height=.8))]
    pl = ml.get('wood', '#5a3420', region='plinth')
    for i in range(9):
        for s in (-1, 1):
            y = -4.4 + i * bay; e = ex[(i * 2 + (s > 0) * 3) % len(ex)]; big = e[0] == 'boiler'; sz = 2.4 if big else 1.3; x = s * 7.7; hp = .25 if big or e[0] == 'belt_machine' else .8; R.box((sz, sz if not big else 2.4, hp), (x, y, hp / 2), pl, bevel=.02); R.box((sz + .1, sz + .1, .06), (x, y, hp + .0), G, bevel=.01); _prop(ctx, e[0], x, y, 90 if big else -90 * s, hp + .03, layer='midground', **e[1])
    for y in (-3.0, 5.4, 22.2, 30.6): [_prop(ctx, 'cc0:potted_plant_02', s * 4.7, y, 0, layer='foreground', height=1.7) for s in (-1, 1)]
    for s in (-1, 1):   # rope barrier along the runner, near the camera
        for k in range(4): R.cyl(.03, .95, (s * 2.1, -4 + k * 2.0, .475), G, 'z', seg=12); R.sph(.055, (s * 2.1, -4 + k * 2.0, .98), G); k < 3 and [R.cyl(.022, .52, (s * 2.1, -3.75 + k * 2.0 + q * .5, .72 + .06 * abs(q - 1.5) ** 1.6), T, 'y', seg=8) for q in range(4)]
    ctx.roots.append(R.root); ctx.layers['main_structures'] += 1; ctx.layers['background'] += 1; _sun(ctx, (-.55, .42, -.72), 4.6, '#fff0d4', 1.0)


def desert(ctx):
    """dunes, an oil pipeline with a tall expansion loop and a pressure gauge, rocks: the pipeline runs away from the camera beside the stage"""
    import materials_lib as ml, assets_lib as al, env_assets as ea
    def fn(x, y): k = min(1.0, max(0.0, (math.hypot(x, y - 8) - 9) / 14)); return k * (1.6 * math.sin(x * .11 + y * .045) ** 2 + 1.1 * _n2(x, y, .045)) + .04 * math.sin(x * 2.2 + 2 * _n2(x, y, .2))
    m = [ml.get('sand', '#e3bd7e', region='sand'), ml.get('sand', '#d2a566', region='dune')]
    terrain('land', -100, 100, -30, 150, fn, m, lambda x, y, z, s: 0, step=1.0)
    R = ea.Rig('pipeline'); steel = ml.get('metal', '#b9bfc4', region='pipe'); dark = ml.get('metal', '#3a3f44', region='flange')
    X = 3.2; P = [(X, -8, .7), (X, 6, .7), (X, 10.5, .7), (X, 11, 1.2), (X, 11, 3.6), (X, 11.6, 4.2), (X, 13.4, 4.2), (X, 14, 3.6), (X, 14, 1.2), (X, 14.5, .7), (X, 20, .7), (X, 60, .7)]
    ea.tube(R, P, .28, steel, seg=16)
    for y in (-4, 1, 6, 17, 23, 29, 36, 44, 52): R.cyl(.36, .12, (X, y, .7), dark, 'y', seg=20); ea._bar(R, (X, y + .6, 0), (X, y + .6, .5), .09, dark)
    R.cyl(.05, .5, (X, 8.6, 1.2), dark, 'z', seg=8); R.cyl(.3, .1, (X - .02, 8.6, 1.6), dark, 'x', seg=28); R.cyl(.25, .02, (X - .08, 8.6, 1.6), ml.get('plaster', '#f6f2e6', region='dial'), 'x', seg=28); ea._bar(R, (X - .1, 8.6, 1.6), (X - .1, 8.75, 1.74), .012, ml.get('metal', '#c8402f', region='needle'))
    ctx.roots.append(R.root)
    ctx.layers['midground'] += len(al.scatter(['rock'], (-16, 16, -4, 40), 40, avoid=lambda x, y: -3.5 < x < 4.5 and y < 24, seed=5, scale=(.3, 1.1), ground_z=fn)); ctx.layers['terrain'] += 1; ctx.layers['main_structures'] += 1; ctx.ground_fn = fn


def drop_tower(ctx):
    """a steel lattice drop tower with a top platform, a catch net under it, a parking lot with lamp posts"""
    import materials_lib as ml, env_assets as ea, sbl
    sbl.plane('ground', size=(500, 500), loc=(0, 100, -.02), mat=ml.get('concrete', '#8d8a82', region='yard')); sbl.plane('lot', size=(34, 30), loc=(0, 8, .0), mat=ml.get('asphalt', '#55585e', region='asphalt'))
    for i in range(-5, 6):
        for y in (-1, 21): sbl.box('bay', size=(.1, 4.0, .01), loc=(i * 2.7, y, .012), mat=ml.get('plaster', '#e8e4d8', region='paint'))
    R = ea.Rig('tower'); red = ml.get('metal', '#c8452f', region='tower'); white = ml.get('metal', '#e9e6de', region='tower_w'); cy, H, b, t, n = 14.0, 18.0, 2.6, 1.3, 9
    at = lambda sx, sy, k: (sx * (b + (t - b) * k / n), cy + sy * (b + (t - b) * k / n), H * k / n); C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for k in range(n):
        mt = red if k % 2 == 0 else white
        for i, (sx, sy) in enumerate(C):
            ux, uy = C[(i + 1) % 4]; ea._bar(R, at(sx, sy, k), at(sx, sy, k + 1), .09, mt); ea._bar(R, at(sx, sy, k + 1), at(ux, uy, k + 1), .05, mt); ea._bar(R, at(sx, sy, k), at(ux, uy, k + 1), .04, mt); ea._bar(R, at(ux, uy, k), at(sx, sy, k + 1), .04, mt)
    R.box((3.8, 3.8, .2), (0, cy, H + .1), white)
    for sx, sy in C: ea._bar(R, (sx * 1.85, cy + sy * 1.85, H), (sx * 1.85, cy + sy * 1.85, H + 1.1), .04, red)
    for i, (sx, sy) in enumerate(C): ux, uy = C[(i + 1) % 4]; ea._bar(R, (sx * 1.85, cy + sy * 1.85, H + 1.1), (ux * 1.85, cy + uy * 1.85, H + 1.1), .04, red)
    ctx.roots.append(R.root)
    N = ea.Rig('net'); cord = ml.get('fabric', '#e8b23a', region='net'); w, ny, z = 3.4, 8.0, 1.9; sag = lambda u, v: z - .7 * (1 - u * u) * (1 - v * v)
    P = lambda u, v: (u * w, ny + v * 2.6, sag(u, v))
    for i in range(13):
        a = -1 + i / 6
        for j in range(12): b0, b1 = -1 + j / 6, -1 + (j + 1) / 6; ea._bar(N, P(a, b0), P(a, b1), .012, cord, seg=5); ea._bar(N, P(b0, a), P(b1, a), .012, cord, seg=5)
    for sx in (-1, 1):
        for sy in (-1, 1): ea._bar(N, (sx * w, ny + sy * 2.6, 0), (sx * w, ny + sy * 2.6, z + .1), .08, red)
    ctx.roots.append(N.root)
    for x, y in ((-8, 4), (8, 4), (-8, 18), (8, 18)):
        L = ea.Rig('lamp_post'); ea._bar(L, (x, y, 0), (x, y, 5), .07, ml.get('metal', '#3a3f44', region='flange')); L.box((.6, .25, .12), (x - .25 * (1 if x > 0 else -1), y, 5), ml.get('metal', '#3a3f44', region='flange')); ctx.roots.append(L.root)
    ctx.layers['terrain'] += 1; ctx.layers['main_structures'] += 2; ctx.layers['supporting_structures'] += 4; ctx.ground_fn = lambda x, y: 0.0


_V = lambda k: lambda ctx, **o: getattr(__import__('venice'), k)(ctx, **o)   # Venice (tools/venice.py) needs bpy: imported when built
BUILD = dict(venice_canal=_V('venice_canal'), lagoon=_V('lagoon'), timber_valley=_V('timber_valley'), section_yard=_V('section_yard'), desert=desert, drop_tower=drop_tower, street_1900s=street_1900s, street_modern=street_modern, station=station, mountain=mountain, beach=beach, farm=farm, factory=factory, exhibition_hall=exhibition_hall)


def build(ctx, kind, **o):
    import env_assets, forest_lib; env_assets.register(); __import__('venice').register()   # forest_lib registers the organic trees over the old lollipop ones
    if kind in ROOMS: R = dict(ROOMS[kind]); R.update(o); room(ctx, R)
    elif kind == 'forest': raise KeyError("forest is a template of its own: set template='forest', forest='summer' | 'dense' | 'autumn' | 'misty' on the location")
    else: BUILD[kind](ctx, **o)
    return layout(kind)
