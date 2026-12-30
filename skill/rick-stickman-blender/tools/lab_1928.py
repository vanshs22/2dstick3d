"""Fleming's lab, built as a furnished room: turned bench legs, a bevelled tile wall, a stone arch, real glassware shapes, pipes, Poly Haven furniture and lamps, brick houses beyond the window.
Layout is the one film_spec/dirty_dish/shoot.py stages in: bench top .92 high over x -2.35..0.55 at y 4.58..5.58, window x -1.62..-.18, door x .8..1.8, back wall at y 5.6."""
import math, random
from mathutils import Vector
import sbl, dishes
from rail_assets import Rig
from sets_1928 import _m, _lit, _point, _rod

Y = 5.6
TOP = .92


def _cc0(R, aid, x, y, z=0.0, yaw=0, **size):
    """a Poly Haven model as part of this set; it must be fetched (tools/cc0.py)"""
    import cc0
    o = cc0.model(aid, **size); o.parent = R.root; o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(yaw)); return o


def _lathe(R, prof, mat, at, seg=24): dishes.lathe(R, prof, mat, at=at, seg=seg)


def _glass(): return _m('glass', '#e6f4f6', 'glassware')


def bottle(R, x, y, z, rnd, kind=None, k=1.0):
    """one piece of glassware. kind: apothecary | jar | erlen | round | beaker. Never two alike: height, width and filling vary"""
    kind = kind or rnd.choice(('apothecary', 'apothecary', 'jar', 'erlen', 'round', 'beaker'))
    k *= rnd.uniform(.85, 1.18); at = (x, y, z)
    tint = rnd.choice(('#2f5a4a', '#7a3f22', '#23395f', '#8a6a1e', '#4a2430', '#2f5a72')); liq = rnd.choice(('#c98a2a', '#3f7a5a', '#8a3a2a', '#3a6a9a', '#b8a44a'))
    body = _m('glass', tint, 'bot' + tint[1:], alpha=.62); juice = _m('ceramic', liq, 'liq' + liq[1:], rough=.1); cork = _m('wood', '#b07a42', 'cork'); paper = _m('paper', '#e8dcbc', 'label'); g = _glass()
    S = lambda P: [(r * k, h * k) for r, h in P]
    if kind == 'apothecary':   # coloured glass, shoulder, short neck, stopper, label
        _lathe(R, S([(0, 0), (.040, 0), (.046, .008), (.046, .105), (.038, .128), (.017, .142), (.017, .165), (.022, .170), (0, .170)]), body, at)
        _lathe(R, S([(0, .170), (.015, .170), (.015, .186), (.020, .190), (.016, .202), (0, .204)]), rnd.choice((cork, body)), at)
        _lathe(R, S([(0, .034), (.0472, .034), (.0474, .088), (0, .088)]), paper, at)
        f = rnd.uniform(.03, .09); _lathe(R, S([(0, .006), (.041, .008), (.041, .008 + f), (0, .008 + f)]), juice, at)   # what is in it, seen through the coloured glass
    elif kind == 'jar':   # wide mouth, ground lid
        _lathe(R, S([(0, 0), (.052, 0), (.056, .010), (.056, .098), (.048, .110), (.048, .120), (.044, .120), (.044, .108), (.052, .096), (.052, .008), (0, .008)]), g, at)
        _lathe(R, S([(0, .009), (.050, .009), (.050, .009 + rnd.uniform(.03, .08)), (0, .050)]), juice, at)
        _lathe(R, S([(0, .121), (.050, .121), (.050, .132), (.014, .136), (.016, .152), (0, .156)]), g, at)
    elif kind == 'erlen':   # conical flask
        _lathe(R, S([(0, 0), (.060, 0), (.064, .006), (.024, .105), (.019, .140), (.024, .150), (.020, .150), (.015, .140), (.020, .104), (.059, .008), (0, .008)]), g, at)
        f = rnd.uniform(.02, .065); _lathe(R, S([(0, .009), (.056, .009), (.056 - f * .40, .009 + f), (0, .009 + f)]), juice, at)
    elif kind == 'round':   # round-bottomed flask in a cork ring
        _lathe(R, S([(0, 0), (.040, 0), (.050, .012), (.040, .022), (0, .018)]), cork, at)
        _lathe(R, S([(0, .018), (.030, .022), (.052, .042), (.058, .068), (.050, .096), (.024, .116), (.016, .128), (.016, .185), (.022, .192), (.014, .192), (.012, .128), (0, .124)]), g, at)
        _lathe(R, S([(0, .024), (.028, .027), (.048, .045), (.053, .066), (0, .070)]), juice, at)
    else:   # beaker with a lip
        _lathe(R, S([(0, 0), (.042, 0), (.046, .008), (.046, .105), (.052, .114), (.046, .112), (.042, .103), (.042, .010), (0, .010)]), g, at)
        _lathe(R, S([(0, .011), (.0405, .011), (.0405, .011 + rnd.uniform(.02, .07)), (0, .04)]), juice, at)


def tube_rack(R, x, y, z):
    wood = _m('wood', '#8a5f3a', 'rack'); g = _glass()
    for h in (.012, .105): R.box((.40, .085, .016), (x, y, z + h), wood, bevel=.004)
    for s in (-.19, .19): R.box((.018, .085, .115), (x + s, y, z + .06), wood, bevel=.004)
    for i, c in enumerate(('#8a3a2a', '#3f6a4a', '#2a4a7a', '#c9a44a', '#5a2a5a', '#b5651d')):
        at = (x - .15 + i * .06, y, z + .02)
        _lathe(R, [(0, 0), (.011, .004), (.015, .016), (.015, .17), (.019, .178), (.013, .178), (.012, .02), (0, .008)], g, at, seg=16)
        _lathe(R, [(0, .006), (.0095, .01), (.0115, .022), (.0115, .03 + .018 * ((i * 3) % 5)), (0, .05)], _m('ceramic', c, 'tube' + c[1:], rough=.1), at, seg=12)


def leg(R, x, y, h, mat):
    """a turned bench leg: square blocks top and bottom, a swelling shaft between"""
    R.box((.085, .085, .13), (x, y, h - .065), mat, bevel=.008); R.box((.075, .075, .10), (x, y, .05), mat, bevel=.008)
    _lathe(R, [(0, .10), (.030, .10), (.040, .125), (.024, .15), (.028, .28), (.042, .46), (.030, .60), (.022, .68), (.040, .70), (.026, h - .13), (0, h - .13)], mat, (x, y, 0), seg=20)


def bench(R, rnd):
    wood = _m('wood', '#a8703f', 'bench', rough=.38); dark = _m('wood', '#7a4f2e', 'benchdark'); br = _m('metal', '#d0a452', 'brass', rough=.28)
    R.box((2.9, 1.0, .055), (-.9, 5.08, TOP - .0275), wood, bevel=.016); R.box((2.82, .92, .03), (-.9, 5.08, TOP - .075), dark, bevel=.008)
    for x in (-2.29, -.9, .49):
        for y in (4.66, 5.50): leg(R, x, y, TOP - .09, dark)
    for x, w in ((-1.95, .58), (-1.30, .66), (-.50, .66), (.15, .58)):   # drawer fronts: a frame and a raised panel, brass cup pulls
        R.box((w, .05, .17), (x, 4.66, TOP - .175), wood, bevel=.006); R.box((w - .09, .02, .095), (x, 4.63, TOP - .175), dark, bevel=.006)
        _rod(R, (x - .035, 4.605, TOP - .165), (x + .035, 4.605, TOP - .165), .011, br, 12); [R.sph(.012, (x + s, 4.612, TOP - .165), br) for s in (-.042, .042)]
    R.box((2.74, .80, .028), (-.9, 5.08, .24), dark, bevel=.008)


def tiles(R, rnd):
    """glazed tiles with real joints, two rows of green trim on top"""
    glaze = [_m('ceramic', c, 'tile' + c[1:], rough=.12) for c in ('#d9d8c4', '#cfd2bc', '#e2ddca', '#c6cdb8')]; trim = _m('ceramic', '#3f6a55', 'tiletrim', rough=.12); grout = _m('plaster', '#b7b59f', 'grout')
    x0, x1, z0, z1 = -2.38, .66, TOP, 1.50; R.box((x1 - x0, .012, z1 - z0), ((x0 + x1) / 2, Y - .006, (z0 + z1) / 2), grout)
    tw, th, n = .152, .0725, 0
    while z0 + n * (th + .004) + th < z1 - .06:
        z = z0 + n * (th + .004) + th / 2; x = x0 - (tw / 2 if n % 2 else 0)
        while x < x1:
            a, b = max(x, x0), min(x + tw, x1)
            if b - a > .03: R.box((b - a - .004, .022, th), ((a + b) / 2, Y - .018 - rnd.uniform(0, .0025), z), rnd.choice(glaze), bevel=.006)
            x += tw + .0035
        n += 1
    for x in [x0 + i * .152 for i in range(20)]: R.box((.147, .032, .046), (x + .076, Y - .022, z1 - .03), trim, bevel=.011)


def arch(R, cx, z, rx, rz, ring, depth, y, mat, seg=24, fill=None, top=None):
    """one curved stone head over an opening: inner half-ellipse rx x rz springing at z; fill: the wall between the curve and the flat top of the opening"""
    pt = lambda i, a, b: (cx - a * math.cos(math.pi * i / seg), z + b * math.sin(math.pi * i / seg))
    V, F = [], []
    for i in range(seg + 1):
        for a, b in ((rx, rz), (rx + ring, rz + ring)):
            x, zz = pt(i, a, b); V += [(x, y - depth / 2, zz), (x, y + depth / 2, zz)]
    for i in range(seg):
        a, b = i * 4, (i + 1) * 4
        F += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
    F += [(0, 1, 3, 2), (seg * 4, seg * 4 + 2, seg * 4 + 3, seg * 4 + 1)]
    o = sbl.mesh_obj('arch', V, F, mat, smooth=False); R._add(o, (0, 0, 0), (0, 0, 0))
    for side in (0, 1):
        if fill is None: break
        half = range(0, seg // 2 + 1) if side == 0 else range(seg // 2, seg + 1); corner = (cx + (-1 if side == 0 else 1) * (rx + ring), top)
        P = [pt(i, rx + ring, rz + ring) for i in half]; V = [(corner[0], y - depth / 2 + .002, corner[1])] + [(px, y - depth / 2 + .002, pz) for px, pz in P]
        o = sbl.mesh_obj('spandrel', V, [(0, i + 1, i + 2) for i in range(len(P) - 1)], fill, smooth=False); R._add(o, (0, 0, 0), (0, 0, 0))


def window(R, rnd):
    tr = _m('plastic', '#d6cfba', 'winframe', rough=.4); stone = _m('plaster', '#c4bba2', 'stone', tsize=.4)
    for x in (-1.665, -.135): R.box((.095, .34, 1.12), (x, Y + .05, 2.10), tr, bevel=.012); R.box((.13, .06, 1.10), (x, Y - .12, 2.10), stone, bevel=.014)
    R.box((1.72, .46, .07), (-.9, Y - .02, 1.52), stone, bevel=.016); R.box((1.66, .34, .04), (-.9, Y - .02, 1.47), stone, bevel=.01)
    arch(R, -.9, 2.62, .72, .30, .13, .40, Y + .01, stone, fill=_m('plaster', '#c6d2bc', 'wall'), top=3.06)
    R.box((.10, .07, .16), (-.9, Y - .19, 3.0), stone, bevel=.014)   # keystone
    for x in (-1.14, -.66): R.box((.03, .035, 1.36), (x, Y + .1, 2.22), tr, bevel=.006)
    for z in (1.58, 2.02, 2.50): R.box((1.44, .035, .032), (-.9, Y + .1, z), tr, bevel=.006)
    bottle(R, -.34, Y - .12, 1.555, rnd, 'round', 1.1); bottle(R, -1.48, Y - .12, 1.555, rnd, 'apothecary', .9); bottle(R, -1.36, Y - .08, 1.555, rnd, 'erlen', .8)


def sky_photo(R, aid, at, w, h):
    """one plane carrying a photograph of a real sky, lit by itself"""
    import bpy, cc0
    m = bpy.data.materials.new('sky_' + aid); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(cc0.sky(aid), check_existing=True); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs['Strength'].default_value = .95
    nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
    q = sbl.mesh_obj('skyplane', [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, smooth=False); uv = q.data.uv_layers.new(name='uv')
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    R._add(q, at, (0, 0, 0))


def town(R):
    """the street seen from an upper floor: brick houses with tiled roofs and chimneys, a sky behind them"""
    import assets_lib as al
    sky_photo(R, 'kloofendal_48d_partly_cloudy_puresky', (-.9, Y + 16.0, -.3), 20.0, 8.6)
    for n, (x, y, z, w, wall, roof, fl) in enumerate(((-4.9, 14.4, -3.4, 4.2, '#a8604a', '#5f5468', 2), (-.7, 15.0, -3.9, 4.0, '#c9a27a', '#8a4434', 2), (3.4, 14.2, -3.2, 3.9, '#8f4a38', '#6a3a30', 2), (-2.6, 19.5, -2.0, 4.6, '#b98a72', '#77708e', 2), (2.2, 20.5, -2.4, 4.8, '#c49c90', '#8f6a78', 2))):
        o = al.build('house', name=f'town{n}', w=w, d=3.0, h=2.7, floors=fl, wall='brick', wall_col=wall, roof_col=roof, seed=n + 2); o.parent = R.root; o.location = (x, y, z)


def shelf(R, x0, x1, z, rnd):
    """a board on two iron brackets, crowded with glass"""
    wood = _m('wood', '#a8703f', 'bench', rough=.45); iron = _m('metal', '#3a3c40', 'iron', rough=.5)
    R.box((x1 - x0, .24, .032), ((x0 + x1) / 2, Y - .12, z), wood, bevel=.008)
    for x in (x0 + .07, x1 - .07):
        _rod(R, (x, Y - .012, z - .17), (x, Y - .012, z - .015), .009, iron); _rod(R, (x, Y - .012, z - .018), (x, Y - .2, z - .018), .009, iron)
        P = [(x, Y - .012 - .17 * math.sin(a), z - .17 + .155 * (1 - math.cos(a))) for a in (math.pi / 2 * i / 6 for i in range(7))]; [_rod(R, p, q, .006, iron, 8) for p, q in zip(P, P[1:])]
    x = x0 + .065
    while x < x1 - .05: bottle(R, x, Y - .12 + rnd.uniform(-.04, .03), z + .016, rnd, k=rnd.uniform(.8, 1.0)); x += rnd.uniform(.11, .145)


def pipes(R):
    cu = _m('metal', '#b4693a', 'copper', rough=.32); br = _m('metal', '#d0a452', 'brass', rough=.28); red = _m('painted_metal', '#a63a30', 'valve')
    run = [(-2.36, 5.52, 1.62), (-2.36, 5.52, 3.16), (.62, 5.52, 3.16), (.62, 5.52, 3.4)]
    for a, b in zip(run, run[1:]): _rod(R, a, b, .028, cu, 16)
    for p in run[:-1]: R.sph(.042, p, br)
    for x in (-1.7, -.9, -.1): R.box((.045, .09, .085), (x, 5.56, 3.16), br, bevel=.008)
    c = Vector((-2.36, 5.45, 2.05))
    for i in range(20):
        a, b = i * math.tau / 20, (i + 1) * math.tau / 20; _rod(R, c + Vector((math.cos(a) * .085, 0, math.sin(a) * .085)), c + Vector((math.cos(b) * .085, 0, math.sin(b) * .085)), .011, red, 8)
    for i in range(3): a = i * math.tau / 3; _rod(R, c, c + Vector((math.cos(a) * .085, 0, math.sin(a) * .085)), .008, red, 8)
    _rod(R, c, c + Vector((0, .07, 0)), .016, br)


def wainscot(R):
    """panelled wood up to a rail on both side walls"""
    wood = _m('wood', '#7a5436', 'wainscot', rough=.5); cap = _m('wood', '#5a3a22', 'wainscotcap')
    for s in (-1, 1):
        x = s * 2.38
        R.box((.03, 7.8, 1.0), (x, 1.7, .50), wood); R.box((.07, 7.8, .05), (x - s * .02, 1.7, 1.02), cap, bevel=.012)
        for i in range(13):
            y = -1.9 + i * .6
            R.box((.035, .06, .96), (x - s * .012, y - .3, .48), cap, bevel=.008); R.box((.025, .42, .62), (x - s * .02, y, .50), wood, bevel=.014)


def corridor(R):
    """beyond the doorway: a real passage with a picture and a warm sconce"""
    br = _m('metal', '#d0a452', 'brass', rough=.28); tr = _m('wood', '#8a5f3a', 'frame'); pl = _m('plaster', '#8a6a4a', 'corridor')
    R.box((1.3, 1.7, .08), (1.3, Y + .85, -.04), _m('planks', '#4a3224', 'hallfloor')); R.box((.08, 1.7, 2.3), (.72, Y + .93, 1.15), pl); R.box((.08, 1.7, 2.3), (1.88, Y + .93, 1.15), pl); R.box((1.3, 1.7, .08), (1.3, Y + .93, 2.32), pl); R.box((1.3, .08, 2.3), (1.3, Y + 1.76, 1.15), pl)
    R.box((1.1, .03, .08), (1.3, Y + 1.7, .95), tr, bevel=.008); R.box((.42, .03, .6), (1.14, Y + 1.7, 1.5), tr, bevel=.012); R.box((.34, .02, .52), (1.14, Y + 1.68, 1.5), _m('fabric', '#5a6a5a', 'picture'))
    R.box((.05, .1, .14), (1.82, Y + .9, 1.6), br, bevel=.008); R.sph(.06, (1.76, Y + .9, 1.72), _lit('sconce', '#ffc276', 7)); _point('hall_lamp', (1.6, Y + .9, 1.75), 22, '#ffbe72')


def paperwork(R, x, y, z, rnd):
    for i in range(5): R.box((.26, .19, .006), (x + rnd.uniform(-.012, .012), y + rnd.uniform(-.012, .012), z + .003 + i * .0065), _m('paper', rnd.choice(('#ddd0ac', '#e8dcc0', '#cfc09a')), f'note{i}'), rot=(0, 0, rnd.uniform(-.2, .2)), bevel=.001)


def pendant(R, x, y, z, k=1.0, top=3.4, green='#1f4a3a'):
    """an enamel factory shade on a cord: painted outside, cream inside, a warm bulb tucked under it; z = the rim"""
    br = _m('metal', '#c99a48', 'brass', rough=.3)
    _lathe(R, [(r * k, h * k) for r, h in ((0, .150), (.045, .146), (.105, .118), (.165, .062), (.208, .012), (.215, 0), (.205, 0), (.196, .014), (.155, .058), (.098, .106), (.04, .134), (0, .136))], _m('ceramic', green, 'enamel' + green[1:], rough=.16), (x, y, z), 36)
    _lathe(R, [(r * k, h * k) for r, h in ((0, .132), (.04, .130), (.096, .102), (.150, .055), (.192, .012), (.19, .012), (.146, .052), (.093, .098), (0, .128))], _lit('shadein', '#ffe3b4', .55), (x, y, z), 36)
    _lathe(R, [(r * k, h * k) for r, h in ((0, .150), (.036, .150), (.036, .19), (.022, .215), (0, .216))], br, (x, y, z), 20)
    R.sph(.042 * k, (x, y, z + .05 * k), _lit('bulb', '#ffd9a0', 2.2)); _rod(R, (x, y, z + .2 * k), (x, y, top), .006, _m('plastic', '#2a2430', 'ink'))


def lab_shell(name='lab_shell'):
    R = Rig(name); rnd = random.Random(12); br = _m('metal', '#d0a452', 'brass', rough=.28); tr = _m('wood', '#8a5f3a', 'frame'); ink = _m('plastic', '#2a2430', 'ink')
    bench(R, rnd); tiles(R, rnd); window(R, rnd); town(R); corridor(R); pipes(R); wainscot(R)
    for x0, x1, z in ((-.06, .66, 1.72), (-.06, .66, 2.18), (-.06, .66, 2.64), (-2.28, -1.74, 1.74), (-2.28, -1.74, 2.22), (-2.28, -1.74, 2.70)): shelf(R, x0, x1, z, rnd)
    # on the bench: the back and the two ends are crowded, the middle front stays free for the story's own dishes
    for x, y, kind, k in ((-2.15, 4.92, 'erlen', 1.5), (-1.98, 5.22, 'round', 1.4), (-2.2, 5.34, 'apothecary', 1.5), (-1.02, 5.36, 'jar', 1.2), (-.86, 5.42, 'apothecary', 1.2), (-.45, 5.34, 'beaker', 1.1), (.22, 5.36, 'erlen', 1.3), (.40, 5.20, 'apothecary', 1.3), (.45, 4.86, 'jar', 1.0), (-1.75, 5.40, 'beaker', 1.3)): bottle(R, x, y, TOP, rnd, kind, k)
    tube_rack(R, -1.38, 5.38, TOP); paperwork(R, -1.22, 4.86, TOP, rnd)
    _cc0(R, 'chemistry_set', -.18, 5.40, TOP, 0, length=.62); _cc0(R, 'bunsen_burner', -1.02, 5.12, TOP, 0, height=.17); _cc0(R, 'binder_notebook', -1.86, 4.80, TOP, 8, length=.42); _cc0(R, 'magnifying_glass_01', -1.58, 4.78, TOP, -35, height=.05)
    # under it
    _cc0(R, 'wooden_crate_01', -1.82, 5.05, 0, 8, height=.42); _cc0(R, 'brass_pot_01', -.32, 5.18, .254, 0, height=.24); _cc0(R, 'pot_enamel_01', -1.28, 5.12, .254, 40, height=.2); _cc0(R, 'metal_jug', .22, 5.02, .254, 0, height=.34)
    # round the walls
    _cc0(R, 'vintage_cabinet_01', -2.04, 3.55, 0, 90, height=2.2); _cc0(R, 'vintage_wooden_drawer_01', -2.0, 1.75, 0, 90, height=.92); _cc0(R, 'painted_wooden_cabinet', 2.06, 4.55, 0, -90, height=.95)
    _cc0(R, 'Shelf_01', 2.22, 1.9, 0, -90, height=1.9); _cc0(R, 'wooden_ladder', 2.08, 5.3, 0, -90, height=1.7); _cc0(R, 'wooden_stool_01', -1.55, 3.95, 0, 20, height=.56); _cc0(R, 'medical_box', 2.04, 4.35, .95, -90, length=.42)
    for k, (z, n) in enumerate(((.40, 3), (.86, 3), (1.32, 2))):
        for i in range(n): bottle(R, 2.18, 1.55 + i * .28 + .05 * k, z, rnd, k=1.1)
    for x, y in ((2.02, 4.75), (2.08, 4.95), (-1.92, 1.45), (-1.98, 2.0)): bottle(R, x, y, .95 if x > 0 else .92, rnd, k=1.2)
    # on the walls: a clock over the door, framed charts over the panelling
    _cc0(R, 'wall_clock', 1.3, Y - .05, 2.42, 0, height=.38); _cc0(R, 'wooden_bowl_01', -1.55, 5.05, TOP, 0, height=.07); _cc0(R, 'ceramic_vase_01', -2.2, 4.72, TOP, 0, height=.24)
    for s, y, z, w, h in ((-1, 2.4, 1.95, .62, .8), (1, 3.55, 1.9, .5, .66), (1, .6, 1.85, .7, .52), (-1, .2, 1.8, .5, .66)):
        x = s * 2.37; R.box((.035, w, h), (x, y, z), tr, bevel=.012); R.box((.02, w - .08, h - .08), (x - s * .016, y, z), _m('paper', '#e8dcbc', 'chart'))
        for i in range(6): R.box((.006, (w - .2) * rnd.uniform(.4, 1.0), .014), (x - s * .03, y, z - h * .3 + i * h * .11), ink)
    # the lamp over the bench
    pendant(R, -.42, 4.9, 2.42); _point('lab_lamp', (-.42, 4.9, 2.34), 14, '#ffc98a')
    return R.root
