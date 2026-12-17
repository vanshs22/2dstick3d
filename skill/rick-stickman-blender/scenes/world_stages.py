"""Stage check renders for world_v2 (the BLENDER_BUILD_GUIDE images): builds the crossing location up to stage N and renders it from test cameras.
usage: python3 world_stages.py --out <dir> [--stages 1,2,3,4,5] [--res 360x640] [--samples 16] [--cams wide,mid,low] [--dens 1.0]
Writes <out>/stage<N>_<cam>.png and prints the build and render time per stage."""
import sys, os, argparse, time, math, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools')]
import sbl, rail_assets as ra, world_v2 as wv
from mathutils import Vector

ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--stages', default='1,2,3,4,5'); ap.add_argument('--res', default='360x640')
ap.add_argument('--samples', type=int, default=16); ap.add_argument('--cams', default='wide,mid,low'); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--nocomp", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
W, H = map(int, a.res.split('x')); os.makedirs(a.out, exist_ok=True)
CAMS = {   # loc, target, lens, fstop, focus point
    'wide': ((14, 1.5, 9), (-40, -1, 0), 24, 16, (0, 0, 0)),          # storyboard shot_001
    'mid': ((-16.5, -15.2, 1.7), (4, -2, 1.0), 32, 5.6, (-10, -11, 1)),  # shot_016: along the line, trees behind
    'low': ((-42, -8, 1.7), (-130, 0, 3.0), 85, 8, (-130, 0, 3)),     # shot_008: long lens down the line, hills
}
for st in map(int, a.stages.split(',')):
    t0 = time.time(); sc = sbl.reset(fps=30, frames=1, res=(W, H)); sbl.render_settings(sc, samples=a.samples, gpu=False, motion_blur=False)
    wd = wv.build(sc, 'autumn', stage=st, dens=a.dens)
    ra.track(300); sbl.box('road', size=(7.0, 44, 0.1), loc=(0, 0, 0.345), mat=ra.M('asphalt', '#3d3d41', rough=0.9)); ra.crossing(ens_side=-1)
    car = ra.car2('car', cabin='open'); car.root.location = (0, 0.2, 0.395); car.root.rotation_euler = (0, 0, math.pi / 2)
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.9; cd.clip_end = 3000; cam = bpy.data.objects.new('cam', cd); sbl.link(cam); sc.camera = cam
    tb = time.time() - t0; sc.render.use_compositing = not a.nocomp
    for cn in a.cams.split(','):
        loc, tgt, lens, fs, fp = CAMS[cn]; cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
        if st >= 4: wv.depth(cam, fp, fs)
        else: cd.dof.use_dof = False
        t1 = time.time(); sc.render.filepath = os.path.join(a.out, f'stage{st}_{cn}.png'); bpy.ops.render.render(write_still=True)
        print(f'STAGE {st} {cn}: build {tb:.0f}s render {time.time() - t1:.0f}s', flush=True)
