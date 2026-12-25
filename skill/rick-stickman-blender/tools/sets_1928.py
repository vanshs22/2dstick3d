"""sets_1928: whole rooms for one period, built in world coordinates (place at 0, 0): a bacteriology lab, a hospital ward, and the inside of a petri dish.
Light is baked by film3d/bake.py with traced rays, so corners and undersides darken by themselves."""
import math, random
from mathutils import Vector
import bpy, sbl, materials_lib as ml, dishes
from rail_assets import Rig

_m = lambda kind, color=None, region='', **o: ml.get(kind, color, region=region, **o)


def _lit(name, col, k): return sbl.principled(name, col, rough=.9, emit=col, emit_strength=k)


def _point(name, loc, energy, col, size=.06):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = sbl.hexlin(col)[:3]; l.shadow_soft_size = size; o = bpy.data.objects.new(name, l); sbl.link(o); o.location = loc


def _rod(R, a, b, r, mat, seg=10):
    a, b = Vector(a), Vector(b); d = b - a; o = sbl.cylinder('rod', r=r, h=d.length, mat=mat, seg=seg); R._add(o, (0, 0, 0), (0, 0, 0)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = (a + b) / 2; return o


def _bottle(R, x, y, z, rnd, h=None):
    h = h or rnd.uniform(.12, .24); r = rnd.uniform(.03, .052); c = rnd.choice(('#2f5a4a', '#7a3f22', '#23395f', '#8a6a1e', '#4a2430', '#2f5a72'))
    R.cyl(r, h * .72, (x, y, z + h * .36), _m('ceramic', c, 'bot' + c[1:], rough=.06), 'z', seg=14); R.cyl(r * .34, h * .2, (x, y, z + h * .82), _m('glass', '#e6f4f6', 'glassware'), 'z', seg=10); R.cyl(r * .42, .024, (x, y, z + h * .93), _m('wood', '#b07a42', 'cork'), 'z', seg=10); R.box((r * 1.2, .004, h * .24), (x, y - r, z + h * .34), _m('paper', '#e8dcbc', 'label'))


def _flask(R, x, y, z, col, k=1.0):
    g = _m('glass', '#e6f4f6', 'glassware'); R.cyl(.07 * k, .1 * k, (x, y, z + .052 * k), _m('ceramic', col, 'liq' + col[1:], rough=.08), 'z', r2=.042 * k, seg=18); R.cyl(.078 * k, .15 * k, (x, y, z + .076 * k), g, 'z', r2=.022 * k, seg=18); R.cyl(.022 * k, .09 * k, (x, y, z + .19 * k), g, 'z', seg=12)


def _gable(R, x, y, z, w, d, h, mat):
    """a pitched roof: ridge along x"""
    V = [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z), (x - w / 2, y, z + h), (x + w / 2, y, z + h)]
    o = sbl.mesh_obj('roof', V, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], mat, smooth=False); R._add(o, (0, 0, 0), (0, 0, 0))


def town(R, cx, Y):
    """the town beyond the window: solid houses at three distances with pitched roofs, chimneys and lit windows, paler the farther off, under a painted sky"""
    for i, c in enumerate(('#f6cfa0', '#eddcc0', '#cfe0ec', '#a8cbe6', '#86b2dc')): R.box((9.0, .03, .9), (cx, Y + 6.0, .4 + i * .9), _lit(f'sky{i}', c, .9))
    for k, (dy, lo, walls, roofs, k_) in enumerate(((1.5, 1.2, ('#c9805a', '#d9a876', '#b8705a'), ('#8a4434', '#5f5468'), .25), (2.6, 1.1, ('#c49c90', '#d6bca4'), ('#8f6a78', '#77708e'), .38), (4.0, 1.0, ('#b6b0c6',), ('#9a96b4',), .55))):
        r = random.Random(k + 1); x = cx - 1.9 - .5 * k
        while x < cx + 1.9 + .5 * k:
            w = r.uniform(.3, .62); h = r.uniform(.35, .75) + .12 * k; y = Y + dy + r.uniform(-.2, .2); wall = r.choice(walls); roof = r.choice(roofs)
            R.box((w, .35, h), (x + w / 2, y, lo + h / 2), _lit('house' + wall[1:], wall, k_)); _gable(R, x + w / 2, y, lo + h, w * 1.08, .42, w * r.uniform(.35, .55), _lit('roofs' + roof[1:], roof, k_ * .8))
            if r.random() < .75: R.box((.06, .06, .2), (x + w * r.uniform(.2, .8), y, lo + h + w * .28), _lit('chimney', '#7a4a3c', k_))
            for wz in (h * .35, h * .68):
                for wx in (w * .3, w * .7):
                    if k < 2 and r.random() < .7: R.box((.06, .012, .09), (x + wx, y - .18, lo + wz), _lit('pane' + str(k), '#ffd58a' if r.random() < .3 else '#4a5a7a', .7))
            x += w + r.uniform(0, .06)


def casement(name='casement', open=38.0):
    """the one window leaf that moves, at the right of the lab window; open = degrees swung into the room, 0 = shut"""
    R = Rig(name); tr = _m('wood', '#8a5f3a', 'frame'); a = math.radians(open); hx, hy = -.19, 5.58; at_ = lambda d: (hx - d * math.cos(a), hy - d * math.sin(a))
    for d in (.02, .46): R.box((.045, .03, 1.0), (*at_(d), 2.02), tr, rot=(0, 0, a))
    for z in (1.52, 2.02, 2.52): R.box((.46, .03, .045), (*at_(.24), z), tr, rot=(0, 0, a))
    R.box((.42, .008, .96), (*at_(.24), 2.02), _m('glass', '#e6f4f6', 'glassware'), rot=(0, 0, a))
    return R.root


def lab_shell(name='lab_shell'):
    """dark worn bench, tiled splash, a tall arched window with rooftops beyond, reagent shelves, a hanging brass lamp, and a real corridor behind the doorway (x .8 to 1.8 of the back wall at y 5.6)"""
    R = Rig(name); rnd = random.Random(12); Y = 5.6
    bench = _m('wood', '#a8703f', 'bench', rough=.4); dark = _m('wood', '#7a4f2e', 'benchdark'); br = _m('metal', '#d0a452', 'brass', rough=.28); tr = _m('wood', '#8a5f3a', 'frame'); stone = _m('plaster', '#c4bba2', 'stone', tsize=.4)
    R.box((2.9, 1.0, .07), (-.9, 5.08, .885), bench, bevel=.015)
    for x in (-2.3, -1.38, -.46, .46):
        for y in (4.64, 5.5): R.box((.08, .08, .85), (x, y, .425), dark)
    for x in (-1.84, -.92, 0.0): R.box((.86, .04, .2), (x, 4.66, .74), bench, bevel=.008); R.sph(.022, (x, 4.63, .74), br)
    R.box((2.7, .05, .05), (-.9, 5.5, .28), dark)
    R.box((2.95, .03, .6), (-.9, Y - .015, 1.22), _m('floor_tile', '#aeb8a4', 'splash', tsize=.45)); R.box((2.95, .06, .05), (-.9, Y - .03, 1.54), tr, bevel=.008)
    # the window: deep reveal, arch, mullions, and beyond it a town in layers
    for x in (-1.65, -.15): R.box((.09, .3, 1.42), (x, Y + .05, 2.25), tr, bevel=.01)
    R.box((1.6, .34, .07), (-.9, Y + .03, 1.53), stone, bevel=.012)
    for k in range(9): a = math.pi * (k + .5) / 9; R.box((.3, .26, .13), (-.9 - .72 * math.cos(a), Y + .05, 2.6 + .36 * math.sin(a)), stone, rot=(0, -math.atan2(.36 * math.cos(a), .72 * math.sin(a)), 0), bevel=.012)
    for x in (-1.14, -.66): R.box((.028, .03, 1.4), (x, Y + .1, 2.24), tr)
    for z in (2.02, 2.5): R.box((1.44, .03, .028), (-.9, Y + .1, z), tr)
    town(R, -.9, Y)
    # shelves of reagents
    for x0, x1, z in ((-.06, .68, 1.7), (-.06, .68, 2.14), (-.06, .68, 2.58), (-2.34, -1.78, 1.72), (-2.34, -1.78, 2.2)):
        R.box((x1 - x0, .22, .035), ((x0 + x1) / 2, Y - .11, z), bench, bevel=.006); x = x0 + .08
        while x < x1 - .05: _bottle(R, x, Y - .11, z + .018, rnd); x += rnd.uniform(.09, .14)
    # on the bench: test tubes, flasks, a stack of notes
    for z in (.93, 1.05): R.box((.34, .07, .015), (-.1, 5.4, z), tr, bevel=.004)
    for k in range(5): x = -.23 + k * .065; R.cyl(.016, .2, (x, 5.4, 1.04), _m('glass', '#e6f4f6', 'glassware'), 'z', seg=10); R.cyl(.012, .06, (x, 5.4, .97), _m('ceramic', ('#8a3a2a', '#3f6a4a', '#2a4a7a', '#8a6a1e', '#5a2a5a')[k], f'tube{k}', rough=.1), 'z', seg=10)
    _flask(R, -2.1, 4.9, .92, '#3f6a4a', 1.25); _flask(R, -1.88, 5.2, .92, '#7a3f22'); _flask(R, .3, 5.2, .92, '#2a4a7a', 1.1)
    for k in range(4): R.box((.3, .22, .008), (-1.2 + .01 * k, 5.3, .925 + .009 * k), _m('paper', '#ddd0ac', f'note{k}'), rot=(0, 0, .12 * k - .2))
    # the lamp
    _rod(R, (-.42, 4.9, 3.4), (-.42, 4.9, 2.5), .012, br); R.cyl(.22, .15, (-.42, 4.9, 2.44), _m('painted_metal', '#23443a', 'shade'), 'z', r2=.05, seg=24); R.cyl(.225, .016, (-.42, 4.9, 2.365), br, 'z', seg=24); R.sph(.055, (-.42, 4.9, 2.36), _lit('bulb', '#ffd79a', 6)); _point('lab_lamp', (-.42, 4.9, 2.28), 28, '#ffc98a')
    # the corridor beyond the door: floor, walls, ceiling, end wall, a warm sconce
    pl = _m('plaster', '#8a6a4a', 'corridor'); R.box((1.3, 1.7, .08), (1.3, Y + .85, -.04), _m('planks', '#4a3224', 'hallfloor')); R.box((.08, 1.7, 2.3), (.72, Y + .93, 1.15), pl); R.box((.08, 1.7, 2.3), (1.88, Y + .93, 1.15), pl); R.box((1.3, 1.7, .08), (1.3, Y + .93, 2.32), pl); R.box((1.3, .08, 2.3), (1.3, Y + 1.76, 1.15), pl)
    R.box((1.1, .03, .08), (1.3, Y + 1.7, .95), tr); R.box((.42, .03, .6), (1.14, Y + 1.7, 1.5), tr, bevel=.01); R.box((.34, .02, .52), (1.14, Y + 1.68, 1.5), _m('fabric', '#5a6a5a', 'picture'))
    R.box((.05, .1, .14), (1.82, Y + .9, 1.6), br); R.sph(.06, (1.76, Y + .9, 1.72), _lit('sconce', '#ffc276', 7)); _point('hall_lamp', (1.6, Y + .9, 1.75), 22, '#ffbe72')
    return R.root


def near_glass(name='near_glass'):
    """glassware on a draped stand, to sit in a bottom corner close to the lens: something in front, so a moving camera shows depth"""
    R = Rig(name); rnd = random.Random(4)
    w = _m('wood', '#b07a48', 'standwood', rough=.45); R.box((.44, .32, .03), (0, 0, .585), w, bevel=.008); R.box((.4, .28, .02), (0, 0, .24), w, bevel=.005)
    for x in (-.19, .19):
        for y in (-.13, .13): R.box((.028, .028, .58), (x, y, .29), w, bevel=.004)
    _flask(R, -.04, 0, .6, '#3a6a9a', 1.25); _bottle(R, .11, .04, .6, rnd, .24); _bottle(R, -.14, -.05, .6, rnd, .17)
    return R.root


WARD_BEDS = ((-.1, 4.45, 0), (.15, 6.3, 180))   # room between them for somebody to lean over the first   # centre x, y; 0 = pillow to the left
VIAL = (1.55, 4.9)          # the lamp table, off to the side so it never stands between the lens and the patient
GLOW = (.36, 3.1)           # where its warm light comes from


def ward_shell(name='ward_shell'):
    """a night ward in silhouette: iron beds with sleepers, tall blue windows, and in front a glass vial that gives warm light"""
    import env_assets
    R = Rig(name); Y = 7.0; iron = _m('metal', '#8a8f9c', 'iron', rough=.45); tr = _m('wood', '#20242f', 'wardframe')
    for x in (-1.8, 0.0, 1.8):
        R.box((.8, .04, 1.9), (x, Y - .02, 2.2), _lit('nightpane', '#38507e', .8)); [R.box((.04, .05, 1.9), (x + s, Y - .04, 2.2), tr) for s in (-.4, 0, .4)]; [R.box((.84, .05, .04), (x, Y - .04, z), tr) for z in (1.25, 2.2, 3.15)]
    for i, (x, y, turn) in enumerate(WARD_BEDS):   # side on to the camera, so a head on its pillow is seen and no iron end stands before it
        b = env_assets.bed(f'wbed{i}', lies=True); b.parent = R.root; b.location = (x, y, 0); b.rotation_euler = (0, 0, math.radians(turn))
    R.box((.6, .5, .05), (VIAL[0], VIAL[1], .9), _m('wood', '#3a2a1c', 'wardtable'), bevel=.01)
    for s in (-1, 1):
        for t in (-1, 1): R.box((.045, .045, .88), (VIAL[0] + s * .25, VIAL[1] + t * .2, .44), tr)
    g = _m('glass', '#e6f4f6', 'glassware'); R.cyl(.075, .17, (VIAL[0], VIAL[1], 1.04), _lit('penicillin', '#ffc24a', 3.2), 'z', seg=20); R.cyl(.092, .24, (VIAL[0], VIAL[1], 1.065), g, 'z', seg=20); R.cyl(.05, .05, (VIAL[0], VIAL[1], 1.205), g, 'z', seg=16); R.cyl(.056, .045, (VIAL[0], VIAL[1], 1.25), _m('metal', '#c79a3e', 'brass', rough=.3), 'z', seg=16); R.box((.09, .004, .07), (VIAL[0], VIAL[1] - .095, 1.04), _m('paper', '#f0e6c8', 'vlabel'))
    _point('vial_glow', (GLOW[0], GLOW[1] - .18, 1.22), 90, '#ffae3a', .1); _point('vial_wash', (0, 4.0, 1.5), 80, '#ffbe58', .5)
    return R.root


def _torus(R, c, rx, ry, r, mat, n=40, m=10):
    V = [(c[0] + (rx + r * math.cos(b * math.tau / m)) * math.cos(a * math.tau / n), c[1] + (ry + r * math.cos(b * math.tau / m)) * math.sin(a * math.tau / n), c[2] + r * math.sin(b * math.tau / m)) for a in range(n) for b in range(m)]
    o = sbl.mesh_obj('torus', V, [(a * m + b, (a + 1) % n * m + b, (a + 1) % n * m + (b + 1) % m, a * m + (b + 1) % m) for a in range(n) for b in range(m)], mat); R._add(o, (0, 0, 0), (0, 0, 0))


def _bedpan(R, x, y, z, rnd, way=(1, 0)):
    """an enamel bedpan with the mould floating in it: a long bowl, a broad rolled seat rim with a blue edge, and the hollow handle that gives it away. way: where the handle points"""
    w = _m('ceramic', '#f3f4ee', 'enamel', rough=.15); blue = _m('ceramic', '#2f4a86', 'enamelrim', rough=.2); ux, uy = way
    def oval(o, k=1.25): o.scale = (k if ux else 1, k if uy else 1, 1); return o
    oval(R.cyl(.085, .07, (x, y, z + .037), w, 'z', r2=.12, seg=24))
    kx, ky = (1.25, 1.0) if ux else (1.0, 1.25); _torus(R, (x, y, z + .08), .124 * kx, .124 * ky, .024, w); _torus(R, (x, y, z + .097), .143 * kx, .143 * ky, .008, blue)
    oval(R.cyl(.105, .008, (x, y, z + .078), _m('fabric', rnd.choice(('#7f9a5a', '#a9bc7a', '#c9a44a')), 'broth' + str(rnd.randint(0, 2))), 'z', seg=24))
    k = 1.25; tip = (x + ux * .29, y + uy * .29, z + .115); _rod(R, (x + ux * .14 * k, y + uy * .14 * k, z + .06), tip, .03, w, 12); R.sph(.022, (tip[0] + ux * .012, tip[1] + uy * .012, tip[2] + .006), blue)


def _window(R, x, y, z, w, h, sky, tr, k=.9):
    R.box((w, .03, h), (x, y - .02, z), _lit('wsky' + sky[1:], sky, k)); [R.box((.05, .05, h), (x + s, y - .05, z), tr) for s in (-w / 2, 0, w / 2)]; [R.box((w + .08, .05, .05), (x, y - .05, z + s), tr) for s in (-h / 2, 0, h / 2)]


def oxford_lab(name='oxford_lab'):
    """1940: a crowded makeshift lab. Racks of bedpans growing mould, a long bench, a taped war window"""
    R = Rig(name); rnd = random.Random(5); Y = 5.6; wood = _m('wood', '#9a6a40', 'oxbench', rough=.45); tr = _m('wood', '#6e5a44', 'oxframe'); br = _m('metal', '#c9a052', 'brass', rough=.3)
    R.box((3.2, .7, .07), (.45, 4.95, .885), wood, bevel=.012)
    for x in (-1.05, .45, 1.95):
        for y in (4.65, 5.25): R.box((.07, .07, .85), (x, y, .425), tr)
    for z in (1.45, 1.95, 2.45):
        R.box((2.9, .34, .035), (.6, Y - .17, z), wood, bevel=.006)
        for k in range(6): _bedpan(R, -.66 + k * .52, Y - .18, z + .018, rnd)
    for x in (-.85, .6, 2.05): R.box((.06, .06, 2.6), (x, Y - .02, 1.3), tr)
    for k in range(4): _bedpan(R, -.66 + k * .68, 4.95, .922, rnd)
    for x, c in ((-1.0, '#e8b84a'), (1.75, '#b5651d')): _flask(R, x, 4.85, .92, c, 1.5)
    _window(R, -1.65, Y, 2.15, .95, 1.3, '#8a93a8', tr, .8)
    for s in (-1, 1): R.box((1.45, .012, .035), (-1.65, Y - .085, 2.15), _m('paper', '#e8dcc0', 'tape'), rot=(0, s * .93, 0))
    for x in (-.5, 1.4): _rod(R, (x, 4.4, 3.4), (x, 4.4, 2.75), .012, br); R.cyl(.2, .12, (x, 4.4, 2.7), _m('painted_metal', '#2f4a3a', 'shade'), 'z', r2=.05, seg=24); R.sph(.05, (x, 4.4, 2.63), _lit('oxbulb', '#ffe2a0', 6))
    _point('ox_lamp', (-.5, 4.4, 2.55), 45, '#ffd9a0', .1); _point('ox_lamp2', (1.4, 4.4, 2.55), 45, '#ffd9a0', .1)
    return R.root


def works(name='works'):
    """1943: the brewing hall. Riveted tanks taller than a man, pipes, gauges, a gantry rail"""
    R = Rig(name); steel = _m('painted_metal', '#8aa0ac', 'tank'); dark = _m('metal', '#5a6470', 'pipe', rough=.4); br = _m('metal', '#c9a052', 'brass', rough=.3); w = _m('paper', '#f4efe0', 'dial')
    for i, (x, y) in enumerate(((-1.75, 5.2), (0.0, 5.6), (1.75, 5.2), (-.9, 7.0), (1.0, 7.0), (-2.9, 7.6), (2.9, 7.6), (-1.95, 8.6), (.05, 8.6), (2.0, 8.6))):
        R.cyl(.6, 2.1, (x, y, 1.25), steel, 'z', seg=36); R.sph((.6, .6, .28), (x, y, 2.3), steel)
        for z in (.3, 1.25, 2.2): R.cyl(.625, .07, (x, y, z), dark, 'z', seg=36)
        for s in (-.4, .4): R.box((.09, .09, .22), (x + s, y - .3, .1), dark)
        if i < 3:
            R.cyl(.11, .02, (x + .18, y - .61, 1.62), w, 'y', seg=20); R.cyl(.125, .012, (x + .18, y - .595, 1.62), br, 'y', seg=20); R.box((.012, .008, .09), (x + .2, y - .625, 1.65), dark, rot=(0, .6, 0))
            g = _m('glass', '#e6f4f6', 'glassware'); gx, gy = x - .22, y - .66; _rod(R, (gx, gy, .82), (gx, gy, 1.12), .024, _m('ceramic', '#e8a52a', 'brewjuice', rough=.1)); _rod(R, (gx, gy, .8), (gx, gy, 1.34), .034, g); [(R.sph(.05, (gx, gy, q), br), _rod(R, (gx, gy, q), (gx, y - .57, q), .018, br)) for q in (.8, 1.34)]; _rod(R, (x, y, 2.55), (x, y, 3.2), .07, dark)
    top = _m('wood', '#a8703f', 'vialbench'); gold = _m('ceramic', '#f0ad2c', 'vialgold', rough=.08); cap = _m('metal', '#c9ccd2', 'vialcap', rough=.3); R.box((1.1, .5, .05), (.85, 4.2, .6), top, bevel=.008)
    for x in (.35, 1.35): [R.box((.05, .05, .58), (x, yy, .29), top) for yy in (4.0, 4.4)]
    for j in range(4):
        for i in range(11): x, y = .37 + i * .096, 4.03 + j * .11; R.cyl(.028, .085, (x, y, .668), gold, 'z', seg=10); R.cyl(.02, .025, (x, y, .723), cap, 'z', seg=10)
    _rod(R, (-2.6, 5.4, 3.1), (2.6, 5.4, 3.1), .08, dark); _rod(R, (-2.6, 4.75, 1.0), (-1.1, 4.75, 1.0), .03, br)
    for x in (-2.5, -1.9, -1.3): _rod(R, (x, 4.75, 0), (x, 4.75, 1.0), .025, br)
    _point('works_key', (-1.2, 3.4, 3.2), 90, '#fff0d0', .3); _point('works_fill', (1.6, 3.8, 2.4), 60, '#bcd4ff', .3)
    return R.root


def cutaway(name='cutaway'):
    """one house sliced open from the front: Fleming's bench upstairs, the mould laboratory on the floor below, the floor between them cut through"""
    R = Rig(name); rnd = random.Random(9); wood = _m('wood', '#a8703f', 'cutbench'); tr = _m('wood', '#7a5234', 'cutframe'); g = _m('glass', '#e6f4f6', 'glassware')
    up = _m('plaster', '#c6d2bc', 'upwall'); down = _m('plaster', '#8f7ea6', 'downwall'); brick = _m('brick', '#b4694a', 'cutbrick'); cut = _m('wood', '#e8c28a', 'endgrain')
    R.box((2.9, .08, 1.7), (0, 5.55, 2.6), up); R.box((2.9, .08, 1.5), (0, 5.55, .75), down)
    for s in (-1, 1): R.box((.16, 1.2, 3.6), (s * 1.52, 5.0, 1.8), brick, bevel=.01)
    R.box((2.9, 1.2, .2), (0, 5.0, 1.6), _m('planks', '#8a5f3a', 'slab')); R.box((2.9, .03, .055), (0, 4.39, 1.67), cut); R.box((2.9, .03, .05), (0, 4.39, 1.52), _m('plaster', '#e4ddca', 'ceil'))
    for k in range(9): R.box((.09, .03, .1), (-1.3 + k * .325, 4.385, 1.585), tr)
    R.box((2.9, 1.2, .1), (0, 5.0, -.05), _m('planks', '#6a4a30', 'cutfloor'))
    _window(R, -.85, 5.55, 2.6, .7, 1.0, '#9fc4e8', tr)
    R.box((1.3, .42, .05), (.45, 5.2, 2.28), wood)
    for x in (-.15, 1.05): R.box((.05, .36, .54), (x, 5.2, 1.98), tr)
    for k in range(6): R.cyl(.075 - .001 * k, .026, (.15 + .006 * k * (-1) ** k, 5.15, 2.318 + .027 * k), g, 'z', seg=20)
    for k in range(4): _bottle(R, .5 + .16 * k, 5.25, 2.31, rnd)
    fur = [_m('grass', c, f'cfur{k}', tsize=.08) for k, c in enumerate(('#e4f4ea', '#6fbf9c', '#2c7a64'))]
    def clump(x, y, z, r):
        for _ in range(90): a, d = rnd.uniform(0, 6.3), r * rnd.random() ** .5; k = 2 if d < r * .35 else 1 if d < r * .72 else 0; R.sph((r * .13, r * .13, r * .09), (x + d * math.cos(a), y + d * math.sin(a) * .7, z + rnd.uniform(0, r * .12)), fur[k])
    R.box((1.5, .46, .05), (-.55, 5.15, .72), wood)
    for x in (-1.25, .15): R.box((.05, .4, .7), (x, 5.15, .35), tr)
    for x in (-1.1, -.68, -.26): R.cyl(.18, .035, (x, 5.02, .765), g, 'z', seg=28); R.cyl(.165, .008, (x, 5.02, .776), _m('ceramic', '#e0a94e', 'cutagar', rough=.15), 'z', seg=28); clump(x, 5.02, .8, .17)
    for z in (.55, 1.05):
        R.box((1.0, .24, .035), (.82, 5.4, z), wood)
        for k in range(4): x = .45 + k * .25; R.cyl(.085, .2, (x, 5.4, z + .12), g, 'z', seg=16); clump(x, 5.36, z + .04, .085)
    _point('cut_up', (.1, 4.1, 3.0), 40, '#ffe2b0', .2); _point('cut_down', (-.3, 4.0, 1.25), 75, '#e6f2c8', .2)
    return R.root


def lab_flask(name='lab_flask'):
    """one flask of the golden juice"""
    R = Rig(name); _flask(R, 0, 0, 0, '#ffb52e', 1.5); R.cyl(.03, .03, (0, 0, .36), _m('wood', '#b07a42', 'cork'), 'z', seg=10)
    return R.root


def agar_world(name='agar_world', r=1.7):
    """the inside of a lab dish at the size of a country: a rolling jelly ground, a glass wall round it, colonies like hills, a furry mould wood. Ground level .9"""
    R = Rig(name); rnd = random.Random(21); n, rings = 72, 26
    S = dishes.Skin('#b98334')
    for _ in range(260): S.blob(rnd.random(), rnd.random(), rnd.uniform(.006, .03), rnd.choice(('#d9a44a', '#a06a22', '#c99440')), .8, rnd)
    agar = S.material('agar_ground', .12)
    def hz(x, y): return .9 + .022 * math.sin(x * 5.3 + 1) * math.cos(y * 4.1) + .016 * math.sin((x + y) * 9.7) + .05 * max(0, (math.hypot(x, y) / r - .9) * 10) ** 2 * .1
    V = [(0, 0, hz(0, 0))] + [(r * k / rings * math.cos(i * math.tau / n), r * k / rings * math.sin(i * math.tau / n), hz(r * k / rings * math.cos(i * math.tau / n), r * k / rings * math.sin(i * math.tau / n))) for k in range(1, rings + 1) for i in range(n)]
    at = lambda k, i: 1 + (k - 1) * n + i % n
    F = [(0, at(1, i), at(1, i + 1)) for i in range(n)] + [(at(k, i), at(k + 1, i), at(k + 1, i + 1), at(k, i + 1)) for k in range(1, rings) for i in range(n)]
    o = sbl.mesh_obj('ground', V, F, agar); L = o.data.uv_layers.new(name='uv')
    for p in o.data.polygons:
        for li in p.loop_indices: v = o.data.vertices[o.data.loops[li].vertex_index].co; L.data[li].uv = (v.x / (2 * r) + .5, v.y / (2 * r) + .5)
    R._add(o, (0, 0, 0), (0, 0, 0))
    R.cyl(r * 1.02, .1, (0, 0, .84), _m('glass', '#e6f4f6', 'glassware'), 'z', seg=72)
    prof = [(r * 1.035, .86), (r * 1.07, .86), (r * 1.075, 1.17), (r * 1.068, 1.2), (r * 1.052, 1.21), (r * 1.038, 1.2), (r * 1.032, 1.17)]; m = len(prof); seg = 144
    W_ = [(q * math.cos(i * math.tau / seg), q * math.sin(i * math.tau / seg), z) for q, z in prof for i in range(seg)]
    w_ = sbl.mesh_obj('wall', W_, [(k * seg + i, k * seg + (i + 1) % seg, ((k + 1) % m) * seg + (i + 1) % seg, ((k + 1) % m) * seg + i) for k in range(m) for i in range(seg)], _m('glass', '#dff0f2', 'glassware')); R._add(w_, (0, 0, 0), (0, 0, 0))
    lip = sbl.principled('lipshine', '#ffffff', rough=.05, emit='#dff4ff', emit_strength=.5); q = r * 1.052
    for i in range(seg): a0, a1 = i * math.tau / seg, (i + 1) * math.tau / seg; _rod(R, (q * math.cos(a0), q * math.sin(a0), 1.212), (q * math.cos(a1), q * math.sin(a1), 1.212), .004, lip, 6)
    cream = _m('ceramic', '#f1e2b0', 'colony', rough=.25)
    for _ in range(46):
        a, d = rnd.uniform(0, 6.3), r * .92 * rnd.random() ** .5; x, y = d * math.cos(a), d * math.sin(a); q = rnd.uniform(.03, .11)
        if math.hypot(x + .2, y + .5) > .55: R.sph((q, q, q * .45), (x, y, hz(x, y)), cream)   # the middle of the stage stays open for the germs
    fur = [_m('grass', c, f'fur{k}', tsize=.1) for k, c in enumerate(('#cfd8b4', '#7f9a5a', '#46663a'))]
    for _ in range(420):
        a, d = rnd.uniform(0, 6.3), .42 * rnd.random() ** .6; x, y = .55 + d * math.cos(a), .75 + d * math.sin(a); k = 0 if d > .3 else 1 if d > .17 else 2; h = (.42 - d) * .5 * rnd.uniform(.5, 1.2) + .03
        R.sph((.02, .02, h / 2), (x, y, hz(x, y) + h / 2), fur[k]); R.sph(.028, (x, y, hz(x, y) + h), fur[k])
    return R.root
