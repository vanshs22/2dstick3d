"""Download the CC0 Poly Haven PBR sets and HDRIs the scene kit uses into <kit>/public/pbr (usage: python3 fetch_pbr.py <kit>/public/pbr)."""
import json, subprocess, sys, os
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def curl(u, o=None): return subprocess.run(['curl', '-s', '-m', '90', '-L', u] + (['-o', o] if o else []), capture_output=True).stdout
TEX = {'road': 'asphalt_02', 'walk': 'concrete_pavement', 'brick': 'red_brick_03', 'plaster': 'beige_wall_001', 'wood': 'wood_floor_deck', 'sand': 'aerial_beach_01', 'cab': 'painted_plaster_wall', 'forest': 'forest_ground_04', 'karoo': 'dry_ground_rocks', 'beach': 'coast_sand_01', 'planks': 'weathered_planks', 'curb': 'concrete_pavement_03', 'meadow': 'leafy_grass'}
HDR = {'day': 'kloofendal_48d_partly_cloudy_puresky', 'sunset': 'venice_sunset', 'inside': 'brown_photostudio_02', 'night': 'moonless_golf', 'dusksky': 'qwantani_dusk_2_puresky'}
for k, a in TEX.items():
    f = json.loads(curl('https://api.polyhaven.com/files/' + a))
    for m in ['Diffuse', 'nor_gl', 'Rough', 'AO']: curl(f[m]['1k']['jpg']['url'], f'{out}/{k}_{m}.jpg')
for k, a in HDR.items():
    f = json.loads(curl('https://api.polyhaven.com/files/' + a)); curl(f['hdri']['2k']['hdr']['url'], f'{out}/hdri_{k}.hdr')
