"""asset_sheet: render every assets_lib kind (or --only a,b) on a neutral stage, one labelled cell each, plus asset_check numbers -> sheet + JSON.
   python scenes/asset_sheet.py --out out_dir [--only house,tree_oak] [--res 360x300]"""
import sys, os, json, math, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import bpy, sbl, materials_lib as ml, assets_lib as al, lighting_rigs as lr
import forest_lib  # noqa: registers the organic species + understory kinds in the CATALOGUE
import period_assets; period_assets.register()   # era families
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); ap.add_argument('--res', default='360x300'); ap.add_argument('--samples', type=int, default=16)
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]); os.makedirs(a.out, exist_ok=True)
W, H = map(int, a.res.split('x')); kinds = a.only.split(',') if a.only else list(al.CATALOGUE); rep = {}
for k in kinds:
    sc = sbl.reset(res=(W, H)); ml.reset(); sbl.render_settings(sc, samples=a.samples, motion_blur=False)
    g = sbl.plane('ground', size=(80, 80), loc=(0, 0, -0.001), mat=ml.get('concrete', '#8a8a86', region='stage', variation=0.1, wear=0.0, bump=0.05))
    root = al.build(k); sc.view_layers[0].update(); lo, hi = al.bounds(root); c = (lo + hi) / 2; r = max((hi - lo).length, 0.6)
    cam_loc = (c.x + r * 0.75, c.y - r * 1.05, c.z + r * 0.3); lr.apply(sc, 'bright_day', subject=tuple(c), cam=cam_loc)
    cam = sbl.make_camera('c', cam_loc, tuple(c), focal=40, fstop=16); sc.camera = cam; sc.render.filepath = os.path.join(a.out, k + '.png'); bpy.ops.render.render(write_still=True)
    rep[k] = al.check(root, expect=al.CATALOGUE[k][1]); print(k, rep[k])
json.dump(rep, open(os.path.join(a.out, 'asset_check.json'), 'w'), indent=1)
