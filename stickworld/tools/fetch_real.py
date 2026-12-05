#!/usr/bin/env python3
"""Fetch CC0 real-world assets from Poly Haven into assets/real (gitignored). Usage: fetch_real.py [name ...]  (no args = all in SET)."""
import json, os, sys, urllib.request
UA = {'User-Agent': 'stickworld-asset-fetch/1.0'}   # polyhaven rejects the default python UA
def rq(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA))
R = os.path.join(os.path.dirname(__file__), '..', 'assets', 'real')
SET = {'tex': ['red_brick', 'brown_brick_02', 'asphalt_02', 'pavement_03', 'concrete_pavement', 'plastered_wall_02', 'white_plaster_02', 'yellow_plaster', 'clay_roof_tiles_03', 'grey_roof_tiles', 'bark_brown_02', 'leafy_grass', 'wood_plank_wall', 'raw_plank_wall', 'cobblestone_01'],
       'hdri': ['kloofendal_48d_partly_cloudy_puresky', 'kloofendal_38d_partly_cloudy_puresky', 'furry_clouds', 'cloud_layers'],
       'model': ['island_tree_02', 'street_lamp_01', 'fire_hydrant', 'painted_wooden_bench', 'modular_street_seating']}
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        with open(p, 'wb') as f: f.write(rq(u).read())
def api(n): return json.load(rq('https://api.polyhaven.com/files/' + n))
want = set(sys.argv[1:])
for n in SET['tex']:
    if want and n not in want: continue
    d = api(n)
    for k, key in (('diff', 'Diffuse'), ('nor', 'nor_gl'), ('rough', 'Rough'), ('ao', 'AO')):
        if key in d: get(d[key]['1k']['jpg']['url'], f'{R}/tex/{n}/{k}.jpg')
    print('tex', n)
for n in SET['hdri']:
    if want and n not in want: continue
    get(api(n)['hdri']['1k']['hdr']['url'], f'{R}/hdri/{n}.hdr'); print('hdri', n)
for n in SET['model']:
    if want and n not in want: continue
    g = api(n)['gltf']['1k']['gltf']; get(g['url'], f'{R}/model/{n}/{n}.gltf')
    for rel, v in g['include'].items(): get(v['url'], f'{R}/model/{n}/{rel}')
    print('model', n)
