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


def lab_shell(name='lab_shell'):
    """dark worn bench, tiled splash, a tall arched window with rooftops beyond, reagent shelves, a hanging brass lamp, and a real corridor behind the doorway (x .8 to 1.8 of the back wall at y 5.6)"""
    R = Rig(name); rnd = random.Random(12); Y = 5.6
    bench = _m('wood', '#3b2616', 'bench', rough=.4); dark = _m('wood', '#2a1a10', 'benchdark'); br = _m('metal', '#b98c3a', 'brass', rough=.28); tr = _m('wood', '#4a3320', 'frame'); stone = _m('plaster', '#c4bba2', 'stone', tsize=.4)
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
    a = math.radians(38); hx, hy = -.19, Y - .02; at_ = lambda d: (hx - d * math.cos(a), hy - d * math.sin(a))   # one casement left open: the clue of the opening
    for d, w_, h_ in ((.02, .045, 1.0), (.46, .045, 1.0)): R.box((w_, .03, h_), (*at_(d), 2.02), tr, rot=(0, 0, a))
    for z in (1.52, 2.02, 2.52): R.box((.46, .03, .045), (*at_(.24), z), tr, rot=(0, 0, a))
    R.box((.42, .008, .96), (*at_(.24), 2.02), _m('glass', '#e6f4f6', 'glassware'), rot=(0, 0, a))
    for i, c in enumerate(('#e9b27a', '#e2c39c', '#bfcad0', '#8fb0cc', '#6f94bc')): R.box((3.2, .03, .42), (-.9, 7.3, 1.35 + i * .42), _lit(f'sky{i}', c, .9))
    for depth, col, lo, seeds in ((6.9, '#7b7a8c', 1.75, 1), (6.55, '#565366', 1.55, 2), (6.2, '#3a3646', 1.38, 3)):
        r2 = random.Random(seeds); x = -2.2
        while x < .4:
            w = r2.uniform(.2, .42); h = r2.uniform(.12, .42); R.box((w, .08, h), (x + w / 2, depth, lo + h / 2), _lit(f'town{seeds}', col, .55)); R.cyl(w * .6, .08, (x + w / 2, depth, lo + h), _lit(f'roof{seeds}', col, .4), 'y', seg=3)
            if r2.random() < .7: R.box((.04, .06, .16), (x + w * .8, depth, lo + h + .1), _lit(f'town{seeds}', col, .55))
            x += w + .02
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
    R.box((.4, .3, .6), (0, 0, .3), _m('fabric', '#3f5a48', 'drape'), bevel=.05)
    _flask(R, -.04, 0, .6, '#3a6a9a', 1.25); _bottle(R, .11, .04, .6, rnd, .24); _bottle(R, -.14, -.05, .6, rnd, .17)
    return R.root


WARD_BEDS = ((-.1, 4.45, 0), (.15, 5.55, 180), (-.1, 6.65, 0))   # centre x, y; 0 = pillow to the left
VIAL = (.36, 3.1)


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
    g = _m('glass', '#e6f4f6', 'glassware'); R.cyl(.075, .17, (VIAL[0], VIAL[1], 1.04), _lit('penicillin', '#ffc24a', 3.2), 'z', seg=20); R.cyl(.092, .24, (VIAL[0], VIAL[1], 1.065), g, 'z', seg=20); R.cyl(.05, .05, (VIAL[0], VIAL[1], 1.205), g, 'z', seg=16); R.cyl(.056, .045, (VIAL[0], VIAL[1], 1.25), _m('metal', '#c79a3e', 'brass', rough=.3), 'z', seg=16); R.box((.09, .004, .07), (0, 2.808, 1.04), _m('paper', '#f0e6c8', 'vlabel'))
    _point('vial_glow', (VIAL[0], VIAL[1] - .18, 1.22), 90, '#ffae3a', .1); _point('vial_wash', (0, 4.0, 1.5), 80, '#ffbe58', .5)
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
