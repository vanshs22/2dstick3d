"""Showcase: steam loco + carriage passing a level crossing with a car waiting, autumn hills, depth/haze. Args: --out dir --res WxH --samples N --frame F --shot name
Shots: hero (3/4 loco), side (profile tracking), cross (car POV at crossing), wide (landscape)."""
import sys, os, argparse, math, bpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools')); sys.path.insert(0, os.path.dirname(__file__))
import sbl, rail_assets as ra, world_real as wr
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/rc'); ap.add_argument('--res', default='960x540'); ap.add_argument('--samples', type=int, default=32)
ap.add_argument('--frame', type=int, default=1); ap.add_argument('--shots', default='hero,side,cross,wide'); ap.add_argument('--preset', default='autumn')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
W, H = map(int, a.res.split('x')); os.makedirs(a.out, exist_ok=True)
sc = sbl.reset(fps=30, frames=120, res=(W, H)); sbl.render_settings(sc, samples=a.samples, gpu=False, motion_blur=False)
world = wr.build(sc, a.preset)
tr = ra.track(260); asphalt = ra.M('asphalt', '#3a3a3e', rough=0.9)
road = sbl.box('road', size=(7, 60, 0.04), loc=(0, 0, 0.3), mat=asphalt); [sbl.box(f'dash{i}', size=(0.18, 2.4, 0.05), loc=(0, -26 + i * 4.2, 0.33), mat=ra.M('paint', '#e8e4d0', rough=0.6)) for i in range(13)]
for s in (-1, 1):   # crossing boards + red/white barrier arms + posts
    ra.Rig('xing').box((0.2, 0.2, 3.0), (5.0 * s, -4.5 * s, 1.8), ra.M('post', '#d8d8d8', rough=0.5))
    sbl.box(f'arm{s}', size=(0.1, 5.0, 0.14), loc=(2.6 * s, -4.5 * s, 2.7), mat=ra.M('armred', '#c01818', rough=0.5))
L = ra.locomotive(); C = ra.carriage(); C2 = ra.carriage('carriage2')
def train_at(x):
    L.root.location = (x, 0, 0.38); C.root.location = (x - 15.2, 0, 0.38); C2.root.location = (x - 27.2, 0, 0.38)
train_at(-3 + (a.frame - 1) * 0.35)
car = ra.car(); car.root.location = (3.2, -10, 0.3); car.root.rotation_euler = (0, 0, math.pi / 2)
smk = wr.smoke(sc, (L.root.location.x + 5.4, 0, 4.9)); wr.wind(world['trees'][0].root.children[:0] or [t.root for t in world['trees']], 0.02)
SH = {'hero': ((14, -17, 3.4), (0, 0, 2.6), 45), 'side': ((-4, -26, 2.8), (-4, 0, 2.6), 50), 'cross': ((6.4, -16, 1.5), (0, 0, 2.0), 35), 'wide': ((-60, -75, 14), (0, 0, 4), 28)}
for nm in a.shots.split(','):
    loc, tgt, fl = SH[nm]; cam = sbl.make_camera('cam', loc, tgt, focal=fl, fstop=5.6, sc=sc); cam.data.clip_end = 2500; sc.camera = cam
    wr.depth_rig(sc, cam, Vector(tgt), fstop=5.6 if nm != 'wide' else 16)
    sc.frame_set(a.frame); sc.render.filepath = f'{a.out}/{nm}.png'; bpy.ops.render.render(write_still=True); print('shot', nm)
