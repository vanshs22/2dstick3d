"""The other rooms of the 1928-1943 story, furnished like lab_1928: Poly Haven models first, the rest shaped (curved, bevelled, with thickness).
Every room has its back wall at y = 5.6 and its main bench about y = 4.95, so the cameras of the film fit."""
import math, random
from mathutils import Vector
import sbl, dishes, env_assets
from rail_assets import Rig
from sets_1928 import _m, _lit, _point, _rod
from lab_1928 import _cc0, _lathe, _glass, bottle, shelf, pendant

Y = 5.6


def mesh(R, name, V, F, mat, smooth=True, at=(0, 0, 0), rot=(0, 0, 0)):
    return R._add(sbl.mesh_obj(name, V, F, mat, smooth=smooth), at, rot)


def tube(R, pts, r, mat, seg=10): env_assets.tube(R, pts, r, mat, seg=seg)


def cloth(R, x0, x1, z0, z1, y, mat, folds=7, deep=.07, gather=0.0, seed=1):
    """a hanging curtain: real folds, a little fuller at the floor; gather pulls its lower middle to one side"""
    rnd = random.Random(seed); nx, nz = folds * 8, 10; ph = rnd.uniform(0, 6.3); V, F = [], []
    for k in range(nz + 1):
        v = k / nz; z = z1 + (z0 - z1) * v
        for i in range(nx + 1):
            u = i / nx; x = x0 + (x1 - x0) * u + gather * math.sin(math.pi * v) * (1 - u)
            V.append((x, y + deep * (.55 + .6 * v) * math.sin(u * folds * math.tau + ph + .6 * math.sin(v * 3)) - .0, z))
    for k in range(nz):
        for i in range(nx): a = k * (nx + 1) + i; F.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh(R, 'curtain', V, F, mat)


# ---------------------------------------------------------------- Oxford, 1940

def outline(n=28, long=.36, wide=.27):
    """the seat of a bedpan seen from above: broad and round in front (+x), narrower at the back"""
    P = []
    for i in range(n):
        a = i * math.tau / n; c, s = math.cos(a), math.sin(a)
        x = long / 2 * math.copysign(abs(c) ** .8, c); taper = .72 + .28 * (x / (long / 2) + 1) / 2; P.append((x, wide / 2 * math.copysign(abs(s) ** .8, s) * taper))
    return P


def bedpan(R, x, y, z, rnd, yaw=0.0, k=1.0):
    """a porcelain hospital bedpan: a wedge (low at the back, high in front), a broad rolled rim, a hollow spout handle, mould broth inside"""
    white = _m('ceramic', '#e4e2d8', 'enamelpan', rough=.22); blue = _m('ceramic', '#2c4468', 'enamelpanrim', rough=.25)   # hospital enamel
    broth = _m('glass', rnd.choice(('#b98a2a', '#a8903a', '#98983e')), 'broth' + str(rnd.randint(0, 2)), alpha=.86)
    P = outline(); n = len(P); c, s = math.cos(yaw), math.sin(yaw); top = lambda px: (.042 + .082 * (px / .18 + 1) / 2)
    def at(px, py, pz): return (x + (px * c - py * s) * k, y + (px * s + py * c) * k, z + pz * k)
    rings = [(.62, lambda px: 0.0), (.80, lambda px: .008), (.96, lambda px: top(px) * .55), (1.0, lambda px: top(px)), (1.10, lambda px: top(px) + .012), (1.02, lambda px: top(px) + .022), (.82, lambda px: top(px) + .014), (.72, lambda px: top(px) * .6)]
    V = [at(px * f, py * f, h(px)) for f, h in rings for px, py in P]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    mesh(R, 'pan', V, F + [tuple(range(n))[::-1]], white)
    mesh(R, 'liquid', [at(px * .735, py * .735, top(px) * .66) for px, py in P], [tuple(range(n))], broth)
    for j in range(3): dishes.mould(R, rnd, at(rnd.uniform(-.07, .07), rnd.uniform(-.04, .04), top(0) * .66 + .001), .018 * k, fine=1)   # what they are growing
    tube(R, [at(px * 1.06, py * 1.06, top(px) + .02) for px, py in P + [P[0]]], .0065 * k, blue, seg=6)
    tube(R, [at(-.15, 0, .028), at(-.23, 0, .045), at(-.29, 0, .085), at(-.305, 0, .13)], .026 * k, white, seg=10)
    tube(R, [at(-.305 + .026 * math.cos(a), .026 * math.sin(a), .132) for a in (i * math.tau / 10 for i in range(11))], .007 * k, blue, seg=6)


def rack(R, x0, x1, levels, y, rnd, per=4):
    """an angle-iron rack of bedpans, each shelf full"""
    iron = _m('painted_metal', '#4b5a52', 'rackiron')
    for x in (x0, x1):
        for yy in (y - .17, y + .15): R.box((.035, .035, levels[-1] + .35), (x, yy, (levels[-1] + .35) / 2), iron, bevel=.004)
    for z in levels:
        R.box((x1 - x0, .34, .025), ((x0 + x1) / 2, y - .01, z), iron, bevel=.004)
        for i in range(per): bedpan(R, x0 + (x1 - x0) * (i + .5) / per, y - .03, z + .014, rnd, math.pi / 2 + rnd.uniform(-.1, .1), .9)


def war_window(R, cx, cz, w, h):
    """taped glass, a blackout curtain drawn back, and the night outside: Oxford's spires and two searchlights"""
    frame = _m('wood', '#3f342a', 'oxframe'); tape = _m('paper', '#d9cfae', 'tape')
    Y = 5.6 - .15   # the room's wall is solid behind it: the window is built out in front
    R.box((w, .02, h), (cx, Y + .12, cz), _lit('nightsky', '#1c2a4a', .9))
    for k, (bx, lean) in enumerate(((-.28, .42), (.20, -.30))):   # searchlight beams: thin wedges of paler sky
        z0, z1 = cz - h / 2, cz + h / 2
        mesh(R, 'beam', [(cx + bx * w - .012, Y + .10, z0), (cx + bx * w + .012, Y + .10, z0), (cx + bx * w + lean * w * .5 + .07, Y + .10, z1), (cx + bx * w + lean * w * .5 - .07, Y + .10, z1)], [(0, 1, 2, 3)], _lit(f'searchbeam{k}', '#8fa8d8', .8), smooth=False)
    stone = _lit('spire', '#0c1120', .6); lamp = _lit('farwindow', '#ffcf7a', 2.0); rnd = random.Random(8); base = cz - h / 2
    x = cx - w / 2 + .07
    while x < cx + w / 2 - .07:
        bw, bh = rnd.uniform(.09, .2), rnd.uniform(.12, .3); R.box((bw, .01, bh), (x, Y + .085, base + bh / 2), stone)
        if rnd.random() < .5: _lathe(R, [(0, 0), (bw * .38, 0), (bw * .2, .1), (0, .26)], stone, (x, Y + .085, base + bh), seg=8)
        elif rnd.random() < .5: R.sph((bw * .42, .01, bw * .35), (x, Y + .085, base + bh), stone)
        if rnd.random() < .6: R.box((.014, .006, .02), (x + rnd.uniform(-.02, .02), Y + .075, base + bh * .55), lamp)
        x += bw * .75
    for s in (-1, 1): R.box((.07, .12, h + .1), (cx + s * (w / 2 + .035), Y + .02, cz), frame, bevel=.01)
    for s in (-1, 0, 1): R.box((w + .14, .12, .06 if s else .03), (cx, Y + .02, cz + s * h / 2), frame, bevel=.008)
    R.box((.03, .05, h), (cx, Y + .02, cz), frame, bevel=.004); R.box((w + .2, .2, .05), (cx, Y - .06, cz - h / 2 - .05), frame, bevel=.012)
    for side in (-1, 1):
        for s in (-1, 1): R.box((math.hypot(w / 2, h) - .06, .006, .028), (cx + side * w / 4, Y - .02, cz), tape, rot=(0, s * math.atan2(h, w / 2), 0))
    rail = _m('metal', '#3a3f44', 'rail'); _rod(R, (cx - w / 2 - .42, Y - .14, cz + h / 2 + .14), (cx + w / 2 + .42, Y - .14, cz + h / 2 + .14), .014, rail)
    cloth(R, cx - w / 2 - .42, cx - w / 2 + .03, cz - h / 2 - .55, cz + h / 2 + .12, Y - .14, _m('fabric', '#1c2030', 'blackout'), folds=4, seed=3)
    cloth(R, cx + w / 2 - .02, cx + w / 2 + .42, cz - h / 2 - .55, cz + h / 2 + .12, Y - .14, _m('fabric', '#1c2030', 'blackout'), folds=4, seed=4)


def work_table(R, x0, x1, y0, y1, z, mat, dark):
    R.box((x1 - x0, y1 - y0, .06), ((x0 + x1) / 2, (y0 + y1) / 2, z - .03), mat, bevel=.014)
    for x in (x0 + .07, x1 - .07):
        for y in (y0 + .07, y1 - .07): R.box((.075, .075, z - .06), (x, y, (z - .06) / 2), dark, bevel=.01)
        R.box((.05, y1 - y0 - .14, .08), (x, (y0 + y1) / 2, .22), dark, bevel=.008)
    R.box((x1 - x0 - .14, .05, .10), ((x0 + x1) / 2, y0 + .07, z - .11), dark, bevel=.008)


def oxford_lab(name='oxford_lab'):
    R = Rig(name); rnd = random.Random(5); wood = _m('wood', '#96663c', 'oxbench', rough=.42); dark = _m('wood', '#5e4430', 'oxdark'); br = _m('metal', '#c9a052', 'brass', rough=.3)
    war_window(R, -1.62, 2.2, 1.0, 1.35)
    rack(R, -.82, 1.12, (.48, 1.03, 1.58, 2.13), Y - .2, rnd, per=4)
    work_table(R, -.95, 1.55, 4.55, 5.05, .92, wood, dark)
    for i, x in enumerate((-.66, -.18, .30)): bedpan(R, x, 4.80, .922, rnd, -.2 + .3 * i)
    for x, kind, k in ((.72, 'erlen', 1.5), (.9, 'round', 1.3), (1.12, 'jar', 1.3), (1.34, 'apothecary', 1.3), (-.86, 'beaker', 1.1)): bottle(R, x, 4.82 + rnd.uniform(-.1, .1), .92, rnd, kind, k)
    tube(R, [(.72, 4.82, 1.18), (.82, 4.78, 1.32), (1.0, 4.8, 1.22), (1.12, 4.8, 1.12)], .006, _m('plastic', '#8a3a2a', 'rubber'), seg=8)
    for z in (1.55, 2.05): shelf(R, 1.32, 2.3, z, rnd)
    for x0, x1, z in ((-2.55, -2.2, 1.6), (-2.55, -2.2, 2.1)): shelf(R, x0, x1, z, rnd)
    _cc0(R, 'old_military_crate', -1.9, 4.9, 0, 6, length=.85); _cc0(R, 'wooden_crate_02', -1.95, 4.88, .42, -12, height=.3); _cc0(R, 'wine_barrel_01', 2.05, 4.75, 0, 0, height=.95)
    _cc0(R, 'wooden_stool_01', 1.55, 3.9, 0, 25, height=.56); _cc0(R, 'metal_jug', -.55, 4.82, 0, 0, height=.38); _cc0(R, 'brass_pot_01', .15, 4.82, 0, 0, height=.26); _cc0(R, 'pot_enamel_01', .75, 4.8, 0, 30, height=.24)
    _cc0(R, 'vintage_cabinet_01', -2.3, 3.6, 0, 90, height=2.1); _cc0(R, 'industrial_microscope', 1.42, 4.82, .92, -30, height=.36); _cc0(R, 'binder_notebook', .5, 4.62, .92, -10, length=.34)
    _cc0(R, 'steel_frame_shelves_01', 2.35, 2.4, 0, -90, height=1.85); _cc0(R, 'wooden_ladder', 2.42, 4.1, 0, -90, height=1.8); _cc0(R, 'wooden_bucket_01', -2.15, 2.7, 0, 0, height=.34)
    for k in range(3): bedpan(R, 2.28, 2.15 + .3 * k, 1.02, rnd, math.pi, .8)
    # the wall between window and rack: a board of pinned notes, a clock, pipes
    R.box((.5, .03, .62), (-2.45, Y - .02, 2.75), dark, bevel=.008)
    for i in range(5): R.box((.16, .008, .2), (-2.56 + .22 * (i % 2), Y - .045, 2.94 - .15 * (i // 2)), _m('paper', '#e8dcbc', 'note'), rot=(0, rnd.uniform(-.12, .12), 0))
    _cc0(R, 'mantel_clock_01', 1.82, Y - .12, 2.078, 0, height=.26)
    for z, r, c in ((3.02, .045, '#6a7078'), (2.9, .022, '#9a6a3a')): tube(R, [(-2.6, Y - .08, z), (2.6, Y - .08, z)], r, _m('metal', c, 'pipe' + c[1:], rough=.35))
    for x in (-.75, .1, 1.05): R.cyl(.05, .03, (x, Y - .08, 3.02), br, 'x', seg=16)
    for x in (-.45, 1.3): pendant(R, x, 4.4, 2.62, 1.0)
    _point('ox_lamp', (-.45, 4.4, 2.55), 26, '#ffcf90', .1); _point('ox_lamp2', (1.3, 4.4, 2.55), 22, '#ffcf90', .1); _point('ox_night', (-1.62, 5.15, 2.3), 16, '#7f9ae0', .3)
    return R.root


# ---------------------------------------------------------------- the brewing hall, 1943

def rivets(R, x, y, z, r, n, mat):
    for i in range(n):
        a = i * math.tau / n
        if math.sin(a) < .35: R._add(sbl.sphere('s', r=(.014, .014, .014), mat=mat, seg=6, rings=4), (x + r * math.cos(a), y + r * math.sin(a), z), (0, 0, 0))   # only the side the camera sees


def wheel(R, at, r, mat, axis='y'):
    """a red hand wheel on a valve: rim, spokes, hub"""
    x, y, z = at; pt = lambda a, q: (x + q * math.cos(a), y, z + q * math.sin(a)) if axis == 'y' else (x + q * math.cos(a), y + q * math.sin(a), z)
    tube(R, [pt(i * math.tau / 16, r) for i in range(17)], r * .11, mat, seg=8)
    for i in range(4): tube(R, [pt(i * math.tau / 4, 0), pt(i * math.tau / 4, r)], r * .07, mat, seg=6)
    R.sph(r * .2, at, mat)


def gauge(R, x, y, z, r=.11, hand=.7):
    br = _m('metal', '#c9a052', 'brass', rough=.3); face = _m('paper', '#f4efe0', 'dial'); ink = _m('plastic', '#1e1a20', 'dialink')
    R.cyl(r * 1.16, .05, (x, y, z), br, 'y', seg=28); R.cyl(r, .02, (x, y - .025, z), face, 'y', seg=28)
    for k in range(9): a = math.radians(210 - k * 30); R.box((.006, .006, r * .2), (x + r * .76 * math.cos(a), y - .037, z + r * .76 * math.sin(a)), ink, rot=(0, math.pi / 2 - a, 0))
    a = math.radians(210 - 240 * hand); tube(R, [(x, y - .04, z), (x + r * .72 * math.cos(a), y - .04, z + r * .72 * math.sin(a))], .007, _m('ceramic', '#b23a2a', 'needle'), seg=5); R.sph(.016, (x, y - .042, z), ink)


def vat(R, x, y, r, h, rnd, dressed=True):
    """a riveted steel fermenting vat on legs: domed lid with a hatch, banded seams, a sight glass of golden broth"""
    steel = _m('painted_metal', '#a9bcc4', 'vatsteel', rough=.3); band = _m('painted_metal', '#70828c', 'vatband', rough=.35); br = _m('metal', '#c9a052', 'brass', rough=.3); dark = _m('metal', '#3c434a', 'vatleg', rough=.5)
    z0 = .34; _lathe(R, [(0, 0), (r * .55, .02), (r * .93, .09), (r, .17), (r, h), (r * .94, h + .09), (r * .7, h + .2), (r * .35, h + .27), (0, h + .29)], steel, (x, y, z0), seg=48)
    for k, z in enumerate((z0 + .19, z0 + h * .52, z0 + h - .02)):
        _lathe(R, [(0, -.03), (r * 1.015, -.03), (r * 1.03, 0), (r * 1.015, .03), (0, .03)], band, (x, y, z), seg=48)
        if dressed: rivets(R, x, y, z, r * 1.035, 40, steel)
    for s in (-1, 1):
        for t in (-1, 1): tube(R, [(x + s * r * .62, y + t * r * .62, z0 + .12), (x + s * r * .72, y + t * r * .72, 0)], .05, dark, seg=8); R.box((.14, .14, .03), (x + s * r * .72, y + t * r * .72, .015), dark, bevel=.006)
    _lathe(R, [(0, 0), (.2, 0), (.2, .07), (.17, .09), (0, .1)], band, (x, y - r * .2, z0 + h + .22), seg=28); wheel(R, (x, y - r * .2, z0 + h + .44), .1, _m('painted_metal', '#b4321e', 'valvered'), 'z'); tube(R, [(x, y - r * .2, z0 + h + .3), (x, y - r * .2, z0 + h + .44)], .02, br)
    if not dressed: return
    fy = y - r - .015; gauge(R, x + r * .36, fy + .02, z0 + h * .76, .12, rnd.uniform(.4, .85))
    gx = x - r * .42; tube(R, [(gx, fy + .06, z0 + h * .26), (gx, fy, z0 + h * .3), (gx, fy, z0 + h * .66), (gx, fy + .06, z0 + h * .7)], .018, br)
    R.cyl(.032, h * .34, (gx, fy - .004, z0 + h * .48), _m('glass', '#e6f4f6', 'glassware'), 'z', seg=12); R.cyl(.024, h * .24, (gx, fy - .004, z0 + h * .43), _lit('broth', '#e8a52a', .7), 'z', seg=10)
    tube(R, [(x + r * .1, fy + .04, z0 + .5), (x + r * .1, fy - .07, z0 + .5), (x + r * .1, fy - .07, z0 + .28)], .035, band); wheel(R, (x + r * .1, fy - .11, z0 + .5), .085, _m('painted_metal', '#b4321e', 'valvered'))


def catwalk(R, x0, x1, y, z, depth=.55):
    iron = _m('metal', '#3c434a', 'walkiron', rough=.5); rail = _m('painted_metal', '#c99a2a', 'walkrail')
    for i in range(int((x1 - x0) / .075)): R.box((.035, depth, .02), (x0 + .04 + i * .075, y, z), iron)
    for s in (-1, 1): R.box((x1 - x0, .045, .07), ((x0 + x1) / 2, y + s * depth / 2, z - .02), iron, bevel=.006)
    tube(R, [(x0, y - depth / 2, z + .72), (x1, y - depth / 2, z + .72)], .022, rail); tube(R, [(x0, y - depth / 2, z + .4), (x1, y - depth / 2, z + .4)], .012, rail)
    for i in range(int((x1 - x0) / .6) + 1): x = min(x1, x0 + i * .6); tube(R, [(x, y - depth / 2, z), (x, y - depth / 2, z + .72)], .016, rail)


def truss(R, y, z, w=6.2):
    iron = _m('metal', '#4a4038', 'trussiron', rough=.55)
    for zz in (z, z - .42): R.box((w, .08, .08), (0, y, zz), iron, bevel=.008)
    n = 10
    for i in range(n):
        x0, x1 = -w / 2 + i * w / n, -w / 2 + (i + 1) * w / n
        tube(R, [(x0, y, z - .42 if i % 2 else z), (x1, y, z if i % 2 else z - .42)], .022, iron, seg=6); R.box((.04, .04, .42), (x0, y, z - .21), iron)


def vial_bench(R, x, y, rnd, rows=4, per=11):
    """the finished drug: a steel-topped bench of small capped vials of gold"""
    top = _m('metal', '#b9c2c8', 'vialtop', rough=.28); wood = _m('wood', '#8a5f3a', 'vialwood'); gold = _m('ceramic', '#f0ad2c', 'vialgold', rough=.06); cap = _m('metal', '#c9ccd2', 'vialcap', rough=.3); paper = _m('paper', '#f0e6c8', 'vlabel'); g = _glass()
    R.box((1.3, .55, .045), (x, y, .62), top, bevel=.012)
    for s in (-1, 1):
        for t in (-1, 1): R.box((.06, .06, .6), (x + s * .58, y + t * .2, .3), wood, bevel=.008)
    R.box((1.14, .46, .03), (x, y, .2), wood, bevel=.006)
    for j in range(rows):
        for i in range(per):
            vx, vy = x - .55 + i * 1.1 / (per - 1), y - .18 + j * .12
            _lathe(R, [(0, 0), (.028, 0), (.03, .008), (.03, .062), (.016, .08), (.016, .09), (0, .09)], g, (vx, vy, .645), seg=10)
            R.cyl(.024, .045, (vx, vy, .672), gold, 'z', seg=8); R.cyl(.019, .018, (vx, vy, .742), cap, 'z', seg=8)
            if j == 0: R.box((.034, .002, .028), (vx, vy - .031, .678), paper)


def works(name='works'):
    R = Rig(name); rnd = random.Random(11); iron = _m('metal', '#4a5058', 'pipe', rough=.42); br = _m('metal', '#c9a052', 'brass', rough=.3)
    for x, y, r, h, d in ((-1.85, 5.0, .66, 2.0, True), (.02, 5.55, .72, 2.25, True), (1.9, 5.0, .66, 2.0, True), (-1.0, 7.2, .62, 2.3, False), (1.05, 7.2, .62, 2.3, False), (-2.85, 6.9, .55, 2.1, False), (2.85, 6.9, .55, 2.1, False)): vat(R, x, y, r, h, rnd, d)
    catwalk(R, -3.1, -1.0, 6.15, 2.2); catwalk(R, 1.0, 3.1, 6.15, 2.2)
    for z, r, y in ((3.12, .085, 5.55), (2.95, .045, 5.3)):
        tube(R, [(-3.2, y, z), (-.6, y, z), (-.3, y, z + .14), (.3, y, z + .14), (.6, y, z), (3.2, y, z)], r, iron, seg=14)
        for x in (-2.4, -1.2, 1.2, 2.4): R.cyl(r * 1.45, .05, (x, y, z), br, 'x', seg=20)
    for x in (-1.85, .02, 1.9): tube(R, [(x + .3, 5.35, 3.0), (x + .3, 5.1, 2.9), (x + .3, 5.05, 2.55)], .05, iron)
    for x in (-.95, .95): tube(R, [(x, 4.55, 0), (x, 4.55, 1.35), (x, 4.75, 1.55), (x, 5.2, 1.6)], .055, iron); wheel(R, (x, 4.48, 1.05), .13, _m('painted_metal', '#b4321e', 'valvered')); gauge(R, x, 4.49, 1.45, .085, rnd.uniform(.3, .8))
    for y in (4.6, 6.3, 7.9): truss(R, y, 3.92)
    vial_bench(R, 1.15, 3.95, rnd)
    for x, y in ((-1.5, 4.0), (1.5, 4.4), (0, 6.0)): pendant(R, x, y, 3.0, 1.35, 3.95, '#24383a')
    _cc0(R, 'metal_tool_chest', -2.55, 3.6, 0, 70, height=.8); _cc0(R, 'Barrel_01', -2.7, 4.6, 0, 0, height=1.0); _cc0(R, 'Barrel_01', -2.6, 2.7, 0, 40, height=1.0); _cc0(R, 'hand_truck', 2.55, 3.2, 0, -60, height=1.15)
    _cc0(R, 'old_military_crate', 2.4, 4.3, 0, -80, length=.85); _cc0(R, 'wooden_crate_02', 2.45, 4.32, .42, 10, height=.3); _cc0(R, 'wooden_crate_01', -1.7, 3.55, 0, 15, height=.42); _cc0(R, 'ladder_sectioned_01', -2.95, 5.7, 0, 90, height=2.4)
    _cc0(R, 'metal_jug', -1.7, 3.55, .42, 0, height=.34); _cc0(R, 'wooden_bucket_01', .25, 3.6, 0, 0, height=.34)
    _point('works_key', (-1.4, 3.2, 3.1), 70, '#ffe8c4', .3); _point('works_fill', (1.7, 3.6, 2.6), 40, '#bcd4ff', .3); _point('works_back', (0, 6.4, 3.3), 50, '#ffcf90', .4)
    return R.root


# ---------------------------------------------------------------- the hospital ward, 1941

def profile(P, u):
    """a height along the bed from a few (place, height) points, smooth between them"""
    for (a, x), (b, y) in zip(P, P[1:]):
        if a <= u <= b: t = (u - a) / (b - a); return x + (y - x) * t * t * (3 - 2 * t)
    return P[-1][1]


BODY_UP = [(0, .10), (.14, .20), (.34, .12), (.46, .14), (.60, .22), (.74, .10), (.90, .17), (1.0, .02)]   # chest, waist, hips, knees, shins, feet


def iron_bed(R, x, y, turn, rnd, cover, asleep=True, L=1.75, w=.95):
    """a tubular iron bed along x, pillow at local -x, a blanket drawn over a body: chest, knees and feet read through it"""
    iron = _m('painted_metal', '#d9dbd4', 'bedframe', rough=.35); brass = _m('metal', '#c9a052', 'brass', rough=.3); linen = _m('plaster', '#efeadc', 'linen'); bl = _m('fabric', cover, 'blanket' + cover[1:]); top = .56
    c, s = math.cos(turn), math.sin(turn); at = lambda px, py, pz: (x + px * c - py * s, y + px * s + py * c, pz)
    for e, H in ((-1, 1.08), (1, .84)):
        ex = e * L / 2
        tube(R, [at(ex, -w / 2, 0), at(ex, -w / 2, H - .1), at(ex, -w / 2 + .06, H - .02), at(ex, -w / 2 + .18, H), at(ex, w / 2 - .18, H), at(ex, w / 2 - .06, H - .02), at(ex, w / 2, H - .1), at(ex, w / 2, 0)], .026, iron, seg=12)
        tube(R, [at(ex, -w / 2, .44), at(ex, w / 2, .44)], .018, iron)
        for k in range(1, 6): py = -w / 2 + k * w / 6; tube(R, [at(ex, py, .44), at(ex, py, H)], .011, iron, seg=8)
        for py in (-w / 2, w / 2): R.sph(.04, at(ex, py, H - .06), brass)
    for py in (-w / 2, w / 2): tube(R, [at(-L / 2, py, .4), at(L / 2, py, .4)], .028, iron)
    mesh_box = lambda size, p, m, bev: R.box(size, at(*p), m, rot=(0, 0, turn), bevel=bev)
    mesh_box((L - .08, w - .06, .18), (0, 0, top - .1), linen, .06); mesh_box((.36, w - .24, .12), (-L / 2 + .25, 0, top + .04), linen, .06)
    n, k = 48, 30; x0, x1 = -L / 2 + .44, L / 2 - .02; V = []
    for i in range(n):
        u = i / (n - 1); px = x0 + (x1 - x0) * u; up = profile(BODY_UP, u) if asleep else .02; wide = .26 - .09 * u
        for j in range(k):
            q = 2 * j / (k - 1) - 1; py = q * (w / 2 + .045)
            body = up * math.exp(-(abs(py) / wide) ** 2.6); z = top + .012 + body + .008 * math.sin(u * 17 + q * 5) * (1 - abs(q))
            if abs(q) > .84: t = (abs(q) - .84) / .16; z = top + .012 - .24 * t + .022 * math.sin(u * 26 + q) * t
            V.append(at(px, py, z))
    mesh(R, 'blanket', V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], bl)
    fold = []
    for i in range(5):
        u = i / 4 * .07; px = x0 + (x1 - x0) * u; up = profile(BODY_UP, u) if asleep else .02
        for j in range(k):
            q = 2 * j / (k - 1) - 1; py = q * (w / 2 + .05); z = top + .026 + up * math.exp(-(abs(py) / .26) ** 2.6)
            if abs(q) > .84: z = top + .026 - .24 * (abs(q) - .84) / .16
            fold.append(at(px, py, z))
    mesh(R, 'sheetfold', fold, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(4) for j in range(k - 1)], linen)


def side_table(R, x, y, z=.9, mat=None):
    wood = mat or _m('wood', '#5a4030', 'wardtable'); R.box((.56, .46, .04), (x, y, z - .02), wood, bevel=.012); R.box((.5, .4, .12), (x, y, z - .10), wood, bevel=.008); R.sph(.016, (x, y - .21, z - .10), _m('metal', '#c9a052', 'brass', rough=.3))
    for s in (-1, 1):
        for t in (-1, 1): tube(R, [(x + s * .23, y + t * .18, z - .14), (x + s * .25, y + t * .2, 0)], .02, wood)


def night_window(R, cx, cz=2.05, w=.8, h=1.7):
    frame = _m('wood', '#1c2130', 'wardframe'); R.box((w, .02, h), (cx, Y - .03, cz), _lit('moonsky', '#43639c', .9))
    R.sph(.085, (cx + w * .22, Y - .06, cz + h * .3), _lit('moon', '#e8eeff', 2.2))
    for s in (-w / 2, 0, w / 2): R.box((.05, .07, h + .05), (cx + s, Y - .08, cz), frame, bevel=.008)
    for s in (-h / 2, -h / 6, h / 6, h / 2): R.box((w + .08, .07, .045), (cx, Y - .08, cz + s), frame, bevel=.008)
    R.box((w + .2, .18, .05), (cx, Y - .12, cz - h / 2 - .03), frame, bevel=.012)
    cloth(R, cx - w / 2 - .26, cx - w / 2 + .02, cz - h / 2 - .3, cz + h / 2 + .06, Y - .17, _m('fabric', '#2c3a5c', 'wardcurtain'), folds=3, deep=.05, seed=int(abs(cx) * 7) + 1)
    cloth(R, cx + w / 2 - .02, cx + w / 2 + .26, cz - h / 2 - .3, cz + h / 2 + .06, Y - .17, _m('fabric', '#2c3a5c', 'wardcurtain'), folds=3, deep=.05, seed=int(abs(cx) * 7) + 2)


def ward_shell(name='ward_shell'):
    R = Rig(name); rnd = random.Random(9); iron = _m('painted_metal', '#c9ccc6', 'standiron', rough=.35); br = _m('metal', '#c9a052', 'brass', rough=.3); g = _glass()
    R.box((5.4, .04, 1.05), (0, Y - .02, .525), _m('painted_metal', '#2a3550', 'warddado', rough=.3)); R.box((5.4, .07, .045), (0, Y - .04, 1.07), _m('wood', '#1c2130', 'wardframe'), bevel=.01)
    for x in (-1.75, .2, 2.0): night_window(R, x)
    iron_bed(R, -.1, 4.45, 0.0, rnd, '#7a96b4'); iron_bed(R, 1.45, 5.15, 0.0, rnd, '#8c8ea8', L=1.6, w=.8); iron_bed(R, -2.05, 3.05, math.pi / 2, rnd, '#8c8ea8', asleep=False, L=1.6, w=.8)
    side_table(R, 1.05, 4.55); vx, vy = 1.0, 4.45
    _lathe(R, [(0, 0), (.062, 0), (.068, .012), (.068, .13), (.038, .165), (.036, .2), (.044, .205), (.03, .21), (0, .21)], g, (vx, vy, .9), seg=24); R.cyl(.058, .1, (vx, vy, .955), _lit('penicillin', '#ffc24a', 3.0), 'z', seg=20); R.cyl(.042, .035, (vx, vy, 1.125), br, 'z', seg=16); R.box((.07, .004, .05), (vx, vy - .07, .955), _m('paper', '#f0e6c8', 'vlabel'))
    tray = _m('metal', '#c9ced4', 'tray', rough=.22); R.box((.24, .16, .012), (1.17, 4.5, .906), tray, bevel=.006)
    tube(R, [(1.09, 4.5, .925), (1.2, 4.52, .925)], .014, g, seg=10); tube(R, [(1.2, 4.52, .925), (1.265, 4.533, .925)], .0028, tray, seg=6); tube(R, [(1.06, 4.494, .925), (1.09, 4.5, .925)], .005, tray, seg=6)
    # the drip stand
    sx, sy = -.95, 4.95
    tube(R, [(sx, sy, .06), (sx, sy, 1.85)], .014, iron); tube(R, [(sx - .14, sy, 1.83), (sx + .14, sy, 1.83)], .01, iron)
    for a in range(3): an = a * math.tau / 3 + .4; tube(R, [(sx, sy, .12), (sx + .2 * math.cos(an), sy + .2 * math.sin(an), .02)], .014, iron)
    _lathe(R, [(0, 0), (.022, .004), (.048, .03), (.048, .17), (.02, .2), (0, .2)], g, (sx + .12, sy, 1.58), seg=20); R.cyl(.04, .09, (sx + .12, sy, 1.64), _m('ceramic', '#d8b45a', 'dripjuice', rough=.06), 'z', seg=14)
    tube(R, [(sx + .12, sy, 1.58), (sx + .16, sy - .08, 1.2), (sx + .3, sy - .3, .84), (-.35, 4.55, .72)], .0045, _m('plastic', '#b8c4d8', 'dripline'), seg=6)
    # round the room
    _cc0(R, 'WoodenChair_01', .82, 3.95, 0, 205, height=.92); _cc0(R, 'ClassicNightstand_01', -1.45, 4.95, 0, 0, height=.7); _cc0(R, 'medical_box', -1.45, 4.92, .7, 0, length=.34); _cc0(R, 'metal_jug', -1.3, 5.0, .7, 0, height=.24); _cc0(R, 'pot_enamel_01', 1.1, 4.62, .28, 0, height=.16)
    _cc0(R, 'vintage_cabinet_01', 2.4, 3.7, 0, -90, height=1.9); _cc0(R, 'painted_wooden_cabinet', -2.4, 4.6, 0, 90, height=.95); _cc0(R, 'vintage_oil_lamp', -2.38, 4.6, .95, 0, height=.36); _cc0(R, 'wicker_basket_01', 1.95, 3.55, 0, 0, height=.26); _cc0(R, 'mantel_clock_01', -2.38, 4.35, .95, 90, height=.24)
    for x in (-.8, 1.1):
        R.box((.06, .1, .16), (x, Y - .08, 1.75), br, bevel=.01); R.sph(.055, (x, Y - .17, 1.82), _lit('wardsconce', '#ffb866', 4))
    c = (-.8, Y - .06, 2.55); R.cyl(.2, .05, c, _m('wood', '#1c2130', 'wardframe'), 'y', seg=32); R.cyl(.17, .02, (c[0], c[1] - .025, c[2]), _m('paper', '#f4efe0', 'dial'), 'y', seg=32)
    ink = _m('plastic', '#2a2430', 'ink'); tube(R, [(c[0], c[1] - .04, c[2]), (c[0] - .09, c[1] - .04, c[2] + .02)], .007, ink, seg=5); tube(R, [(c[0], c[1] - .04, c[2]), (c[0] + .02, c[1] - .04, c[2] + .12)], .005, ink, seg=5)
    R.box((.3, .03, .4), (1.1, Y - .05, 2.45), _m('wood', '#3a2a1c', 'chartboard'), bevel=.008); R.box((.25, .008, .34), (1.1, Y - .07, 2.45), _m('paper', '#e8dcbc', 'chart'))
    tube(R, [(.98 + .024 * i, Y - .08, 2.38 + .1 * abs(math.sin(i * 1.7))) for i in range(11)], .004, _m('ceramic', '#b23a2a', 'fever'), seg=5)
    _point('vial_glow', (vx - .25, vy - .55, 1.3), 26, '#ffae3a', .12); _point('ward_moon', (-1.6, 4.9, 2.6), 38, '#6f8fe0', .35); _point('ward_fill', (.6, 2.2, 2.6), 22, '#8aa0e0', .6)
    return R.root


# ---------------------------------------------------------------- inside the dish

def agar_world(name='agar_world', r=1.7):
    """the inside of a lab dish at the size of a country: wet amber jelly, a tall velvet wall of blue-green mould with the clear ring it keeps round itself,
    colonies like low hills, the glass rim, and the lab far beyond it as soft shapes of light. Ground level .9"""
    R = Rig(name); rnd = random.Random(21); n, rings = 96, 30
    S = dishes.Skin('#c8902e')
    for _ in range(340): S.blob(rnd.random(), rnd.random(), rnd.uniform(.004, .026), rnd.choice(('#e0ac48', '#b27a20', '#d79b34', '#f0c262')), .75, rnd)
    S.blob(.66, .72, .26, '#ecc46a', .85, rnd, .5, .2)   # the clear ring: nothing grows, the jelly stays bright
    jelly = S.material('agar_ground', .07)
    def hz(x, y): return .9 + .016 * math.sin(x * 4.3 + 1) * math.cos(y * 3.1) + .009 * math.sin((x + y) * 8.7) - .03 * math.exp(-((x - .55) ** 2 + (y - .75) ** 2) * 2.2)
    V = [(0, 0, hz(0, 0))] + [(r * k / rings * math.cos(i * math.tau / n), r * k / rings * math.sin(i * math.tau / n), hz(r * k / rings * math.cos(i * math.tau / n), r * k / rings * math.sin(i * math.tau / n))) for k in range(1, rings + 1) for i in range(n)]
    at = lambda k, i: 1 + (k - 1) * n + i % n
    F = [(0, at(1, i), at(1, i + 1)) for i in range(n)] + [(at(k, i), at(k + 1, i), at(k + 1, i + 1), at(k, i + 1)) for k in range(1, rings) for i in range(n)]
    o = sbl.mesh_obj('ground', V, F, jelly); L = o.data.uv_layers.new(name='uv')
    for p in o.data.polygons:
        for li in p.loop_indices: v = o.data.vertices[o.data.loops[li].vertex_index].co; L.data[li].uv = (v.x / (2 * r) + .5, v.y / (2 * r) + .5)
    R._add(o, (0, 0, 0), (0, 0, 0))
    g = _glass(); R.cyl(r * 1.02, .1, (0, 0, .84), g, 'z', seg=96)
    prof = [(r * 1.035, .86), (r * 1.07, .86), (r * 1.075, 1.17), (r * 1.068, 1.2), (r * 1.052, 1.21), (r * 1.038, 1.2), (r * 1.032, 1.17)]; m, seg = len(prof), 144
    W = [(q * math.cos(i * math.tau / seg), q * math.sin(i * math.tau / seg), z) for q, z in prof for i in range(seg)]
    R._add(sbl.mesh_obj('wall', W, [(k * seg + i, k * seg + (i + 1) % seg, ((k + 1) % m) * seg + (i + 1) % seg, ((k + 1) % m) * seg + i) for k in range(m) for i in range(seg)], g), (0, 0, 0), (0, 0, 0))
    lip = sbl.principled('lipshine', '#ffffff', rough=.05, emit='#fff0d0', emit_strength=.9)
    tube(R, [(r * 1.052 * math.cos(i * math.tau / 72), r * 1.052 * math.sin(i * math.tau / 72), 1.212) for i in range(73)], .005, lip, seg=6)
    # the mould: one great velvet colony with its fringe, taller ones crowded at its back
    dishes.mould(R, rnd, (.6, .82, hz(.6, .82) - .01), .34, fine=7)
    for dx, dy, q in ((-.22, .22, .2), (.2, .24, .24), (.02, .34, .27), (.32, .02, .17), (-.05, .1, .2)):
        dishes.mould(R, rnd, (.6 + dx, .82 + dy, hz(.6 + dx, .82 + dy) + q * .12), q, fine=4)
    stalk = _m('plaster', '#d9e6dc', 'mycstalk'); heads = [_m('plaster', c, 'spore' + c[1:]) for c in ('#3d7b6e', '#69a58c', '#9cc4ae')]
    for _ in range(70):   # spore stalks stand up out of the velvet, each with its little brush of spores
        a, d = rnd.uniform(0, 6.3), .42 * rnd.random() ** .5; x, y = .62 + d * math.cos(a), .95 + d * .7 * math.sin(a); h = rnd.uniform(.1, .34) * (1 - d); z = hz(x, y) + .04
        tip = (x + rnd.uniform(-.04, .04), y + rnd.uniform(-.04, .04), z + h); tube(R, [(x, y, z), (x, y, z + h * .5), tip], .006, stalk, seg=5)
        for _ in range(5): R._add(sbl.sphere('s', r=(.016, .016, .016), mat=rnd.choice(heads), seg=8, rings=5), (tip[0] + rnd.uniform(-.022, .022), tip[1] + rnd.uniform(-.022, .022), tip[2] + rnd.uniform(0, .03)), (0, 0, 0))
    cream = [_m('ceramic', c, 'colony' + c[1:], rough=.12) for c in ('#f1e2b0', '#eccd7c', '#f7edd0')]
    for _ in range(54):
        a, d = rnd.uniform(0, 6.3), r * .93 * rnd.random() ** .5; x, y = d * math.cos(a), d * math.sin(a); q = rnd.uniform(.028, .095)
        if math.hypot(x + .2, y + .5) > .6 and math.hypot(x - .6, y - .85) > .72: R._add(sbl.sphere('s', r=(q, q, q * .5), mat=rnd.choice(cream), seg=16, rings=9), (x, y, hz(x, y) + q * .1), (0, 0, 0))
    for _ in range(90):   # droplets on the jelly
        a, d = rnd.uniform(0, 6.3), r * .96 * rnd.random() ** .5; x, y = d * math.cos(a), d * math.sin(a); q = rnd.uniform(.006, .016)
        R._add(sbl.sphere('s', r=(q, q, q * .7), mat=g, seg=8, rings=6), (x, y, hz(x, y) + q * .4), (0, 0, 0))
    # beyond the glass: the real lab, seen from the size of a germ and thrown far out of focus: bench, tiled wall, window on a real sky, the same glassware grown huge
    import lab_1928 as lab
    R.box((11.0, 7.5, .06), (0, 1.5, .72), _m('wood', '#8a5a34', 'farbench', rough=.4), bevel=.02)
    R.box((14, .1, 4.4), (0, 5.0, 2.6), _m('plaster', '#a9bea8', 'farwall'))
    tile = [_m('ceramic', c, 'fartile' + c[1:], rough=.12) for c in ('#d9d8c4', '#cfd2bc', '#e2ddca')]
    for row in range(5):
        for i in range(-14, 15): R.box((.45, .04, .2), (i * .47 + (row % 2) * .23, 4.93, .9 + row * .215), rnd.choice(tile), bevel=.012)
    fr = _m('plastic', '#d6cfba', 'farframe', rough=.4)
    for x in (-2.3, 2.5):
        lab.sky_photo(R, 'kloofendal_48d_partly_cloudy_puresky', (x, 4.9, 2.0), 1.7, 1.9)
        for s_ in (-.85, 0, .85): R.box((.08, .08, 1.95), (x + s_, 4.84, 2.95), fr, bevel=.01)
        for z in (2.0, 2.95, 3.92): R.box((1.8, .08, .08), (x, 4.84, z), fr, bevel=.01)
    for x, kind, k in ((-3.6, 'apothecary', 5.5), (-3.0, 'erlen', 4.5), (-1.25, 'round', 5.0), (-.65, 'jar', 4.2), (.35, 'apothecary', 3.8), (1.0, 'erlen', 5.2), (1.55, 'beaker', 4.0), (3.5, 'apothecary', 5.8), (4.1, 'jar', 4.5)):
        lab.bottle(R, x, 4.3 + rnd.uniform(-.25, .25), .75, rnd, kind, k)
    _point('dish_key', (-.9, -.7, 2.6), 55, '#ffe2b0', .5); _point('mould_glow', (.55, .5, 1.75), 8, '#bfe8d0', .3); _point('dish_rim', (.3, 2.0, 1.5), 26, '#ffb860', .2)
    return R.root


# ---------------------------------------------------------------- the house cut open

def brickwork(R, x, z0, z1, mats, rnd, width=.16, y0=4.4, y1=5.6):
    """the cut end of a wall: real bricks in courses with mortar between"""
    R.box((width, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, (z0 + z1) / 2), _m('plaster', '#c9bda4', 'mortar'))
    k, z = 0, z0 + .03
    while z + .05 < z1:
        for dx, w in (((0, width - .01),) if k % 2 else ((-width / 4, width / 2 - .012), (width / 4, width / 2 - .012))): R.box((w, .02, .055), (x + dx, y0 - .006, z + .028), rnd.choice(mats), bevel=.006)
        z += .068; k += 1


def cutaway(name='cutaway'):
    """one house sliced open from the front: Fleming's bench upstairs, La Touche's mould laboratory below, and between them the cut floor with its joists, boards and ceiling plaster"""
    R = Rig(name); rnd = random.Random(9); wood = _m('wood', '#a8703f', 'cutbench'); dark = _m('wood', '#5e4430', 'cutdark'); g = _glass()
    up = _m('plaster', '#b3c8ae', 'upwall'); down = _m('brick', '#b7ab97', 'downwall'); brick = [_m('brick', c, 'cutbrick' + c[1:]) for c in ('#a85a42', '#b46a4a', '#944c38')]
    R.box((2.9, .08, 1.85), (0, 5.56, 2.62), up); R.box((2.9, .08, 1.55), (0, 5.56, .775), down)
    for s in (-1, 1): brickwork(R, s * 1.52, -.1, 3.6, brick, rnd)
    # the floor between: ceiling plaster under, joists cut across, floorboards on top
    R.box((2.9, 1.2, .025), (0, 5.0, 1.525), _m('plaster', '#e4ddca', 'ceil'), bevel=.006)
    for k in range(10): x = -1.3 + k * .29; R.box((.075, 1.2, .13), (x, 5.0, 1.6), _m('wood', '#c99a62', 'joistend', rough=.7), bevel=.008); R.box((.05, .006, .09), (x, 4.397, 1.6), _m('wood', '#e8c28a', 'endgrain', rough=.8))
    for k in range(12): R.box((.238, 1.2, .035), (-1.33 + k * .242, 5.0, 1.683), _m('wood', ('#8a5f3a', '#7f5634', '#966a42')[k % 3], f'board{k % 3}'), bevel=.005)
    R.box((2.9, 1.2, .12), (0, 5.0, -.06), _m('planks', '#6a4a30', 'cutfloor'))
    # a roof line and slates on top
    for s in (-1, 1): R.box((1.72, 1.3, .06), (s * .78, 5.0, 3.86), _m('plaster', '#4f4a5c', 'slate'), rot=(0, s * .34, 0), bevel=.008)
    R.box((3.2, 1.25, .07), (0, 5.0, 3.56), dark, bevel=.012)
    # the drainpipe from the bench down into the mould room
    tube(R, [(1.18, 5.3, 2.55), (1.3, 5.3, 2.4), (1.3, 5.3, 1.8), (1.3, 5.3, .9), (1.34, 5.3, .35), (1.34, 5.3, 0)], .032, _m('metal', '#b0724a', 'copper', rough=.35), seg=10)
    # upstairs: window, bench, glass, shelves
    import lab_1928 as lab; fr = _m('wood', '#8a5f3a', 'cutframe'); lab.sky_photo(R, 'kloofendal_48d_partly_cloudy_puresky', (-.95, 5.50, 2.68), .66, .9)
    for s in (-.33, 0, .33): R.box((.035, .05, .92), (-.95 + s, 5.47, 2.68), fr, bevel=.005)
    for s in (-.45, 0, .45): R.box((.72, .05, .035), (-.95, 5.47, 2.68 + s), fr, bevel=.005)
    R.box((1.35, .45, .045), (.45, 5.15, 2.13), wood, bevel=.01)
    for x in (-.17, 1.07):
        for y in (4.98, 5.32): tube(R, [(x, y, 1.70), (x, y, 2.11)], .022, dark)
    for k in range(7): R.cyl(.085 - .001 * k, .024, (.02 + .012 * k * (-1) ** k, 5.05, 2.165 + .026 * k), g, 'z', seg=24); R.cyl(.075 - .001 * k, .006, (.02 + .012 * k * (-1) ** k, 5.05, 2.158 + .026 * k), _m('ceramic', '#e0a94e', 'cutagar', rough=.12), 'z', seg=20)
    for x, kind, k in ((.32, 'erlen', .8), (.5, 'round', .75), (.68, 'jar', .8), (.85, 'apothecary', .8), (1.0, 'beaker', .7)): bottle(R, x, 5.2, 2.153, rnd, kind, k)
    for z in (2.62, 2.98): shelf(R, .28, 1.32, z, rnd)
    pendant(R, -.2, 4.8, 3.15, .62, 3.53)
    _cc0(R, 'wooden_stool_01', -.3, 4.7, 1.70, 10, height=.34); _cc0(R, 'vintage_microscope', .68, 5.05, 2.153, -20, height=.26); _cc0(R, 'binder_notebook', 1.0, 4.98, 2.153, 12, length=.22)
    # below: the mould laboratory, crowded and damp
    def clump(x, y, z, q): dishes.mould(R, rnd, (x, y, z), q, fine=2)
    R.box((1.55, .46, .045), (-.55, 5.1, .72), wood, bevel=.01)
    for x in (-1.27, .17):
        for y in (4.93, 5.27): tube(R, [(x, y, 0), (x, y, .70)], .024, dark)
    for x in (-1.12, -.7, -.28): R.cyl(.18, .03, (x, 5.02, .76), g, 'z', seg=32); R.cyl(.167, .008, (x, 5.02, .752), _m('ceramic', '#e0a94e', 'cutagar', rough=.12), 'z', seg=28); clump(x, 5.02, .76, .15)
    R.cyl(.09, .2, (.03, 5.1, .845), g, 'z', seg=20); clump(.03, 5.1, .76, .07)
    for z in (.45, .95, 1.32):
        R.box((.95, .22, .028), (.78, 5.42, z), wood, bevel=.006)
        for k in range(4):
            x = .42 + k * .24; R.cyl(.075, .17 if z < 1.2 else .12, (x, 5.42, z + (.1 if z < 1.2 else .075)), g, 'z', seg=18); clump(x, 5.40, z + .02, .055)
    pendant(R, -.55, 4.75, 1.33, .55, 1.51, '#2f4a3a')
    for z in (1.02, 1.27): shelf(R, -1.36, .16, z, rnd)   # the wall behind the bench is as crowded as the bench
    for x, z, a in ((-1.22, .42, .06), (-.92, .46, -.05), (-.58, .4, .03)): R.box((.24, .006, .3), (x, 5.51, z), _m('paper', '#d8cfae', 'notes'), rot=(0, a, 0))
    _cc0(R, 'wooden_crate_02', -.72, 5.2, 0, -8, height=.36); _cc0(R, 'metal_jug', -1.05, 5.15, 0, 40, height=.26)
    _cc0(R, 'wooden_crate_02', .55, 4.75, 0, 15, height=.24); _cc0(R, 'wooden_bucket_01', 1.02, 4.8, 0, 0, height=.28); _cc0(R, 'metal_jug', -.2, 4.85, 0, 0, height=.3); _cc0(R, 'wicker_basket_01', -1.15, 4.8, 0, 0, height=.22); _cc0(R, 'book_encyclopedia_set_01', .25, 5.02, .743, 8, height=.14)
    _point('cut_up', (-.1, 4.2, 3.0), 28, '#ffe2b0', .2); _point('cut_down', (-.45, 4.35, 1.2), 26, '#d8f0c8', .2); _point('cut_front', (.3, 2.2, 1.9), 30, '#fff0d8', .8)
    return R.root


# ---------------------------------------------------------------- the desk and the forgotten shelf

def web(R, a, b, c, mat, spokes=4, rings=5, sag=.05):
    """a cobweb filling a corner: threads from corner a out to the edge b..c, joined by threads that hang in curves"""
    a, b, c = Vector(a), Vector(b), Vector(c); ends = [b.lerp(c, i / spokes) for i in range(spokes + 1)]
    for e in ends: tube(R, [a, a.lerp(e, .5) + Vector((0, 0, -sag * .4)), e], .0016, mat, seg=4)
    for k in range(1, rings + 1):
        u = (k / (rings + .5)) ** 1.1
        for p, q in zip(ends, ends[1:]): x, y = a.lerp(p, u), a.lerp(q, u); tube(R, [x, x.lerp(y, .5) + Vector((0, 0, -sag * u)), y], .0011, mat, seg=4)


def study_shelf(name='study_shelf'):
    """a corner to write in: a desk with the manuscript, pen and lamp, and over it the shelf where one amber flask is left to gather dust and webs"""
    R = Rig(name); rnd = random.Random(31); wood = _m('wood', '#7a4a28', 'deskwood', rough=.35); dark = _m('wood', '#4a2e1c', 'deskdark'); br = _m('metal', '#c9a052', 'brass', rough=.3); g = _glass()
    paper = _m('paper', '#efe6cd', 'manuscript'); ink = _m('plastic', '#201a2a', 'ink')
    R.box((2.2, .05, 1.0), (0, 5.56, .5), dark, bevel=.008)
    for x in [-1.05 + .3 * i for i in range(8)]: R.box((.24, .03, .72), (x, 5.53, .5), wood, bevel=.012)
    R.box((2.3, .08, .06), (0, 5.52, 1.03), wood, bevel=.012)
    # the desk
    work_table(R, -.8, .8, 4.6, 5.2, .80, wood, dark)
    R.box((.9, .5, .006), (-.3, 4.84, .803), _m('leather', '#3f5a44', 'blotter'), bevel=.002)
    for k in range(5): R.box((.21, .29, .002), (-.46 + .012 * k, 4.82 - .006 * k, .808 + .0025 * k), paper, rot=(0, 0, .14 - .05 * k))
    for k in range(11): R.box((.12 + .04 * rnd.random(), .0035, .001), (-.43, 4.92 - .019 * k, .8215), ink, rot=(0, 0, -.06))
    _lathe(R, [(0, 0), (.045, 0), (.05, .015), (.045, .055), (.02, .065), (.022, .085), (0, .085)], g, (.3, 4.95, .80), seg=20); R.cyl(.038, .03, (.3, 4.95, .82), ink, 'z', seg=16)
    _cc0(R, 'book_encyclopedia_set_01', .55, 5.04, .80, -6, height=.22); _cc0(R, 'magnifying_glass_01', .42, 4.72, .80, 25, height=.035)
    _cc0(R, 'vintage_wooden_drawer_01', -1.85, 5.1, 0, 0, height=.78); _cc0(R, 'wicker_basket_01', 1.15, 4.75, 0, 20, height=.3); _cc0(R, 'brass_vase_01', -1.85, 5.1, .78, 0, height=.3)
    # his chair, at the left end, facing the desk: the seat top is where the seated rig puts his hips
    R.box((.42, .44, .05), (-1.06, 4.82, .5), wood, bevel=.015)
    for x in (-1.23, -.89):
        for y in (4.66, 4.98): tube(R, [(x, y, 0), (x, y, .48)], .026, dark)
    for y in (4.66, 4.98): tube(R, [(-1.25, y, .5), (-1.31, y, 1.08)], .026, dark)
    for z, x in ((.8, -1.28), (1.0, -1.305)): R.box((.035, .36, .09), (x, 4.82, z), wood, bevel=.012)
    for x, z, w, h in ((-.72, 1.82, .26, .32), (.62, 1.8, .3, .22), (-.95, 1.38, .24, .3), (.95, 1.45, .28, .34), (.64, 2.3, .22, .3), (-.3, 2.34, .34, .24)):   # pinned sketches: the wall is not bare
        R.box((w + .03, .008, h + .03), (x, 5.552, z), dark); R.box((w, .004, h), (x, 5.546, z), paper)
        for k in range(3): R.box((w * .7, .002, .008), (x, 5.543, z + h * (.22 - .2 * k)), ink)
    shelf(R, -.55, .75, 1.2, rnd)   # under the flask: no bare wall
    # the shelf above, and the flask nobody came back for
    z = 1.55
    R.box((1.7, .3, .045), (0, 5.42, z), wood, bevel=.01)
    for s in (-.62, .62): tube(R, [(s, 5.56, z - .28), (s, 5.34, z - .03)], .014, br); tube(R, [(s, 5.56, z - .02), (s, 5.32, z - .02)], .012, br)
    fz = z + .024
    _lathe(R, [(0, 0), (.105, 0), (.125, .02), (.04, .2), (.033, .27), (.045, .29), (.03, .292), (0, .292)], g, (.04, 5.38, fz), seg=32)
    _lathe(R, [(0, .006), (.098, .008), (.112, .022), (.072, .09), (0, .091)], _lit('amberjuice', '#e8a52a', .5), (.04, 5.38, fz), seg=28)
    R.cyl(.032, .03, (.04, 5.38, fz + .3), _m('wood', '#b07a42', 'cork'), 'z', seg=12); R.box((.1, .003, .06), (.04, 5.263, fz + .055), _m('paper', '#e2d4ac', 'oldlabel'))
    for x, k, kind in ((-.66, 1.0, 'apothecary'), (-.5, .8, 'jar'), (.55, 1.1, 'round'), (.7, .85, 'erlen')): bottle(R, x, 5.42, fz, rnd, kind, k)
    for k, (x, c) in enumerate(((-.32, '#5a2a2a'), (-.27, '#2a3a5a'), (-.22, '#4a5a3a'))): R.box((.038, .2, .27 - .02 * k), (x, 5.43, fz + .135 - .01 * k), _m('leather', c, 'spine' + c[1:]), bevel=.006)
    for k in range(3): R.box((.24, .2, .035), (.33, 5.42, fz + .018 + .036 * k), _m('leather', ('#6a4a2a', '#3a3a4a', '#5a2a2a')[k], f'stack{k}'), rot=(0, 0, rnd.uniform(-.12, .12)), bevel=.006)
    silk = sbl.principled('silk', '#8d93a6', rough=.4, emit='#c4cbe0', emit_strength=.18)
    web(R, (-.01, 5.33, fz + .3), (-.34, 5.34, fz + .02), (-.1, 5.29, fz), silk, sag=.035)
    web(R, (.05, 5.33, fz + .3), (.12, 5.29, fz), (.4, 5.34, fz + .14), silk, sag=.04)
    web(R, (.84, 5.3, 2.06), (.45, 5.3, 2.02), (.84, 5.3, 1.62), silk, spokes=5, rings=6)
    R.box((1.7, .24, .035), (0, 5.45, 2.06), wood, bevel=.008)
    for x, kind in ((-.68, 'round'), (-.45, 'jar'), (-.2, 'apothecary'), (.28, 'beaker'), (.62, 'apothecary')): bottle(R, x, 5.45, 2.078, rnd, kind, .9)
    for x, w, h, zz in ((-1.35, .5, .66, 1.75), (1.33, .46, .6, 1.62)):
        R.box((w, .03, h), (x, 5.55, zz), dark, bevel=.012); R.box((w - .07, .008, h - .07), (x, 5.53, zz), paper)
        for i in range(6): R.box(((w - .18) * rnd.uniform(.4, 1.0), .004, .012), (x, 5.523, zz - h * .3 + i * h * .11), ink)
    pendant(R, -.45, 4.9, 2.34, .8, 3.0)
    _point('desk_lamp', (-.56, 4.85, 1.3), 14, '#ffbe70', .08); _point('shelf_rim', (.55, 5.15, 1.95), 9, '#ffd9a0', .1); _point('desk_fill', (.3, 2.9, 2.2), 16, '#8a9ac8', .7)
    return R.root
