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
    white = _m('ceramic', '#f4f2ea', 'porcelain', rough=.1); blue = _m('ceramic', '#3a5a8a', 'porcelainrim', rough=.12)
    broth = _m('ceramic', rnd.choice(('#c79a3a', '#b9a04a', '#a8a85a')), 'broth' + str(rnd.randint(0, 2)), rough=.06)
    P = outline(); n = len(P); c, s = math.cos(yaw), math.sin(yaw); top = lambda px: (.042 + .082 * (px / .18 + 1) / 2)
    def at(px, py, pz): return (x + (px * c - py * s) * k, y + (px * s + py * c) * k, z + pz * k)
    rings = [(.62, lambda px: 0.0), (.80, lambda px: .008), (.96, lambda px: top(px) * .55), (1.0, lambda px: top(px)), (1.10, lambda px: top(px) + .012), (1.02, lambda px: top(px) + .022), (.82, lambda px: top(px) + .014), (.72, lambda px: top(px) * .6)]
    V = [at(px * f, py * f, h(px)) for f, h in rings for px, py in P]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    mesh(R, 'pan', V, F + [tuple(range(n))[::-1]], white)
    mesh(R, 'liquid', [at(px * .735, py * .735, top(px) * .66) for px, py in P], [tuple(range(n))], broth)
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
