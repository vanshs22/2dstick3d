"""industrial_lib: factory / workshop environments built from structure, not wallpaper. Used by scene_templates (spec['shell'] = {'type': 'factory_hall', ...}).

    hall = factory_hall(ctx, w=16, d=44, h=7.5, variant='brick_mill', seed=3, side_light=True)
      -> dict(floor_z=0, free_x=(-4, 4) (the clear working aisle), columns=[...x,y], bays=n, lights=[...])
Axes: hall centred on x = 0, long axis +Y (y 0..d), front (y = 0) open for the camera. A long narrow hall is also the portrait-format answer:
looking down the length gives depth and converging lines instead of a wide room that fills a 9:16 frame with floor and ceiling.

Structure (every variant): concrete floor with expansion joints and oil staining, brick pilasters + stepped steel-framed windows with glass and
bright exterior, columns on two rows, transverse roof trusses + purlins + deck, skylight strip, line shafting with pulleys and belts, steam pipes with
flanges and brackets, wall tool racks, crates / barrels / bins as material storage, pendant lamps. Variants change materials, proportions, window rhythm and roof type:
  brick_mill      red brick, tall small-pane windows, timber deck roof, cast-iron columns
  concrete_ford   reinforced-concrete frame, glass curtain walls between piers, white-painted steel, sawtooth skylights
  steel_shed      corrugated cladding, steel portal frames, clerestory band
Props: workbench, parts_bin, crate_stack, barrel, tool_rack, line_shaft are also registered as asset kinds (register())."""
import bpy, math, random
import sbl, materials_lib as ml, assets_lib as al
from rail_assets import Rig
_m = lambda kind, color=None, region='', **o: ml.get(kind, color, region=region, **o)
VARIANTS = {
    'brick_mill':    dict(wall='brick', wall_col='#7c3a28', pier_col='#6c3223', steel='#3f4a44', trim='#d9d2c0', roof='timber', bay=4.2, win_sill=1.1, win_top=1.5, panes=(5, 4), floor_col='#77746d'),
    'concrete_ford': dict(wall='concrete', wall_col='#a9a69e', pier_col='#9c998f', steel='#e6e3da', trim='#c9c6bc', roof='sawtooth', bay=5.0, win_sill=0.9, win_top=1.0, panes=(6, 5), floor_col='#8a8780'),
    'steel_shed':    dict(wall='metal', wall_col='#7d8a8c', pier_col='#4a5658', steel='#46525a', trim='#cfd3d0', roof='portal', bay=5.0, win_sill=3.4, win_top=0.6, panes=(10, 1), floor_col='#6c6a66'),
}


def _lamp(name, loc, energy, col, size, rot=(0, 0, 0), shape='RECTANGLE', sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = sbl.hexlin(col)[:3]; ld.size = size; ld.shape = shape
    if sy: ld.size_y = sy
    o = bpy.data.objects.new(name, ld); sbl.link(o); o.location = loc; o.rotation_euler = rot; return o


def _emit(name, size, loc, rot, col, strength, parent=None):
    o = sbl.plane(name, size=(size[0] / 2, size[1] / 2), loc=loc);   # sbl.plane takes half-extents
    o.rotation_euler = rot
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = sbl.hexlin(col); em.inputs['Strength'].default_value = strength; out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0]); o.data.materials.append(m)
    if parent: o.parent = parent
    return o


def _window_bay(R, x, y0, y1, side, V, h, glow):
    """one stepped window between two piers on a side wall (x = wall plane, side = -1 left / +1 right): glass, mullions + transoms, sill, lintel, bright exterior, light"""
    steel = _m('painted_metal', V['steel'], 'sash', rough=0.5); glass = _m('glass', '#bcd0dc', 'pane', alpha=0.25); trim = _m('concrete', V['trim'], 'sill', variation=0.15, wear=0.1)
    L = y1 - y0; yc = (y0 + y1) / 2; z0 = V['win_sill']; z1 = h - V['win_top']; zc = (z0 + z1) / 2; H = z1 - z0; nx, nz = V['panes']
    R.box((0.03, L, H), (x, yc, zc), glass)
    for i in range(1, nx): R.box((0.07, 0.04, H), (x - side * 0.02, y0 + L * i / nx, zc), steel)
    for j in range(1, nz): R.box((0.07, L, 0.04), (x - side * 0.02, yc, z0 + H * j / nz), steel)
    R.box((0.2, L + 0.06, 0.1), (x - side * 0.08, yc, z0 - 0.05), trim, bevel=0.015); R.box((0.24, L + 0.1, 0.18), (x, yc, z1 + 0.09), trim, bevel=0.015)   # sill + lintel
    if glow: o = _emit('win_out', (L, H), (x + side * 0.35, yc, zc), (0, math.pi / 2 * side, 0), '#cfe0f2' if glow > .5 else '#5f86d8', glow); o.rotation_euler = (math.pi / 2, 0, math.pi / 2 if side > 0 else -math.pi / 2); R._add(o, tuple(o.location), tuple(o.rotation_euler))


def factory_hall(ctx, w=16.0, d=44.0, h=7.5, variant='brick_mill', seed=3, window_glow=2.2, shafting=True, pipes=True, storage=True, light=True, lux=0.35, night=False):
    if night: window_glow, lux = .10, .012   # moon behind the panes, warm pools under the hanging lamps
    V = VARIANTS[variant]; rnd = random.Random(seed); R = Rig('factory_hall_' + variant); bay = V['bay']; nb = max(2, int(d // bay)); bay = d / nb; hw = w / 2; t = 0.5
    wall = _m(V['wall'], V['wall_col'], 'hallwall', scale=0.22 if V['wall'] == 'brick' else 1.2, variation=0.4, wear=0.3, bump=0.6); pier = _m(V['wall'], V['pier_col'], 'pier', scale=0.22 if V['wall'] == 'brick' else 1.2, variation=0.35, wear=0.3)
    steel = _m('painted_metal', V['steel'], 'steel', rough=0.5, wear=0.35); dark = _m('metal', '#26282a', 'darkiron', rough=0.5, wear=0.3); conc = _m('concrete', V['floor_col'], 'hallfloor', scale=1.6, variation=0.35, wear=0.3, bump=0.3)
    # floor + expansion joints + oil staining
    R.box((w + 2 * t + 4, d + 14, 0.2), (0, d / 2 - 5.0, -0.1), conc)
    for k in range(0, int(d) + 2, 4): R.box((w, 0.025, 0.012), (0, k, 0.002), _m('plastic', '#2c2b29', 'joint', variation=0, wear=0, bump=0))
    for k in range(-1, 2): R.box((0.025, d, 0.012), (k * w / 3, d / 2, 0.002), _m('plastic', '#2c2b29', 'joint', variation=0, wear=0, bump=0))
    oil = _m('plastic', '#3a3936', 'oil', rough=0.3, variation=0.5, wear=0, bump=0)
    for _ in range(int(d // 3)): o = R.cyl(rnd.uniform(0.3, 0.9), 0.004, (rnd.uniform(-w * 0.35, w * 0.35), rnd.uniform(2, d - 2), 0.003), oil, 'z', seg=20); o.scale = (rnd.uniform(0.8, 1.6), rnd.uniform(0.6, 1.2), 1)   # soft oil stains
    # side walls: piers + sill/lintel masonry + windows ; back wall
    cols = []
    for side in (-1, 1):
        x = side * hw
        for i in range(nb + 1):
            y = i * bay; R.box((0.7, 0.8, h), (x + side * 0.05, y, h / 2), pier, bevel=0.02); R.box((0.82, 0.92, 0.35), (x + side * 0.05, y, h - 0.17), _m('concrete', V['trim'], 'corbel', variation=0.15), bevel=0.02)
        for i in range(nb):
            y0, y1 = i * bay + 0.4, (i + 1) * bay - 0.4
            R.box((0.4, y1 - y0, V['win_sill']), (x, (y0 + y1) / 2, V['win_sill'] / 2), wall)   # sill wall
            R.box((0.4, y1 - y0, V['win_top']), (x, (y0 + y1) / 2, h - V['win_top'] / 2), wall)   # head wall
            _window_bay(R, x, y0, y1, side, V, h, window_glow)
            if light and i % 2 == 1: R._add(_lamp('win_light', (x - side * 1.2, (y0 + y1) / 2, V['win_sill'] + (h - V['win_sill'] - V['win_top']) * 0.5), 900.0 * lux, '#e9f0fa', min(bay, 4.0), rot=(0, math.pi / 2 * -side, 0), sy=h * 0.55), (x - side * 1.2, (y0 + y1) / 2, 4.2), (0, math.pi / 2 * -side, 0))
        R.box((0.4, d, 0.1), (x, d / 2, 0.05), dark)   # kick plate
    R.box((w + 1.0, 0.5, h), (0, d + 0.25, h / 2), wall)
    doorw = min(5.0, w * 0.3); R.box((doorw, 0.12, 4.2), (0, d - 0.02, 2.1), _m('wood', '#2e2a24', 'bigdoor', scale=0.3), bevel=0.02); R.box((doorw + 0.5, 0.2, 0.3), (0, d - 0.06, 4.35), _m('concrete', V['trim'], 'dlintel'))
    for s in (-1, 1): R.box((0.3, 0.2, 4.3), (s * (doorw / 2 + 0.15), d - 0.06, 2.15), _m('concrete', V['trim'], 'dpost'))
    for s in (-1, 1):   # high windows on the back wall flank the door
        R.box((2.2, 0.06, 1.6), (s * (w * 0.32), d - 0.02, h - 2.2), _m('glass', '#bcd0dc', 'pane', alpha=0.25)); _emit('bw', (2.2, 1.6), (s * (w * 0.32), d + 0.4, h - 2.2), (math.pi / 2, 0, 0), '#cfe0f2' if not night else '#5f86d8', window_glow * 0.7)
    R.box((w + 1.0, 0.5, h), (0, -0.25, h / 2), wall); R.box((doorw, 0.12, 4.2), (0, 0.02, 2.1), _m('wood', '#2e2a24', 'bigdoor', scale=0.3), bevel=0.02); R.box((doorw + 0.5, 0.2, 0.3), (0, 0.06, 4.35), _m('concrete', V['trim'], 'dlintel'))   # closed front: the hall is a room, not a stage set
    # columns (two rows), girders, trusses, purlins, deck, skylights
    for s in (-1, 1):
        for i in range(0, nb + 1):
            y = i * bay; cx = s * w * 0.25
            if variant == 'brick_mill': R.cyl(0.2, h - 0.4, (cx, y, (h - 0.4) / 2 + 0.2), steel, 'z', seg=20); R.cyl(0.32, 0.22, (cx, y, 0.12), steel, 'z', seg=20); R.cyl(0.3, 0.3, (cx, y, h - 0.45), steel, 'z', r2=0.2, seg=20)
            else: R.box((0.42, 0.42, h - 0.3), (cx, y, (h - 0.3) / 2), steel if variant != 'concrete_ford' else _m('concrete', '#b3b0a6', 'ccol', variation=0.2), bevel=0.02); R.box((0.6, 0.6, 0.25), (cx, y, 0.12), dark)
            cols.append((cx, y))
    gz = h - 0.35
    for s in (-1, 1): R.box((0.3, d, 0.5), (s * w * 0.25, d / 2, gz), steel, bevel=0.02)   # longitudinal girders
    deck = _m('wood', '#5b4a35', 'deck', scale=0.4, variation=0.3, wear=0.3) if V['roof'] == 'timber' else _m('concrete', '#9e9b92', 'slab', scale=1.4, variation=0.25)
    R.box((w + 1.0, d + 0.6, 0.12), (0, d / 2, h + 0.06), deck)
    for i in range(nb + 1):
        y = i * bay; R.box((w, 0.22, 0.45), (0, y, h - 0.3), steel, bevel=0.015)   # transverse beam
        if V['roof'] in ('timber', 'portal'):
            for k in range(1, 5):   # truss web: diagonals between top chord and the beam
                xa = -hw + k * w / 5; R.box((0.07, 0.07, 1.0), (xa, y, h - 0.85), steel, rot=(0, math.radians(32 * (1 if k % 2 else -1)), 0))
            R.box((w, 0.12, 0.12), (0, y, h - 1.25), steel)
    for k in range(-3, 4): R.box((0.14, d, 0.2), (k * w / 7, d / 2, h - 0.12), steel if V['roof'] != 'timber' else _m('wood', '#6a563b', 'joist', scale=0.3), bevel=0.01)   # purlins
    if light:
        for k in range(0, nb, 1):   # skylight strip between trusses
            yc = k * bay + bay / 2; R._add(_emit('sky', (w * 0.34, bay * 0.55), (0, yc, h - 0.03), (math.pi, 0, 0), '#e4eef8' if not night else '#5f86d8', window_glow * 0.9), (0, yc, h - 0.03), (math.pi, 0, 0))   # bright skylight panel in the ceiling plane
            if k % 2 == 0: R._add(_lamp('sky_light', (0, yc, h - 0.6), 1500.0 * lux, '#eef3fa', w * 0.3, rot=(0, 0, 0), sy=bay * 0.5), (0, yc, h - 0.6), (0, 0, 0))
    # line shafting: shaft, hangers, pulleys, belts
    if shafting:
        sz = h - 1.5
        for s in (-1, 1):
            xs = s * w * 0.18; R.cyl(0.05, d - 2, (xs, d / 2, sz), dark, 'y', seg=14)
            for i in range(1, nb + 1): y = i * bay - bay / 2; R.box((0.04, 0.04, 0.9), (xs, y, sz + 0.45), dark); R.box((0.18, 0.1, 0.06), (xs, y, sz + 0.9), dark); R.cyl(0.26, 0.1, (xs, y + 0.9, sz), dark, 'y', seg=24); R.cyl(0.08, 0.14, (xs, y + 0.9, sz), steel, 'y', seg=12)
            for i in range(1, nb, 2): y = i * bay + 0.3; R.box((0.04, 0.09, sz - 1.3), (xs + s * 0.0, y + 0.6, (sz + 1.3) / 2), _m('leather', '#4a3524', 'belt', rough=0.8), rot=(math.radians(0), 0, 0))
    # steam / water pipes with flanges and brackets
    if pipes:
        for s in (-1, 1):
            px = s * (hw - 0.6)
            for z, r, col in ((3.4, 0.09, '#6b6f72'), (3.75, 0.05, '#7a5a3a')):
                R.cyl(r, d - 1.5, (px, d / 2, z), _m('mechanical', col, 'pipe', rough=0.5, wear=0.4), 'y', seg=16)
                for i in range(1, nb + 1): y = i * bay - bay * 0.5; R.cyl(r * 1.5, 0.05, (px, y, z), dark, 'y', seg=16); R.box((0.04, 0.04, 0.9), (px + s * 0.0, y + 0.3, z - 0.1), dark)
    # material storage + workstations along the side walls (aisle stays clear)
    if storage:
        for s in (-1, 1):
            n = int(d // 3.0)
            for i in range(n):
                if rnd.random() < 0.55: continue
                y = 1.5 + i * 3.0 + rnd.uniform(-0.3, 0.3); x = s * (hw - 1.1 - rnd.uniform(0, 0.5)); kind = rnd.choice(['crate_stack', 'barrel', 'parts_bin', 'workbench', 'crate_stack'])
                o = al.build(kind); o.location = (x, y, 0); o.rotation_euler = (0, 0, rnd.uniform(-0.15, 0.15) + (math.pi / 2 if kind == 'workbench' else 0)); ctx.roots.append(o)
            for i in range(0, nb, 2): o = al.build('tool_rack'); o.location = (s * (hw - 0.22), i * bay + bay / 2, 1.4); o.rotation_euler = (0, 0, -s * math.pi / 2); ctx.roots.append(o)
    # pendant lamps
    for i in range(0, nb, 1):
        for s in (-1, 1):
            y = i * bay + bay / 2; x = s * w * 0.25 + 0.0; R.cyl(0.01, 1.1, (x, y, h - 0.75), dark, 'z', seg=6); R.cyl(0.04, 0.2, (x, y, h - 1.4), _m('painted_metal', '#2f4a3a', 'shade'), 'z', r2=0.3, seg=20)
            R._add(_emit('bulb', (0.22, 0.22), (x, y, h - 1.52), (math.pi, 0, 0), '#ffe2b0', 40.0), (x, y, h - 1.52), (math.pi, 0, 0))
            if night and i % 2 == 0 and y < 20: ld = bpy.data.lights.new('hall_lamp', 'POINT'); ld.energy = 120; ld.color = (1, .72, .42); ld.shadow_soft_size = .14; o = bpy.data.objects.new('hall_lamp', ld); sbl.link(o); o.location = (x, y, h - 1.7)
    for o in R.parts:   # see-through parts (glass, emitters) never count as camera occluders
        mt = o.data.materials[0].name if getattr(o.data, 'materials', None) and o.data.materials else ''
        if mt.startswith('ml_glass') or (mt.endswith('_m') and not mt.startswith('ml_')): o['no_occlude'] = True
    ctx.roots.append(R.root); ctx.layers['main_structures'] += 4; ctx.layers['supporting_structures'] += 3
    return dict(floor_z=0.0, free_x=(-w * 0.18, w * 0.18), columns=cols, bays=nb, w=w, d=d, h=h)


def yard_surroundings(ctx, seed=5, front_y=10.0, span=70.0, siding_y=6.5):
    """what makes an industrial exterior read as a works district and not one building on a plain: cinder yard, rail siding with sleepers, coal pile, stacked crates + barrels, picket fence, background sheds (sawtooth + brick) and tall stacks
    thinning out into the haze. Everything seeded; nothing placed on the camera corridors (ctx.avoid) or the road."""
    rnd = random.Random(seed); R = Rig('yard'); cin = _m('concrete', '#6b665c', 'cinder', scale=0.8, variation=0.6, wear=0.4, bump=0.7)
    R.box((span * 2, front_y - 0.5, 0.03), (0, (front_y + 0.5) / 2 + 2.0, 0.015), cin)   # cinder yard in front of the building
    L = span * 1.6; R.box((L, 3.2, 0.14), (0, siding_y, 0.07), _m('soil', '#5a5650', 'ballast', scale=0.3, variation=0.5, bump=0.9))
    for k in range(int(L / 0.8)): R.box((0.22, 2.4, 0.1), (-L / 2 + k * 0.8, siding_y, 0.19), _m('wood', '#3a2c20', 'sleeper', scale=0.2, wear=0.5))
    for sy in (-0.72, 0.72): R.box((L, 0.07, 0.12), (0, siding_y + sy, 0.3), _m('metal', '#5a4a40', 'rail', rough=0.5, wear=0.5))
    R.cyl(2.6, 1.9, (-26, 12.5, 0.95), _m('soil', '#1c1c1d', 'coal', scale=0.1, variation=0.5, bump=1.0, rough=0.7), 'z', r2=0.3, seg=18)
    ctx.roots.append(R.root)
    for i in range(14):
        kind = rnd.choice(['crate_stack', 'barrel', 'crate_stack', 'barrel', 'parts_bin']); x = rnd.choice([-1, 1]) * rnd.uniform(10, 34); y = rnd.uniform(front_y - 3.0, front_y + 0.5)
        if ctx.avoid_ground(x, y): continue
        o = al.build(kind); o.location = (x, y, 0); o.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); ctx.roots.append(o)
    F = Rig('fence'); post = _m('wood', '#6a5a46', 'fencepost', scale=0.2, wear=0.5); rail = _m('wood', '#7a6a54', 'fencerail', scale=0.2)
    for k in range(int(span * 2 / 2.4)):
        x = -span + k * 2.4; F.box((0.12, 0.12, 1.5), (x, -4.2, 0.75), post); F.box((2.4, 0.04, 0.12), (x + 1.2, -4.2, 1.25), rail); F.box((2.4, 0.04, 0.12), (x + 1.2, -4.2, 0.7), rail)
    ctx.roots.append(F.root)
    for i in range(16):   # background works district, receding into the haze
        x = rnd.uniform(-130, 130); y = rnd.uniform(70, 190)
        if abs(x) < 38 and y < 100: continue
        if rnd.random() < 0.4: o = al.build('sawtooth_factory'); o.scale = (rnd.uniform(0.9, 1.5),) * 3
        else:
            bw, bd, bh = rnd.uniform(14, 36), rnd.uniform(10, 24), rnd.uniform(5, 13); o = sbl.box('shed', size=(bw, bd, bh), loc=(0, 0, bh / 2), mat=_m('brick', rnd.choice(['#7a3f2e', '#8a5038', '#6d4a3a']), 'shed', scale=0.4, variation=0.4, wear=0.4))
        o.location = (x, y, 0); o.rotation_euler = (0, 0, rnd.choice([0, 0, math.pi / 2])); ctx.roots.append(o); ctx.layers['background'] += 1
    for x, y, hh in ((52, 60, 38.0), (-60, 85, 46.0), (95, 120, 52.0), (-110, 150, 44.0)):
        o = al.build('chimney_stack', h=hh); o.location = (x, y, 0); ctx.roots.append(o); ctx.layers['background'] += 1
    ctx.layers['foreground'] += 3; ctx.layers['supporting_structures'] += 4


# --- props registered as asset kinds ---------------------------------------------------------------------------------------------------------
def workbench(name='workbench', L=1.8, seed=1):
    """joinery bench: thick plank top, four legs with stretchers, lower shelf, iron vice, tools on the top, drawers"""
    R = Rig(name); rnd = random.Random(seed); wd = _m('wood', '#7a5a38', 'bench', scale=0.3, wear=0.35); wd2 = _m('wood', '#5e4429', 'benchleg', scale=0.3); fe = _m('mechanical', '#3a3c40', 'vice', wear=0.4)
    for sx in (-1, 1):
        for sy in (-1, 1): R.box((0.08, 0.08, 0.86), (sx * (L / 2 - 0.1), sy * 0.3, 0.43), wd2, bevel=0.008)
    R.box((L, 0.72, 0.07), (0, 0, 0.9), wd, bevel=0.01); R.box((L - 0.2, 0.55, 0.04), (0, 0, 0.3), wd2); R.box((L - 0.2, 0.04, 0.12), (0, 0.3, 0.8), wd2); R.box((L - 0.2, 0.04, 0.12), (0, -0.3, 0.8), wd2)
    R.box((0.14, 0.2, 0.14), (-L / 2 + 0.2, -0.38, 0.97), fe, bevel=0.01); R.box((0.03, 0.18, 0.1), (-L / 2 + 0.2, -0.5, 1.0), fe); R.cyl(0.012, 0.24, (-L / 2 + 0.2, -0.62, 0.99), fe, 'y', seg=8)   # vice
    for k in range(3): R.box((0.4, 0.5, 0.15), (-L / 2 + 0.5 + k * 0.45, 0.0, 0.2), _m('wood', '#6a4c2f', 'drawer'), bevel=0.01)
    for _ in range(4): R.box((rnd.uniform(0.1, 0.28), 0.05, 0.03), (rnd.uniform(-L / 3, L / 2 - 0.4), rnd.uniform(-0.2, 0.2), 0.955), _m('mechanical', '#5a5d62', 'tool'), rot=(0, 0, rnd.uniform(0, 3)))
    R.box((0.28, 0.2, 0.12), (L / 2 - 0.3, 0.1, 0.98), _m('metal', '#45484c', 'toolbox', wear=0.4), bevel=0.01)
    return R.root


def parts_bin(name='parts_bin', seed=1):
    """sheet-steel parts bin on a low stand, filled with castings"""
    R = Rig(name); rnd = random.Random(seed); sh = _m('painted_metal', '#2f4a3a', 'bin', wear=0.45, rough=0.55); R.box((0.7, 0.5, 0.05), (0, 0, 0.22), _m('wood', '#5e4429', 'pallet'))
    for sx in (-1, 1): R.box((0.06, 0.4, 0.2), (sx * 0.3, 0, 0.1), _m('wood', '#5e4429', 'skid'))
    R.box((0.7, 0.04, 0.5), (0, 0.23, 0.5), sh, bevel=0.01); R.box((0.7, 0.04, 0.4), (0, -0.23, 0.45), sh, bevel=0.01); R.box((0.04, 0.5, 0.45), (0.33, 0, 0.47), sh, bevel=0.01); R.box((0.04, 0.5, 0.45), (-0.33, 0, 0.47), sh, bevel=0.01)
    cast = _m('mechanical', '#4a4d52', 'casting', wear=0.5)
    for _ in range(14): R.cyl(rnd.uniform(0.04, 0.07), rnd.uniform(0.03, 0.06), (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.15, 0.15), rnd.uniform(0.3, 0.45)), cast, 'z', seg=10)
    return R.root


def crate_stack(name='crate_stack', seed=1):
    """2-3 slatted wooden crates stacked, slightly mis-aligned, with a stencil band"""
    R = Rig(name); rnd = random.Random(seed); wd = _m('wood', '#9a7a4c', 'crate', scale=0.25, wear=0.4); sl = _m('wood', '#7a5c36', 'slat', scale=0.25)
    for lv in range(rnd.choice([1, 2, 2, 3])):
        s = rnd.uniform(0.7, 0.95); ox, oy, rz = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), rnd.uniform(-0.08, 0.08); z0 = lv * 0.62
        R.box((s, s, 0.6), (ox, oy, z0 + 0.31), wd, rot=(0, 0, rz), bevel=0.01)
        for k in range(4): R.box((s + 0.04, 0.08, 0.04), (ox, oy, z0 + 0.1 + k * 0.15), sl, rot=(0, 0, rz))   # slat edge bands read as boards
        R.box((0.05, s + 0.06, 0.6), (ox + s * 0.3, oy, z0 + 0.31), sl, rot=(0, 0, rz))
    return R.root


def barrel(name='barrel', col='#4a3a2a'):
    """oak barrel: bulged staves (3 stacked tapered cylinders), two iron hoops, lid"""
    R = Rig(name); wd = _m('wood', col, 'stave', scale=0.2, wear=0.35); fe = _m('metal', '#2a2a2c', 'hoop')
    R.cyl(0.3, 0.3, (0, 0, 0.17), wd, 'z', r2=0.34, seg=28); R.cyl(0.34, 0.34, (0, 0, 0.47), wd, 'z', r2=0.34, seg=28); R.cyl(0.34, 0.3, (0, 0, 0.77), wd, 'z', r2=0.3, seg=28)
    for z in (0.2, 0.75): R.cyl(0.31 if z < 0.5 else 0.31, 0.03, (0, 0, z), fe, 'z', seg=28)
    R.cyl(0.35, 0.03, (0, 0, 0.47), fe, 'z', seg=28); R.cyl(0.285, 0.02, (0, 0, 0.93), _m('wood', '#6a4f33', 'lid'), 'z', seg=28)
    return R.root


def tool_rack(name='tool_rack', seed=1):
    """wall board with hung tools: hammers, wrenches, saws, pliers on a painted outline board"""
    R = Rig(name); rnd = random.Random(seed); R.box((0.05, 1.5, 0.9), (0, 0, 0), _m('wood', '#6a4c2f', 'toolboard', scale=0.3, wear=0.3), bevel=0.01); R.box((0.06, 1.46, 0.04), (0.04, 0, -0.2), _m('wood', '#4a3520', 'rail'))
    fe = _m('mechanical', '#55585d', 'tool', wear=0.4); wd = _m('wood', '#8a6a42', 'toolwood')
    for i in range(7):
        y = -0.62 + i * 0.2; k = rnd.choice(['hammer', 'wrench', 'saw', 'pliers'])
        if k == 'hammer': R.box((0.03, 0.04, 0.34), (0.05, y, 0.0), wd); R.box((0.04, 0.1, 0.05), (0.05, y, 0.19), fe)
        elif k == 'wrench': R.box((0.025, 0.03, 0.4), (0.05, y, 0.0), fe); R.box((0.03, 0.08, 0.05), (0.05, y, 0.2), fe)
        elif k == 'saw': R.box((0.015, 0.14, 0.36), (0.05, y, 0.02), fe); R.box((0.03, 0.04, 0.1), (0.05, y, 0.25), wd)
        else: R.box((0.03, 0.05, 0.22), (0.05, y, 0.0), fe)
    return R.root


def line_shaft(name='line_shaft', L=8.0):
    """overhead line shafting: rotating shaft on hangers with stepped pulleys and drive belts (mechanical clarity for 'power from one engine')"""
    R = Rig(name); fe = _m('mechanical', '#34363a', 'shaft', wear=0.4); R.cyl(0.05, L, (0, 0, 0), fe, 'y', seg=14)
    for i in range(int(L // 2) + 1):
        y = -L / 2 + 0.5 + i * 2.0; R.box((0.04, 0.04, 0.8), (0, y, 0.4), fe); R.cyl(0.24, 0.09, (0, y + 0.5, 0), fe, 'y', seg=24); R.cyl(0.17, 0.09, (0, y + 0.62, 0), fe, 'y', seg=24)
        R.box((0.03, 0.08, 2.4), (0.24, y + 0.5, -1.2), _m('leather', '#4a3524', 'belt', rough=0.8))
    return R.root


FAMILIES = {
    'workbench': (workbench, (1.8, 0.72, 1.0), 'interior industrial furniture era:1900s'), 'parts_bin': (parts_bin, (0.7, 0.5, 0.65), 'industrial prop era:1900s'),
    'crate_stack': (crate_stack, (0.9, 0.9, 1.9), 'industrial prop storage era:1900s'), 'barrel': (barrel, (0.7, 0.7, 0.95), 'industrial prop storage era:1900s'),
    'tool_rack': (tool_rack, (0.1, 1.5, 0.9), 'industrial prop wall era:1900s'), 'line_shaft': (line_shaft, (0.5, 8.0, 3.0), 'machinery industrial era:1900s'),
}


def register():
    for k, v in FAMILIES.items(): al.CATALOGUE[k] = v
    return list(FAMILIES)
