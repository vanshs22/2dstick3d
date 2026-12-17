"""Test 1 (asset previews): each round-3 hero asset alone under the warm_autumn theme, plus the seated-cast fit check for the story car.
usage: python3 hero_preview.py --out <dir> [--only car,interior,carriage,loco,steam,crossing] [--res 480] [--samples 24]
Writes <out>/<view>.png, <out>/hero_sheet.jpg and <out>/fit.json (car_fit problems per seated pose; empty = fits)."""
import sys, os, argparse, math, json, time, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools'), HERE]
import sbl, world_v2 as wv, rail_assets as ra, hero_assets as ha, kit_cast as kc
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default='car,interior,carriage,loco,steam,crossing')
ap.add_argument('--res', type=int, default=480); ap.add_argument('--samples', type=int, default=24)
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]); os.makedirs(a.out, exist_ok=True)
ONLY = a.only.split(','); shots = []; fit = {}

def stage(res=(a.res, a.res)):
    sc = sbl.reset(fps=30, frames=1, res=res); sbl.render_settings(sc, samples=a.samples, gpu=False, motion_blur=False)
    P = wv.PALETTE['autumn']; T = wv.THEMES['warm_autumn']; wv.light(sc, P, T); wv.grade(sc, P, T)
    sbl.box('ground', size=(200, 200, 0.1), loc=(0, 0, -0.05), mat=sbl.principled('grd', '#5d7a32', rough=0.95))
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.9; cam = bpy.data.objects.new('cam', cd); sbl.link(cam); sc.camera = cam
    return sc, cam

def shoot(sc, cam, name, loc, tgt, lens=35, fstop=None):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    if fstop: wv.depth(cam, tgt, fstop)
    else: cam.data.dof.use_dof = False
    t = time.time(); sc.render.filepath = os.path.join(a.out, name + '.png'); bpy.ops.render.render(write_still=True); shots.append(name)
    print(f'HERO {name} {time.time() - t:.0f}s', flush=True)

if 'car' in ONLY:
    sc, cam = stage(); c = ha.car3()
    shoot(sc, cam, 'car_front34', (5.2, -4.6, 1.6), (0, 0, 0.9), 35); shoot(sc, cam, 'car_rear34', (-5.4, 4.2, 2.0), (0, 0, 0.9), 35)
    shoot(sc, cam, 'car_side', (0, -7.5, 1.1), (0, 0, 0.95), 35)
if 'interior' in ONLY:
    sc, cam = stage(); c = ha.car3(); cast = kc.Cast(os.path.join(HERE, '..', 'film_spec', 'wrong_way_cast')); S = ha.CAR_CAST_SCALE
    for nm, seat, key in (('dad', 'driver', 'dad|sit_chair|worried|front|1|0.0'), ('maya', 'passenger', 'maya|sit_chair|neutral|front|1|0.0')):
        x, y, z = ha.CAR3_SEATS[seat]; camp = Vector((1.05, 0.0, 1.45))   # camera on the dashboard looking back at them: the cards face it
        bill = math.atan2(camp.x - x, -(camp.y - y)); cast.build(nm, cast.index[key], Vector((x, y, z - kc.SEAT_TOP * S)), bill, S)
    bpy.context.view_layer.update(); fit['front_seats'] = ha.car_fit((0, 0, 0), 0.0, {k: v[1:] for k, v in cast.live.items()})
    shoot(sc, cam, 'int_dash_pov', (0.70, -0.05, 1.50), (-0.4, 0.0, 1.15), 18)            # from the dashboard back to both faces (ref car 015/017)
    shoot(sc, cam, 'int_window', (0.0, -3.4, 1.45), (0.0, 0.2, 1.25), 28)                 # exterior through the side glass
    shoot(sc, cam, 'int_windscreen', (4.6, -0.6, 1.55), (0.0, 0.0, 1.25), 35, 4.0)        # through the windscreen, head-on
if 'carriage' in ONLY:
    sc, cam = stage(); ha.carriage2(passengers=0.6)
    shoot(sc, cam, 'carriage_34', (10, -9, 2.6), (0, 0, 1.8), 30); shoot(sc, cam, 'carriage_bogie', (5.2, -3.2, 0.7), (3.8, 0, 0.6), 30)
if 'loco' in ONLY:
    sc, cam = stage(); L = ra.locomotive(); ra.loco_details(L)
    for i, d in enumerate((0.0, 0.8, 1.6)):
        ha.loco_motion(L, d); shoot(sc, cam, f'loco_rods_{i}', (1.6, -7.5, 1.15), (1.8, 0, 1.0), 26)
if 'steam' in ONLY:
    sc, cam = stage(); L = ra.locomotive(); ra.loco_details(L); ha.steam_plume('steam', (5.4, 0, 5.0), length=16)
    sc.cycles.volume_step_rate = 4.0; shoot(sc, cam, 'steam', (8, -16, 4), (-1, 0, 5), 30)
if 'crossing' in ONLY:
    sc, cam = stage(); ra.track(60); sbl.box('road', size=(7.0, 30, 0.1), loc=(0, 0, 0.345), mat=ra.M('asphalt', '#3d3d41', rough=0.9)); x = ra.crossing(ens_side=-1)
    ha.crossing_anim(x, 1, 30); sc.frame_set(16); shoot(sc, cam, 'crossing_half', (9, -11, 3.2), (0, 0, 1.2), 28)
json.dump(fit, open(os.path.join(a.out, 'fit.json'), 'w'), indent=1); print('FIT', json.dumps(fit))
from PIL import Image, ImageDraw
ims = [(n, Image.open(os.path.join(a.out, n + '.png')).convert('RGB')) for n in shots if os.path.exists(os.path.join(a.out, n + '.png'))]
if ims:
    t = 300; cols = 4; S = Image.new('RGB', (cols * t, ((len(ims) + cols - 1) // cols) * (t + 18)), 'white'); d = ImageDraw.Draw(S)
    for i, (n, im) in enumerate(ims): S.paste(im.resize((t, t)), ((i % cols) * t, (i // cols) * (t + 18))); d.text(((i % cols) * t + 4, (i // cols) * (t + 18) + t + 2), n, fill='black')
    S.save(os.path.join(a.out, 'hero_sheet.jpg'), quality=88)
