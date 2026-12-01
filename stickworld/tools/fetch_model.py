#!/usr/bin/env python3
"""Real-world 3D models on demand (Poly Haven, CC0).
  python3 tools/fetch_model.py catalog             -> assets/model_catalog.json (id, name, categories, tags) for searching
  python3 tools/fetch_model.py search kitchen chair -> ids whose name/categories/tags match ALL words
  python3 tools/fetch_model.py get WoodenTable_01 jug_01 ...  -> assets/cache/models/<id>/ (gltf 1k + bin + textures)
Downloads go through curl (it honours the proxy)."""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'assets', 'cache', 'models')
CAT = os.path.join(ROOT, 'assets', 'model_catalog.json')

def curl_json(url):
    return json.loads(subprocess.run(['curl', '-sf', '-m', '60', url], capture_output=True, check=True).stdout)

def curl_file(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    subprocess.run(['curl', '-sf', '-m', '120', '-o', dest, url], check=True)

def catalog():
    d = curl_json('https://api.polyhaven.com/assets?t=models')
    out = {k: {'name': v.get('name', k), 'categories': v.get('categories', []), 'tags': v.get('tags', [])} for k, v in sorted(d.items())}
    json.dump(out, open(CAT, 'w'), indent=0); print(len(out), 'models ->', CAT)

def search(words):
    cat = json.load(open(CAT))
    for k, v in cat.items():
        hay = ' '.join([k, v['name'], *v['categories'], *v['tags']]).lower()
        if all(w.lower() in hay for w in words): print(k, '|', ', '.join(v['categories'][:3]))

def get(ids):
    for i in ids:
        dest = os.path.join(CACHE, i)
        if os.path.exists(os.path.join(dest, f'{i}_1k.gltf')): print('cached', i); continue
        g = curl_json(f'https://api.polyhaven.com/files/{i}')['gltf']['1k']['gltf']
        curl_file(g['url'], os.path.join(dest, f'{i}_1k.gltf'))
        for rel, inc in g['include'].items(): curl_file(inc['url'], os.path.join(dest, rel))
        print('got', i)

if __name__ == '__main__':
    cmd, args = sys.argv[1], sys.argv[2:]
    {'catalog': lambda: catalog(), 'search': lambda: search(args), 'get': lambda: get(args)}[cmd]()
