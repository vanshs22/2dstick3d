"""period_assets: era-aware asset families built from real construction (frame, body, glass, wheels, mounts), registered in assets_lib.CATALOGUE with era tags.
   1900s: model_t_car horse_carriage gas_lamp period_shopfront cobble_road telegraph_pole milk_churn hand_cart sawtooth_factory chimney_stack boiler belt_machine assembly_line
          station_canopy semaphore_signal water_tower     1940s: bakelite_radio rounded_fridge enamel_cooker armchair_1940s sideboard rotary_phone pendant_lamp table_lamp_tungsten
   modern: modern_sedan traffic_light street_light_led glass_tower bus_stop bin_street neon_sign cafe_table
   Axes: vehicles face +X, origin on the ground at the centre. Era windows live in studio/period_db.ERA_KINDS (a kind used outside its window fails the era gate)."""
import bpy, bmesh, math, random
from mathutils import Vector
import sbl, materials_lib as ml, assets_lib as al
from rail_assets import Rig, wheel, M as _RM
_m = lambda kind, color=None, region='', **o: ml.get(kind, color, region=region, **o); _w = al._window; rad = math.radians


def _wheel_w(R, r, x, y, z, side, spokes=12, col='#c9a56a'):
    """wooden artillery wheel with steel tyre; axis y"""
    wood = _m('wood', col, 'spoke'); iron = _m('metal', '#2a2a2c', 'tyre'); n0 = len(R.parts)
    R.cyl(r, 0.07, (x, y, z), iron, axis='y', seg=40); R.cyl(r * 0.92, 0.1, (x, y, z), wood, axis='y', seg=40, r2=r * 0.92)
    R.cyl(r * 0.78, 0.12, (x, y, z), _m('wood', '#8a6a3a', 'inner'), axis='y', seg=40)
    for k in range(spokes):
        a = k * 2 * math.pi / spokes; R.box((0.045, 0.07, r * 0.72), (x + math.sin(a) * r * 0.42, y, z + math.cos(a) * r * 0.42), wood, rot=(0, a, 0))
    R.cyl(r * 0.16, 0.2, (x, y, z), _m('metal', '#3a3a3c', 'hub'), axis='y', seg=16); R.wheels.append(((x, y, z), r, R.parts[n0:]))


def model_t_car(name='model_t_car', color='#16181a', top=True, seed=1):
    """open touring car c.1910: ladder frame, upright body with two bench seats, tall flat windscreen, brass radiator and lamps, running boards, wooden wheels"""
    R = Rig(name); body = _m('painted_metal', color, 'body'); blk = _m('painted_metal', '#101112', 'fender'); brass = _m('metal', '#b8903a', 'brass', rough=0.3); lea = _m('leather', '#3a2a1e', 'seat')
    R.box((3.2, 1.0, 0.1), (0, 0, 0.5), _m('metal', '#1d1d20', 'frame')); R.box((0.06, 1.5, 0.06), (1.05, 0, 0.42), _m('metal', '#1d1d20', 'axle')); R.box((0.06, 1.5, 0.06), (-0.95, 0, 0.42), _m('metal', '#1d1d20', 'axle'))
    # hood: narrow, slightly tapered, louvred sides; cowl behind it; tall narrow brass radiator shell with cap and honeycomb core
    R.box((0.9, 0.56, 0.5), (0.98, 0, 0.98), body, bevel=0.05); R.box((0.5, 0.7, 0.42), (0.42, 0, 0.98), body, bevel=0.05)
    for sgn in (-1, 1):
        for k in range(7): R.box((0.025, 0.012, 0.22), (0.7 + k * 0.1, sgn * 0.285, 1.02), blk)
    R.box((0.1, 0.44, 0.66), (1.5, 0, 1.0), brass, bevel=0.035); R.box((0.02, 0.36, 0.56), (1.56, 0, 0.99), _m('metal', '#2a2420', 'core'))
    for k in range(8): R.box((0.012, 0.012, 0.54), (1.572, -0.16 + k * 0.046, 0.99), brass)
    for k in range(5): R.box((0.012, 0.34, 0.012), (1.572, 0, 0.78 + k * 0.1), brass)
    R.cyl(0.04, 0.05, (1.5, 0, 1.36), brass, axis='z', seg=14); R.cyl(0.018, 0.03, (1.5, 0, 1.4), brass, axis='z', seg=10)   # filler cap
    R.box((0.04, 0.2, 0.05), (1.57, 0, 0.58), brass)   # crank slot
    R.box((1.55, 1.04, 0.5), (-0.55, 0, 0.88), body, bevel=0.04); R.box((1.5, 0.98, 0.04), (-0.55, 0, 1.15), lea)  # passenger body, bench
    R.box((0.1, 0.9, 0.72), (-0.05, 0, 1.4), lea, rot=(0, rad(-8), 0)); R.box((0.1, 0.9, 0.6), (-1.15, 0, 1.4), lea, rot=(0, rad(-8), 0))   # seat backs
    R.box((0.04, 0.84, 0.5), (0.6, 0, 1.45), _m('glass', None, 'wind')); [R.box((0.04, 0.04, 0.55), (0.6, s * 0.43, 1.45), brass) for s in (-1, 1)]; R.box((0.05, 0.9, 0.04), (0.6, 0, 1.72), brass)
    for s in (-1, 1):
        R.box((2.4, 0.22, 0.04), (0.1, s * 0.66, 0.55), blk, bevel=0.01)   # running board
        for x in (1.05, -0.95): R.box((0.62, 0.26, 0.04), (x, s * 0.7, 0.8), blk, rot=(0, rad(18 if x > 0 else -18) * 0, 0), bevel=0.02); R.box((0.62, 0.04, 0.3), (x, s * 0.84, 0.66), blk, bevel=0.01)   # fenders
        R.cyl(0.095, 0.15, (1.5, s * 0.40, 1.28), brass, axis='x', seg=24); R.cyl(0.075, 0.02, (1.585, s * 0.40, 1.28), _m('glass', None, 'lens'), axis='x', seg=24); R.box((0.03, 0.03, 0.14), (1.45, s * 0.34, 1.14), blk)   # head lamp
        R.cyl(0.05, 0.1, (-1.55, s * 0.4, 1.0), brass, axis='x', seg=12)   # tail lamp
    for x, y in ((1.05, 1), (1.05, -1), (-0.95, 1), (-0.95, -1)): _wheel_w(R, 0.38, x, y * 0.82, 0.38, y)
    R.cyl(0.12, 0.03, (0.45, 0, 1.2), blk, axis='x', seg=24, r2=0.12); R.box((0.04, 0.04, 0.4), (0.55, 0, 1.0), blk, rot=(0, rad(35), 0))   # steering wheel + column
    R.cyl(0.02, 0.2, (1.78, 0, 0.55), _m('metal', '#8a8a8a', 'crank'), axis='x', seg=8)
    if top: R.box((1.4, 1.0, 0.05), (-0.65, 0, 1.95), _m('fabric', '#1c1a18', 'hood'), bevel=0.02); [R.box((0.04, 0.04, 0.8), (x, s * 0.48, 1.55), _m('metal', '#222222', 'bow')) for x in (-0.05, -1.25) for s in (-1, 1)]
    return R.root


def horse(R, x=0, y=0, col='#6a4326'):
    """one smooth body (env_assets.organic), legs with joints, mane, tail, harness. Faces +X"""
    from env_assets import organic, _bar
    c = _m('leather', col, 'horse', rough=0.65); dk = _m('fabric', '#1c140c', 'mane'); hn = _m('leather', '#2a1e16', 'harness'); B = [((0, 0, 1.15), (.62, .27, .30), 0), ((-.42, 0, 1.2), (.34, .28, .32), 0), ((.42, 0, 1.2), (.32, .25, .33), 0), ((.66, 0, 1.45), (.34, .14, .2), -52), ((.84, 0, 1.7), (.26, .11, .15), -58), ((1.02, 0, 1.83), (.24, .11, .13), 28), ((1.2, 0, 1.72), (.16, .085, .09), 34)]
    for dx, dy in ((.46, .13), (.5, -.13), (-.5, .13), (-.44, -.13)): B += [((dx, dy, .85), (.13, .1, .26), 0), ((dx + .02, dy, .52), (.065, .06, .24), 0), ((dx, dy, .22), (.05, .05, .2), 0)]
    o = organic('horse_body', B, c); R._add(o, (x, y, 0), (0, 0, 0))
    for dx, dy in ((.46, .13), (.5, -.13), (-.5, .13), (-.44, -.13)): R.cyl(.065, .1, (x + dx + .01, y + dy, .05), _m('rubber', '#1a1512', 'hoof'), axis='z', r2=.05, seg=14)
    for k in range(9): t = k / 8; R.sph((.07, .035, .1), (x + .56 + .36 * t, y, 1.62 + .36 * t), dk)
    for k in range(6): t = k / 5; R.sph((.07 - .02 * t, .06, .13), (x - .78 - .1 * math.sin(t * 2), y, 1.25 - .62 * t), dk)
    for s_ in (-1, 1): R.box((.05, .035, .13), (x + .97, y + s_ * .065, 2.0), c, rot=(0, rad(-10), 0), bevel=.015); R.sph(.022, (x + 1.08, y + s_ * .105, 1.86), _m('ceramic', '#120c08', 'eye', rough=.1))
    R.cyl(.31, .1, (x + .5, y, 1.3), hn, axis='x', r2=.29, seg=28).rotation_euler = (0, rad(68), 0); R.cyl(.3, .07, (x + .02, y, 1.16), hn, axis='x', seg=28)
    for s_ in (-1, 1): _bar(R, (x + .55, y + s_ * .3, 1.2), (x - .75, y + s_ * .33, 1.0), .018, hn)


def horse_carriage(name='horse_carriage', color='#2a3a2e', with_horse=True, seed=1):
    R = Rig(name); body = _m('painted_metal', color, 'body'); wood = _m('wood', '#6a4a2a', 'wood'); lea = _m('leather', '#2a1e16', 'seat')
    R.box((1.4, 0.95, 0.12), (0, 0, 0.62), wood); R.box((1.4, 0.05, 0.45), (0, 0.47, 0.88), body, bevel=0.02); R.box((1.4, 0.05, 0.45), (0, -0.47, 0.88), body, bevel=0.02); R.box((0.05, 0.95, 0.5), (-0.7, 0, 0.9), body)
    R.box((0.5, 0.9, 0.12), (0.2, 0, 1.0), lea); R.box((0.1, 0.9, 0.5), (-0.1, 0, 1.25), lea, rot=(0, rad(-6), 0)); R.box((0.5, 0.9, 0.12), (-0.45, 0, 1.0), lea); R.box((0.1, 0.9, 0.5), (-0.7, 0, 1.25), lea)
    for s in (-1, 1): R.box((0.03, 0.03, 0.9), (0.8, s * 0.4, 1.05), wood)
    R.box((1.6, 1.0, 0.04), (0.05, 0, 1.55), body, bevel=0.02); R.box((0.03, 0.9, 0.04), (0.4, 0, 1.6), wood)
    for s in (-1, 1): _wheel_w(R, 0.6, -0.55, s * 0.62, 0.6, s, spokes=16, col='#7a4a2a'); _wheel_w(R, 0.45, 0.65, s * 0.58, 0.45, s, spokes=14, col='#7a4a2a')
    for s in (-1, 1): R.box((1.8, 0.04, 0.05), (1.5, s * 0.34, 0.8), wood, rot=(0, rad(-4), 0))
    R.sph(0.07, (0.85, 0.55, 1.5), _m('metal', '#b8903a', 'brass')); R.sph(0.07, (0.85, -0.55, 1.5), _m('metal', '#b8903a', 'brass'))
    if with_horse: horse(R, 2.0, 0)
    return R.root


def gas_lamp(name='gas_lamp', h=3.6, lit=True):
    R = Rig(name); iron = _m('painted_metal', '#1f2a25', 'cast'); gl = _m('glass', '#ffe9b0', 'pane', alpha=0.5)
    R.cyl(0.17, 0.2, (0, 0, 0.1), iron, axis='z', r2=0.13, seg=12); R.cyl(0.12, 0.6, (0, 0, 0.5), iron, axis='z', r2=0.09, seg=12); R.cyl(0.14, 0.08, (0, 0, 0.82), iron, axis='z', seg=12)
    R.cyl(0.06, h - 1.0, (0, 0, 0.8 + (h - 1.0) / 2), iron, axis='z', r2=0.045, seg=10); R.box((0.5, 0.025, 0.03), (0, 0, h - 1.0), iron); [R.sph(0.04, (s * 0.25, 0, h - 1.0), iron) for s in (-1, 1)]   # ladder bar
    R.cyl(0.1, 0.1, (0, 0, h - 0.05), iron, axis='z', r2=0.16, seg=4)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): R.box((0.015 if dx else 0.26, 0.26 if dx else 0.015, 0.34), (dx * 0.13, dy * 0.13, h + 0.2), gl)
    for dx in (-1, 1):
        for dy in (-1, 1): R.box((0.025, 0.025, 0.36), (dx * 0.13, dy * 0.13, h + 0.2), iron)
    R.cyl(0.05, 0.2, (0, 0, h + 0.2), _m('plastic', '#fff2c0', 'mantle'), axis='z', seg=8); R.cyl(0.2, 0.06, (0, 0, h + 0.4), iron, axis='z', r2=0.04, seg=4); R.sph(0.03, (0, 0, h + 0.46), iron)
    return R.root


def period_shopfront(name='period_shopfront', w=6.5, d=9.0, floors=3, wall_col='#8a4a36', fascia='#1f3a2c', sign='G. HOLLOWAY  GROCER', seed=1, awning=None):
    """brick terrace shop c.1905: glazed front with stock behind the glass, optional striped awning, pilasters, gilt fascia, recessed door, tall sash windows with stone lintels, bracketed cornice, chimney stacks"""
    R = Rig(name); fh = 3.6; H = fh + 3.1 * (floors - 1); wm = _m('brick', wall_col, 'wall'); st = _m('stone', '#b8ad98', 'stone'); wd = _m('wood', '#e8dfc8', 'sash'); dk = _m('wood', fascia, 'fascia'); gl = _m('glass', None, 'glass'); yf = -d / 2
    from env_assets import _front, _awning
    R.box((w, d, H - fh), (0, 0, fh + (H - fh) / 2), wm); R.box((w, d - 1.3, fh), (0, 0.65, fh / 2), wm); [R.box((0.3, 1.4, fh), (s_ * (w / 2 - 0.15), yf + 0.65, fh / 2), wm) for s_ in (-1, 1)]; R.box((w + 0.12, d - 1.2, 0.35), (0, 0.6, 0.18), st, bevel=0.02)
    _front(R, w, yf, 2.95, dk, seed)
    if awning: _awning(R, w * 0.9, yf - 0.2, 3.0, awning)
    for x in (-w / 2 + 0.16, w / 2 - 0.16): R.box((0.3, 0.22, 3.4), (x, yf - 0.1, 1.85), st, bevel=0.02)   # pilasters
    R.box((w, 0.2, 0.6), (0, yf - 0.1, fh - 0.3), dk, bevel=0.02); R.box((w, 0.1, 0.08), (0, yf - 0.16, fh - 0.62), _m('metal', '#b8903a', 'gilt')); R.box((w, 0.1, 0.08), (0, yf - 0.16, fh - 0.0), _m('metal', '#b8903a', 'gilt'))
    t = sbl.text(f'{name}_sign', sign, (0, yf - 0.215, fh - 0.4), size=min(0.34, (w - 0.8) / max(6, len(sign)) * 1.35), color='#ecc65a', rot=(math.pi / 2, 0, 0)); R._add(t, tuple(t.location), tuple(t.rotation_euler))
    for fl in range(1, floors):
        z = fh + 3.1 * (fl - 1) + 1.5
        for wx in (-w * 0.28, w * 0.28):
            _w(R, wx, yf, z, 1.0, 1.7, wd, gl, -1); R.box((1.35, 0.14, 0.18), (wx, yf - 0.07, z + 1.0), st, bevel=0.01); R.box((1.3, 0.2, 0.08), (wx, yf - 0.12, z - 1.0), st)   # lintel, sill
        R.box((w + 0.06, 0.06, 0.1), (0, yf - 0.03, fh + 3.1 * (fl - 1)), st)
    R.box((w + 0.5, d + 0.4, 0.22), (0, 0, H + 0.11), st, bevel=0.02)
    for i in range(9): R.box((0.16, 0.22, 0.3), (-w / 2 + 0.3 + i * (w - 0.6) / 8, yf - 0.12, H - 0.15), st)   # cornice brackets
    R.box((w - 0.4, d - 0.5, 0.5), (0, 0, H + 0.45), _m('slate', '#4e5058', 'slate')); R.box((0.7, 0.7, 1.4), (-w / 3, 0.5, H + 1.0), wm); R.box((0.8, 0.8, 0.1), (-w / 3, 0.5, H + 1.7), st); R.box((0.7, 0.7, 1.2), (w / 3, 1.0, H + 0.9), wm)
    R.box((1.0, 0.04, 0.5), (w / 2 + 0.01, yf - 0.4, fh + 0.3), _m('painted_metal', '#2a2a2a', 'bracket'))   # hanging sign bracket
    return R.root


def cobble_road(name='cobble_road', L=60.0, W=7.0, seed=3, wet=False, **_):
    """granite setts (image texture with relief), gutter course, stone kerbs and flags; replaces the asphalt road for pre-1920 scenes"""
    R = Rig(name); mat = _m('cobble', '#7d776e', 'setts', **(dict(rough=0.3, spec=0.6) if wet else {}))
    R.box((L, W, 0.12), (0, 0, 0.005), mat)   # top at 0.065, same as the old modelled setts
    for s in (-1, 1): R.box((L, 0.34, 0.012), (0, s * (W / 2 - 0.17), 0.066), _m('cobble', '#5d574f', 'gutter', tsize=1.6))   # darker gutter course
    for s in (-1, 1): R.box((L, 0.22, 0.2), (0, s * (W / 2 + 0.11), 0.08), _m('stone', '#a29c90', 'kerb'), bevel=0.02); R.box((L, 0.5, 0.1), (0, s * (W / 2 + 0.55), 0.08), _m('paving', '#9a9488', 'flag'), bevel=0.01)
    return R.root


def telegraph_pole(name='telegraph_pole', h=7.0, seed=1):
    R = Rig(name); w = _m('wood', '#5a4630', 'pole'); R.cyl(0.11, h, (0, 0, h / 2), w, axis='z', r2=0.07, seg=10)
    for z, ln in ((h - 0.3, 1.6), (h - 0.85, 1.2)):
        R.box((0.08, ln, 0.09), (0, 0, z), w)
        for k in range(4): R.cyl(0.03, 0.09, (0.0, (-ln / 2 + 0.14 + k * (ln - 0.28) / 3), z + 0.09), _m('glass', '#5f8a7a', 'insulator'), axis='z', seg=8)
    R.box((0.04, 0.5, 0.04), (0.12, 0, h - 1.5), _m('metal', '#444444', 'brace'), rot=(0, rad(35), 0)); return R.root


def milk_churn(name='milk_churn', col='#a8aaa8'):
    R = Rig(name); m = _m('metal', col, 'tin', rough=0.4); R.cyl(0.2, 0.55, (0, 0, 0.4), m, axis='z', r2=0.2, seg=20); R.cyl(0.14, 0.2, (0, 0, 0.78), m, axis='z', r2=0.1, seg=20); R.cyl(0.19, 0.04, (0, 0, 0.62), m, axis='z', seg=20); R.cyl(0.12, 0.05, (0, 0, 0.92), m, axis='z', r2=0.13, seg=20)
    for s in (-1, 1): R.box((0.04, 0.06, 0.14), (s * 0.19, 0, 0.7), m)
    return R.root


def hand_cart(name='hand_cart', col='#5a3a22'):
    R = Rig(name); wd = _m('wood', col, 'bed'); R.box((1.3, 0.8, 0.08), (0, 0, 0.55), wd); [R.box((1.3, 0.05, 0.3), (0, s * 0.4, 0.73), wd) for s in (-1, 1)]; R.box((0.05, 0.8, 0.3), (-0.65, 0, 0.73), wd)
    for s in (-1, 1): _wheel_w(R, 0.5, 0.1, s * 0.5, 0.5, s, spokes=12, col='#7a5a30'); R.box((1.4, 0.05, 0.05), (1.05, s * 0.3, 0.5), wd, rot=(0, rad(8), 0))
    R.box((0.05, 0.7, 0.05), (1.7, 0, 0.45), wd); return R.root


def chimney_stack(name='chimney_stack', h=28.0, r=1.0, col='#8a4a36'):
    R = Rig(name); m = _m('brick', col, 'brick', scale=0.3); R.cyl(r, h, (0, 0, h / 2), m, axis='z', r2=r * 0.62, seg=24); R.cyl(r * 0.7, 0.8, (0, 0, h + 0.2), _m('stone', '#8a8478', 'cap'), axis='z', r2=r * 0.8, seg=24)
    for k in range(3): R.cyl(r * (0.95 - k * 0.12 * (h / 28)), 0.18, (0, 0, h * (0.3 + 0.28 * k)), _m('metal', '#2a2a2c', 'band'), axis='z', seg=24)
    R.box((r * 2.6, r * 2.6, 1.6), (0, 0, 0.8), m); return R.root


def sawtooth_factory(name='sawtooth_factory', w=34.0, d=18.0, bays=5, col='#8a4a36', seed=1):
    """brick mill c.1900-1930: tall arched-window walls, saw-tooth north-light roof, loading doors, steel-framed glazing, stack nearby"""
    R = Rig(name); h = 7.0; wm = _m('brick', col, 'wall'); st = _m('stone', '#b0a690', 'lintel'); gl = _m('glass', '#7fa0b0', 'glass', alpha=0.45); fr = _m('metal', '#1f2a24', 'sash'); sl = _m('stone', '#55585e', 'roof'); yf = -d / 2
    R.box((w, d, h), (0, 0, h / 2), wm); R.box((w + 0.3, d + 0.3, 0.5), (0, 0, 0.25), _m('concrete', '#8a8780', 'plinth'))
    n = int(w // 3.4)
    for i in range(n):
        x = -w / 2 + 1.7 + i * (w - 3.4) / (n - 1)
        for z in (1.9, 4.6):
            R.box((1.6, 0.1, 2.0), (x, yf - 0.02, z), gl); R.box((1.8, 0.14, 0.2), (x, yf - 0.05, z + 1.1), st); R.box((1.8, 0.18, 0.12), (x, yf - 0.08, z - 1.05), st)
            for dz in (0,): R.box((0.05, 0.12, 2.0), (x, yf - 0.06, z), fr); R.box((1.6, 0.12, 0.05), (x, yf - 0.06, z), fr)
        R.box((0.5, 0.22, h), (x - 1.7, yf - 0.1, h / 2), wm)   # pilaster
    R.box((3.0, 0.2, 3.6), (w / 2 - 4, yf - 0.1, 1.8), _m('wood', '#2a2a22', 'loading_door')); R.box((3.4, 0.24, 0.2), (w / 2 - 4, yf - 0.12, 3.7), st)
    bw = w / bays
    for b in range(bays):
        x0 = -w / 2 + b * bw; pts = [(x0, h), (x0 + bw, h), (x0 + bw, h + 2.6), (x0, h)]   # sloping roof panel + vertical glazed north face
        al._prism(R, f'saw{b}', [(x0, h), (x0 + bw, h), (x0 + bw, h + 2.6)], -d / 2 - 0.2, d / 2 + 0.2, sl)
        R.box((0.05, d, 2.5), (x0 + bw - 0.05, 0, h + 1.3), gl); R.box((0.08, d + 0.1, 0.08), (x0 + bw - 0.05, 0, h + 2.6), fr)
    R.box((w, 0.2, 0.3), (0, yf - 0.1, h - 0.15), st); return R.root


def boiler(name='boiler', L=4.2, r=0.95, col='#3a3d42'):
    """Lancashire-type boiler on brick seating: drum, manhole, dome, safety valve, gauge, stop-valve wheel, feed pipe, firing door"""
    R = Rig(name); bl = _m('mechanical', col, 'shell'); brass = _m('metal', '#b8903a', 'brass', rough=0.3); br = _m('brick', '#7a3a2a', 'seat')
    R.box((L, 1.7, 0.9), (0, 0, 0.45), br); R.cyl(r, L, (0, 0, 0.9 + r), bl, 'x', seg=40); [R.cyl(r * 1.03, 0.1, (x, 0, 0.9 + r), _m('metal', '#222428', 'strap'), 'x', seg=40) for x in (-L * 0.3, 0, L * 0.3)]
    R.cyl(0.32, 0.5, (0.4, 0, 0.9 + 2 * r + 0.15), bl, 'z', seg=20); R.cyl(0.07, 0.4, (-0.6, 0, 0.9 + 2 * r + 0.15), brass, 'z', seg=12); R.sph(0.09, (-0.6, 0, 0.9 + 2 * r + 0.4), brass)
    R.cyl(0.2, 0.06, (L / 2 + 0.03, 0, 0.9 + r), _m('metal', '#8a8a8e', 'door'), 'x', seg=24); R.box((0.45, 0.7, 0.5), (L / 2 + 0.2, 0, 1.0), _m('mechanical', '#2a2c30', 'firedoor'), bevel=0.03)
    R.cyl(0.12, 0.04, (L / 2 + 0.02, 0.5, 0.9 + r + 0.5), _m('glass', '#f2f2ee', 'gauge'), 'x', seg=24); R.cyl(0.14, 0.02, (L / 2 + 0.05, 0.5, 0.9 + r + 0.5), brass, 'x', seg=24)
    R.cyl(0.06, 2.4, (-L / 2 + 0.3, 0.7, 0.9 + 2 * r + 1.2), _m('metal', '#6a5a4a', 'pipe'), 'z', seg=10); R.cyl(0.14, 0.03, (-L / 2 + 0.3, 0.7, 0.9 + 2 * r + 0.8), brass, 'y', seg=16)
    return R.root


def belt_machine(name='belt_machine', col='#3c5a48'):
    """belt-driven drill press / lathe on a cast frame with flat leather belt up to the line shaft (visible pulleys)"""
    R = Rig(name); pt = _m('painted_metal', col, 'cast'); ir = _m('mechanical', '#44474c', 'iron'); lea = _m('leather', '#4a3320', 'belt')
    R.box((1.6, 0.6, 0.12), (0, 0, 0.9), pt, bevel=0.02); [R.box((0.4, 0.5, 0.9), (s * 0.6, 0, 0.45), pt, bevel=0.03) for s in (-1, 1)]; R.box((0.3, 0.3, 0.9), (-0.6, 0, 1.45), pt, bevel=0.03)
    R.cyl(0.09, 1.0, (0.1, 0, 1.5), ir, 'z', seg=16); R.cyl(0.26, 0.06, (0.1, 0, 2.05), ir, 'z', seg=24); R.cyl(0.18, 0.1, (0.1, 0, 1.4), ir, 'z', seg=20); R.cyl(0.2, 0.05, (0.1, 0, 0.98), ir, 'z', seg=20)
    R.cyl(0.04, 0.5, (0.1, 0, 0.78), ir, 'z', seg=8, r2=0.01); R.cyl(0.04, 0.5, (0.45, 0.05, 1.55), ir, 'y', seg=8)
    R.cyl(0.36, 0.12, (0.45, 0.0, 1.45), ir, 'y', seg=32); R.cyl(0.04, 0.2, (0.45, 0.0, 1.45), ir, 'y', seg=8)
    for s in (-1, 1): R.box((0.04, 0.1, 2.6), (0.45 + s * 0.3, -0.06, 2.9), lea, rot=(0, rad(s * -3), 0))   # belts to ceiling shaft
    R.cyl(0.05, 4.0, (0.45, 0.0, 4.4), ir, 'y', seg=10); R.cyl(0.32, 0.14, (0.45, -0.06, 4.4), ir, 'y', seg=28); return R.root


def _chassis(R, x, p, fr, wood):
    """one Model T chassis at completeness p (0 trestles+frame, 1 axles+springs, 2 engine+gearbox, 3 wheels, 4 radiator+steering, 5 fenders+body tub, 6 seats, screen, lamps = finished): C-channel rails with flange lips,
    cross members, transverse leaf springs, front/rear axles with diff housing, engine block + head + manifold, wooden wheels, brass radiator, steering column, running boards."""
    bl = _m('mechanical', '#2c2e32', 'engine', wear=0.5); brass = _m('metal', '#b8903a', 'brass', rough=0.3); sp = _m('metal', '#3a3c40', 'spring', rough=0.45); blk = _m('painted_metal', '#15171a', 'bodyblk', wear=0.2)
    for sy in (-1, 1):   # C-channel rails: web + two lips; kicked up over the axles
        R.box((2.6, 0.012, 0.14), (x, sy * 0.38, 0.6), fr, bevel=0.004); R.box((2.6, 0.06, 0.012), (x, sy * 0.38 - sy * 0.03, 0.67), fr); R.box((2.6, 0.06, 0.012), (x, sy * 0.38 - sy * 0.03, 0.53), fr)
    for dx in (-1.2, -0.45, 0.25, 0.75, 1.2): R.box((0.06, 0.8, 0.06), (x + dx, 0, 0.6), fr, bevel=0.004)
    if p <= 1: [R.box((0.5, 0.4, 0.25), (x + dx, 0, 0.35), wood, bevel=0.01) for dx in (-0.8, 0.8)]   # trestles: the chassis still on blocks
    if p >= 1:
        for dx in (-0.8, 0.85):
            R.cyl(0.03, 1.5, (x + dx, 0, 0.4), fr, 'y', seg=10)   # axle
            for sy in (-1, 1): R.box((0.06, 0.06, 0.08), (x + dx, sy * 0.38, 0.5), fr); R.box((0.36, 0.05, 0.02), (x + dx, sy * 0.38, 0.56 + (0.02 if dx > 0 else 0)), sp, bevel=0.004)   # leaf spring stacks
        R.sph((0.09, 0.09, 0.09), (x - 0.8, 0, 0.4), fr); R.cyl(0.02, 0.8, (x - 0.4, 0, 0.42), fr, 'x', seg=8)   # diff housing + propeller shaft
    if p >= 2: R.box((0.62, 0.46, 0.38), (x + 0.72, 0, 0.88), bl, bevel=0.03); R.box((0.5, 0.4, 0.07), (x + 0.72, 0, 1.1), bl, bevel=0.02); R.cyl(0.03, 0.55, (x + 0.72, 0.22, 0.98), fr, 'x', seg=8); R.box((0.5, 0.35, 0.18), (x + 0.2, 0, 0.78), bl, bevel=0.03)   # block, head, manifold, gearbox
    if p >= 3: [_wheel_w(R, 0.38, x + dx, s * 0.8, 0.38, s) for dx in (-0.8, 0.85) for s in (-1, 1)]
    if p >= 4: R.box((0.22, 0.52, 0.62), (x + 1.28, 0, 0.95), brass, bevel=0.03); R.cyl(0.02, 0.9, (x - 0.15, 0.2, 1.1), fr, 'z', seg=8); R.cyl(0.18, 0.02, (x - 0.15, 0.2, 1.58), blk, 'z', seg=20)   # radiator + steering column + wheel
    if p >= 5: R.box((1.3, 0.95, 0.5), (x - 0.4, 0, 1.0), blk, bevel=0.04); R.box((0.8, 0.5, 0.45), (x + 0.75, 0, 1.15), blk, bevel=0.05)
    for sy in ((-1, 1) if p >= 5 else ()): R.box((0.5, 0.2, 0.03), (x + 1.15, sy * 0.62, 0.75), blk, rot=(0, 0.2, 0.0)); R.box((2.0, 0.22, 0.03), (x - 0.1, sy * 0.62, 0.66), blk)   # fenders + running board
    if p >= 6: R.box((0.1, 0.9, 0.6), (x - 0.9, 0, 1.5), _m('leather', '#3a2a1e', 'seat'), rot=(0, rad(-8), 0)); R.box((0.04, 0.84, 0.5), (x + 0.35, 0, 1.5), _m('glass', None, 'wind')); [R.cyl(0.07, 0.05, (x + 1.25, sy * 0.4, 1.12), brass, 'x', seg=14) for sy in (-1, 1)]


def assembly_line(name='assembly_line', L=14.0, n=7, progress=(0, 1, 2, 3, 4, 5, 6), rails=True, seed=1, rope=True):
    """moving chassis line c.1913: floor rails, a hauling rope (or chain) with a winch drum at the far end, n chassis at increasing completeness (see _chassis), parts trolleys beside the line"""
    R = Rig(name); fr = _m('painted_metal', '#26282b', 'frame', wear=0.3); wood = _m('wood', '#8a6a3a', 'wood'); ch = _m('metal', '#6a6e74', 'chain'); rp = _m('fabric', '#a58a5c', 'rope', variation=0.3)
    if rails:
        R.box((L + 0.6, 1.5, 0.03), (0, 0, 0.015), _m('concrete', '#5f5c56', 'trench', scale=0.8)); [R.box((L, 0.06, 0.08), (0, s * 0.6, 0.07), _m('metal', '#44474c', 'rail')) for s in (-1, 1)]
        if rope:
            R.cyl(0.028, L + 1.5, (0, 0, 0.22), rp, 'x', seg=10)   # rope
            for k in range(int(L // 2)): R.box((0.08, 0.1, 0.1), (-L / 2 + 1 + k * 2.0, 0, 0.16), fr)   # rope guides
            R.cyl(0.32, 0.9, (L / 2 + 1.4, 0, 0.55), _m('wood', '#6a4a2a', 'drum'), 'y', seg=24); R.cyl(0.06, 1.3, (L / 2 + 1.4, 0, 0.55), fr, 'y', seg=10)   # winch drum
            for sy in (-1, 1): R.box((0.1, 0.1, 0.8), (L / 2 + 1.4, sy * 0.62, 0.4), fr)
            R.box((0.06, 0.06, 0.8), (L / 2 + 1.4, 0.75, 0.9), fr, rot=(rad(60), 0, 0))   # crank handle
        else: R.box((L, 0.05, 0.05), (0, 0, 0.14), ch)
    gap = L / n
    for i in range(n): _chassis(R, -L / 2 + gap * (i + 0.5), progress[i], fr, wood)
    return R.root


def station_canopy(name='station_canopy', L=24.0, W=5.5, h=4.6, seed=1):
    """platform with edge stones, cast-iron columns with bracket spandrels, glazed + slatted canopy, valance board"""
    from env_assets import tube
    R = Rig(name); ir = _m('painted_metal', '#2e3a34', 'iron'); wd = _m('wood', '#d8cdb0', 'valance'); gl = _m('glass', '#9ab6c0', 'glaze', alpha=0.4); pf = _m('stone', '#8f8a80', 'platform', scale=0.6)
    R.box((L, W, 0.9), (0, 0, 0.45), pf, bevel=0.02); R.box((L, 0.35, 0.08), (0, -W / 2 + 0.2, 0.92), _m('stone', '#cfc9bc', 'edge')); R.box((L, 0.06, 0.02), (0, -W / 2 + 0.55, 0.92), _m('paper', '#e8e2d0', 'whiteline'))
    n = int(L // 4) + 1
    for i in range(n):
        x = -L / 2 + 0.6 + i * (L - 1.2) / (n - 1); R.cyl(0.11, h, (x, 0.9, 0.9 + h / 2), ir, 'z', seg=12, r2=0.09); R.cyl(0.16, 0.3, (x, 0.9, 1.05), ir, 'z', seg=12); R.cyl(0.15, 0.2, (x, 0.9, h + 0.8), ir, 'z', seg=12, r2=0.2)
        R.box((0.07, W - 0.7, 0.1), (x, 0.3, h + 0.95), ir)   # the beam the roof lies on
        for s in (-1, 1):   # cast spandrels: a curved arm, a ring in the corner, both reaching from column to beam
            tube(R, [(x, 0.9 + s * (0.09 + 1.3 * (1 - math.cos(q))), h - 0.35 + 1.25 * math.sin(q)) for q in [i_ * math.pi / 16 for i_ in range(9)]], .035, ir); tube(R, [(x, 0.9 + s * (.42 + .2 * math.cos(q)), h + .66 + .2 * math.sin(q)) for q in [i_ * math.pi / 8 for i_ in range(17)]], .022, ir)
    R.box((L, W - 0.2, 0.08), (0, 0.3, h + 1.05), _m('wood', '#6a5a46', 'roofboard')); R.box((L, 2.2, 0.06), (0, 0.5, h + 1.15), gl, rot=(rad(-6), 0, 0)); R.box((L, 0.05, 0.45), (0, -W / 2 + 0.3, h + 0.85), wd)
    R.box((0.2, 3.0, 2.2), (L / 2 - 3, 1.7, 2.0), _m('brick', '#7a3a2a', 'wall'))  # waiting-room wall stub
    return R.root


def semaphore_signal(name='semaphore_signal', h=6.5, arm_deg=-35):
    R = Rig(name); wd = _m('painted_metal', '#d8d4c4', 'post'); R.cyl(0.07, h, (0, 0, h / 2), wd, 'z', seg=10, r2=0.05); R.box((0.5, 0.04, 0.4), (0, 0.06, h + 0.1), _m('painted_metal', '#202020', 'backplate'))
    arm = R.box((1.3, 0.04, 0.2), (0.65, -0.05, h + 0.1), _m('painted_metal', '#c4262a', 'arm'), rot=(0, rad(arm_deg), 0)); R.box((1.0, 0.045, 0.05), (0.7, -0.06, h + 0.1), _m('paper', '#f2f2ee', 'stripe'), rot=(0, rad(arm_deg), 0))
    R.cyl(0.12, 0.08, (-0.1, -0.1, h - 1.4), _m('glass', '#ff5a3a', 'lens'), 'y', seg=12); R.box((0.04, 0.04, 2.4), (0.0, 0.2, h / 2 + 1.0), _m('metal', '#555555', 'rod')); return R.root


def water_tower(name='water_tower', h=8.0, r=2.2):
    R = Rig(name); wd = _m('wood', '#5a4a38', 'stave'); R.cyl(r, 3.2, (0, 0, h + 1.6), wd, 'z', seg=32); [R.cyl(r * 1.02, 0.07, (0, 0, h + z), _m('metal', '#222222', 'hoop'), 'z', seg=32) for z in (0.4, 1.4, 2.4, 3.0)]
    R.cyl(r * 1.05, 0.6, (0, 0, h + 3.4), _m('painted_metal', '#4a4a4c', 'roof'), 'z', seg=32, r2=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1): R.cyl(0.12, h, (sx * r * 0.75, sy * r * 0.75, h / 2), _m('painted_metal', '#2e3a34', 'leg'), 'z', seg=10)
    R.cyl(0.18, 3.0, (r * 0.9, 0, h / 2 + 0.2), _m('mechanical', '#3a3d42', 'pipe'), 'z', seg=10); R.box((r * 2.3, 0.1, 0.1), (0, 0, h * 0.45), _m('metal', '#333333', 'brace'), rot=(0, rad(35), 0)); return R.root


# ---------------------------------------------------------------- 1940s interiors
def bakelite_radio(name='bakelite_radio', col='#4a2a1a'):
    R = Rig(name); bk = _m('plastic', col, 'bakelite', rough=0.3, spec=0.7); cl = _m('fabric', '#b09a6a', 'cloth')
    R.box((0.42, 0.2, 0.3), (0, 0, 0.15), bk, bevel=0.05); R.box((0.28, 0.01, 0.2), (-0.03, -0.105, 0.15), cl); R.box((0.08, 0.012, 0.16), (0.14, -0.105, 0.15), _m('glass', '#e8d9a8', 'dial', alpha=0.9))
    [R.cyl(0.025, 0.03, (0.14, -0.115, z), _m('plastic', '#d8c8a0', 'knob'), 'y', seg=14) for z in (0.07, 0.24)]; R.cyl(0.05, 0.012, (0.14, -0.109, 0.155), _m('metal', '#b8903a', 'brass'), 'y', seg=18); return R.root


def rounded_fridge(name='rounded_fridge', w=0.68, d=0.7, h=1.45, col='#e6e2d4'):
    R = Rig(name); en = _m('ceramic', col, 'enamel', rough=0.25); cr = _m('metal', '#c8c8c8', 'chrome', rough=0.15)
    R.box((w, d, h), (0, 0, h / 2), en, bevel=0.09); R.box((w - 0.04, 0.02, h * 0.62), (0, -d / 2 - 0.005, h * 0.66), en); R.box((w - 0.04, 0.02, h * 0.3), (0, -d / 2 - 0.005, h * 0.17), en)
    R.box((0.03, 0.04, 0.22), (-w / 2 + 0.07, -d / 2 - 0.04, h * 0.66), cr, bevel=0.01); R.box((w * 0.4, 0.03, 0.05), (0.0, -d / 2 - 0.02, h - 0.1), cr, bevel=0.01)
    R.box((w * 0.8, d * 0.9, 0.08), (0, 0, 0.04), _m('metal', '#555555', 'base')); R.cyl(0.18, 0.15, (0, 0.05, h + 0.07), _m('metal', '#b8b8b8', 'compressor'), 'z', seg=20); return R.root


def enamel_cooker(name='enamel_cooker', w=0.75, d=0.65, h=0.92, col='#cfd8c8'):
    R = Rig(name); en = _m('ceramic', col, 'enamel', rough=0.2); bk = _m('painted_metal', '#1a1a1c', 'iron'); cr = _m('metal', '#c8c8c8', 'chrome', rough=0.15)
    R.box((w, d, h - 0.15), (0, 0, 0.1 + (h - 0.15) / 2), en, bevel=0.03); [R.box((0.05, 0.05, 0.1), (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), 0.05), bk) for sx in (-1, 1) for sy in (-1, 1)]
    R.box((w + 0.02, d + 0.02, 0.05), (0, 0, h - 0.05), bk, bevel=0.01); [R.cyl(0.1, 0.02, (sx * 0.18, sy * 0.15, h - 0.015), bk, 'z', seg=20) for sx in (-1, 1) for sy in (-1, 1)]
    R.box((w * 0.8, 0.02, 0.4), (0, -d / 2 - 0.005, 0.5), _m('glass', '#2a2a2a', 'oven'), bevel=0.01); R.cyl(0.015, w * 0.7, (0, -d / 2 - 0.05, 0.76), cr, 'x', seg=8)
    [R.cyl(0.025, 0.03, (x, -d / 2 - 0.02, h - 0.12), _m('plastic', '#222222', 'knob'), 'y', seg=12) for x in (-0.25, -0.08, 0.08, 0.25)]; R.box((w, 0.06, 0.2), (0, d / 2 - 0.03, h + 0.05), en, bevel=0.01); return R.root


def armchair_1940s(name='armchair_1940s', col='#6a3a2a'):
    R = Rig(name); f = _m('fabric', col, 'moquette'); wd = _m('wood', '#4a2e1c', 'leg')
    R.box((0.8, 0.8, 0.28), (0, 0, 0.36), f, bevel=0.06); R.box((0.8, 0.18, 0.55), (0, 0.32, 0.7), f, rot=(rad(-8), 0, 0), bevel=0.06); [R.box((0.16, 0.8, 0.3), (s * 0.4, 0, 0.62), f, bevel=0.05) for s in (-1, 1)]
    [R.cyl(0.035, 0.2, (sx * 0.34, sy * 0.34, 0.1), wd, 'z', r2=0.025, seg=8) for sx in (-1, 1) for sy in (-1, 1)]; R.box((0.4, 0.05, 0.28), (0, 0.4, 0.86), _m('fabric', '#d8c8a8', 'antimacassar')); return R.root


def sideboard(name='sideboard', w=1.5, d=0.45, h=0.85):
    R = Rig(name); wd = _m('wood', '#6a4226', 'walnut', rough=0.4); R.box((w, d, h - 0.15), (0, 0, 0.15 + (h - 0.15) / 2), wd, bevel=0.012); R.box((w + 0.04, d + 0.04, 0.04), (0, 0, h + 0.02), _m('wood', '#7a5230', 'top'), bevel=0.01)
    [R.box((0.04, 0.04, 0.16), (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), 0.08), wd) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(3): R.box((w / 3 - 0.04, 0.01, h - 0.3), (-w / 3 + i * w / 3, -d / 2 - 0.005, 0.15 + (h - 0.15) / 2), _m('wood', '#74482a', 'door')); R.cyl(0.015, 0.02, (-w / 3 + i * w / 3 + 0.12, -d / 2 - 0.02, 0.5), _m('metal', '#b8903a', 'knob'), 'y', seg=8)
    return R.root


def rotary_phone(name='rotary_phone', col='#1a1a1c'):
    R = Rig(name); bk = _m('plastic', col, 'bakelite', rough=0.3); R.box((0.2, 0.22, 0.07), (0, 0, 0.035), bk, bevel=0.03); R.cyl(0.07, 0.02, (0, -0.02, 0.085), _m('metal', '#c8c8c8', 'dial'), 'z', seg=24); R.cyl(0.045, 0.012, (0, -0.02, 0.1), _m('paper', '#f2f2ee', 'face'), 'z', seg=20)
    R.box((0.2, 0.05, 0.035), (0, 0.0, 0.13), bk, bevel=0.015); [R.cyl(0.03, 0.04, (s * 0.09, 0.0, 0.12), bk, 'z', seg=10) for s in (-1, 1)]; return R.root


def pendant_lamp(name='pendant_lamp', drop=0.7, col='#d8c9a0'):
    R = Rig(name); R.cyl(0.006, drop, (0, 0, -drop / 2), _m('fabric', '#1a1a1a', 'flex'), 'z', seg=6); R.cyl(0.14, 0.12, (0, 0, -drop - 0.05), _m('glass', col, 'shade', alpha=0.7), 'z', seg=24, r2=0.05); R.sph(0.05, (0, 0, -drop - 0.08), _m('plastic', '#fff2c0', 'bulb')); R.cyl(0.05, 0.03, (0, 0, 0.0), _m('plastic', '#e8e2d0', 'rose'), 'z', seg=16); return R.root


def table_lamp_tungsten(name='table_lamp_tungsten', h=0.42, col='#d8c9a0'):
    R = Rig(name); R.cyl(0.08, 0.03, (0, 0, 0.015), _m('ceramic', '#6a4a2a', 'base'), 'z', seg=20, r2=0.07); R.cyl(0.025, h * 0.6, (0, 0, h * 0.35), _m('ceramic', '#6a4a2a', 'stem'), 'z', seg=12); R.sph(0.05, (0, 0, h * 0.18), _m('ceramic', '#6a4a2a', 'belly'))
    R.cyl(0.14, h * 0.4, (0, 0, h * 0.8), _m('fabric', col, 'shade', alpha=0.85), 'z', seg=24, r2=0.08); R.sph(0.04, (0, 0, h * 0.78), _m('plastic', '#fff2c0', 'bulb')); return R.root


# ---------------------------------------------------------------- modern
def modern_sedan(name='modern_sedan', color='#c4262a', interior=True):
    """hero_assets.car3 (real body panels, cabin, lamps) turned to the catalogue convention: nose +X"""
    import hero_assets as ha
    r = ha.car3(name=name + '_body', color=color, interior=interior); r = getattr(r, 'root', r); top = bpy.data.objects.new(name, None); sbl.link(top); r.parent = top; return top


def traffic_light(name='traffic_light', h=5.2):
    R = Rig(name); m = _m('painted_metal', '#26282b', 'pole'); R.cyl(0.07, h, (0, 0, h / 2), m, 'z', seg=10); R.box((2.2, 0.08, 0.08), (1.1, 0, h - 0.3), m)
    R.box((0.3, 0.26, 0.9), (2.0, 0, h - 0.3), m, bevel=0.03); [R.cyl(0.09, 0.05, (2.0, -0.14, h - 0.3 + dz), _m('plastic', c, 'lamp'), 'y', seg=16) for dz, c in ((0.28, '#c4262a'), (0, '#6a5a1a'), (-0.28, '#1f6a3a'))]
    R.box((0.3, 0.26, 0.9), (0.2, 0, 2.6), m, bevel=0.03); [R.cyl(0.09, 0.05, (0.2, -0.14, 2.6 + dz), _m('plastic', c, 'lamp'), 'y', seg=16) for dz, c in ((0.28, '#2a1a1a'), (0, '#6a5a1a'), (-0.28, '#1f6a3a'))]; return R.root


def street_light_led(name='street_light_led', h=8.0):
    R = Rig(name); m = _m('painted_metal', '#6a6e72', 'pole'); R.cyl(0.1, h, (0, 0, h / 2), m, 'z', seg=12, r2=0.06); R.box((1.8, 0.07, 0.07), (0.85, 0, h - 0.1), m, rot=(0, rad(8), 0)); R.box((0.7, 0.28, 0.07), (1.7, 0, h + 0.12), _m('plastic', '#d8d8d4', 'housing'), bevel=0.02); R.box((0.62, 0.22, 0.02), (1.7, 0, h + 0.07), _m('plastic', '#f2f6ff', 'led')); return R.root


def glass_tower(name='glass_tower', w=18.0, d=14.0, floors=14, seed=1):
    """curtain-wall block: every pane is its own sheet, a hair out of true and one of four tints (that is what breaks the reflection up on a real tower), slim floor bands, fins, two-floor lobby, plant room, mast"""
    rnd = random.Random(seed); R = Rig(name); fh = 3.6; H = fh * floors; tone = rnd.choice((('#6f97b4', '#5f88a6', '#83a9c2', '#4c7490'), ('#7ea39f', '#6c938f', '#93b5b0', '#577d7a'), ('#8295ab', '#70849b', '#97a9bd', '#5b6f86')))
    gl = [_m('metal', c, f'curtain{i}', rough=0.08, metal=0.85) for i, c in enumerate(tone)]; band = _m('metal', '#3b434c', 'band', rough=0.4); fin = _m('metal', '#c3c9ce', 'fin', rough=0.3); core = _m('metal', '#39424b', 'core', rough=0.5)
    R.box((w - .3, d - .3, H), (0, 0, H / 2), core)
    for L, turn, off in ((w, 0, d / 2), (d, 1, w / 2)):   # front and back, then the two sides
        n = max(3, round(L / 1.8)); pw = L / n
        for s in (-1, 1):
            for f in range(2 if s < 0 or turn else 0, floors):
                for i in range(n):
                    q = R.box((pw - .05, .05, fh - .32) if not turn else (.05, pw - .05, fh - .32), (-L / 2 + (i + .5) * pw, s * off, (f + .5) * fh + .1) if not turn else (s * off, -L / 2 + (i + .5) * pw, (f + .5) * fh + .1), gl[min(3, int(rnd.random() ** 1.6 * 4))]); q.rotation_euler = (rnd.gauss(0, .006), rnd.gauss(0, .006), rnd.gauss(0, .006))
            for f in range(2, floors + 1): R.box((L + .1, .14, .26) if not turn else (.14, L + .1, .26), (0, s * off, f * fh) if not turn else (s * off, 0, f * fh), band)
            for i in range(0, n + 1, 2): R.box((.07, .34, H - 2 * fh + .3) if not turn else (.34, .07, H - 2 * fh + .3), (-L / 2 + i * pw, s * (off + .12), H / 2 + fh) if not turn else (s * (off + .12), -L / 2 + i * pw, H / 2 + fh), fin)
    R.box((w - 1.6, .06, 2 * fh - .5), (0, -d / 2 + .1, fh), _m('glass', '#2c4250', 'lobby', rough=.05)); [R.box((.5, .5, 2 * fh), (x, -d / 2 + .1, fh), fin) for x in (-w / 2 + .4, -w / 6, w / 6, w / 2 - .4)]
    R.box((w * .5, 3.0, .22), (0, -d / 2 - 1.4, 3.5), band); R.box((w * .6, d * .55, 3.0), (0, 0, H + 1.5), band); R.box((.16, .16, 7.0), (w * .16, 0, H + 6.5), fin); return R.root


def bus_stop(name='bus_stop', L=3.2):
    R = Rig(name); m = _m('metal', '#3a3d42', 'frame'); gl = _m('glass', '#a8c4d0', 'pane', alpha=0.35)
    [R.box((0.07, 0.07, 2.5), (x, 0.8, 1.25), m) for x in (-L / 2, L / 2)]; R.box((L + 0.3, 1.1, 0.08), (0, 0.35, 2.5), m, bevel=0.02); R.box((L, 0.03, 2.2), (0, 0.8, 1.2), gl); [R.box((0.03, 0.9, 2.2), (s * L / 2, 0.38, 1.2), gl) for s in (-1, 1)]
    R.box((1.8, 0.4, 0.06), (0, 0.55, 0.5), m); R.box((0.5, 0.05, 0.9), (L / 2 + 0.3, 0.3, 1.4), _m('plastic', '#f2f2ee', 'timetable')); return R.root


def bin_street(name='bin_street', col='#2e5a3a'):
    R = Rig(name); m = _m('painted_metal', col, 'bin'); R.cyl(0.24, 0.9, (0, 0, 0.45), m, 'z', seg=20, r2=0.2); R.cyl(0.25, 0.06, (0, 0, 0.93), _m('metal', '#444444', 'lid'), 'z', seg=20); R.box((0.16, 0.04, 0.08), (0, -0.22, 0.7), _m('plastic', '#111111', 'slot')); return R.root


def neon_sign(name='neon_sign', text='CAFE', col='#ff3a5a'):
    R = Rig(name); R.box((1.6, 0.08, 0.5), (0, 0, 0.25), _m('painted_metal', '#1a1a1c', 'board')); t = sbl.text(f'{name}_t', text, (0, -0.06, 0.18), size=0.28, color=col, rot=(math.pi / 2, 0, 0)); t.location.x -= len(text) * 0.1; R._add(t, tuple(t.location), tuple(t.rotation_euler)); return R.root


def cafe_table(name='cafe_table', col='#2a2a2c'):
    R = Rig(name); m = _m('metal', col, 'cafe'); R.cyl(0.32, 0.03, (0, 0, 0.74), _m('metal', '#d0d0d0', 'top'), 'z', seg=24); R.cyl(0.03, 0.72, (0, 0, 0.37), m, 'z', seg=10); R.cyl(0.22, 0.03, (0, 0, 0.015), m, 'z', seg=20); return R.root


def kahn_factory(name='kahn_factory', w=48.0, d=22.0, floors=4, seed=1):
    """reinforced-concrete frame factory c.1910 (Albert Kahn type, e.g. Highland Park): exposed piers + floor slabs, brick spandrels under near-continuous steel-sash glazing (dark reflective glass over a lit interior),
    stair/lift tower, parapet, roof sawtooth monitors, water tank on legs, loading dock with canopy and gates, painted name sign."""
    R = Rig(name); rnd = random.Random(seed); fh = 4.6; H = fh * floors; cc = _m('concrete', '#b2aea2', 'pier', variation=0.25, wear=0.3); sp = _m('brick', '#8a4a38', 'spandrel', scale=0.22, variation=0.35, wear=0.3)
    gl = _m('glass', '#4d6670', 'pane', alpha=0.55, rough=0.06); fr = _m('painted_metal', '#1d2a24', 'sash', rough=0.5); yf = -d / 2; inner = _m('plastic', '#5a5148', 'innerwall', variation=0.1, wear=0, bump=0)
    R.box((w, d, H), (0, 0, H / 2), inner); n = int(w // 4.5); pw = w / n
    for k in range(floors + 1): R.box((w + 0.3, 0.45, 0.6), (0, yf - 0.16, k * fh + 0.3), cc, bevel=0.02)    # floor slabs
    for i in range(n + 1): R.box((0.7, 0.5, H), (-w / 2 + i * pw, yf - 0.18, H / 2), cc, bevel=0.02)       # piers
    for f in range(floors):
        z0 = f * fh + 1.1; hh = fh - 1.7
        for i in range(n):
            x = -w / 2 + (i + 0.5) * pw; gw = pw - 0.8
            R.box((gw, 0.18, 0.55), (x, yf - 0.1, f * fh + 0.85), sp, bevel=0.01)   # brick spandrel panel under the glass
            R.box((gw, 0.05, hh), (x, yf - 0.02, z0 + hh / 2), gl)
            for q in range(1, 5): R.box((0.04, 0.08, hh), (x - gw / 2 + q * gw / 5, yf - 0.07, z0 + hh / 2), fr)
            for q in range(1, 6): R.box((gw, 0.08, 0.04), (x, yf - 0.07, z0 + q * hh / 6), fr)
            if rnd.random() < 0.35: R.box((gw * 0.5, 0.04, hh * 0.55), (x + gw * 0.15, yf - 0.1, z0 + hh * 0.55), _m('plastic', '#ffe3a0', 'lit', variation=0, wear=0, bump=0, rough=0.5), rot=(0, 0, 0))   # lit interior behind some panes
    R.box((w + 0.8, d + 0.8, 0.5), (0, 0, H + 0.25), cc); R.box((w + 0.6, 0.35, 1.0), (0, yf - 0.25, H + 0.95), cc, bevel=0.02)
    for i in range(3): R.box((w / 4, d * 0.34, 2.2), (-w / 3 + i * w / 3, d * 0.12, H + 1.35), cc, bevel=0.03); R.box((w / 4 - 0.4, 0.05, 1.6), (-w / 3 + i * w / 3, d * 0.12 + d * 0.17, H + 1.5), _m('glass', '#7a98a4', 'monitor', alpha=0.5))   # sawtooth monitors
    R.box((4.2, 4.2, H + 4.0), (-w / 2 + 3.0, yf + 3.0, (H + 4.0) / 2), cc, bevel=0.03); R.box((3.6, 0.05, H * 0.7), (-w / 2 + 3.0, yf + 0.88, H * 0.45), gl)   # stair tower
    for k in range(4): R.cyl(0.14, 3.0, (w / 3 + (k % 2) * 3.4 - 1.7, 3 + (k // 2) * 3.4 - 1.7, H + 1.5), _m('wood', '#5a4a38', 'leg'), 'z', seg=8)
    R.cyl(2.3, 3.4, (w / 3, 3, H + 4.5), _m('wood', '#5a4a38', 'tank', scale=0.2), 'z', seg=28); [R.cyl(2.35, 0.08, (w / 3, 3, H + 3.2 + z), _m('metal', '#222222', 'hoop'), 'z', seg=28) for z in (0.5, 1.7, 2.9)]; R.cyl(2.5, 0.5, (w / 3, 3, H + 6.4), _m('painted_metal', '#3a342c', 'lid'), 'z', r2=0.3, seg=28)
    R.box((w * 0.5, 4.0, 0.3), (w * 0.12, yf - 2.0, 4.4), _m('painted_metal', '#2a3a32', 'dockcanopy', rough=0.55), bevel=0.02); [R.cyl(0.1, 4.4, (w * 0.12 - w * 0.25 + k * w * 0.125, yf - 3.8, 2.2), _m('painted_metal', '#2a3a32', 'dockpost'), 'z', seg=10) for k in range(5)]   # loading dock canopy
    for k in range(4): R.box((3.2, 0.2, 3.2), (-w / 2 + 11 + k * 3.8, yf - 0.1, 1.6), _m('wood', '#2a2a22', 'gate', scale=0.3), bevel=0.01)   # dock doors
    R.box((w * 0.5, 1.2, 0.9), (w * 0.12, yf - 0.2, H + 0.95), _m('plastic', '#d9d3c0', 'signband', variation=0, wear=0.05, bump=0)); t = sbl.text(f'{name}_sign', 'FORD MOTOR COMPANY', (w * 0.12, yf - 0.62, H + 0.95), size=0.9, color='#1a1a1a', rot=(math.pi / 2, 0, 0)); R._add(t, tuple(t.location), tuple(t.rotation_euler)); return R.root


def flywheel_magneto(name='flywheel_magneto', r=0.2, col='#2a2a2e'):
    """flywheel magneto: cast disc with 16 radial coil/magnet segments, hub and a bolt ring (the part of the 1913 magneto-line experiment)"""
    R = Rig(name); m = _m('mechanical', col, 'cast'); cu = _m('metal', '#b0703a', 'coil', rough=0.35); R.cyl(r, 0.05, (0, 0, 0.025), m, 'z', seg=36); R.cyl(r * 0.28, 0.09, (0, 0, 0.045), _m('metal', '#8a8c90', 'hub'), 'z', seg=20)
    for k in range(16):
        a = k * 2 * math.pi / 16; R.box((r * 0.5, r * 0.15, 0.04), (math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, 0.065), cu, rot=(0, 0, a), bevel=0.004)
    for k in range(8): a = k * math.pi / 4 + 0.2; R.cyl(0.008, 0.02, (math.cos(a) * r * 0.9, math.sin(a) * r * 0.9, 0.06), _m('metal', '#8a8c90', 'bolt'), 'z', seg=8)
    return R.root


def factory_clock(name='factory_clock', r=0.5):
    """large wall clock for a works: brass-black bezel, white enamel dial, 12 numerals, minute ticks, black spade hands + slim second hand, wall bracket"""
    R = Rig(name); face = _m('ceramic', '#efeadb', 'dial'); bez = _m('metal', '#2a2a2a', 'bezel', rough=0.35)
    R.cyl(r, 0.06, (0, 0, 0), face, 'y', seg=48); R.cyl(r * 1.08, 0.05, (0, 0.02, 0), bez, 'y', seg=48); R.cyl(r * 0.96, 0.03, (0, -0.035, 0), face, 'y', seg=48)
    for k in range(60):
        a = k * math.pi / 30; big = k % 5 == 0; ln = r * (0.1 if big else 0.05); R.box((0.008 if not big else 0.016, 0.004, ln), (math.sin(a) * r * (0.86 - ln / 2 / r + 0.04), -0.052, math.cos(a) * r * (0.86 - ln / 2 / r + 0.04)), _m('plastic', '#151515', 'tick', variation=0, wear=0, bump=0), rot=(0, a, 0))
    for k in range(12):
        a = k * math.pi / 6; num = str(12 if k == 0 else k); t = sbl.text(f'{name}_n{k}', num, (math.sin(a) * r * 0.68, -0.056, math.cos(a) * r * 0.68), size=r * 0.17, color='#151515', rot=(math.pi / 2, 0, 0)); R._add(t, tuple(t.location), tuple(t.rotation_euler))
    R.box((0.03, 0.01, r * 0.5), (-r * 0.12, -0.06, r * 0.2), _m('plastic', '#111111', 'hand'), rot=(0, rad(35), 0)); R.box((0.02, 0.01, r * 0.72), (r * 0.2, -0.062, r * 0.1), _m('plastic', '#111111', 'hand'), rot=(0, rad(-70), 0)); R.box((0.008, 0.01, r * 0.8), (0.0, -0.064, -r * 0.2), _m('plastic', '#a01010', 'hand2'), rot=(0, rad(160), 0)); R.cyl(0.025, 0.02, (0, -0.066, 0), bez, 'y', seg=12)
    return R.root


def steam_loco(name='steam_loco', **k):
    import rail_assets as ra; return ra.locomotive(name).root
def carriage(name='carriage', L=10.5, **k):
    import rail_assets as ra; return ra.carriage(name, L).root


FAMILIES = {   # kind -> (builder, nominal (w,d,h) m, tags). 'era:' tags feed studio/catalogue.py
 'steam_loco': (steam_loco, (11, 2.8, 4.2), 'vehicle railway era:1900s transport'), 'carriage': (carriage, (10.5, 2.7, 3.4), 'vehicle railway era:1900s transport'),
 'factory_clock': (factory_clock, (1.1, 0.12, 1.1), 'interior industrial decor era:1900s'),
 'kahn_factory': (kahn_factory, (48, 22.6, 20), 'building industrial era:1910s'), 'flywheel_magneto': (flywheel_magneto, (0.4, 0.4, 0.1), 'machinery prop era:1910s'),
 'horse_carriage': (horse_carriage, (3.2, 1.3, 2.0), 'vehicle street era:1900s transport'), 'model_t_car': (model_t_car, (3.6, 1.7, 1.95), 'vehicle street road era:1900s transport'), 'gas_lamp': (gas_lamp, (0.5, 0.5, 4.1), 'street era:1900s lighting'),
 'period_shopfront': (period_shopfront, (6.5, 9, 11.5), 'building street shop era:1900s'), 'cobble_road': (cobble_road, (60, 8, 0.15), 'road terrain era:1900s'), 'telegraph_pole': (telegraph_pole, (1.6, 0.3, 7), 'street era:1900s'),
 'milk_churn': (milk_churn, (0.45, 0.45, 1.0), 'prop street farm era:1900s'), 'hand_cart': (hand_cart, (2.2, 1.3, 1.0), 'prop street era:1900s'), 'sawtooth_factory': (sawtooth_factory, (34, 18, 9.6), 'building industrial era:1900s'),
 'chimney_stack': (chimney_stack, (2.6, 2.6, 29), 'industrial era:1900s'), 'boiler': (boiler, (4.7, 1.7, 3.0), 'machinery industrial era:1900s'), 'belt_machine': (belt_machine, (1.6, 0.6, 2.2), 'machinery industrial era:1900s'),
 'assembly_line': (assembly_line, (14, 1.5, 1.7), 'machinery industrial vehicle era:1910s'), 'station_canopy': (station_canopy, (24, 5.5, 6.0), 'building railway era:1900s'), 'semaphore_signal': (semaphore_signal, (1.4, 0.2, 7), 'railway era:1900s'),
 'water_tower': (water_tower, (5, 5, 12), 'railway industrial era:1900s'), 'bakelite_radio': (bakelite_radio, (0.42, 0.2, 0.3), 'interior prop era:1940s'), 'rounded_fridge': (rounded_fridge, (0.68, 0.7, 1.6), 'interior kitchen era:1940s'),
 'enamel_cooker': (enamel_cooker, (0.75, 0.65, 1.1), 'interior kitchen era:1940s'), 'armchair_1940s': (armchair_1940s, (0.8, 0.8, 1.0), 'interior era:1940s'), 'sideboard': (sideboard, (1.5, 0.45, 0.9), 'interior era:1940s'),
 'rotary_phone': (rotary_phone, (0.2, 0.22, 0.14), 'interior prop era:1940s'), 'pendant_lamp': (pendant_lamp, (0.3, 0.3, 0.8), 'interior lighting'), 'table_lamp_tungsten': (table_lamp_tungsten, (0.3, 0.3, 0.45), 'interior lighting prop'),
 'modern_sedan': (modern_sedan, (4.4, 1.9, 1.7), 'vehicle road era:modern'), 'traffic_light': (traffic_light, (2.4, 0.3, 5.2), 'street era:modern'), 'street_light_led': (street_light_led, (2.2, 0.3, 8.2), 'street lighting era:modern'),
 'glass_tower': (glass_tower, (18, 14, 51), 'building city era:modern'), 'bus_stop': (bus_stop, (3.6, 1.2, 2.6), 'street era:modern'), 'bin_street': (bin_street, (0.5, 0.5, 0.95), 'street prop era:modern'),
 'neon_sign': (neon_sign, (1.6, 0.08, 0.5), 'street sign era:modern'), 'cafe_table': (cafe_table, (0.64, 0.64, 0.77), 'street prop era:modern'),
}
def register():
    for k, v in FAMILIES.items(): al.CATALOGUE[k] = v
    return list(FAMILIES)
