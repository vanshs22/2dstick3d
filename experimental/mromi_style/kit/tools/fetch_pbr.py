"""Download the CC0 Poly Haven PBR sets and HDRIs the scene kit uses into <kit>/public/pbr (usage: python3 fetch_pbr.py <kit>/public/pbr)."""
import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def curl(u, o=None): return subprocess.run(['curl', '-s', '-m', '90', '-L', u] + (['-o', o] if o else []), capture_output=True).stdout
TEX = {'road': 'asphalt_02', 'walk': 'concrete_pavement', 'brick': 'red_brick_03', 'plaster': 'beige_wall_001', 'wood': 'wood_floor_deck', 'sand': 'aerial_beach_01', 'cab': 'painted_plaster_wall', 'forest': 'forest_ground_04', 'karoo': 'dry_ground_rocks', 'beach': 'coast_sand_01', 'planks': 'weathered_planks', 'curb': 'concrete_pavement_03', 'meadow': 'leafy_grass'}
HDR = {'day': 'kloofendal_48d_partly_cloudy_puresky', 'sunset': 'venice_sunset', 'inside': 'brown_photostudio_02', 'night': 'moonless_golf', 'dusksky': 'qwantani_dusk_2_puresky'}
want = {f'{k}_{m}.jpg': (a, lambda f, m=m: f[m]['1k']['jpg']['url']) for k, a in TEX.items() for m in ('Diffuse', 'nor_gl', 'Rough', 'AO')}
want.update({f'hdri_{k}.hdr': (a, lambda f: f['hdri']['2k']['hdr']['url']) for k, a in HDR.items()})
def one(j):   # fetches what is missing; a file counts only when it is whole
    n, (a, url) = j; p = os.path.join(out, n)
    if os.path.exists(p) and os.path.getsize(p) > 2000: return None
    try:
        if subprocess.run(['curl', '-sfL', '-m', '180', '--retry', '3', url(json.loads(curl('https://api.polyhaven.com/files/' + a))), '-o', p + '.part']).returncode: return n
        os.replace(p + '.part', p)
    except (ValueError, KeyError): return n
with ThreadPoolExecutor(8) as ex: bad = [x for x in ex.map(one, want.items()) if x]
if bad: sys.exit('could not fetch: ' + ', '.join(bad))
print(len(want), 'files ready in', out)
