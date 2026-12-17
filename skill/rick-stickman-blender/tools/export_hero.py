"""Shared asset pipeline (Blender is canonical): build each hero asset, run el4cteo qa_check on it, export GLB, re-import the GLB in a clean
Blender (el4cteo check_export, subprocess) and write the asset catalogue.
usage: python3 export_hero.py --out <models dir> [--catalogue <json>] [--only storycar,carriage2,loco,crossing]
GLBs land in <out>/<id>/<id>.glb (kit: public/models). The catalogue records id, name, category, source, glb, blender_source, dimensions,
scale, materials, animation, lod, licence, validation, reference_shots and tier."""
import sys, os, json, argparse, subprocess, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); VEN = os.path.join(HERE, '..', 'vendor', 'el4cteo'); sys.path[:0] = [HERE, VEN]
import sbl, rail_assets as ra, hero_assets as ha, qa_check

ASSETS = {   # id: (builder, category, blender_source, animation, reference shots, tier)
    'storycar': (lambda: ha.car3(), 'vehicle', 'tools/hero_assets.py:car3', 'none (wheels separate parts)', ['car 015', 'car 017', 'car 003'], 1),
    'carriage2': (lambda: ha.carriage2(passengers=0.6), 'rolling stock', 'tools/hero_assets.py:carriage2', 'none', ['train 004', 'train 011'], 1),
    'loco': (lambda: (lambda L: (ra.loco_details(L), L)[1])(ra.locomotive()), 'rolling stock', 'tools/rail_assets.py:locomotive+loco_details',
             'Blender: hero_assets.loco_motion(dist) turns wheels and drives rods; GLB: static', ['train 001', 'train 007'], 1),
    'crossing': (lambda: ra.crossing(ens_side=-1), 'set dressing', 'tools/rail_assets.py:crossing', 'Blender: hero_assets.crossing_anim keys arms and lamps; GLB: static',
                 ['train 009', 'car 009'], 2),
}

def objs_of(R):
    roots = R if isinstance(R, (list, tuple)) else [R]
    return [o for r in roots for o in [r.root] + list(r.root.children_recursive)]

def dims(objs):
    import mathutils
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    return [round(hi[i] - lo[i], 3) for i in range(3)]

def main(a):
    os.makedirs(a.out, exist_ok=True); cat = []
    for aid in a.only.split(','):
        build, catg, src, anim, refs, tier = ASSETS[aid]
        sbl.reset(fps=30, frames=1, res=(64, 64)); R = build(); objs = objs_of(R)
        meshes = [o for o in objs if o.type == 'MESH']; bpy.context.view_layer.update()
        qa = qa_check.run(objects=[o.name for o in meshes], profile='render', uv=False)
        d = os.path.join(a.out, aid); os.makedirs(d, exist_ok=True); glb = os.path.join(d, aid + '.glb')
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format='GLB', export_apply=True, export_yup=True)
        mats = sorted({s.material.name for o in meshes for s in o.material_slots if s.material and s.material.name != 'ra_cutter'})
        ck = subprocess.run([sys.executable, os.path.join(VEN, 'check_export.py'), '--', '--file', glb, '--require', 'materials'],
                            capture_output=True, text=True, timeout=600)
        js = [l for l in ck.stdout.splitlines() if l.startswith('@@JSON@@')]
        rj = json.loads(js[-1][8:]) if js else {'pass': False, 'errors': ['no result: ' + ck.stderr[-300:]]}
        ok = bool(rj.get('pass')); tail = rj.get('errors', [])
        mat_of = {o.name: (o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else '-') for o in meshes}
        qa['errors'] = [__import__('re').sub(r'(\w+_\d{3})', lambda m: f"{m.group(1)}[{mat_of.get(m.group(1), '?')}]", e) for e in qa['errors']]
        rec = dict(id=aid, name=aid, category=catg, source='procedural (this repo)', glb=os.path.relpath(glb, a.out), blender_source=src,
                   dimensions_m=dims(objs), scale='1 unit = 1 m, Z-up in Blender, Y-up in GLB', materials=mats, animation=anim, lod='LOD0 only',
                   licence='project-owned (procedural); bevel/QA tools el4cteo MIT', reference_shots=refs, tier=tier,
                   validation=dict(qa_check_pass=qa['pass'], qa_errors=qa['errors'][:12], qa_error_count=len(qa['errors']), qa_warnings=len(qa['warnings']),
                                   reimport_pass=ok, reimport_log=tail, glb_kb=round(os.path.getsize(glb) / 1024)))
        cat.append(rec); print('ASSET', aid, 'qa', qa['pass'], 'reimport', ok, rec['dimensions_m'], rec['validation']['glb_kb'], 'KB', flush=True)
    if a.catalogue:
        old = json.load(open(a.catalogue)) if os.path.exists(a.catalogue) else {'assets': []}
        keep = [r for r in old['assets'] if r['id'] not in {r['id'] for r in cat}]
        json.dump({'note': 'written by tools/export_hero.py', 'assets': keep + cat}, open(a.catalogue, 'w'), indent=1)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--catalogue'); ap.add_argument('--only', default=','.join(ASSETS))
    main(ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]))
