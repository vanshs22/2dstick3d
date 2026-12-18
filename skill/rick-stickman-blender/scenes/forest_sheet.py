"""forest_sheet: species x LOD and understory/floor assets on a neutral stage -> one PNG per cell (use scenes/sheet.py to tile).
   python scenes/forest_sheet.py --out /tmp/fsheet [--res 300x420] [--samples 12]"""
import sys, os, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import bpy, sbl, materials_lib as ml, assets_lib as al, lighting_rigs as lr, forest_lib as fl
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--res', default='300x420'); ap.add_argument('--samples', type=int, default=12)
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]); os.makedirs(a.out, exist_ok=True); W, H = map(int, a.res.split('x'))
CELLS = [(f'oak_{l}', lambda l=l: fl.tree('oak', seed=3, lod=l)) for l in ('hi', 'mid', 'lo', 'far')] + [('maple_autumn', lambda: fl.tree('maple', seed=2, autumn=.9)), ('birch_mature', lambda: fl.tree('birch', seed=4, mature=True)),
    ('shrub', lambda: fl.shrub(r=.8, seed=2)), ('sapling', lambda: fl.sapling(seed=2)), ('grass_tall', lambda: fl.grass_clump(h=.5, blades=18)), ('litter_maple', lambda: fl.leaf_litter(species='maple', n=18, seed=2)),
    ('moss', lambda: fl.moss(r=.3)), ('mushroom', lambda: fl.mushroom(seed=2)), ('rock', lambda: fl.rock(r=.5)), ('log', lambda: fl.log()), ('twig', lambda: fl.twig()), ('root', lambda: fl.root())]
for name, mk in CELLS:
    sc = sbl.reset(res=(W, H)); ml.reset(); sbl.render_settings(sc, samples=a.samples, motion_blur=False)
    sbl.plane('ground', size=(80, 80), loc=(0, 0, -0.001), mat=ml.get('soil', '#6a5a44', region='stage', variation=0.3, wear=0.1, bump=0.2)); root = mk(); sc.view_layers[0].update(); lo, hi = al.bounds(root); c = (lo + hi) / 2; r = max((hi - lo).length, 0.6)
    cam_loc = (c.x + r * 0.75, c.y - r * 1.05, c.z + r * 0.3); lr.apply(sc, 'forest_bright', subject=tuple(c), cam=cam_loc); lr.grade(sc, 'forest_bright')
    cam = sbl.make_camera('c', cam_loc, tuple(c), focal=40, fstop=16); sc.camera = cam; sc.render.filepath = os.path.join(a.out, name + '.png'); bpy.ops.render.render(write_still=True); print(name, 'ok')
