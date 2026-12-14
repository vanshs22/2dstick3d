# Build the in-house props (REFERENCE_QUALITY_PLAN phase D): every assets/src/<id>.sculta -> assets/models/<id>.glb with Sculta (npm sculta-3d, WASM, GPL-3.0-or-later:
# an EXTERNAL tool, run through npx; none of its code is in this repo, only our scripts and the GLBs it wrote). Then each GLB is copied to public/models/<id>/<id>.glb
# (what the renderer loads) and a catalog entry is written/updated in assets/catalog.json: src "sculta", licence CC0 (our own scripts), h_m measured from the GLB,
# sha256 of the GLB. `nouns` and `probe` of an existing entry are kept.
# usage: python3 tools/build_sculta.py [id ...]   (no id = all scripts). Run tools/ph_dims.py afterwards (fetch_assets.py does it).
import hashlib, json, os, re, shutil, subprocess, sys
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(K)
NOUNS = {'coin': ['coin'], 'egg': ['egg'], 'glass': ['glass', 'tumbler'], 'jar': ['jar'], 'frisbee': ['frisbee', 'disc'], 'chip': ['chip', 'crisp'], 'toaster': ['toaster'], 'fridge': ['fridge', 'refrigerator'],
         'sink': ['sink'], 'keyboard': ['keyboard'], 'door': ['door'], 'window': ['window'], 'plate': ['plate'], 'tin': ['tin'], 'ticket': ['ticket'], 'pocket_watch': ['watch', 'watches', 'pocket watch'], 'toast': ['toast', 'bread'],
         'shovel': ['shovel', 'spade', 'dig'], 'snail': ['snail', 'snails'], 'crucible_furnace': ['furnace', 'crucible', 'melt', 'molten', 'forge', 'smelt'],
         'potato': ['potato', 'potatoes', 'starch'], 'dirt_pit': ['pit', 'hole', 'mine', 'dig', 'ore', 'ground'], 'plastic_pile': ['dump', 'plastic', 'rubbish', 'junk', 'litter'],
         'wall_socket': ['socket', 'outlet', 'wall', 'mains', 'power'], 'plug': ['plug', 'cable', 'cord', 'plugged'],
         'five_materials': ['materials', 'steel', 'copper', 'nickel', 'mica', 'plastic', 'five', 'samples'], 'toaster_parts': ['parts', 'screws', 'springs', 'components', 'pieces', 'bits']}
cat = json.load(open('assets/catalog.json')); by = {e['id']: e for e in cat}
ids = sys.argv[1:] or sorted(f[:-7] for f in os.listdir('assets/src') if f.endswith('.sculta'))
os.makedirs('assets/models', exist_ok=True)
for i in ids:
    out = f'assets/models/{i}.glb'
    r = subprocess.run(['npx', '-y', 'sculta-3d', 'eval', '--json', '--strict', '--scene', '--pivot', 'base', '-o', out, f'assets/src/{i}.sculta'], capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: sys.exit(f'{i}: sculta failed: {r.stdout[:300]} {r.stderr[:300]}')
    if not d.get('ok'): sys.exit(f'{i}: {d.get("error")}')
    p = list(d['parts'].values())[0]
    if not p['watertight'] or p['non_manifold_edges']: sys.exit(f'{i}: not watertight')
    os.makedirs(f'public/models/{i}', exist_ok=True); shutil.copy(out, f'public/models/{i}/{i}.glb')
    h = json.loads(subprocess.run([sys.executable, 'tools/glb_dims.py', 'public/models', i], capture_output=True, text=True, check=True).stdout)[i]
    e = by.get(i) or {'id': i, 'nouns': NOUNS.get(i, [i]), 'era': ['any']}
    e.update({'src': 'sculta', 'script': f'assets/src/{i}.sculta', 'licence': 'CC0', 'file': out, 'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest(), 'h_m': h, 'url': 'in-house: built with Sculta from assets/src'})
    if i not in by: cat.append(e); by[i] = e
    print(f'{i}: ok h={h} m, {os.path.getsize(out)} bytes')
open('assets/catalog.json', 'w').write('[\n' + ',\n'.join(json.dumps(e) for e in cat) + '\n]\n')
