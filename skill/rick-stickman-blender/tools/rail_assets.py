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
    R.cyl(rad * 0.72, 0.22, (x, y, z), BLACK(), axis='y', seg=40)   # dark disc behind the spokes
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
