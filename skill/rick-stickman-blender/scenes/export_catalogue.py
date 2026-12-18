"""export_catalogue: every tools/assets_lib.CATALOGUE kind -> GLB for the kit, merged into assets/manifest.json (existing entries kept).
    python3 scenes/export_catalogue.py --out <repo>/assets [--kinds tree_oak,table] [--version 2.1.0]
Per kind: build -> asset gate (assets_lib.check) -> fix_zfight (coplanar faces offset) -> materials replaced by flat twins (materials_lib.bake_flat: procedural
variation does not survive glTF) -> export (Z-up -> Y-up) -> vendored check_export. The manifest row says which of these steps passed.
Same ids as the scene templates use (`kind`), so a film spec names an asset once and both renderers load it."""
import sys, os, json, argparse, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools'), os.path.join(HERE, '..', 'vendor', 'el4cteo')]
import sbl, assets_lib as al, materials_lib as ml, qa_gates as qg, check_export
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--kinds', default=''); ap.add_argument('--version', default='2.1.0')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
os.makedirs(os.path.join(a.out, 'glb'), exist_ok=True); mp = os.path.join(a.out, 'manifest.json')
man = json.load(open(mp)) if os.path.exists(mp) else dict(version=a.version, assets=[]); have = {x['id']: x for x in man['assets']}
class _R:  # export_glb wants .root
    def __init__(s, r): s.root = r
import rail_assets as ra
for kind in (a.kinds.split(',') if a.kinds else list(al.CATALOGUE)):
    if kind in ('road',): continue    # a road is scene geometry, not a prop
    sbl.reset(); ml.reset(); root = al.build(kind); bpy.context.view_layer.update(); info = al.check(root)
    left = qg.fix_zfight([root] + list(root.children_recursive))
    for o in root.children_recursive:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if m and m.get('ml_kind'): o.data.materials[i] = ml.bake_flat(m)
    path = os.path.join(a.out, 'glb', f'{kind}.glb'); ra.export_glb(_R(root), path); chk = check_export.run(file=path)
    lo, hi = al.bounds(root)
    have[kind] = dict(id=kind, category='catalogue', description=al.CATALOGUE[kind][2], source=f'skill/rick-stickman-blender/tools/assets_lib.py ({kind})', glb=os.path.relpath(path, a.out), version=a.version,
                      licence='project-original (built in code)', units='metres', up='Z in Blender, Y in glTF', origin='ground contact, centre', dimensions_m=[round(h - l, 3) for l, h in zip(lo, hi)],
                      mesh_count=info['n_mesh'], regions=info['regions'], gate_problems=info['problems'], zfight_pairs_left=left, check_export=dict(ok=chk.get('ok'), passed=chk.get('pass')))
    print('EXPORT', kind, have[kind]['dimensions_m'], 'problems', info['problems'], 'zfight_left', left, 'pass', chk.get('pass'), flush=True)
man['assets'] = list(have.values()); man['version'] = a.version; json.dump(man, open(mp, 'w'), indent=1)
