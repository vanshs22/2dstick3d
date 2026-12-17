#!/usr/bin/env python3
"""spec_models.py <film_spec.json> <out_models_dir> [kit_dir]: put every model a film spec uses where film_from_spec.py loads it ($MODELS layout: <dir>/<id>/<id>.glb|gltf).
In-house (Sculta) props are copied from kit/assets/models/<id>.glb; Poly Haven models are downloaded with fetch_models.py (CC0). Foliage models (trees, ferns, shrubs) are skipped:
the Blender builder draws its own trees. Prints 'N of M models ok' and the ones that failed."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
spec, out = sys.argv[1], sys.argv[2]; kit = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit')
HEAVY = ('island_tree', 'tree_small', 'pine_sapling', 'searsia', 'shrub_01', 'fern_02', 'wild_rooibos')
ids = sorted({o['model'] for pl in json.load(open(spec))['world']['places'].values() for o in pl['objects'] if o['kind'] == 'model' and not o['model'].startswith(HEAVY)})
os.makedirs(out, exist_ok=True); fm = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fetch_models.py')
def one(i):
    if os.path.exists(os.path.join(out, i, i + '.glb')) or os.path.exists(os.path.join(out, i, i + '.gltf')): return 'ok ' + i
    g = os.path.join(kit, 'assets', 'models', i + '.glb')
    if os.path.exists(g): os.makedirs(os.path.join(out, i), exist_ok=True); shutil.copy(g, os.path.join(out, i, i + '.glb')); return 'ok ' + i + ' (copied)'
    return subprocess.run([sys.executable, fm, out, i], capture_output=True, text=True).stdout.strip() or 'FAIL ' + i
with ThreadPoolExecutor(8) as ex: res = list(ex.map(one, ids))
for _ in range(2): res = [r if r.startswith('ok') else one(i) for r, i in zip(res, ids)]
bad = [r for r in res if not r.startswith('ok')]; print(f'{len(ids) - len(bad)} of {len(ids)} models ok'); [print(b) for b in bad]
sys.exit(1 if bad else 0)
