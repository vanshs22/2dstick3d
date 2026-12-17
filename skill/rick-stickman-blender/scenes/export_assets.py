"""Shared asset library export: builds each production asset from rail_assets, exports one GLB per asset (Blender Z-up -> glTF Y-up),
verifies it with the vendored el4cteo check_export, and writes assets/manifest.json (id, source, glb, dimensions, origin, materials, licence, version, previews).
The Remotion/three.js kit loads these same GLBs. Usage: python3 export_assets.py --out <repo>/assets"""
import sys, os, json, argparse, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'tools'), os.path.join(HERE, '..', 'vendor', 'el4cteo')]
import sbl, rail_assets as ra, check_export
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
VERSION = '2.0.0'
ASSETS = {
  'vehicle_car_hatchback': ('vehicles', lambda: ra.car2('car', cabin=True), 'five-door hatchback, glass cabin with interior'),
  'vehicle_car_convertible': ('vehicles', lambda: ra.car2('carc', cabin='open'), 'same body as an open-top convertible (story car)'),
  'railway_steam_loco': ('railway', lambda: ra.loco_details(ra.locomotive()) or None, 'steam locomotive + tender, open cab'),
  'railway_carriage': ('railway', lambda: ra.carriage(), 'heritage passenger carriage'),
}
os.makedirs(os.path.join(a.out, 'glb'), exist_ok=True); man = []
for aid, (cat, build, desc) in ASSETS.items():
    sbl.reset()
    if aid == 'railway_steam_loco': R = ra.locomotive('steam_loco'); ra.loco_details(R)
    else: R = build()
    bpy.context.view_layer.update()
    objs = [o for o in R.root.children_recursive if o.type == 'MESH' and not o.hide_render]
    for o in R.root.children_recursive:   # boolean cutters stay out of the export
        if o.hide_render: o.select_set(False); bpy.data.objects.remove(o, do_unlink=True)
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    mats = sorted({s.material.name for o in objs for s in o.material_slots if s.material}); nmesh = len(objs)
    path = os.path.join(a.out, 'glb', aid + '.glb'); ra.export_glb(R, path)
    chk = check_export.run(file=path)
    man.append(dict(id=aid, category=cat, description=desc, source=f'skill/rick-stickman-blender/tools/rail_assets.py ({build.__code__.co_names[-1] if aid != "railway_steam_loco" else "locomotive+loco_details"})',
                    glb=os.path.relpath(path, a.out), version=VERSION, licence='project-original (built in code)', units='metres', up='Z in Blender, Y in glTF',
                    forward='+X in Blender (+X in glTF)', origin='ground contact, centre of wheelbase', dimensions_m=[round(h - l, 3) for l, h in zip(lo, hi)],
                    bbox_min=[round(v, 3) for v in lo], materials=mats, mesh_count=nmesh, check_export=dict(ok=chk.get('ok'), passed=chk.get('pass'), tris=chk.get('triangles') or chk.get('tris'), warnings=chk.get('warnings', [])[:5]),
                    previews=[f'previews/{aid}_review.jpg']))
    print('EXPORT', aid, man[-1]['dimensions_m'], 'pass', chk.get('pass'), flush=True)
json.dump(dict(version=VERSION, assets=man), open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1)
