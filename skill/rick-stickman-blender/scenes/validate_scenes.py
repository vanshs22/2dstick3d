"""validate_scenes: build + shoot scene design specs through the template engine, QA every shot, write labelled sheets.
   blender -b -P / python scenes/validate_scenes.py --out output/skill_validation [--only kitchen,forest] [--res 540x960] [--samples 24]
Inputs: film_spec/validation/*.json (python film_spec/validation/make_specs.py regenerates them). Outputs per scene: <out>/<id>/shot_*.png, qa/*.json|md, scene.json; <out>/validation_summary.json."""
import sys, os, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); ap.add_argument('--res', default=''); ap.add_argument('--samples', type=int, default=0); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--specs', default=os.path.join(HERE, '..', 'film_spec', 'validation'))
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
import scene_templates as st
ids = a.only.split(',') if a.only else ['railway', 'kitchen', 'roadside', 'forest', 'village', 'vehicle']; summ = {}
for i in ids:
    spec = json.load(open(os.path.join(a.specs, i + '.json')))
    if a.res: spec['res'] = [int(v) for v in a.res.split('x')]
    if a.samples: spec['samples'] = a.samples
    if a.gpu: spec['gpu'] = True
    ctx = st.build(spec); r = st.shoot(spec, ctx, os.path.join(a.out, i)); summ[i] = {k: v['summary'] if 'summary' in v else v for k, v in r.items()}; summ[i]['_layers'] = ctx.layers
    print(i, {k: (v['summary']['passed'] if 'summary' in v else '') for k, v in r.items()})
os.makedirs(a.out, exist_ok=True); json.dump(summ, open(os.path.join(a.out, 'validation_summary_%s.json' % ('_'.join(ids))), 'w'), indent=1, default=str)
