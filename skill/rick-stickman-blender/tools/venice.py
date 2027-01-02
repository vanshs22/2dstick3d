"""Venice: the city on wooden piles. Things (palazzo, campanile, canal_bridge, gondola, paline, pile, pile_rig, stone_hut, pile_section) and
places (venice_canal, lagoon, timber_valley). Units metres, +Y away from the default camera, Z up. Surfaces take the Poly Haven textures of
materials_lib (plaster, brick, roof_tile, marble, mud, planks). Registered by env_builders.build() through register()."""
import math, random
import bpy, bmesh
import sbl, materials_lib as ml, assets_lib as al
from rail_assets import Rig

M = lambda kind, col=None, reg='', **o: ml.get(kind, col, region=reg, **o)
PLASTER = ('#d9a35f', '#c4664a', '#d98f80', '#e3cfa6', '#b24d3a', '#e0b47c', '#c98a6a', '#a9b59a')   # ochre, terracotta, rose, cream, Venetian red, sand, salmon, sage
WATER = '#2f7f82'


def _lit(name, col, k): return sbl.principled(name, col, rough=.9, emit=col, emit_strength=k)


def _rod(R, a, b, r, mat, seg=8):
    from mathutils import Vector
    a, b = Vector(a), Vector(b); d = b - a; o = sbl.cylinder('rod', r=r, h=d.length, mat=mat, seg=seg); R._add(o, (0, 0, 0), (0, 0, 0)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = (a + b) / 2; return o


def _loft(R, name, rings, mat):
    """a closed skin through rings of points (each ring the same count), capped at both ends"""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in ring] for ring in rings]; n = len(rings[0])
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(V[0][::-1]); bm.faces.new(V[-1]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat); sbl.link(o)
    for p in me.polygons: p.use_smooth = True
    return R._add(o, (0, 0, 0), (0, 0, 0))


# ---------------------------------------------------------------------------------------------------------------- buildings
def palazzo(name='palazzo', w=7.0, d=9.0, floors=3, col=None, seed=1, water=True, lit=0.0, lod='hi'):
    """a Venetian house front: stone water door or shop door, arched windows in white stone frames, green shutters, a balcony on the noble floor,
    a cornice, a tiled roof and funnel chimneys. Its front is at y = 0 and faces -Y; it stands on z = 0. lit: share of windows lit from inside"""
    R = Rig(name); rnd = random.Random(seed); col = col or PLASTER[seed % len(PLASTER)]; fh = 3.1; h = floors * fh + .6
    wall = M('plaster', col, 'pal' + col[1:]); stone = M('marble', '#ece6da', 'istria'); glass = M('glass', '#2a3c46', 'palglass', rough=.1, metal=.75, alpha=1.0); shut = M('painted_wood', '#3f6a4a', 'shutter'); dark = M('wood', '#3a2618', 'paldoor')
    glow = _lit('palglow', '#ffc46a', 2.2); roof = M('roof_tile', '#a9543a', 'palroof')
    R.box((w, d, h), (0, d / 2, h / 2), wall)
    R.box((w + .04, .06, .7), (0, -.03, .35), stone)   # Istrian stone foot: water does not climb it
    R.box((w + .3, .5, .22), (0, .1, h - .11), stone, bevel=.03)   # cornice
    if lod == 'hi':
        dw = 1.5; R.box((dw, .12, 2.3), (0, -.02, 1.15), dark); R.cyl(dw / 2, .12, (0, -.02, 2.3), dark, 'y', seg=20)   # the door, arched
        R.box((dw + .3, .14, .16), (0, -.04, .06), stone); [R.box((.14, .14, 2.4), (s * (dw / 2 + .08), -.04, 1.2), stone) for s in (-1, 1)]
        R.cyl(dw / 2 + .12, .1, (0, -.03, 2.3), stone, 'y', seg=20)
    n = max(2, int(w / 1.55)); xs = [-w / 2 + (i + .5) * w / n for i in range(n)]
    for f in range(floors):
        z0 = .9 + f * fh + (.0 if f else .35); noble = f == 1; ww, wh = (.82, 1.9) if noble else (.72, 1.45)
        for i, x in enumerate(xs):
            if f == 0 and lod == 'hi' and abs(x) < 1.0: continue
            on = rnd.random() < lit
            R.box((ww, .08, wh), (x, -.01, z0 + wh / 2), glow if on else glass); R.cyl(ww / 2, .08, (x, -.01, z0 + wh), glow if on else glass, 'y', seg=16)
            R.box((ww + .2, .1, .12), (x, -.04, z0 - .04), stone); [R.box((.1, .1, wh), (x + s * (ww / 2 + .05), -.04, z0 + wh / 2), stone) for s in (-1, 1)]
            if lod == 'hi':
                R.cyl(ww / 2 + .1, .06, (x, -.03, z0 + wh), stone, 'y', r2=None, seg=16)
                if not noble and rnd.random() < .7: [R.box((ww / 2 + .02, .05, wh + .1), (x + s * (ww * .75 + .06), -.06, z0 + wh / 2), shut) for s in (-1, 1)]
        if noble and lod == 'hi':
            R.box((w * .6, .7, .12), (0, -.35, z0 - .1), stone, bevel=.02)
            for k in range(int(w * .6 / .22)): R.cyl(.045, .62, (-w * .3 + .11 + k * .22, -.62, z0 + .25), stone, 'z', seg=8)
            R.box((w * .6, .12, .08), (0, -.64, z0 + .58), stone)
    R.box((w + .1, d * .55, .16), (0, d * .22, h + .55), roof, rot=(math.radians(-14), 0, 0)); R.box((w + .1, d * .55, .16), (0, d * .72, h + .55), roof, rot=(math.radians(14), 0, 0))
    for k in range(1 + seed % 2):
        x = -w / 3 + k * w / 2.4 + rnd.uniform(-.4, .4); R.cyl(.16, 1.6, (x, d * .3, h + 1.2), wall, 'z', seg=12); R.cyl(.2, .55, (x, d * .3, h + 2.2), wall, 'z', r2=.42, seg=12)
    return R.root


def campanile(name='campanile', h=38.0, col='#b56a4a'):
    """a brick bell tower: shaft with pilaster strips, open bell chamber, white stone attic and a green pyramid spire"""
    R = Rig(name); b = M('brick', col, 'camp'); st = M('marble', '#ece6da', 'istria'); sp = M('painted_metal', '#5f8f7a', 'spire'); w = 4.2; s = h * .72
    R.box((w, w, s), (0, 0, s / 2), b)
    for k in (-1, 1): [R.box((.35, .35, s), (k * w / 2, q * w / 2, s / 2), b) for q in (-1, 1)]
    R.box((w + .4, w + .4, .5), (0, 0, s + .25), st)
    for k in range(4): R.box((.5, .5, h * .1), ((k % 2 * 2 - 1) * (w / 2 - .25), (k // 2 * 2 - 1) * (w / 2 - .25), s + .5 + h * .05), st)
    R.box((w - .4, w - .4, h * .1), (0, 0, s + .5 + h * .05), M('plastic', '#1a1410', 'belldark'))
    R.box((w + .4, w + .4, .5), (0, 0, s + .75 + h * .1), st); R.box((w * .8, w * .8, h * .08), (0, 0, s + 1 + h * .14), b)
    R.cyl(w * .56, h * .14, (0, 0, s + 1 + h * .25), sp, 'z', r2=.05, seg=4)
    return R.root


def canal_bridge(name='canal_bridge', span=9.0, rise=2.6, width=4.0):
    """an arched stone bridge over a canal, steps up both sides, parapets with balusters (after the Rialto's single arch)"""
    R = Rig(name); st = M('marble', '#e8e1d2', 'bridge'); n = 18
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; x0, x1 = (t0 - .5) * span, (t1 - .5) * span; z = lambda t: rise * math.sin(math.pi * t)
        zc = (z(t0) + z(t1)) / 2; ang = math.atan2(z(t1) - z(t0), x1 - x0)
        R.box((x1 - x0 + .05, width, .55), ((x0 + x1) / 2, 0, zc - .1), st, rot=(0, -ang, 0))
        for s in (-1, 1): R.box((x1 - x0 + .05, .22, .12), ((x0 + x1) / 2, s * (width / 2 - .11), zc + .95), st, rot=(0, -ang, 0)); R.cyl(.06, .8, ((x0 + x1) / 2, s * (width / 2 - .11), zc + .5), st, 'z', seg=8)
    for s in (-1, 1): R.box((2.5, width + .4, 1.0), (s * (span / 2 + 1.0), 0, .0), st)
    return R.root


def gondola(name='gondola', L=10.0, lit=False):
    """a black gondola: long thin hull that rises at both ends, the steel ferro at the bow, a red seat in the middle"""
    R = Rig(name); hull = M('painted_metal', '#15151a', 'gondola', rough=.25); n = 28; ring = 10; rings = []
    for i in range(n + 1):
        t = i / n; x = (t - .5) * L; hw = .72 * math.sin(math.pi * t) ** .55 + .02; lift = .95 * abs(2 * t - 1) ** 5; bot = -.18 + lift; top = .32 + lift * 1.25
        rings.append([(x, hw * math.cos(a) * (1 if math.sin(a) <= 0 else 1), (bot + top) / 2 + (top - bot) / 2 * math.sin(a)) for a in [k / ring * 2 * math.pi for k in range(ring)]])
    _loft(R, name + '_hull', rings, hull)
    fe = M('metal', '#d8d8dc', 'ferro', rough=.2); R.box((.06, .04, .6), (L / 2 - .1, 0, 1.55), fe); [R.box((.05, .34, .05), (L / 2 - .02, 0, 1.3 + k * .14), fe) for k in range(4)]
    R.box((1.3, .9, .2), (0, 0, .28), M('fabric', '#8a1f24', 'gondseat')); R.box((.2, .6, .5), (-.5, 0, .45), M('fabric', '#8a1f24', 'gondseat'))
    return R.root


def paline(name='paline', h=3.6, col='#1f4f9a', n=2):
    """mooring poles in front of a water door: white with a coloured spiral, a painted cap"""
    R = Rig(name); wh = M('painted_wood', '#f2efe6', 'palwhite'); c = M('painted_wood', col, 'pal' + col[1:])
    for k in range(n):
        x = (k - (n - 1) / 2) * .7; R.cyl(.11, h, (x, 0, h / 2 - .9), wh, 'z', seg=12)
        for j in range(9): R.cyl(.115, .14, (x, 0, -.7 + j * .36), c, 'z', seg=12)
        R.cyl(.14, .22, (x, 0, h - .8), c, 'z', r2=.06, seg=12)
    return R.root


# ---------------------------------------------------------------------------------------------------------------- the piles
def _trunk(R, x, y, top, bottom, r, mat, tip=.45, rnd=None):
    """one pile: a trunk standing on its sharpened point"""
    R.cyl(r, top - bottom - tip, (x, y, (top + bottom + tip) / 2), mat, 'z', seg=12); R.cyl(r, tip, (x, y, bottom + tip / 2), mat, 'z', r2=.02, seg=12)
    R.cyl(r * .82, .012, (x, y, top + .004), M('wood', '#d2a46e', 'endgrain'), 'z', seg=12)


def pile(name='pile', L=3.2, r=.13, driven=0.0, bark=True):
    """one trunk sharpened to a point, standing on it. driven 0..1: how far it is in (the mud surface is z = 0)"""
    R = Rig(name); mat = M('wood', '#6e4b30' if bark else '#b98a5a', 'pilewood'); z = L * (1 - driven) - L * .0
    _trunk(R, 0, 0, z, z - L, r, mat); return R.root


def pile_rig(name='pile_rig', ram=1.0, ropes=8):
    """the pile drivers' frame: two posts and a beam with a pulley, the iron-bound ram on its rope over the pile being driven, the rope split into
    ropes that fan out to where the men pull. ram 0..1: 0 the ram rests on the pile head, 1 it is hauled 1.7 m up"""
    R = Rig(name); wd = M('wood', '#8a6240', 'rigwood'); iron = M('metal', '#3a3a40', 'rigiron', rough=.5); rope = M('fabric', '#c9a366', 'rope'); H = 5.2
    for s in (-1, 1): _rod(R, (s * 1.4, -.6, 0), (s * .45, 0, H), .11, wd); _rod(R, (s * 1.4, .6, 0), (s * .45, 0, H), .11, wd)
    R.box((1.3, .26, .26), (0, 0, H), wd, bevel=.02); R.cyl(.28, .14, (0, 0, H - .18), iron, 'y', seg=20)
    for s in (-1, 1): R.box((.08, .08, H - .8), (s * .26, 0, (H - .8) / 2 + .6), wd)   # the guide the ram runs in
    head = 1.05; zr = head + .02 + 1.7 * ram
    R.box((.42, .42, .62), (0, 0, zr + .31), wd, bevel=.03); [R.box((.45, .45, .06), (0, 0, zr + .08 + k * .46), iron) for k in (0, 1)]
    _trunk(R, 0, 0, head, head - 3.2, .14, M('wood', '#6e4b30', 'pilewood'))
    _rod(R, (0, 0, zr + .62), (0, 0, H - .18), .025, rope); ring = (0, -.35, 1.35); _rod(R, (0, -.28, H - .18), ring, .025, rope)
    for k in range(ropes): a = math.pi * (.15 + .7 * k / (ropes - 1)); e = (2.4 * math.cos(a), -2.4 * math.sin(a) - .35, 1.0); _rod(R, ring, e, .018, rope)
    return R.root


def stone_hut(name='stone_hut', sink=0.0):
    """a small stone house on soft mud. sink 0..1: it sinks 1.5 m and leans, the way stone on bare mud does"""
    R = Rig(name); st = M('stone_block', '#b3a68e', 'hutstone'); rf = M('roof_tile', '#a9543a', 'hutroof'); dz = -1.5 * sink; tilt = math.radians(9 * sink)
    parts = [R.box((3.2, 2.6, 2.4), (0, 0, 1.2), st), R.box((3.5, 1.6, .14), (0, -.6, 2.75), rf, rot=(math.radians(-24), 0, 0)), R.box((3.5, 1.6, .14), (0, .6, 2.75), rf, rot=(math.radians(24), 0, 0)),
             R.box((.8, .08, 1.5), (0, -1.31, .75), M('wood', '#5a3a24', 'hutdoor')), R.box((.6, .08, .6), (-1.0, -1.31, 1.5), M('glass', '#2a3c46', 'palglass', rough=.1, metal=.75, alpha=1.0))]
    R.root.location = (0, 0, 0)
    for o in parts: o.location.z += dz; o.rotation_euler.y += tilt
    return R.root


def pile_section(name='pile_section', stage=5, water=1.0, rot=0.0, fungi=False, bugs=False, lit=0.0):
    """Venice sliced open, the way a diagram shows it: a house on the left stands on packed piles in the mud, the canal on the right.
    Layers from the bottom: hard clay, mud, the piles (points down), the plank raft, white Istrian stone, the house.
    The cut face is at y = 0 and faces -Y; the canal's water surface is at z = -0.3 (water 1.0) or lower (water < 1).
    stage: 1 piles driven, ragged tops; 2 tops cut level; 3 planks; 4 stone; 5 the house. rot 0..1: fungus on the pile heads, darker wood.
    fungi: little fungus caps on a mooring post above the water, where there is air. bugs: bacteria specks on the piles"""
    R = Rig(name); rnd = random.Random(5)
    clay = M('soil', '#b88f55', 'clay'); mud = M('mud', '#5b4532', 'mud'); mud2 = M('mud', '#4a3828', 'canalbed')
    woods = [M('wood', c if rot < .5 else '#3d2a1c', 'pilewood' + c[1:], rough=.8) for c in ('#5c3f29', '#6b4a30', '#4e3624')]; wood = woods[0]; plank = M('planks', '#9a6e44', 'zatterone'); st = M('marble', '#ece6da', 'istria')
    X0, X1, XC = -6.0, 6.0, 1.6; D = 4.0; surf = -.3 - 1.0 * (1 - water)
    R.box((X1 - X0, D, 2.6), ((X0 + X1) / 2, D / 2, -5.9), clay)
    R.box((XC - X0, D, 3.9), ((X0 + XC) / 2, D / 2, -2.65), mud); R.box((X1 - XC, D, 2.0), ((XC + X1) / 2, D / 2, -3.6), mud2)
    R.box((.35, D, 2.9), (XC + .17, D / 2, -1.15), M('stone_block', '#8e8676', 'canalwall'))   # the canal wall
    R.box((X1 - XC - .35, D, surf + 2.6), ((XC + .35 + X1) / 2, D / 2, (surf - 2.6) / 2), M('water', WATER, 'canalwater', alpha=.55))
    if stage >= 1:
        for j, y in enumerate((.02, .36, .7, 1.04, 1.38)):
            for i in range(int((XC - X0 - .5) / .34)):
                x = X0 + .35 + i * .34 + (.17 if j % 2 else 0); top = -.9 if stage >= 2 else -.9 + rnd.uniform(-.1, .45)
                _trunk(R, x, y, top, -4.75 + rnd.uniform(-.1, .1), .13 + rnd.uniform(-.01, .02), woods[(i + j) % 3])   # no two trunks alike side by side
                if rot > 0 and j == 0 and rnd.random() < rot: R.sph((.09, .09, .035), (x + .08, y - .08, top - .05), M('ceramic', '#e8dcc0', 'fungus'))
                if bugs and j == 0 and rnd.random() < .5: [R.sph(.018, (x + rnd.uniform(-.13, .13), y - .12, rnd.uniform(-4, -1.2)), M('plastic', '#a8d06a', 'bact')) for _ in range(2)]
    if stage >= 3:
        R.box((XC - X0 - .1, D, .12), ((X0 + XC) / 2, D / 2, -.84), plank)
        for k in range(int((XC - X0) / .5)): R.box((.42, D, .06), (X0 + .3 + k * .5, D / 2, -.75), plank)
    if stage >= 4:
        for z in (-.6, -.25, .1):
            for k in range(int((XC - X0) / .9)): R.box((.86, D, .33), (X0 + .45 + k * .9 + (.2 if z > -.3 else 0), D / 2, z + .16), st, bevel=.02)
    if stage >= 5:
        p = palazzo(name + '_house', w=XC - X0 - .2, d=D - .2, floors=3, col='#d9a35f', seed=3, lit=lit); p.parent = R.root; p.location = ((X0 + XC) / 2, .1, .44)
    post = M('painted_wood', '#f2efe6', 'palwhite')
    R.cyl(.12, 4.6, (XC + 1.3, .35, surf - .7), post, 'z', seg=12)
    if fungi: [R.sph((.11, .11, .04), (XC + 1.3 + .1 * math.cos(a), .35 - .1 * math.sin(a), surf + .3 + k * .22), M('ceramic', '#e8dcc0', 'fungus')) for k, a in enumerate((0, 2.2, 4.1, 1.1))]
    return R.root


def log_stack(name='log_stack', n=9, L=4.0, seed=2):
    """felled trunks stacked in a pyramid, sharpened ends toward the front"""
    R = Rig(name); rnd = random.Random(seed); mat = M('wood', '#7a5234', 'logwood'); k = 0
    for row in range(4):
        for i in range(4 - row):
            if k >= n: break
            z = .17 + row * .3; x = (i - (3 - row) / 2) * .34; R.cyl(.16, L, (x, 0, z), mat, 'y', seg=12); R.cyl(.16, .5, (x, -L / 2 - .25, z), mat, 'y', r2=.03, seg=12); k += 1
    return R.root


SIZES = dict(palazzo=((7, 9, 11), 'building venice'), campanile=((4.6, 4.6, 38), 'building venice background'), canal_bridge=((11, 4.4, 3.6), 'building venice'), gondola=((10, 1.5, 1.9), 'vehicle venice'),
             paline=((1.2, .3, 3.6), 'prop venice'), pile=((.3, .3, 3.2), 'prop venice'), pile_rig=((5, 5, 5.4), 'machinery venice'), stone_hut=((3.5, 2.8, 3.2), 'building venice'),
             pile_section=((12, 4, 16), 'cutaway venice'), log_stack=((1.4, 4.6, 1.2), 'prop venice'))


def register():
    for k, (dim, tags) in SIZES.items(): al.CATALOGUE[k] = (globals()[k], dim, tags)
    return list(SIZES)


# ---------------------------------------------------------------------------------------------------------------- places
def _water(name, size, loc, col=WATER): sbl.plane(name, size=size, loc=loc, mat=M('water', col, name))


def _skyline(ctx, y, x0, x1, seed=4, lit=0.0):
    """Venice seen across the water: low house fronts and bell towers"""
    rnd = random.Random(seed); x = x0
    while x < x1:
        w = rnd.uniform(6, 10); ctx.put('palazzo', (x + w / 2, y + rnd.uniform(-2, 2)), 0, 0.0, w=w, d=6, floors=rnd.choice((2, 3, 3, 4)), seed=rnd.randrange(99), lit=lit, lod='lo', layer='background'); x += w + rnd.uniform(0, 1.5)
    for cx in (x0 + (x1 - x0) * .3, x0 + (x1 - x0) * .72): ctx.put('campanile', (cx, y + 4), 0, 0.0, h=rnd.uniform(34, 44), layer='background')


def venice_canal(ctx, lit=0.0):
    """a canal running away from the camera: house fronts rising straight out of the water on the left, a stone walk (fondamenta) and houses on the
    right, mooring poles, a gondola and a rowboat, lanterns, an arched bridge across at 30 m, a bell tower closing the end"""
    import env_builders as eb
    _water('canal', (8.6, 150), (-.3, 55, -.55)); st = M('stone_block', '#8e8676', 'canalwall'); pav = M('paving', '#b9b0a0', 'fondamenta')
    sbl.box('fondamenta', size=(3.4, 150, .6), loc=(5.7, 55, -.3), mat=pav); sbl.box('canal_edge', size=(.3, 150, .62), loc=(4.0, 55, -.3), mat=M('marble', '#e6e0d2', 'istria'))
    sbl.box('canal_wall_l', size=(.4, 150, 1.6), loc=(-4.6, 55, -1.0), mat=st); sbl.box('canal_bed', size=(9, 150, .2), loc=(-.3, 55, -1.7), mat=M('mud', '#3a2e22', 'canalbed'))
    rnd = random.Random(8); y = -8.0; k = 0
    while y < 75:
        w = rnd.uniform(6.2, 8.8)
        if not 24 < y + w / 2 < 36: ctx.put('palazzo', (-4.5 - 4.5, y + w / 2), 90, -.55, w=w, d=9, floors=rnd.choice((3, 3, 4)), seed=k, lit=lit, layer='main_structures')
        ctx.put('palazzo', (7.4 + 4.5, y + w / 2), -90, 0.0, w=w, d=9, floors=rnd.choice((3, 4, 4)), seed=k + 11, water=False, lit=lit, layer='main_structures'); y += w; k += 1
    ctx.put('canal_bridge', (-.3, 30), 90, -.4, span=9.6, width=4.2, layer='main_structures'); ctx.put('campanile', (1.5, 96), 0, 0.0, h=44, layer='background')
    for yy, c in ((4.0, '#1f4f9a'), (14.5, '#a8322c'), (44, '#1f6a4a')): ctx.put('paline', (-3.6, yy), 90, 0.0, col=c, layer='midground')
    ctx.put('gondola', (-1.6, 9.0), 92, -.55, layer='midground'); ctx.put('rowboat', (-2.6, 19), 88, -.5, layer='midground')
    for yy in (2, 12, 22, 40, 52): eb._prop(ctx, 'gas_lamp', 4.6, yy)
    for kd, x, yy, o in (('cc0:wooden_crate_01', 6.6, 3.2, dict(height=.5)), ('cc0:wine_barrel_01', 6.8, 4.2, dict(height=.9)), ('cc0:wicker_basket_01', 6.4, 11.5, dict(height=.4)), ('cc0:wooden_crate_02', 6.9, 16.4, dict(height=.45)), ('bench', 6.9, 7.0, {})):
        eb._prop(ctx, kd, x, yy, -90, 0.0, layer='foreground', **o)
    ctx.layers['terrain'] += 1; ctx.layers['background'] += 1


def lagoon(ctx, lit=0.0):
    """the building ground: a mud island in the shallow lagoon, piles already driven in rows with their heads cut level, a stack of sharpened logs,
    a raft of logs at the edge, reeds, and the city across the water"""
    import env_builders as eb
    def fn(x, y): return .35 - .012 * max(0, math.hypot(x * .8, y - 6) - 9) ** 1.5 + .05 * eb._n2(x, y, .3)
    eb.terrain('island', -40, 40, -14, 40, fn, [M('mud', '#6a5138', 'islandmud'), M('wet_sand', '#5a4a38', 'wetmud')], lambda x, y, z, s: 0 if z > .12 else 1, step=1.0)
    _water('lagoon', (900, 700), (0, 300, .02), '#3d8a8e')
    for i in range(14):   # a foundation being laid: piles in rows, heads cut level, planks and a mallet left on them
        for j in range(10): ctx.put('pile', (-8.6 + i * .34, 7.8 + j * .34), 0, fn(-7.5, 8.5) - 2.95, L=3.2, layer='midground')
    for k in range(3): sbl.box('plank', size=(2.6, .24, .05), loc=(-7.0 + k * .9, 7.5 - k * .2, fn(-7, 7.5) + .3), mat=M('planks', '#9a6e44', 'zatterone'))
    for kd, x, y, o in (('cc0:wooden_bucket_01', -4.6, 8.0, dict(height=.35)), ('cc0:wooden_crate_02', -4.5, 9.4, dict(height=.45)), ('cc0:hatchet', -5.0, 8.7, dict(length=.6))): eb._prop(ctx, kd, x, y, 20, fn(x, y), layer='foreground', **o)
    ctx.put('log_stack', (5.2, 6.5), 12, fn(5.2, 6.5), layer='midground'); ctx.put('log_stack', (6.4, 9.5), -20, fn(6.4, 9.5), seed=5, layer='midground')
    ctx.put('rowboat', (-9, 17), 30, .0, layer='midground'); al.scatter(['tuft'], (-16, 16, -8, 20), 220, avoid=lambda x, y: math.hypot(x, y - 5) < 5.5, seed=7, scale=(1, 2.4), ground_z=fn)
    _skyline(ctx, 150, -70, 70, lit=lit); ctx.ground_fn = fn; ctx.layers['terrain'] += 1; ctx.layers['foreground'] += 1


def timber_valley(ctx):
    """a mountain valley of larch and pine: a river down the middle with trunks floating in it, felled logs and stumps on the banks, peaks behind"""
    import env_builders as eb
    def fn(x, y): return .02 * max(0, abs(x) - 4) ** 1.8 + .004 * max(0, y - 20) ** 1.6 + .25 * eb._n2(x, y, .12)
    eb.terrain('valley', -60, 60, -14, 140, fn, [M('grass', '#6f8a46', 'valleygrass'), M('rock', '#8a8378', 'valleyrock'), M('wet_sand', '#6a5a44', 'bank')], lambda x, y, z, s: 2 if abs(x) < 2.6 else 1 if s > .5 else 0, step=1.0)
    eb.ribbon('river', [(0, y) for y in range(-14, 140, 4)], 4.6, fn, M('water', '#4a8f9a', 'river'), lift=.06)
    for i, (x, y, a) in enumerate(((-.8, 4, 20), (.9, 9, -12), (-.3, 15, 8), (.6, 22, 30), (-.6, 30, -5), (.2, 40, 14))): ctx.put('log', (x, y), a + 80, fn(x, y) + .02, layer='midground')
    al.scatter(['tree_pine'], (-34, 34, 4, 90), 70, avoid=lambda x, y: abs(x) < 6, seed=3, scale=(.8, 1.4), ground_z=fn)
    al.scatter(['stump'], (-9, 9, -6, 18), 14, avoid=lambda x, y: abs(x) < 3, seed=4, scale=(.8, 1.3), ground_z=fn)
    ctx.put('log_stack', (-4.6, 3.0), 75, fn(-4.6, 3), layer='foreground'); ctx.ground_fn = fn; ctx.layers['terrain'] += 1; ctx.layers['vegetation'] += 1


def section_yard(ctx, lit=0.0):
    """where the story's pile_section stands (story thing at 0, 0): the canal runs on behind it, its neighbours stand behind the cut house,
    the city closes the far end. Nothing is in front of the cut face (y < 0): the camera stands there, above and below the ground line"""
    _water('canal_on', (30, 200), (16.0, 102, -.3)); sbl.box('fond_on', size=(60, 200, .6), loc=(-28.4, 102, .14), mat=M('paving', '#b9b0a0', 'fondamenta'))
    rnd = random.Random(12); x = -40.0
    while x < 1.2: w = rnd.uniform(6, 8.5); ctx.put('palazzo', (x + w / 2, 6.5), 0, .44, w=w, d=8, floors=rnd.choice((3, 4)), seed=rnd.randrange(99), lit=lit, layer='background'); x += w
    for k in range(6): ctx.put('palazzo', (24 + 4.5, 10 + k * 8.2), -90, 0.0, w=8, d=9, floors=rnd.choice((3, 4)), seed=40 + k, lit=lit, lod='lo', layer='background')
    ctx.put('campanile', (10, 80), 0, 0.0, h=44, layer='background'); ctx.put('paline', (3.6, 3.2), 0, -.3, col='#a8322c', layer='midground'); ctx.put('gondola', (6.5, 7.5), 80, -.3, layer='midground')
    ctx.layers['terrain'] += 1; ctx.layers['foreground'] += 1


BUILD = dict(venice_canal=venice_canal, lagoon=lagoon, timber_valley=timber_valley, section_yard=section_yard)
