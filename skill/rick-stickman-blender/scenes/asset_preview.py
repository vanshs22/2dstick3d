"""Asset review renders (ASSET_PRODUCTION_GUIDE: no asset is approved from a script run, only from these images).
Cycles studio: soft key, fill, rim, neutral floor. Views: front, side, three-quarter, detail (closer 3/4 on a named sub-part), fitted with the vendored el4cteo camera_frame.
usage: python3 asset_preview.py --asset car|loco|carriage|crossing|dad|girl --out DIR [--res 640] [--samples 32]"""
import sys, os, argparse, math, bpy
H = os.path.dirname(__file__); sys.path[:0] = [os.path.join(H, '..', 'tools'), os.path.join(H, '..', 'vendor', 'el4cteo'), H]
import sbl, rail_assets as ra, camera_frame
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument('--asset'); ap.add_argument('--out'); ap.add_argument('--res', type=int, default=640); ap.add_argument('--samples', type=int, default=32)
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]); os.makedirs(a.out, exist_ok=True)
sc = sbl.reset(fps=30, frames=1, res=(a.res, a.res)); sbl.render_settings(sc, samples=a.samples, motion_blur=False)
w = bpy.data.worlds.new('studio'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.66, 0.72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'
def area(name, loc, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color; o = bpy.data.objects.new(name, l); sbl.link(o); o.location = loc
    o.rotation_euler = (__import__('mathutils').Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
import importlib; import character_rig as cr
if a.asset == 'car': R = ra.car2(); detail = (1.6, -1.2, 0.8)
elif a.asset == 'loco': R = ra.loco_details(ra.locomotive()); detail = (4.0, -1.3, 1.4)
elif a.asset == 'carriage': R = ra.carriage(); detail = (-3.5, -1.3, 1.4)
elif a.asset == 'crossing': R = None; ra.crossing(); ra.track(30); detail = (4.4, -4.2, 2.4)
else: R = None; act = cr.make(a.asset); act.pose_frame(1, (0, 0, 0), expr='happy'); detail = (0, 0, act.height() - act.s.hr[2])
bpy.context.view_layer.update()
subj = [o for o in sc.objects if o.type in ('MESH', 'FONT') and not o.hide_render]
lo = [min((o.matrix_world @ __import__('mathutils').Vector(c))[i] for o in subj for c in o.bound_box) for i in range(3)]
hi = [max((o.matrix_world @ __import__('mathutils').Vector(c))[i] for o in subj for c in o.bound_box) for i in range(3)]
size = max(hi[i] - lo[i] for i in range(3)); ctr = [(lo[i] + hi[i]) / 2 for i in range(3)]
sbl.plane('floor', size=(size * 8, size * 8), loc=(ctr[0], ctr[1], lo[2] - 0.001), mat=sbl.principled('floor', '#9a9d9f', rough=0.8))
area('key', (ctr[0] + size, ctr[1] - size * 1.2, hi[2] + size), 900 * size * size / 16, size * 0.8, (1, 0.96, 0.9))
area('fill', (ctr[0] - size * 1.3, ctr[1] - size * 0.6, hi[2] + size * 0.3), 250 * size * size / 16, size * 1.2, (0.9, 0.95, 1))
area('rim', (ctr[0] - size * 0.4, ctr[1] + size * 1.4, hi[2] + size * 0.8), 500 * size * size / 16, size * 0.6)
names = [o.name for o in subj]; shots = []
for nm, az, el in (('front', 90, 5), ('side', 0, 5), ('three_quarter', 35, 14)) if a.asset in ('car', 'loco', 'carriage', 'crossing') else (('front', 0, 5), ('side', 90, 5), ('three_quarter', 35, 10)):
    r = camera_frame.run(objects=names, create='CAM_' + nm, activate=True, lens=50, azimuth=az, elevation=el, safe=(0.06, 0.06, 0.94, 0.94))
    sc.camera.data.clip_end = 1000; sc.render.filepath = f'{a.out}/{a.asset}_{nm}.png'; bpy.ops.render.render(write_still=True); shots.append((nm, sc.render.filepath))
dk = 0.25 if R or a.asset == 'crossing' else 0.6
cam = sbl.make_camera('CAM_detail', (detail[0] + size * dk, detail[1] - size * dk * 1.4, detail[2] + size * 0.08), detail, focal=50, fstop=4, sc=sc); sc.camera = cam
sc.render.filepath = f'{a.out}/{a.asset}_detail.png'; bpy.ops.render.render(write_still=True); shots.append(('detail', sc.render.filepath))
S = Image.new('RGB', (a.res * 2, a.res * 2 + 40), 'white'); d = ImageDraw.Draw(S)
for i, (nm, p) in enumerate(shots): S.paste(Image.open(p).convert('RGB'), ((i % 2) * a.res, (i // 2) * a.res + 40)); d.text(((i % 2) * a.res + 8, (i // 2) * a.res + 44), nm, fill='white')
d.text((8, 12), f'asset review: {a.asset}  (Cycles {a.samples} spp, studio key/fill/rim)', fill='black'); S.save(f'{a.out}/{a.asset}_review.jpg', quality=90); print('sheet', f'{a.out}/{a.asset}_review.jpg')
