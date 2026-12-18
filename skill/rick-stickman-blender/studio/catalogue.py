"""catalogue: searchable reusable asset catalogue (assets/catalogue_universal.json). Pure python (parses tools/*.py tables, no bpy).
   python3 studio/catalogue.py build            -> writes assets/catalogue_universal.json
   catalogue.search(era='1900s', category='vehicle', text='car')  /  catalogue.find_for(need, year)"""
import json, os, re, sys, ast
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
import period_db as pdb
OUT = os.path.join(ROOT, 'assets', 'catalogue_universal.json')
CATS = {'vehicle': 'vehicle', 'building': 'building', 'vegetation': 'vegetation', 'interior': 'interior', 'street': 'street', 'machinery': 'machinery', 'road': 'terrain', 'railway': 'railway', 'industrial': 'industrial', 'prop': 'prop', 'lighting': 'lighting'}
def _entries(path, pat):
    s = open(os.path.join(ROOT, 'tools', path)).read(); return re.findall(pat, s)
def build():
    items = {}
    for k, w, d, h, tags in _entries('assets_lib.py', r"'([a-z_0-9]+)': \((?:lambda \*\*k: tree\('\w+', \*\*k\)|\w+), \(([\d.]+), ([\d.]+), ([\d.]+)\), '([^']*)'\)"):
        items[k] = dict(source='tools/assets_lib.py', dims=[float(w), float(d), float(h)], tags=tags.split(), origin='procedural (this repo)')
    for k, w, d, h, tags in _entries('period_assets.py', r"'([a-z_0-9]+)': \(\w+, \(([\d.]+), ([\d.]+), ([\d.]+)\), '([^']*)'\)"):
        items[k] = dict(source='tools/period_assets.py', dims=[float(w), float(d), float(h)], tags=tags.split(), origin='procedural (this repo)')
    for k, w, d, h, tags in _entries('forest_lib.py', r"'([a-z_0-9]+)': \(\w+, \(([\d.]+), ([\d.]+), ([\d.]+)\), '([^']*)'\)"):
        items.setdefault(k, dict(source='tools/forest_lib.py', dims=[float(w), float(d), float(h)], tags=tags.split(), origin='procedural (this repo)'))
    hp = os.path.join(ROOT, 'assets', 'catalogue.json')
    if os.path.exists(hp):   # approved hero assets exported earlier (GLB + manifest)
        for a in json.load(open(hp)).get('assets', []): items.setdefault(a['id'], dict(source=a.get('blender_source', 'tools/hero_assets.py').split(':')[0], dims=a.get('dimensions_m', [1, 1, 1]), tags=[a.get('category', 'prop'), 'hero'], origin=a.get('source', 'procedural')))
    glbdir = os.path.join(ROOT, 'assets'); out = []
    for k, v in sorted(items.items()):
        win = pdb.ERA_KINDS.get(k); cat = next((CATS[t] for t in v['tags'] if t in CATS), 'prop'); era = [t[4:] for t in v['tags'] if t.startswith('era:')]
        glb = next((os.path.relpath(os.path.join(r, f), ROOT) for r, _, fs in os.walk(glbdir) for f in fs if f == k + '.glb'), None)
        out.append(dict(id=k, category=cat, name=k.replace('_', ' '), era=era or (['%d-%d' % win] if win else ['timeless']), era_window=list(win) if win else None, geography='any (generic)' if not win else 'Western/European-US (reference: US/UK)', style='procedural stylised-realistic',
            source=v['source'], licence='project-original (procedural)', dimensions_m=v['dims'], materials='materials_lib kinds, see builder', geometry_quality='hero' if cat in ('vehicle', 'building', 'machinery') else 'standard', lods=['hi', 'lo'] if 'tree' in k else ['single'],
            animation='wheels/rods via rail_assets.Rig.wheels' if k in ('model_t_car', 'horse_carriage', 'hand_cart', 'assembly_line', 'steam_loco') else None, glb=glb, blender_source=f"{v['source']}:{k}", validation_status='built+checked (scenes/asset_sheet.py)' if k in pdb.ERA_KINDS else 'built', tags=v['tags']))
    json.dump(dict(generated_by='studio/catalogue.py', n=len(out), assets=out), open(OUT, 'w'), indent=1); return out
def load(): return json.load(open(OUT))['assets'] if os.path.exists(OUT) else build()
def search(era=None, category=None, text=None, year=None):
    r = []
    for a in load():
        if category and a['category'] != category: continue
        if text and text not in a['id'] and text not in ' '.join(a['tags']): continue
        w = a['era_window']
        if year is not None and w and not (w[0] <= year <= w[1]): continue
        if era and era not in ' '.join(a['era']) and a['era'] != ['timeless']: continue
        r.append(a)
    return r
if __name__ == '__main__':
    if sys.argv[1:2] == ['build']: o = build(); print(len(o), 'assets ->', OUT)
    else: print([a['id'] for a in search(year=int(sys.argv[1]) if sys.argv[1:] else None)])
