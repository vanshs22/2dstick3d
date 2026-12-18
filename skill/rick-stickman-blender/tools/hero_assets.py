"""Tier-1 hero assets, round 3 (master prompt Part 6). Built once in Blender, exported as GLB for the kit (one asset, two renderers).

car3()          the story car: compact MPV/van with a closed roof, A/B/C/D pillars, framed windows, doors with handles and inner panels, bonnet, tailgate,
                bumpers, grille, lamps, number plate, mirrors, 4 wheels (tyre, rim, spokes, hub), full interior (dashboard with binnacle, steering wheel
                on a column, front seats with headrests, rear bench, door cards, gear lever, headliner, dome light). Sized for the kit cast:
                seated actors at CAR_CAST_SCALE fit under the roof (car_fit).
carriage2()     passenger coach: tumblehome body with beading, framed windows set into openings, doors with handles and droplights, arched roof with
                vents, underframe with truss rods, two bogies (frames, springs, axleboxes, wheels), buffers, couplings, gangway ends, number plate,
                lit interior with seat rows and optional passenger silhouettes.
loco_motion()   wheels turn and rods move from the distance travelled (deterministic: same distance, same pose).
steam_plume()   soft volumetric steam (Principled Volume in noise-shaped blobs that expand and thin along the plume), seeded.
crossing_anim() barrier arms and alternating lamp flash keyframed between two frames.
All dimensions in metres; vehicles face +X, wheels on z=0, origin at ground centre."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import sbl, rail_assets as ra
from rail_assets import M, Rig, BLACK, BRASS, GLASS, PAINT, _extrude_profile, _bevel

# ------------------------------------------------------------------ helpers
def _hw(z, W, tumble):
    z0, z1, k = tumble; t = min(1, max(0, (z - z0) / (z1 - z0))); return W / 2 * (1 - (1 - k) * t)

def _side_poly(R, nm, pts, mat, s, W, tumble, off=0.008):
    vs = [(x, s * (_hw(z, W, tumble) + off), z) for x, z in pts]
    return R._add(sbl.mesh_obj(f'{R.name}_{nm}', vs, [list(range(len(vs)))], mat=mat, smooth=False), (0, 0, 0), (0, 0, 0))

def _strip(R, a, b, y, mat, w=0.045, t=0.02):
    """thin bar from a=(x,z) to b=(x,z) at side offset y (window frame / beading)"""
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz)
    return R.box((L + w * 0.6, t, w), ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2), mat, rot=(0, -math.atan2(dz, dx), 0))

def _frame(R, pts, s, W, tumble, mat, w=0.045, off=0.014):
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; zm = (a[1] + b[1]) / 2
        _strip(R, a, b, s * (_hw(zm, W, tumble) + off), mat, w)

def _torus(name, R1, r2, mat, seg=40, sides=12):
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(sides):
            b = 2 * math.pi * j / sides; rr = R1 + r2 * math.cos(b)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), r2 * math.sin(b))))
        rings.append(ring)
    for i in range(seg):
        for j in range(sides): bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % sides], rings[i][(j + 1) % sides]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sbl.link(o); return o

# ------------------------------------------------------------------ the story car
CAR3_W, CAR3_TUMBLE = 1.86, (1.05, 1.86, 0.86)
CAR_CAST_SCALE = 0.85     # kit cast scale inside car3 (outside shots use the film's actor scale); car_fit() checks it
CAR3_SEATS = {'driver': (0.02, 0.44, 0.66), 'passenger': (0.02, -0.44, 0.66), 'rear_l': (-1.05, 0.45, 0.70), 'rear_r': (-1.05, -0.45, 0.70)}   # seat-cushion top centre (x, y, z), car frame
# side openings (x, z): front door, rear door, rear quarter; the pillars are the body left between them
# window tops stop 0.16 m under the roof (painted roof rail) and the front opening sits 0.16 m behind the windscreen line (A-pillar)
CAR3_WIN = [[(1.00, 1.08), (0.50, 1.68), (-0.30, 1.70), (-0.30, 1.08)],
            [(-0.44, 1.08), (-0.44, 1.70), (-1.36, 1.70), (-1.36, 1.08)],
            [(-1.50, 1.08), (-1.50, 1.70), (-1.90, 1.68), (-1.98, 1.12)]]

def car3(name='storycar', color='#2f62b0', interior=True, plate='WRG 744'):
    W, TB = CAR3_W, CAR3_TUMBLE; R = Rig(name)
    P = M('paint3_' + color[1:], color, rough=0.32, spec=0.5, clear=1.0); TRIM = M('trim_black', '#1b1c1f', rough=0.55); RUB = M('rubber', '#121214', rough=0.7)
    GL = bpy.data.materials.get('ra_car3_glass') or sbl.principled('ra_car3_glass', '#1a2a38', rough=0.03, spec=0.9, alpha=0.5)
    CH = M('chrome', '#c4c7cc', rough=0.15, metal=1.0); TY = M('tyre', '#262626', rough=0.85)
    # body shell: side profile with a short bonnet, steep windscreen, long flat roof, near-vertical tailgate
    prof = [(-2.08, 0.34), (2.06, 0.34), (2.12, 0.58), (2.08, 0.80), (1.95, 0.92), (1.20, 1.04), (0.55, 1.80), (-1.85, 1.86), (-2.04, 1.80), (-2.10, 1.40), (-2.12, 0.62)]
    body = _extrude_profile(name + '_body', prof, W, P, TB); R._add(body, (0, 0, 0), (0, 0, 0))
    CUT = M('cutter', '#ff00ff'); cut = [sbl.cylinder(f'{name}_arch{i}', r=0.42, h=2.6, loc=(x, 0, 0.34)) for i, x in enumerate((1.32, -1.34))]
    for c in cut: c.rotation_euler = (math.pi / 2, 0, 0)
    if interior:   # hollow cabin seen through real openings
        cut += [_extrude_profile(f'{name}_cab', [(-1.98, 0.50), (1.15, 0.50), (1.15, 1.04), (0.57, 1.76), (-1.98, 1.80)], W - 0.14, CUT, TB)]   # tumbled like the shell so the greenhouse keeps its walls
        cut += [_extrude_profile(f'{name}_w{i}', w, W + 0.6, CUT) for i, w in enumerate(CAR3_WIN)]
        cut += [_extrude_profile(f'{name}_ws', [(1.05, 1.10), (1.50, 1.10), (1.50, 2.0), (0.80, 2.0), (0.58, 1.70)], W - 0.30, CUT, TB),          # windscreen
                _extrude_profile(f'{name}_rw', [(-2.3, 1.14), (-1.9, 1.14), (-1.9, 1.74), (-2.3, 1.74)], W - 0.34, CUT)]                       # tailgate glass
    for c in cut:   # exact booleans first; a bevel BEFORE them leaves a stray sheet inside the cabin (blocked the cast cameras), a wide one after them refills the glass openings
        m = body.modifiers.new('cut_' + c.name, 'BOOLEAN'); m.object = c; m.solver = 'EXACT'
    bv = body.modifiers.new('soften', 'BEVEL'); bv.width = 0.015; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40)
    for c in cut: c.hide_render = True; c.hide_viewport = True
    for s in (-1, 1):
        for i, w in enumerate(CAR3_WIN):
            if interior: _side_poly(R, f'glass{i}', w, GL, s, W, TB, 0.004)
            _frame(R, w, s, W, TB, RUB, 0.04)                                                                          # rubber window frames
        for xs in (1.10, -0.37, -1.43):                                                                                # door shut lines: A-B, B-C, C
            _side_poly(R, 'seam', [(xs, 0.40), (xs, 1.04), (xs - 0.018, 1.04), (xs - 0.018, 0.40)], TRIM, s, W, TB, 0.004)
        _side_poly(R, 'seam', [(1.10, 1.04), (-1.43, 1.04), (-1.43, 1.025), (1.10, 1.025)], TRIM, s, W, TB, 0.004)     # beltline
        for hx in (0.82, -0.62): R.box((0.18, 0.035, 0.04), (hx, s * (_hw(0.98, W, TB) + 0.014), 0.98), CH, bevel=0.012)   # door handles
        R.box((0.22, 0.10, 0.15), (1.02, s * (_hw(1.12, W, TB) + 0.12), 1.16), P, bevel=0.035); R.box((0.07, 0.11, 0.05), (1.07, s * (_hw(1.12, W, TB) + 0.04), 1.12), TRIM)   # mirror + stalk
        R.box((0.02, 0.08, 0.12), (0.92, s * (_hw(1.12, W, TB) + 0.165), 1.16), M('mirror', '#9fb4c4', rough=0.02, metal=1.0))
        R.box((3.0, 0.05, 0.12), (0.0, s * (W / 2 + 0.006), 0.46), TRIM, bevel=0.015)                                  # rubbing strip
        R.box((0.10, 0.36, 0.17), (2.07, s * 0.62, 0.76), M('hl', '#fff4d6', rough=0.1, emit='#fff4d6', es=2.0), bevel=0.03)   # headlamps
        R.box((0.07, 0.40, 0.21), (2.06, s * 0.62, 0.76), CH, bevel=0.02)
        R.box((0.08, 0.20, 0.42), (-2.10, s * 0.78, 1.12), M('tl', '#b3121a', rough=0.2, emit='#b3121a', es=0.6), bevel=0.02)  # tall tail lamps in the D-pillars
        R.box((0.04, 0.20, 0.06), (2.08, s * 0.66, 0.52), M('ind', '#ff9a2a', rough=0.2, emit='#ff9a2a', es=0.3))       # indicators
    # windscreen and tailgate glass with frames
    def slope_glass(a, b, k=0.92):
        vs = [(a[0], -_hw(a[1], W, TB) * k, a[1] + 0.01), (a[0], _hw(a[1], W, TB) * k, a[1] + 0.01), (b[0], _hw(b[1], W, TB) * k, b[1] + 0.01), (b[0], -_hw(b[1], W, TB) * k, b[1] + 0.01)]
        return R._add(sbl.mesh_obj(f'{name}_screen', vs, [[0, 1, 2, 3]], mat=GL, smooth=False), (0, 0, 0), (0, 0, 0))
    if interior:
        slope_glass((1.18, 1.06), (0.58, 1.77)); slope_glass((-2.11, 1.16), (-2.06, 1.74), 0.82)
    R.box((0.04, 1.2, 0.03), (0.86, 0, 1.43), TRIM, rot=(0, -0.88, 0))                                                 # wiper
    R.box((0.06, 0.9, 0.22), (2.10, 0, 0.72), TRIM, bevel=0.03)                                                       # grille
    for k in range(3): R.box((0.065, 0.82, 0.025), (2.12, 0, 0.66 + k * 0.06), CH)
    for xb in (2.13, -2.13): R.box((0.18, W + 0.03, 0.24), (xb, 0, 0.44), TRIM, bevel=0.07)                           # bumpers
    PL = M('plate', '#f2efe4', rough=0.4)
    for xb, zp, sg in ((2.225, 0.46, 1), (-2.225, 0.86, -1)):
        R.box((0.02, 0.52, 0.12), (xb, 0, zp), PL)
        t = sbl.text(f'{name}_plate{sg}', plate, (xb + sg * 0.012, 0, zp), size=0.08, color='#1a1a1a', rot=(math.pi / 2, 0, sg * math.pi / 2)); t.parent = R.root
    R.box((0.03, 0.9, 0.03), (-2.11, 0, 1.06), CH)                                                                    # tailgate handle bar
    for x in (1.32, -1.34):                                                                                           # wheels
        for s in (-1, 1):
            t = R.cyl(0.33, 0.22, (x, s * 0.80, 0.33), TY, 'y', seg=40); _bevel([t], 0.06, 3)
            R.cyl(0.21, 0.25, (x, s * 0.805, 0.33), CH, 'y', seg=32)
            R.cyl(0.165, 0.26, (x, s * 0.807, 0.33), M('rimdark', '#3a3d42', rough=0.4, metal=0.8), 'y', seg=32)
            for k in range(5):
                a = k * 2 * math.pi / 5; R.box((0.045, 0.27 + k * 0.012, 0.16), (x + math.sin(a) * 0.085, s * 0.808, 0.33 + math.cos(a) * 0.085), CH, rot=(0, a, 0))
            R.cyl(0.045, 0.29, (x, s * 0.81, 0.33), CH, 'y', seg=16)
    if interior:
        IN = M('car_interior', '#2c2d33', rough=0.8); SE = M('car_seat3', '#5a5650', rough=0.95); HL = M('headliner', '#7d786e', rough=0.95); DASH = M('dash', '#26272c', rough=0.7)
        R.box((3.1, W - 0.18, 0.04), (-0.40, 0, 1.775), HL)                                                            # headliner, runs to the windscreen header
        R.box((0.14, W - 0.22, 0.12), (1.12, 0, 1.73), M('header', '#2c2d33', rough=0.8))                              # windscreen header rail
        for sy in (-1, 1): R.box((2.6, 0.10, 0.10), (-0.55, sy * (W / 2 - 0.12), 1.70), M('header', '#2c2d33', rough=0.8))   # side header rails above the windows
        R.box((0.22, 0.14, 0.03), (-0.6, 0, 1.75), M('dome', '#fff6dc', emit='#fff6dc', es=3.0), bevel=0.01)          # dome light
        ld = bpy.data.lights.new(f'{name}_cabin', 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = 1.6, 1.0; ld.energy = 70; ld.color = (1.0, 0.93, 0.82)
        cl = bpy.data.objects.new(f'{name}_cabin', ld); sbl.link(cl); R._add(cl, (-0.1, 0, 1.30), (0, 0, 0))                               # warm cabin fill: interiors read like the refs
        R.box((3.1, W - 0.16, 0.06), (-0.45, 0, 0.485), M('carpet', '#1f2024', rough=1.0))                              # floor
        R.box((0.50, W - 0.20, 0.30), (0.88, 0, 0.98), DASH, bevel=0.06)                                               # dashboard
        R.box((0.30, 0.42, 0.16), (0.78, 0.44, 1.14), DASH, bevel=0.05)                                                # binnacle
        R.box((0.02, 0.34, 0.10), (0.63, 0.44, 1.14), M('gauges', '#e8e2d0', rough=0.4, emit='#c8f0ff', es=0.3))       # dials
        R.box((0.36, 0.22, 0.40), (0.62, 0, 0.66), DASH, bevel=0.04)                                                   # centre console
        R.cyl(0.03, 0.22, (0.40, 0, 0.88), CH, 'z', seg=12); R.sph(0.05, (0.40, 0, 1.0), TRIM)                          # gear lever
        sw = _torus(f'{name}_wheel', 0.19, 0.025, TRIM); R._add(sw, (0.50, 0.44, 1.18), (0, math.radians(62), 0))      # steering wheel
        R.cyl(0.035, 0.42, (0.66, 0.44, 1.08), TRIM, 'x', seg=12).rotation_euler = (0, math.radians(90 - 28), 0)        # column
        R.box((0.03, 0.30, 0.04), (0.50, 0.44, 1.18), TRIM, rot=(0, math.radians(62 - 90), 0))                          # wheel spoke
        for key in ('driver', 'passenger'):
            x, y, z = CAR3_SEATS[key]
            R.box((0.52, 0.50, 0.16), (x, y, z - 0.08), SE, bevel=0.06)                                                 # cushion
            R.box((0.14, 0.50, 0.68), (x - 0.30, y, z + 0.28), SE, rot=(0, -0.20, 0), bevel=0.06)                      # backrest
            R.box((0.10, 0.28, 0.18), (x - 0.38, y, z + 0.70), SE, rot=(0, -0.20, 0), bevel=0.05)                      # headrest
            R.box((0.40, 0.40, 0.18), (x, y, z - 0.25), IN)                                                             # seat base
        R.box((0.55, W - 0.28, 0.18), (-1.05, 0, 0.62), SE, bevel=0.06); R.box((0.14, W - 0.28, 0.62), (-1.36, 0, 0.98), SE, rot=(0, -0.15, 0), bevel=0.06)   # rear bench
        for s in (-1, 1):
            for x0, x1 in ((1.05, -0.33), (-0.48, -1.40)):                                                              # door cards with armrests
                R.box((x0 - x1 - 0.06, 0.04, 0.55), ((x0 + x1) / 2, s * (W / 2 - 0.10), 0.80), IN)
                R.box((0.40, 0.08, 0.05), ((x0 + x1) / 2, s * (W / 2 - 0.13), 0.90), DASH, bevel=0.02)
    R.root['tier'] = 1; R.root['asset'] = 'storycar'
    return R

def car_fit(car_loc, car_yaw, actors, roof_in=1.76, clear=0.03):
    """seated-actor check for car3: every actor card (list of objects) lies inside the cabin box (car frame), head top below the roof
    lining with `clear` margin and above the seat. Returns a list of problems (empty = fits)."""
    inv = (Matrix.Translation(Vector(car_loc)) @ Matrix.Rotation(car_yaw, 4, 'Z')).inverted(); bad = []
    for nm, objs in actors.items():
        pts = [inv @ (o.matrix_world @ v.co) for o in objs if o.type == 'MESH' for v in o.data.vertices]
        if not pts: bad.append(f'{nm}: no cards'); continue
        top = max(p.z for p in pts); y0, y1 = min(p.y for p in pts), max(p.y for p in pts); x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
        if top > roof_in - clear: bad.append(f'{nm}: head top {top:.2f} above roof lining {roof_in - clear:.2f}')
        if y0 < -CAR3_W / 2 + 0.08 or y1 > CAR3_W / 2 - 0.08: bad.append(f'{nm}: wider than the cabin (y {y0:.2f}..{y1:.2f})')
        if x0 < -2.0 or x1 > 1.2: bad.append(f'{nm}: outside the cabin length (x {x0:.2f}..{x1:.2f})')
    return bad

# ------------------------------------------------------------------ carriage
def carriage2(name='carriage', L=12.0, color='#6e1a1c', upper='#e6d6aa', passengers=0, seed=3):
    W = 2.7; TB = (2.0, 3.2, 0.93); R = Rig(name)
    RD = PAINT('coach_' + color[1:], color); CR = PAINT('coach_' + upper[1:], upper); BK = BLACK(); BR = BRASS(); GR = M('roofgrey', '#5b5e63', rough=0.7)
    GLc = bpy.data.materials.get('ra_coach_glass') or sbl.principled('ra_coach_glass', '#2a3a44', rough=0.03, spec=0.9, alpha=0.3)
    prof = [(-L / 2, 1.05), (L / 2, 1.05), (L / 2, 3.25), (-L / 2, 3.25)]
    body = _extrude_profile(name + '_body', prof, W, RD, TB); R._add(body, (0, 0, 0), (0, 0, 0))
    CUT = M('cutter', '#ff00ff'); n = 8; pitch = (L - 3.4) / n; wins = []
    for i in range(n):
        x = -L / 2 + 1.7 + (i + 0.5) * pitch; wins.append([(x - pitch * 0.38, 2.15), (x + pitch * 0.38, 2.15), (x + pitch * 0.38, 2.95), (x - pitch * 0.38, 2.95)])
    cut = [_extrude_profile(f'{name}_in', [(-L / 2 + 0.25, 1.25), (L / 2 - 0.25, 1.25), (L / 2 - 0.25, 3.15), (-L / 2 + 0.25, 3.15)], W - 0.14, CUT)]
    cut += [_extrude_profile(f'{name}_w{i}', w, W + 0.6, CUT) for i, w in enumerate(wins)]
    _bevel([body], 0.03, 2, cut)
    for c in cut: c.hide_render = True; c.hide_viewport = True
    for s in (-1, 1):
        _side_poly(R, 'cream', [(-L / 2 + 0.02, 2.05), (L / 2 - 0.02, 2.05), (L / 2 - 0.02, 3.2), (-L / 2 + 0.02, 3.2)], CR, s, W, TB, 0.003)   # two-tone upper panel
        for i, w in enumerate(wins):
            _side_poly(R, f'glass{i}', w, GLc, s, W, TB, 0.002); _frame(R, w, s, W, TB, M('teak', '#7a4a26', rough=0.5), 0.06, 0.012)
            R.box((pitch * 0.76, 0.05, 0.04), ((w[0][0] + w[1][0]) / 2, s * (_hw(2.55, W, TB) + 0.006), 2.55), M('teak', '#7a4a26', rough=0.5))   # droplight bar
        for z in (1.25, 2.05, 3.15): _strip(R, (-L / 2 + 0.1, z), (L / 2 - 0.1, z), s * (_hw(z, W, TB) + 0.016), BR, 0.035)                # brass beading
        for xd in (-L / 2 + 0.85, L / 2 - 0.85):                                                                                       # end doors
            _frame(R, [(xd - 0.38, 1.2), (xd + 0.38, 1.2), (xd + 0.38, 3.0), (xd - 0.38, 3.0)], s, W, TB, BK, 0.03, 0.012)
            _side_poly(R, 'dglass', [(xd - 0.26, 2.3), (xd + 0.26, 2.3), (xd + 0.26, 2.9), (xd - 0.26, 2.9)], GLc, s, W, TB, 0.016)
            R.box((0.05, 0.05, 0.22), (xd + 0.28, s * (_hw(2.0, W, TB) + 0.03), 2.0), BR)                                               # handle
        R.box((0.6, 0.03, 0.22), (0, s * (_hw(1.6, W, TB) + 0.01), 1.6), BR); t = sbl.text(f'{name}_no{s}', '89', (0, s * (_hw(1.6, W, TB) + 0.03), 1.6), size=0.16, color='#2a1a0a', rot=(math.pi / 2, 0, 0 if s < 0 else math.pi)); t.parent = R.root
    rf = R.cyl(1.55, L + 0.1, (0, 0, 2.95), GR, 'x', seg=48); rf.scale = (0.42, 0.88, 1)   # local x is world z after the 'x' axis turn                                               # arched roof
    for x in [-L / 2 + 1.5 + k * (L - 3) / 5 for k in range(6)]: R.cyl(0.14, 0.16, (x, 0, 3.66), BK, 'z', seg=16); R.sph((0.16, 0.16, 0.06), (x, 0, 3.75), BK)   # torpedo vents
    R.box((L - 0.4, 2.3, 0.22), (0, 0, 0.95), BK, bevel=0.02)                                                                          # underframe
    for s in (-0.9, 0.9): R.cyl(0.025, L - 4.4, (0, s, 0.62), M('steel', '#8a8d92', rough=0.35, metal=1.0), 'x', seg=8)               # truss rods
    for x in (-1.2, 1.2): R.box((0.5, 1.6, 0.3), (x, 0, 0.7), BK)                                                                     # battery boxes
    for bx in (-L / 2 + 2.2, L / 2 - 2.2):                                                                                            # bogies
        R.box((2.6, 2.1, 0.18), (bx, 0, 0.72), BK, bevel=0.02)
        for s in (-1, 1):
            R.box((2.7, 0.1, 0.3), (bx, s * 1.05, 0.55), BK, bevel=0.02)
            for dx in (-0.85, 0.85):
                ra.wheel(R, 0.46, bx + dx, s * 1.2, 0.46, BK, s)
                R.box((0.24, 0.16, 0.26), (bx + dx, s * 1.36, 0.48), BK, bevel=0.02)                                                 # axlebox
            for k in range(3): R.cyl(0.07, 0.24, (bx - 0.25 + k * 0.25, s * 1.05, 0.83), M('spring', '#3a3a3c', rough=0.5, metal=0.6), 'z', seg=10)
    for xe in (-L / 2, L / 2):
        sg = 1 if xe > 0 else -1
        for s in (-0.85, 0.85): R.cyl(0.08, 0.45, (xe + sg * 0.2, s, 1.05), BK, 'x', seg=12); R.cyl(0.22, 0.06, (xe + sg * 0.45, s, 1.05), M('steel', '#8a8d92', rough=0.35, metal=1.0), 'x', seg=24)   # buffers
        R.box((0.3, 1.0, 2.0), (xe + sg * 0.12, 0, 2.2), M('gangway', '#2a2a2c', rough=0.9), bevel=0.05)                                 # gangway bellows
        R.box((0.3, 0.12, 0.12), (xe + sg * 0.3, 0, 1.05), BK)
    # interior: seat rows facing each other, warm lights
    SE = M('coachseat', '#2f5a3a', rough=0.95); LT = M('coachlamp', '#ffe2a8', emit='#ffe2a8', es=6.0)
    rnd = random.Random(seed)
    for i, w in enumerate(wins):
        x = (w[0][0] + w[1][0]) / 2
        for s in (-1, 1):
            R.box((0.5, 0.95, 0.12), (x, s * 0.62, 1.75), SE, bevel=0.03); R.box((0.12, 0.95, 0.7), (x - pitch * 0.42, s * 0.62, 2.1), SE, bevel=0.03)
            if passengers and rnd.random() < passengers:
                R.sph((0.17, 0.17, 0.19), (x, s * 0.75, 2.55), M('silhouette', '#f2ece0', rough=0.9)); R.box((0.28, 0.4, 0.5), (x, s * 0.75, 2.1), M('coat' + str(i % 3), ['#3a4a6a', '#6a3a2a', '#3a5a3a'][i % 3], rough=0.9), bevel=0.06)
        R.box((0.3, 0.2, 0.04), (x, 0, 3.12), LT)
    R.root['tier'] = 1; R.root['asset'] = 'carriage2'
    return R

# ------------------------------------------------------------------ loco motion
def loco_motion(R, dist, phase=(0.0, math.pi / 2)):
    """turn every wheel of a locomotive() rig by the distance travelled (rad = dist / radius) and drive the coupling, connecting and piston rods.
    Deterministic: the pose depends only on dist. phase: crank angle of the left (+y) and right (-y) side (quartered)."""
    if not hasattr(R, '_piv'):   # one pivot empty per wheel, parts re-parented once
        R._piv = []; bpy.context.view_layer.update(); rinv = R.root.matrix_world.inverted()   # fresh world matrices before re-parenting
        for (c, rad, parts) in R.wheels:
            e = bpy.data.objects.new(f'{R.name}_axle', None); sbl.link(e); e.parent = R.root; e.location = c
            for o in parts:
                mw = rinv @ o.matrix_world; o.parent = e; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Translation(-Vector(c)) @ mw
            R._piv.append((e, rad, c))
        R._rod0 = {k: (v[0].location.copy(), v[1].location.copy()) if isinstance(v, tuple) else v.location.copy() for k, v in R.rods.items()}
    for e, rad, c in R._piv:
        side = 1 if c[1] > 0 else -1; e.rotation_euler = (0, dist / rad + (phase[0] if side > 0 else phase[1]), 0)
    drv = max(R.wheels, key=lambda w: w[1]); rd, zd = drv[1], drv[0][2]   # driving wheels: radius and axle height
    rc, Lr, zc = 0.36 * rd, 2.25, 1.35   # crank radius (the pin boss in wheel()), connecting rod length, cylinder axis height
    for s in (1, -1):
        if s not in R.rods: continue
        th = dist / rd + (phase[0] if s > 0 else phase[1]); px, pz = rc * math.sin(th), rc * math.cos(th)
        cpl, con = R.rods[s]; b0, _ = R._rod0[s]
        cpl.location = (b0.x + px, b0.y, zd + pz)                                                          # coupling rod: pure translation with the pins
        pin = Vector((3.0 + px, b0.y, zd + pz)); xh = pin.x + math.sqrt(max(Lr * Lr - (zc - pin.z) ** 2, 0.01))
        con.location = ((pin.x + xh) / 2, b0.y, (pin.z + zc) / 2); con.rotation_euler = (0, -math.atan2(zc - pin.z, xh - pin.x), 0); con.scale.x = Lr / 2.4
        if ('piston', s) in R.rods: R.rods[('piston', s)].location.x = xh + 0.8

# ------------------------------------------------------------------ steam
def steam_material(name='steam_vol', density=2.2, color='#f4f2ee'):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); vol = N.new('ShaderNodeVolumePrincipled'); vol.inputs['Color'].default_value = sbl.hexlin(color)
    vol.inputs['Anisotropy'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.42; ramp.color_ramp.elements[1].position = 0.68; L.new(nz.outputs['Fac'], ramp.inputs[0])
    att = N.new('ShaderNodeAttribute'); att.attribute_type = 'OBJECT'; att.attribute_name = 'steam_density'
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(ramp.outputs[0], mul.inputs[0]); L.new(att.outputs['Fac'], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = density; L.new(mul.outputs[0], mul2.inputs[0])
    L.new(mul2.outputs[0], vol.inputs['Density']); L.new(vol.outputs[0], out.inputs['Volume'])
    return m

def steam_plume(name, origin, direction=(-1, 0, 0.35), length=14.0, n=14, r0=0.45, r1=2.6, seed=7, t=0.0, density=2.2):
    """chimney steam: n soft volume puffs along a rising, drifting path; each puff grows (r0 -> r1) and thins with age.
    t (seconds) advances the puffs along the path (looping), so an animated plume is a pure function of t: same t, same image."""
    rnd = random.Random(seed); d = Vector(direction).normalized(); mat = steam_material(density=density); objs = []
    root = bpy.data.objects.new(name, None); sbl.link(root); root.location = origin
    for i in range(n):
        u = ((i + rnd.random() * 0.5) / n + t * 0.35) % 1.0                                                  # age 0..1 along the plume
        p = d * (u * length) + Vector((0, rnd.uniform(-0.3, 0.3) * u * length * 0.15, u * u * length * 0.18))
        r = r0 + (r1 - r0) * (u ** 0.7)
        o = sbl.sphere(f'{name}_p{i}', r=(r * rnd.uniform(1.0, 1.4), r * rnd.uniform(0.8, 1.1), r * rnd.uniform(0.7, 0.95)), loc=p, mat=mat, seg=16, rings=10)
        o.parent = root; o['steam_density'] = (1 - u) ** 1.5; o.visible_shadow = True; objs.append(o)
    root['tier'] = 2; return root

# ------------------------------------------------------------------ crossing animation
def crossing_anim(xing, f_start, f_down, flash_period=15):
    """barrier arms lower from up (f_start) to down (f_down) with ease-in-out; signal lamps flash in alternation from f_start (keyframed emission)"""
    for R in xing:
        if not hasattr(R, 'side'): continue
        for f, k in ((f_start, 0.0), (f_down, 1.0)):
            R.root.rotation_euler = ((1 - k) * math.pi / 2, 0, R.side * math.pi / 2); R.root.keyframe_insert('rotation_euler', frame=f)
    m = bpy.data.materials.get('ra_siglamp')
    if m:
        es = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for f in range(f_start, f_down + 4 * flash_period, flash_period):
            es.default_value = 6.0 if ((f - f_start) // flash_period) % 2 == 0 else 0.6; es.keyframe_insert('default_value', frame=f)
