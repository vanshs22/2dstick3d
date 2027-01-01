"""photo_angle: a copy of a film folder in which the carded shots are seen from a turned and raised camera, so floor, a side wall and depth show. The original is not touched.
    python3 scenes/photo_angle.py <film dir> <new film dir> <direction.json>"""
import json, math, os, sys

src, dst, cards = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), json.load(open(sys.argv[3]))
os.makedirs(dst + '/x', exist_ok=True)
for base, out, skip in ((src, dst, 'x'), (src + '/x', dst + '/x', 'manifest.json')):
    for n in os.listdir(base):
        if n != skip and not os.path.lexists(f'{out}/{n}'): os.symlink(f'{base}/{n}', f'{out}/{n}')
M = json.load(open(src + '/x/manifest.json')); W = dict(lab_1928=4.8, ward_1928=5.4, study_1930=4.2, works_1943=6.4, oxford_1940=5.4)
for s in M['shots']:
    a = cards.get(s['id'], {}).get('angle')
    if not a or not s.get('cam'): continue
    def turned(e, t, side):
        c, n = math.cos(math.radians(side)), math.sin(math.radians(side)); dx, dz = e[0] - t[0], e[2] - t[2]
        return [t[0] + dx * c + dz * n, e[1] + a['rise'], t[2] - dx * n + dz * c]
    mid = s['cam'][min(len(s['cam']) - 1, round(s['still'] * s['duration'] * 30))]; side = a['side']; half = W.get(s['place'], 5.0) / 2 - .3
    while abs(turned(mid[:3], mid[3:6], side)[0]) > half and abs(side) > 1: side *= .9   # the camera stays inside the side walls
    for row in s['cam']: row[:3] = turned(row[:3], row[3:6], side)
    for k in ('a', 'b'):
        if k in s: s[k]['eye'] = turned(s[k]['eye'], s[k]['aim'], side)
    print(s['id'], 'turned', round(side, 1), 'raised', a['rise'])
json.dump(M, open(dst + '/x/manifest.json', 'w'))
