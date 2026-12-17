"""Hero vehicles and track for the real-world look: steam locomotive + tender, passenger carriage, hatchback car, railway track. Built from real-scale parts (metres,
length along +X, wheels on z=0), every part named, materials shared. `export_glb(root, path)` writes the same asset for the Remotion/three.js kit (one asset, two renderers)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import sbl
from sbl import hexlin

def M(name, color, rough=0.5, metal=0.0, spec=0.4, clear=0.0, emit=None, es=0.0):
    key = 'ra_' + name
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = sbl.principled(key, color, rough=rough, metal=metal, spec=spec, emit=emit, emit_strength=es)
    if clear:
        b = m.node_tree.nodes['Principled BSDF']
        for k in ('Coat Weight', 'Clearcoat'):
            if k in b.inputs: b.inputs[k].default_value = clear; break
    return m
PAINT = lambda n, c: M(n, c, rough=0.32, spec=0.5, clear=0.6)
BRASS = lambda: M('brass', '#c9a24a', rough=0.28, metal=1.0)
BLACK = lambda: M('blackmetal', '#1c1c1f', rough=0.5, metal=0.6)
GLASS = lambda: M('glass', '#10202c', rough=0.05, spec=0.9)

class Rig:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None); sbl.link(self.root); self.n = 0; self.name = name
    def _add(self, o, loc, rot):
        o.location = loc; o.rotation_euler = rot; o.parent = self.root; self.n += 1; o.name = f'{self.name}_{self.n:03d}'; return o
    def box(self, size, loc, mat, rot=(0, 0, 0), bevel=0.0): return self._add(sbl.box('b', size=size, mat=mat, bevel=bevel), loc, rot)
    def cyl(self, r, h, loc, mat, axis='x', r2=None, seg=32):
        rot = {'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0), 'z': (0, 0, 0)}[axis]; return self._add(sbl.cylinder('c', r=r, h=h, mat=mat, r2=r2, seg=seg), loc, rot)
    def sph(self, r, loc, mat):
        r = (r, r, r) if isinstance(r, (int, float)) else r
        return self._add(sbl.sphere('s', r=r, mat=mat), loc, (0, 0, 0))

def wheel(R, rad, x, y, z, paint, side):
    """spoked driving wheel: tyre, rim, 12 spokes, hub, counterweight (axis along y)"""
    R.cyl(rad, 0.16, (x, y, z), BLACK(), axis='y', seg=40); R.cyl(rad * 0.9, 0.2, (x, y, z), paint, axis='y', seg=40, r2=rad * 0.9)
    R.cyl(rad * 0.72, 0.05, (x, y - side * 0.07, z), BLACK(), axis='y', seg=40)   # dark disc behind the spokes
    for k in range(12):
        a = k * math.pi / 6; R.box((0.07, 0.1, rad * 0.8), (x + math.sin(a) * rad * 0.45, y + side * 0.02, z + math.cos(a) * rad * 0.45), paint, rot=(0, a, 0))
    R.cyl(rad * 0.22, 0.3, (x, y + side * 0.05, z), BRASS(), axis='y', seg=20)

def locomotive(name='steam_loco'):
    R = Rig(name); G = PAINT('loco_green', '#1f5a3a'); RED = PAINT('loco_red', '#a3231c'); BK = BLACK(); BR = BRASS(); CREAM = PAINT('cream', '#e8dcb8')
    R.box((9.0, 2.5, 0.35), (0.6, 0, 1.15), BK, bevel=0.03)                           # frame
    R.cyl(1.12, 6.2, (2.3, 0, 2.55), G, 'x', seg=48)                                     # boiler
    R.cyl(1.16, 1.2, (5.6, 0, 2.55), BK, 'x', seg=48)                                    # smokebox
    for x in (0.2, 1.7, 3.2, 4.6): R.cyl(1.145, 0.14, (x, 0, 2.55), BR, 'x', seg=48)   # brass bands
    R.cyl(0.55, 0.12, (6.25, 0, 2.55), BR, 'x', seg=32); R.cyl(0.5, 0.1, (6.3, 0, 2.55), BK, 'x', seg=32)   # smokebox door + ring
    R.cyl(0.34, 1.5, (5.4, 0, 4.1), BK, 'z', r2=0.55, seg=32); R.cyl(0.6, 0.12, (5.4, 0, 4.88), BR, 'z', seg=32)   # chimney + brass cap
    R.sph((0.62, 0.62, 0.5), (3.0, 0, 3.7), BR); R.cyl(0.62, 0.3, (3.0, 0, 3.55), BR, 'z', seg=24)   # brass dome
    R.sph((0.5, 0.5, 0.42), (1.0, 0, 3.7), G); R.cyl(0.07, 0.5, (1.9, 0, 3.85), BR, 'z', seg=12)       # steam dome + whistle
    for s in (-1, 1):
        R.box((2.5, 0.12, 0.35), (4.2, s * 1.19, 1.62), BK)
        R.cyl(0.34, 1.3, (4.6, s * 1.2, 1.35), BK, 'x', seg=24); R.cyl(0.09, 1.6, (5.0, s * 1.2, 1.35), BR, 'x', seg=12)   # steam cylinder + piston rod
    for s in (-1, 1):
        for x in (-0.2, 1.4, 3.0): wheel(R, 0.98, x, s * 1.3, 1.0, RED, s)
        R.box((3.4, 0.07, 0.12), (1.4, s * 1.43, 1.15), BR); R.box((2.4, 0.06, 0.1), (3.9, s * 1.43, 1.05), BR)   # coupling + connecting rods
        for x in (5.2, 6.0): wheel(R, 0.5, x, s * 1.2, 0.5, BK, s)   # leading bogie
        R.box((0.7, 0.14, 0.4), (3.2, s * 1.18, 1.9), BR)                                                   # nameplate
    # cab
    R.box((2.8, 2.6, 2.7), (-2.3, 0, 2.95), RED, bevel=0.04); R.box((3.2, 3.0, 0.16), (-2.3, 0, 4.4), BK, bevel=0.03)
    for s in (-1, 1): R.box((1.2, 0.06, 1.0), (-2.2, s * 1.31, 3.35), GLASS()); R.box((1.36, 0.08, 1.16), (-2.2, s * 1.30, 3.35), BR)
    R.box((2.6, 2.4, 2.4), (-2.3, 0, 3.0), M('cabin_in', '#6b4a2e', rough=0.8))   # warm cab interior behind the glass
    R.box((0.05, 1.6, 1.0), (-0.95, 0, 3.35), GLASS()); R.box((3.0, 2.7, 0.08), (-2.3, 0, 1.45), BK)
    # headlamp, buffer beam, cowcatcher
    R.sph((0.22, 0.22, 0.22), (6.45, 0, 3.0), M('lamp', '#fff2c0', emit='#fff2c0', es=12.0)); R.cyl(0.26, 0.12, (6.38, 0, 3.0), BR, 'x')
    R.box((0.25, 2.8, 0.38), (6.3, 0, 1.3), RED); R.box((1.0, 2.0, 0.1), (6.7, 0, 0.9), BK, rot=(0, 0.45, 0))
    for s in (-0.9, 0.9): R.cyl(0.14, 0.4, (6.55, s, 1.3), BK, 'x'); R.cyl(0.2, 0.06, (6.78, s, 1.3), BK, 'x')
    # tender
    R.box((4.4, 2.5, 0.35), (-6.6, 0, 1.15), BK, bevel=0.03); R.box((4.4, 2.5, 1.7), (-6.6, 0, 2.3), G, bevel=0.05); R.box((4.5, 2.6, 0.12), (-6.6, 0, 3.2), BK)
    R.sph((1.9, 1.0, 0.7), (-6.6, 0, 3.3), M('coal', '#141414', rough=0.9)); R.box((0.12, 1.4, 0.5), (-4.5, 0, 1.3), BK); R.box((1.2, 0.08, 0.5), (-6.6, 1.27, 2.4), BR)
    for s in (-1, 1):
        for x in (-5.3, -7.9): wheel(R, 0.6, x, s * 1.2, 0.6, BK, s)
        R.box((2.6, 0.06, 0.1), (-6.6, s * 1.35, 1.15), BR)
    return R

def carriage(name='carriage', L=10.5):
    R = Rig(name); RD = PAINT('car_maroon', '#6e1a1c'); CR = PAINT('car_cream', '#e6d6aa'); BK = BLACK(); BR = BRASS()
    R.box((L, 2.5, 0.3), (0, 0, 0.95), BK, bevel=0.02); R.box((L, 2.6, 1.2), (0, 0, 1.75), RD, bevel=0.05); R.box((L, 2.62, 1.0), (0, 0, 2.85), CR, bevel=0.05)
    R.box((L, 2.66, 0.1), (0, 0, 2.28), BR); R.box((L, 2.66, 0.08), (0, 0, 1.2), BR)
    R.cyl(1.3, L - 0.3, (0, 0, 3.15), RD, 'x', seg=40).scale = (0.34, 1, 1)                          # arched roof
    for i in range(7):
        x = -L / 2 + 1.0 + i * (L - 2.0) / 6
        for s in (-1, 1): R.box((0.95, 0.06, 0.8), (x, s * 1.32, 2.85), GLASS()); R.box((1.1, 0.07, 0.95), (x, s * 1.31, 2.85), BR)
    for s in (-1, 1):
        for x in (-L / 2 + 0.5, L / 2 - 0.5): R.box((0.8, 0.08, 1.9), (x, s * 1.32, 1.9), PAINT('door', '#4a1214')); R.box((0.05, 0.09, 0.3), (x + 0.25, s * 1.37, 1.9), BR)
    for xe in (-L / 2, L / 2):
        for s in (-0.85, 0.85): R.cyl(0.16, 0.5, (xe + (0.25 if xe < 0 else -0.25) * -1, s, 1.0), BK, 'x'); R.cyl(0.22, 0.06, (xe + (0.5 if xe > 0 else -0.5) * 1, s, 1.0), BK, 'x')
    for bx in (-L / 2 + 1.7, L / 2 - 1.7):
        for dx in (-0.9, 0.9):
            for s in (-1, 1): wheel(R, 0.45, bx + dx, s * 1.2, 0.45, BK, s)
        R.box((2.4, 2.4, 0.2), (bx, 0, 0.62), BK)
    for x in (-L / 4, L / 4): R.cyl(0.25, 0.3, (x, 0, 3.45), BK, 'z')
    return R

def car(name='hatchback', color='#2b5fa8'):
    R = Rig(name); P = PAINT('car_' + color[1:], color); BK = BLACK(); GL = GLASS(); RUB = M('rubber', '#0e0e10', rough=0.8)
    R.box((3.8, 1.7, 0.62), (0, 0, 0.62), P, bevel=0.14)                                                  # lower body
    R.box((2.1, 1.6, 0.58), (-0.35, 0, 1.12), P, bevel=0.16)                                              # cabin
    R.box((0.5, 1.6, 0.06), (-0.35, 0, 1.43), P)
    R.box((0.05, 1.5, 0.46), (0.72, 0, 1.12), GL, rot=(0, -0.5, 0)); R.box((0.05, 1.5, 0.44), (-1.45, 0, 1.12), GL, rot=(0, 0.55, 0))   # windscreen + rear glass
    for s in (-1, 1): R.box((1.7, 0.05, 0.4), (-0.35, s * 0.81, 1.12), GL)
    for s in (-1, 1):
        R.box((0.08, 0.28, 0.12), (1.92, s * 0.62, 0.78), M('hl', '#fff2c8', emit='#fff2c8', es=6.0)); R.box((0.08, 0.26, 0.12), (-1.92, s * 0.62, 0.8), M('tl', '#c01818', emit='#c01818', es=2.0))
        for x in (1.15, -1.15): R.cyl(0.3, 0.22, (x, s * 0.78, 0.3), RUB, 'y', seg=28); R.cyl(0.19, 0.24, (x, s * 0.78, 0.3), M('rim', '#b8bcc4', rough=0.25, metal=1.0), 'y', seg=16)
    R.box((0.12, 1.7, 0.2), (1.95, 0, 0.45), BK, bevel=0.03); R.box((0.12, 1.7, 0.2), (-1.95, 0, 0.45), BK, bevel=0.03); R.box((0.1, 0.5, 0.1), (1.98, 0, 0.7), BK)
    return R

def track(length=80.0, gauge=1.435, name='track'):
    """ballast bed + sleepers + two rails, one merged mesh each (cheap), centre line on y=0, running along x"""
    rnd = random.Random(4); out = {}
    bm = bmesh.new(); n = int(length / 0.6)
    for i in range(n):
        x = -length / 2 + i * 0.6; bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, rnd.uniform(-0.02, 0.02), 0.1)) @ Matrix.Diagonal((0.26, 2.5, 0.16, 1.0)))
    me = bpy.data.meshes.new(name + '_sleepers'); bm.to_mesh(me); bm.free(); sl = bpy.data.objects.new(name + '_sleepers', me); sbl.link(sl); sl.data.materials.append(M('sleeper', '#3a2a1e', rough=0.9))
    bed = sbl.box(name + '_ballast', size=(length, 3.8, 0.28), loc=(0, 0, 0.0), mat=M('ballast', '#8a8478', rough=1.0), bevel=0.06)
    nz = bed.modifiers.new('rough', 'DISPLACE'); tx = bpy.data.textures.new('bal', 'CLOUDS'); tx.noise_scale = 0.12; nz.texture = tx; nz.strength = 0.08
    sd = bed.modifiers.new('sub', 'SUBSURF'); sd.levels = 0
    rails = []
    for s in (-1, 1):
        r = sbl.box(f'{name}_rail{s}', size=(length, 0.07, 0.15), loc=(0, s * gauge / 2, 0.285), mat=M('rail', '#6c6560', rough=0.35, metal=0.9), bevel=0.01); rails.append(r)
        h = sbl.box(f'{name}_railhead{s}', size=(length, 0.1, 0.04), loc=(0, s * gauge / 2, 0.38), mat=M('railtop', '#a9a39c', rough=0.2, metal=1.0)); rails.append(h)
    return [bed, sl] + rails

def export_glb(rig, path):
    bpy.ops.object.select_all(action='DESELECT')
    objs = [o for o in rig.root.children_recursive] + [rig.root]
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = rig.root
    # bake the part modifiers (bevels) into the export
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_apply=True, export_yup=True)


# ---------------------------------------------------------------- v2 assets (vehicle-artist workflow: proportions first, separate body/glass/wheels/lights,
# bevel + weighted normals through the vendored el4cteo apply_stack; PBR start values from el4cteo pbr-values.md)
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(__file__), '..', 'vendor', 'el4cteo'))

def _bevel(objs, width, segments=3, cutters=None):
    import apply_stack
    apply_stack.run(objects=[o.name for o in objs], preset='midpoly', width=width, segments=segments, cutters=[c.name for c in cutters or []], solver='EXACT')

def _extrude_profile(name, prof, width, mat, tumble=None):
    """side profile [(x,z)...] extruded across y (centred). tumble=(z0, z1, k): half-width shrinks linearly to k between z0 and z1 (car greenhouse)"""
    bm = bmesh.new(); vs = [bm.verts.new((x, -width / 2, z)) for x, z in prof]; f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, width, 0), verts=[e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)])
    if tumble:
        z0, z1, k = tumble
        for v in bm.verts:
            t = min(1, max(0, (v.co.z - z0) / (z1 - z0))); v.co.y *= 1 - (1 - k) * t
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sbl.link(o); o.data.materials.append(mat); return o

CAR_W = 1.72; CAR_TUMBLE = (0.95, 1.45, 0.80)
def _car_hw(z):
    z0, z1, k = CAR_TUMBLE; t = min(1, max(0, (z - z0) / (z1 - z0))); return CAR_W / 2 * (1 - (1 - k) * t)

def car2(name='car', color='#2f62b0'):
    """3.9 m five-door hatchback: lofted body with tumblehome, cut wheel arches, glass set into the greenhouse, B-pillar, door seams and handles,
    head/tail lamps, grille, bumpers, mirrors, plate, 4 separate wheels (tyre, 5-spoke rim, hub)"""
    R = Rig(name); P = M('paint_' + color[1:], color, rough=0.35, spec=0.5, clear=1.0); TRIM = M('trim_black', '#1b1c1f', rough=0.55)
    GL = M('car_glass', '#16232e', rough=0.05, spec=0.9); CH = M('chrome', '#c4c7cc', rough=0.15, metal=1.0); TY = M('tyre', '#262626', rough=0.85)
    prof = [(-1.95, 0.30), (1.95, 0.30), (1.98, 0.60), (1.86, 0.80), (0.86, 0.93), (0.12, 1.43), (-1.32, 1.45), (-1.74, 1.31), (-1.93, 0.98), (-1.98, 0.60)]
    body = _extrude_profile(name + '_body', prof, CAR_W, P, CAR_TUMBLE); R._add(body, (0, 0, 0), (0, 0, 0))
    cut = [sbl.cylinder(f'{name}_arch{i}', r=0.39, h=2.4, loc=(x, 0, 0.31)) for i, x in enumerate((1.22, -1.24))]
    for c in cut: c.rotation_euler = (math.pi / 2, 0, 0)
    _bevel([body], 0.05, 4, cut)
    for c in cut: c.hide_render = True; c.hide_viewport = True
    def side_poly(pts, mat, s, off=0.008, nm='g'):
        vs = [(x, s * (_car_hw(z) + off), z) for x, z in pts]; return R._add(sbl.mesh_obj(f'{name}_{nm}', vs, [list(range(len(vs)))], mat=mat, smooth=False), (0, 0, 0), (0, 0, 0))
    for s in (-1, 1):
        side_poly([(0.76, 0.99), (0.14, 1.37), (-0.42, 1.385), (-0.42, 0.99)], GL, s, nm='glass_f')
        side_poly([(-0.52, 0.99), (-0.52, 1.385), (-1.28, 1.39), (-1.66, 1.27), (-1.78, 0.99)], GL, s, nm='glass_r')
        side_poly([(0.62, 0.36), (0.62, 0.95), (0.6, 0.95), (0.6, 0.36)], TRIM, s, 0.004, 'seam')          # door shut lines
        side_poly([(-0.46, 0.36), (-0.46, 0.95), (-0.48, 0.95), (-0.48, 0.36)], TRIM, s, 0.004, 'seam')
        side_poly([(-1.42, 0.40), (-1.42, 0.95), (-1.44, 0.95), (-1.44, 0.40)], TRIM, s, 0.004, 'seam')
        for hx in (0.38, -0.72): R.box((0.16, 0.03, 0.035), (hx, s * (_car_hw(0.86) + 0.012), 0.86), CH, bevel=0.01)       # handles
        R.box((0.2, 0.09, 0.13), (0.70, s * (_car_hw(1.0) + 0.1), 1.03), P, bevel=0.03); R.box((0.06, 0.09, 0.05), (0.76, s * (_car_hw(1.0) + 0.03), 1.0), TRIM)   # mirror + stalk
        R.box((0.02, 0.07, 0.10), (0.61, s * (_car_hw(1.0) + 0.145), 1.03), GL)
        R.box((1.5, 0.04, 0.09), (-0.02, s * (CAR_W / 2 + 0.004), 0.42), TRIM, bevel=0.01)                                    # side sill strip
        R.box((0.08, 0.32, 0.13), (1.955, s * 0.6, 0.71), M('hl', '#fff4d6', rough=0.1, emit='#fff4d6', es=2.0), bevel=0.02)  # headlamp
        R.box((0.08, 0.24, 0.16), (-1.955, s * 0.62, 0.84), M('tl', '#b3121a', rough=0.2, emit='#b3121a', es=0.6), bevel=0.02)  # tail lamp
    for xx, sg in ((1.0, 1), (-1.0, -1)):     # windscreen and hatch glass: quads on the slope, slightly proud of the body
        a, b = ((0.84, 0.95), (0.15, 1.41)) if sg > 0 else ((-1.34, 1.43), (-1.89, 1.0))
        vs = [(a[0], -_car_hw(a[1]) * 0.93, a[1] + 0.012), (a[0], _car_hw(a[1]) * 0.93, a[1] + 0.012), (b[0], _car_hw(b[1]) * 0.9, b[1] + 0.012), (b[0], -_car_hw(b[1]) * 0.9, b[1] + 0.012)]
        R._add(sbl.mesh_obj(f'{name}_screen{sg}', vs, [[0, 1, 2, 3]], mat=GL, smooth=False), (0, 0, 0), (0, 0, 0))
    R.box((0.06, 0.7, 0.14), (1.965, 0, 0.62), TRIM, bevel=0.02)                                                               # grille
    for xb in (1.99, -1.99): R.box((0.16, CAR_W + 0.02, 0.2), (xb, 0, 0.42), TRIM, bevel=0.06)                               # bumpers
    R.box((0.02, 0.5, 0.12), (2.075, 0, 0.42), M('plate', '#f2efe4', rough=0.4)); R.box((0.02, 0.5, 0.12), (-2.075, 0, 0.62), M('plate', '#f2efe4', rough=0.4))
    for x in (1.22, -1.24):
        for s in (-1, 1):
            t = R.cyl(0.31, 0.2, (x, s * 0.76, 0.31), TY, 'y', seg=40); _bevel([t], 0.05, 3)
            R.cyl(0.2, 0.21, (x, s * 0.765, 0.31), CH, 'y', seg=32)
            R.cyl(0.155, 0.215, (x, s * 0.767, 0.31), M('rimdark', '#3a3d42', rough=0.4, metal=0.8), 'y', seg=32)
            for k in range(5):
                a = k * 2 * math.pi / 5; R.box((0.04, 0.23, 0.15), (x + math.sin(a) * 0.08, s * 0.768, 0.31 + math.cos(a) * 0.08), CH, rot=(0, a, 0))
            R.cyl(0.04, 0.24, (x, s * 0.77, 0.31), CH, 'y', seg=16)
    return R

def loco_details(L):
    """add to a locomotive() rig: boiler handrails on stanchions, injector and feed pipes, sandboxes, lamp irons, couplings with chain, visible axles, cab steps, buffer heads"""
    BR = BRASS(); BK = BLACK(); ST = M('steel', '#8a8d92', rough=0.35, metal=1.0)
    for s in (-1, 1):
        L.cyl(0.03, 5.6, (2.5, s * 1.2, 3.05), BR, 'x', seg=10)                                   # handrail
        for x in (0.2, 1.6, 3.0, 4.4, 5.6): L.cyl(0.02, 0.18, (x, s * 1.13, 3.05), BR, 'y', seg=8)  # stanchions
        L.cyl(0.05, 3.6, (1.3, s * 1.17, 2.0), ST, 'x', seg=12)                                    # feed pipe along boiler
        L.cyl(0.045, 0.9, (-0.6, s * 1.2, 1.6), ST, 'z', seg=12)                                   # injector drop pipe
        L.box((0.5, 0.35, 0.45), (2.2, s * 1.05, 1.62), G2(), bevel=0.04)                           # sandbox on running plate
        L.box((0.35, 0.08, 0.25), (-1.1, s * 1.36, 0.95), BK); L.box((0.35, 0.08, 0.25), (-1.1, s * 1.36, 0.6), BK)   # cab steps
        L.cyl(0.24, 0.1, (6.92, s * 0.9, 1.3), ST, 'x', seg=24)                                    # buffer heads
        L.box((5.4, 0.06, 0.3), (2.6, s * 1.27, 1.52), BK)                                          # valance
    for x in (-0.2, 1.4, 3.0, 5.2, 6.0): L.cyl(0.09, 2.5, (x, 0, x in (5.2, 6.0) and 0.5 or 0.98), ST, 'y', seg=12)   # axles
    L.box((0.25, 0.25, 0.1), (6.4, 0, 3.6), BK); L.box((0.25, 0.25, 0.1), (6.4, 0.9, 1.7), BK)      # lamp irons
    L.box((0.4, 0.12, 0.12), (7.1, 0, 1.3), ST); L.cyl(0.05, 0.4, (7.3, 0, 1.25), ST, 'z', seg=8)   # coupling hook + link
    L.cyl(0.06, 0.5, (1.9, 0, 4.05), BR, 'z', seg=12); L.sph(0.09, (1.9, 0, 4.32), BR)              # whistle
    return L

def G2(): return M('loco_green2', '#24603f', rough=0.35, clear=0.6)

def crossing(name='crossing', road_w=7.0, track_y=0.0):
    """level crossing equipment for a road along y crossing the track along x at x=0: two barrier pedestals with motor housing, counterweight,
    striped arm with lamps, crossbuck + twin red flashing signal on each side, blue emergency sign with crossing ID, road markings"""
    out = []; WH = M('signwhite', '#f2f0ea', rough=0.5); RD = M('signred', '#c3161c', rough=0.45); BK = BLACK(); GR = M('galv', '#9aa0a6', rough=0.4, metal=0.8)
    for s in (-1, 1):
        R = Rig(f'{name}_side{s}'); R.root.location = (s * (road_w / 2 + 0.9), -s * 4.2 + track_y, 0); out.append(R)
        R.box((0.5, 0.5, 1.0), (0, 0, 0.5), GR, bevel=0.03); R.box((0.6, 0.7, 0.35), (0, 0, 1.15), M('housing', '#d7d2c4', rough=0.5), bevel=0.05)   # pedestal + motor housing
        R.cyl(0.08, 0.5, (0, 0, 1.15), BK, 'y', seg=16)
        arm = R.box((0.1, road_w * 0.95, 0.12), (-s * 0.0, s * road_w * 0.48, 1.15), WH, bevel=0.02)
        for k in range(7): R.box((0.105, 0.42, 0.125), (0, s * (0.5 + k * road_w * 0.95 / 7.2), 1.15), RD)
        for k in range(3): R.sph(0.06, (0, s * (1.4 + k * 1.9), 1.27), M('armlamp', '#ff3a2a', emit='#ff3a2a', es=4.0))
        R.box((0.3, 0.3, 0.3), (0, -s * 0.55, 1.15), BK)                                           # counterweight
        # signal post: crossbuck + twin red lamps on a black backboard + bell
        P = Rig(f'{name}_signal{s}'); P.root.location = (s * (road_w / 2 + 0.6), -s * 2.8 + track_y, 0); out.append(P)
        P.cyl(0.07, 3.6, (0, 0, 1.8), GR, 'z', seg=12)
        for a in (0.6, -0.6): P.box((0.03, 1.5, 0.22), (0.05 * -s, 0, 3.3), WH, rot=(a, 0, 0)); P.box((0.032, 1.5, 0.06), (0.05 * -s, 0, 3.3), RD, rot=(a, 0, 0))
        P.box((0.04, 1.2, 0.5), (-s * 0.06, 0, 2.5), BK, bevel=0.02)
        for ly in (-0.32, 0.32): P.cyl(0.14, 0.08, (-s * 0.1, ly, 2.5), M('siglamp', '#ff2414', emit='#ff2414', es=6.0), 'x', seg=24); P.cyl(0.18, 0.12, (-s * 0.12, ly, 2.62), BK, 'x', seg=24, r2=0.18)
        P.sph((0.12, 0.12, 0.08), (0, 0, 3.75), BK)
    E = Rig(f'{name}_ens'); E.root.location = (road_w / 2 + 1.6, 5.6 + track_y, 0); out.append(E)
    E.cyl(0.05, 2.2, (0, 0, 1.1), GR, 'z', seg=10); E.box((0.03, 0.9, 0.6), (-0.05, 0, 2.0), M('ensblue', '#1f4fa8', rough=0.4), bevel=0.01)
    sbl.text(f'{name}_ens_t1', 'EMERGENCY OR STALLED CAR?', (road_w / 2 + 1.6 - 0.07, 5.6 + track_y, 2.16), size=0.075, color='#ffffff', rot=(math.pi / 2, 0, -math.pi / 2))
    sbl.text(f'{name}_ens_t2', 'CALL 0800 555 0199', (road_w / 2 + 1.6 - 0.07, 5.6 + track_y, 2.0), size=0.09, color='#ffffff', rot=(math.pi / 2, 0, -math.pi / 2))
    sbl.text(f'{name}_ens_t3', 'CROSSING No 4417', (road_w / 2 + 1.6 - 0.07, 5.6 + track_y, 1.84), size=0.075, color='#ffffff', rot=(math.pi / 2, 0, -math.pi / 2))
    paint = M('roadpaint', '#ece6d2', rough=0.6)
    for s in (-1, 1):
        sbl.box(f'{name}_stop{s}', size=(road_w / 2 - 0.2, 0.3, 0.012), loc=(s * (road_w / 4), -s * 6.2 + track_y, 0.006), mat=paint)
        for k in range(2): sbl.box(f'{name}_x{s}{k}', size=(0.18, 2.6, 0.012), loc=(-s * road_w / 4, -s * 10 + track_y, 0.006), mat=paint).rotation_euler = (0, 0, 0.5 * (1 if k else -1))
    return out
