"""Writes the six validation scene design specs (JSON). Scene-independent schema, see tools/scene_templates.py. The same JSON is read by tools/spec_to_kit.py (kit)."""
import json, os, math
OUT = os.path.dirname(os.path.abspath(__file__))
def person(x, y, h=1.65, w=0.0): return [[x, y, 0.0], [x, y, h]]
def save(name, d): json.dump(d, open(os.path.join(OUT, name + '.json'), 'w'), indent=1); print(name)

# 1. railway crossing: car + locomotive (railway template)
save('railway', dict(id='railway', template='railway', theme='warm_afternoon', seed=11, res=[540, 960], veg_area=[-70, 70, -60, 60], ridge_opts=dict(dist=170, base='#7d9468', far='#b3c0cc'),
    design=dict(purpose='geography of a crossing: who is where', mood='tense, afternoon', layers='track + ballast + road deck (main), crossing gear (support), poplars/oaks (vegetation), ridges (background)'),
    assets=[dict(kind='car', at=[0.0, 0.0], z=0.205, yaw=90, subject=True, clear=2.5, opts=dict(color='#2f62b0')), dict(kind='tree_poplar', at=[-12, 12], opts=dict(h=9.0, seed=2)), dict(kind='tree_poplar', at=[-14, 16], opts=dict(h=8.0, seed=4))],
    veg=[dict(kinds=['tree_oak', 'tree_poplar', 'tree_birch', 'bush'], n=26, area=[-70, 70, -45, -8], seed=3, zones=[[-40, -20, 18, 1.0]]), dict(kinds=['tree_oak', 'tree_poplar', 'bush', 'flower_patch'], n=26, area=[-70, 70, 8, 50], seed=7, zones=[[30, 25, 20, 1.0]])],
    cover=[dict(area=[-40, 40, -30, -5], n=900, seed=2), dict(area=[-40, 40, 5, 30], n=900, seed=3)],
    subjects=dict(car=[[-0.9, -2.2, 0.2], [0.9, 2.2, 1.9]], crossing=[[-2.5, -3.2, 0.2], [2.5, 3.2, 2.6]]),
    shots=[dict(id='wide', shot='WS', subject='car', az=40, el=10, purpose='where the car stands on the crossing'), dict(id='low', shot='LOW', subject='car', az=-30, el=2, purpose='threat: the car on the rails'), dict(id='detail', shot='MS', subject='crossing', az=65, el=4, purpose='the crossing gear and signs')]))

# 2. kitchen interior: character + furniture (interior template; unrelated to railway)
W, D, H = 5.0, 4.2, 2.7
save('kitchen', dict(id='kitchen', template='interior', theme='warm_interior', seed=5, res=[540, 960], room=[W, D, H], floor='wood', floor_col='#b98a58', wall_col='#eadfc6', window=['right', 2.2, 0.95, 1.6, 1.2],
    design=dict(purpose='a morning kitchen where someone cooks and someone waits', mood='warm, domestic', layers='room shell (geography), counters/fridge/stove (main), table+chairs (support), plant/cups (foreground props), window garden (background)'),
    assets=[dict(kind='counter', at=[-0.35, 3.89], opts=dict(L=3.0)), dict(kind='stove', at=[1.45, 3.89]), dict(kind='fridge', at=[2.15, 3.85]), dict(kind='table', at=[-0.2, 1.9], clear=0.6, subject=True),
            dict(kind='chair', at=[-0.55, 1.15], yaw=0, opts=dict(pad='#a8553f')), dict(kind='chair', at=[0.15, 1.15], yaw=0), dict(kind='chair', at=[-0.55, 2.65], yaw=180), dict(kind='chair', at=[0.15, 2.65], yaw=180),
            dict(kind='shelf', at=[-2.34, 3.2], yaw=90), dict(kind='plant', at=[2.2, 0.6], layer='foreground'), dict(kind='cup', at=[-0.45, 1.8, ], z=0.76, layer='foreground'), dict(kind='pot', at=[1.45, 3.89], z=0.9, layer='foreground'), dict(kind='sofa', at=[-2.0, 1.7], yaw=90), dict(kind='tiles', at=[-0.35, 4.18], z=0.9, layer='supporting_structures', opts=dict(L=3.0)), dict(kind='clock', at=[0.9, 4.18], z=2.0, layer='foreground'), dict(kind='picture', at=[-2.0, 4.18], z=1.55, layer='foreground', opts=dict(seed=2)), dict(kind='picture', at=[-2.48, 3.4], z=1.6, yaw=90, layer='foreground', opts=dict(seed=5, w=0.5, h=0.7)), dict(kind='rug', at=[-0.2, 1.9], opts=dict(w=2.6, d=1.9))],
    subjects=dict(room=[[-1.2, 1.0, 0.0], [1.2, 3.9, 2.1]], dad=[[-1.0, 3.1, 0.5], [-1.0, 3.1, 1.7]], dad_face=[[-1.0, 3.1, 1.1], [-1.0, 3.1, 1.65]], maya=[[-0.2, 1.15, 0.3], [-0.2, 1.15, 1.55]], maya_face=[[-0.2, 1.15, 1.15], [-0.2, 1.15, 1.5]], table=[[-0.9, 1.5, 0.0], [0.5, 2.3, 0.9]]),
    characters=[dict(id='dad', act='phone', expr='neutral', pos=[-1.0, 3.1], face=[-1.0, -5]), dict(id='maya', act='sit_drive', expr='neutral', pos=[-0.2, 1.15, 0.48], face=[-0.2, -5], sit=True)],
    shots=[dict(id='wide', shot='MWS', subject='room', az=0, el=6, lens=20, screen=[0.5, 0.52], purpose='establish the kitchen: counter, table, window', also=['dad', 'maya'], faces=[]), dict(id='dad', shot='MS', subject='dad', az=-12, el=2, purpose='dad at the counter', faces=['dad_face']), dict(id='table', shot='MWS', subject='maya', az=-20, el=4, purpose='maya waits at the table', faces=['maya_face'])]))

# 3. roadside: vehicles + trees (roadside template)
save('roadside', dict(id='roadside', template='roadside', theme='bright_day', seed=21, res=[540, 960], road=dict(L=140, W=7.0), veg_area=[-70, 70, 6, 45], ridge_opts=dict(dist=150, base='#7a9a6a', far='#b8c8d6'),
    design=dict(purpose='a truck and a car pass on a country road', mood='bright, calm', layers='asphalt + verge (terrain), vehicles (main), signs/lamps/fence (support), poplar row + oaks (vegetation), ridges (background)'),
    assets=[dict(kind='truck', at=[-3.0, -1.7], z=0.0, yaw=0, subject=True, clear=3.5), dict(kind='car', at=[7.0, 1.7], yaw=180, subject=True, opts=dict(color='#c0392b', interior=False)), dict(kind='sign_post', at=[10, -4.6], yaw=0), dict(kind='lamp_post', at=[16, -4.9]), dict(kind='lamp_post', at=[-18, -4.9]),
            dict(kind='fence', at=[-8, 5.4], opts=dict(L=12)), dict(kind='fence', at=[6, 5.4], opts=dict(L=12)), dict(kind='mailbox', at=[-14, -4.8])] + [dict(kind='tree_poplar', at=[-60 + i * 9, 9.5], opts=dict(h=8.5 + (i % 3), seed=i + 1)) for i in range(14)],
    veg=[dict(kinds=['tree_oak', 'bush', 'flower_patch'], n=30, area=[-70, 70, -30, -6], seed=4, zones=[[-30, -14, 14, 1]]), dict(kinds=['bush', 'flower_patch'], n=40, area=[-70, 70, 5.8, 8.8], seed=9)],
    cover=[dict(area=[-45, 45, -20, -4.8], n=1100, seed=2), dict(area=[-45, 45, 5.6, 14], n=900, seed=3)],
    subjects=dict(truck=[[-6.1, -2.8, 0.0], [0.1, -0.6, 2.9]], car=[[5, 0.8, 0.0], [9, 2.6, 1.6]]),
    shots=[dict(id='wide', shot='WS', subject='truck', az=-35, el=5, purpose='the truck on the road in its landscape'), dict(id='car', shot='MWS', subject='car', az=40, el=3, purpose='the oncoming car'), dict(id='high', shot='HIGH', subject='truck', az=20, el=28, purpose='overview of the road geometry')]))

# 4. dense forest with a walking character (forest template; unrelated to railway)
save('forest', dict(id='forest', template='forest', theme='overcast', seed=33, zfight_fix=False, zfight=False, res=[540, 960], ground=dict(kind='soil', color='#5a4a30'), veg_area=[-34, 34, -6, 70], ridge_opts=dict(dist=210, base='#58745a', far='#a7b5bf', n=2),
    design=dict(purpose='someone walks a path through dense forest', mood='quiet, overcast', layers='soil/moss ground (terrain), path corridor (geography), 4 tree silhouettes in density zones (vegetation), bushes/flowers (foreground), fog ridges (background)'),
    veg=[dict(kinds=['tree_pine'], n=75, seed=3, zones=[[-18, 30, 20, 1.2], [18, 40, 22, 1.2]], lod='lo'), dict(kinds=['tree_oak'], n=48, seed=5, zones=[[0, 45, 22, 1.0]]), dict(kinds=['tree_birch'], n=60, seed=7, zones=[[-8, 20, 14, 1.2], [12, 55, 12, 1.0]]),
         dict(kinds=['bush'], n=70, seed=9, area=[-20, 20, -4, 40], layer='foreground'), dict(kinds=['flower_patch'], n=16, seed=11, area=[-12, 12, -4, 30], layer='foreground')],
    cover=[dict(area=[-22, 22, -4, 45], n=1400, seed=2, )], subject_clear=2.2, corridor=2.4, subjects=dict(walker=person(0.0, 8.0)), characters=[dict(id='dad', act='walk', expr='neutral', pos=[0.0, 8.0], face=[10, 8.0])],
    shots=[dict(id='wide', shot='WS', subject='walker', az=10, el=3, purpose='tiny figure in dense forest: scale and isolation', faces=[]), dict(id='side', shot='MWS', subject='walker', az=0, el=2, purpose='walking beat, side on'), dict(id='close', shot='MCU', subject='walker', az=-12, el=2, purpose='face of the walker', screen=[0.5, 0.45])]))

# 5. village street: buildings + props (village template; unrelated to railway)
shops = []; xs = -38.0; cols = ['#c9a77a', '#b87a62', '#9bb0a0', '#d8c8a0', '#a89070', '#c88a6a']; names = ['BAKERY', 'CAFE', 'BOOKS', 'FLOWERS', 'CHEMIST', 'TAILOR']
for i in range(8):
    w = 6.0 + (i % 3); kind = 'shop' if i % 2 == 0 else 'house'; opts = dict(wall_col=cols[i % 6]) if kind == 'shop' else dict(wall='brick', wall_col=cols[(i + 2) % 6], seed=i + 1, floors=2 if i % 3 == 1 else 1)
    if kind == 'shop': opts.update(w=w, sign=names[i % 6], awning=['#a63a30', '#2f6a8a', '#3a7a4a', '#a68a30'][i % 4], floors=2)
    else: opts.update(w=w + 1.5)
    shops.append(dict(kind=kind, at=[xs + w / 2, 6.0 + 3.5 + 2.0], yaw=0, opts=opts, clear=0.0)); xs += w + 1.2 + (2.5 if i == 3 else 0)
xs = -38.0
for i in range(8):
    w = 6.5 + (i % 2); kind = 'house' if i % 2 == 0 else 'shop'; opts = dict(wall='brick', wall_col=cols[(i + 3) % 6], seed=i + 4, w=w + 1.0, floors=2) if kind == 'house' else dict(wall_col=cols[(i + 1) % 6], w=w, sign=names[(i + 3) % 6], awning=['#2f6a8a', '#a63a30'][i % 2], floors=2)
    shops.append(dict(kind=kind, at=[xs + w / 2, -(6.0 + 3.5 + 2.0)], yaw=180, opts=opts)); xs += w + 1.4
street = [dict(kind='lamp_post', at=[x, 3.5 + 0.2 + (0 if x > 0 else 0)], yaw=0) for x in (-26, -6, 8, 22)] + [dict(kind='lamp_post', at=[x, -3.9], yaw=180) for x in (-13, 1, 15)] + [dict(kind='bench', at=[-2.5, 4.5], yaw=0), dict(kind='bench', at=[12, -4.5], yaw=180),
         dict(kind='mailbox', at=[4, -4.0]), dict(kind='crate', at=[-9, 5.2]), dict(kind='barrel', at=[-8.0, 5.4], opts=dict(col='#7a4a2a')), dict(kind='tree_birch', at=[-14, 4.8], opts=dict(h=6.0, seed=2)), dict(kind='tree_oak', at=[17, -4.8], opts=dict(h=6.5, seed=5)), dict(kind='truck', at=[14, -1.8], yaw=0, opts=dict(col='#2f6a8a'))]
save('village', dict(id='village', template='village', theme='golden_hour', seed=41, res=[540, 960], road=dict(L=130, W=6.0), veg_area=[-60, 60, 10, 60], ridge_opts=dict(dist=190, base='#8a9a70', far='#d0b898'),
    design=dict(purpose='a street of a small town with shops, houses and props', mood='golden evening', layers='road + pavements (terrain), shopfronts + houses on both sides (main), lamps/benches/crates (support), birch/oak (vegetation), ridge (background)'),
    assets=shops + street, subject_clear=1.0, corridor=0.9, subjects=dict(maya=person(3.0, -3.8, 1.33), shop=[[-22.6, 9, 0], [-14.6, 9, 7]], street=[[-6, -3, 0], [12, 4.5, 4.5]]),
    characters=[dict(id='maya', act='walk', expr='happy', pos=[3.0, -3.8], face=[10, -3.8])],
    shots=[dict(id='wide', shot='WS', subject='street', camera=dict(loc=[-30.0, -1.2, 2.3], target=[4.0, 1.5, 2.6], lens=22, fstop=8.0), purpose='geography of the street: both rows, lamps, depth', also=['maya']), dict(id='walk', shot='MWS', subject='maya', az=5, el=2, purpose='someone walks past the shops'), dict(id='shop', shot='MS', subject='shop', camera=dict(loc=[-18.6, -5.5, 1.9], target=[-18.6, 9.0, 3.2], lens=22, fstop=5.6), purpose='a shopfront with awning and sign')], zfight=True))

# 6. vehicle interior with two seated characters (vehicle_interior template; unrelated to railway)
save('vehicle', dict(id='vehicle', template='vehicle_interior', theme='bright_day', seed=51, res=[540, 960], ridge_opts=dict(dist=120, base='#7d9468', far='#b3c0cc'), ground=dict(kind='concrete', color='#44464a'),
    design=dict(purpose='two people sit in a car: faces, hands, dashboard readable', mood='tense, close', layers='car body+cabin (main), seats/dash/wheel (support), road backdrop (background)'),
    assets=[dict(kind='car', at=[0, 0], z=0.0, yaw=90, subject=True, opts=dict(color='#2f62b0', interior=True))], veg=[dict(kinds=['tree_poplar', 'tree_oak'], n=30, area=[-40, 40, 12, 60], seed=2)],
    subjects=dict(front_seats=[[-0.75, 0.0, 0.7], [0.75, 0.5, 1.7]], driver=[[-0.44, 0.22, 1.0], [-0.44, 0.22, 1.6]], passenger=[[0.44, 0.22, 1.0], [0.44, 0.22, 1.6]]),
    characters=[dict(id='dad', act='sit_drive', expr='worried', pos=[-0.44, 0.02, 0.66], face=[-0.44, 20], sit=True, scale=0.85), dict(id='maya', act='sit_drive', expr='neutral', pos=[0.44, 0.02, 0.66], face=[0.44, 20], sit=True, scale=0.85)],
    shots=[dict(id='dash', shot='MCU', subject='driver', camera=dict(loc=[0.1, 1.0, 1.3], target=[-0.44, 0.22, 1.3], lens=20, fstop=3.5), purpose='dash-cam close-up: the driver worries, the passenger is beside', faces=[]), dict(id='through', shot='MS', subject='front_seats', camera=dict(loc=[-1.3, 3.3, 1.4], target=[0.0, 0.2, 1.3], lens=24, fstop=5.6), purpose='through the windscreen, 3/4 view of the pair', see_through=True),
           dict(id='passenger', shot='MCU', subject='passenger', camera=dict(loc=[-0.1, 1.0, 1.3], target=[0.44, 0.22, 1.3], lens=20, fstop=3.5), purpose='dash-cam close-up: the passenger answers, the driver is beside', faces=[])], zfight=True))

# ---- smoke tests: the four remaining templates (one scene each, two shots)
save('smoke_exterior', dict(id='smoke_exterior', template='exterior', theme='golden_hour', seed=41, res=[540, 960], veg_area=[-40, 40, 4, 50], ridge_opts=dict(dist=190, base='#7a9166', far='#b6c2c8'),
    design=dict(purpose='a lone cottage on a hill at golden hour', mood='warm, still', layers='hill ground, cottage (main), fence + bench (support), oaks + bushes (vegetation), tree belt + ridges (background)'),
    assets=[dict(kind='house', at=[0, 14], yaw=180, subject=True, clear=6, opts=dict(wall_col='#d8c8a0', floors=1, w=7.5)), dict(kind='fence', at=[-6, 8], opts=dict(L=10)), dict(kind='bench', at=[4, 9], yaw=200)],
    veg=[dict(kinds=['tree_oak'], n=14, area=[-30, 30, 16, 50], seed=2, zones=[[-18, 28, 12, 1.0]]), dict(kinds=['bush', 'flower_patch'], n=30, area=[-12, 12, 6, 24], seed=3, layer='foreground')],
    subjects=dict(house=[[-4, 14, 0], [4, 14, 6.5]]), shots=[dict(id='wide', shot='WS', subject='house', az=20, el=6, purpose='the cottage in its landscape'), dict(id='low', shot='LOW', subject='house', az=-35, el=3, purpose='the cottage looms')]))
save('smoke_industrial', dict(id='smoke_industrial', template='industrial', theme='overcast', seed=42, res=[540, 960], ground=dict(kind='concrete', color='#8d8a84'), ridge_opts=dict(dist=200, base='#6f7f78', far='#aab5ba'),
    design=dict(purpose='a loading yard: warehouse, truck, barrels', mood='cold, working', layers='concrete yard (terrain), warehouse (main), truck + crates + barrels (support), fence (support), ridges'),
    assets=[dict(kind='warehouse', at=[0, 22], yaw=180, subject=True, clear=8), dict(kind='truck', at=[-6, 8], yaw=90, subject=True, clear=4), dict(kind='barrel', at=[5, 6]), dict(kind='barrel', at=[5.7, 6.4]), dict(kind='crate', at=[7, 9]), dict(kind='crate', at=[7.9, 9.3]), dict(kind='fence', at=[0, 3], opts=dict(L=14))],
    subjects=dict(yard=[[-9, 4, 0], [9, 24, 8]], truck=[[-8, 6, 0], [-4, 10, 2.9]]), shots=[dict(id='wide', shot='WS', subject='yard', az=15, el=8, purpose='the whole yard'), dict(id='truck', shot='MS', subject='truck', az=-30, el=4, purpose='the truck waits')]))
save('smoke_vehicle_exterior', dict(id='smoke_vehicle_exterior', template='vehicle_exterior', theme='warm_afternoon', seed=43, res=[540, 960], veg_area=[-40, 40, 8, 60], ridge_opts=dict(dist=180, base='#7a9166', far='#b6c2c8'),
    design=dict(purpose='a parked car beside a lamp and a tree', mood='quiet', layers='grass + gravel (terrain), car (main), lamp + sign (support), trees (vegetation), belt + ridges'),
    assets=[dict(kind='car', at=[0, 6], yaw=20, subject=True, clear=4, opts=dict(color='#b03a2e', interior=False)), dict(kind='lamp_post', at=[-5, 8]), dict(kind='sign_post', at=[6, 8]), dict(kind='tree_birch', at=[9, 14], opts=dict(h=7))],
    veg=[dict(kinds=['tree_oak', 'tree_birch'], n=16, area=[-30, 30, 14, 50], seed=4)], subjects=dict(car=[[-2.2, 4, 0], [2.2, 8, 1.7]]),
    shots=[dict(id='three_quarter', shot='MS', subject='car', az=35, el=6, purpose='the car, three quarter'), dict(id='low', shot='LOW', subject='car', az=-25, el=2, purpose='the car, low and heavy')]))
save('smoke_interaction', dict(id='smoke_interaction', template='character_interaction', theme='bright_day', seed=44, res=[540, 960], veg_area=[-30, 30, 4, 40], ridge_opts=dict(dist=170, base='#7a9166', far='#b6c2c8'),
    design=dict(purpose='two people talk on a park bench beside a sign', mood='warm, close', layers='lawn, bench + sign (support), trees (vegetation), belt + ridges'),
    assets=[dict(kind='bench', at=[0, 6], yaw=0, subject=True, clear=2.5), dict(kind='sign_post', at=[3.5, 6.5]), dict(kind='tree_oak', at=[-5, 10], opts=dict(h=7))],
    veg=[dict(kinds=['tree_oak', 'tree_birch'], n=12, area=[-25, 25, 12, 40], seed=6), dict(kinds=['bush'], n=14, area=[-10, 10, 8, 20], seed=7, layer='foreground')],
    subjects=dict(pair=[[-0.9, 6, 0], [0.9, 6, 1.4]], dad=[[-0.45, 6, 0.0], [-0.45, 6, 1.65]]), characters=[dict(id='dad', act='sit_chair', expr='worried', pos=[-0.45, 5.95, 0.48], face=[-0.45, -10], sit=True), dict(id='maya', act='sit_chair', expr='neutral', pos=[0.45, 5.95, 0.48], face=[0.45, -10], sit=True)],
    shots=[dict(id='two', shot='TWO', subject='pair', az=0, el=3, purpose='two people side by side'), dict(id='cu', shot='MCU', subject='dad', az=-15, el=2, purpose='his worry', screen=[0.5, 0.45])]))
