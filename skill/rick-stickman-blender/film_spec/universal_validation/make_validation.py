"""Six validation scenes for the universal studio (none of them is the Model T story): 1905 street, 1940s interior, modern street, woodland, industrial hall, 1905 railway.
Each has wide / medium / close shots with explicit cameras solved by camera_grammar (+ fit_in_bounds for enclosed spaces). Writes:
   film/universal_validation/scene_specs/<id>.json, shots.json (for the cast dump), cast.json
Run:  python3 film_spec/universal_validation/make_validation.py   then   python3 studio/studio.py cast film/universal_validation film_spec/universal_validation/cast"""
import os, sys, json, copy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'studio'))
import camera_grammar as cg
OUT = os.path.join(ROOT, 'film', 'universal_validation'); CAST_DIR = os.path.join(HERE, 'cast')
ASP = 540 / 960
CAST = {'gentleman': dict(who='man', cast=dict(era='1910s', outfit='gentleman', body=dict(seed='gent1', height=1.04))), 'lady': dict(who='youngwoman', cast=dict(era='1910s', outfit='lady', body=dict(seed='lady1', height=0.8))),
        'husband': dict(who='man', cast=dict(era='1940s', outfit='husband', body=dict(seed='husb1', height=1.02))), 'housewife': dict(who='youngwoman', cast=dict(era='1940s', outfit='housewife', body=dict(seed='wife1', height=0.8))),
        'worker': dict(who='man', cast=dict(era='1910s', outfit='factory_worker', body=dict(seed='ford_worker', height=0.98)))}   # dad / maya come from kit_cast.CAST (today)
def person(x, y, h=1.75): return [[x, y, 0.0], [x, y, h]]
def box(x0, y0, z0, x1, y1, z1): return [[x0, y0, z0], [x1, y1, z1]]
def shot(id, code, subj, pts, az, el, purpose, bounds=None, lens=None, chars=None, screen=(0.5, 0.5)):
    c = cg.place(code, pts, az=az, el=el, aspect=ASP, purpose=purpose, screen=screen, lens=lens); note = ''
    if bounds: c, note = cg.fit_in_bounds(c, pts, bounds)
    cam = dict(loc=[round(v, 3) for v in c['loc']], target=[round(v, 3) for v in c['target']], lens=c['lens'], fstop=c['fstop'], focus=round(c.get('focus', 8.0), 3))
    return dict(id=id, shot=code, subject=subj, camera=cam, purpose=purpose, chars=chars or [], note=note)
def wide(id, subj, near, far, purpose, chars=None, **k):
    """establishing shot on the crane recipe (camera_grammar.crane): the place runs up the portrait frame"""
    c = cg.crane(near, far, aspect=ASP, purpose=purpose, **k); return dict(id=id, shot='EWS', subject=subj, camera={q: (list(c[q]) if q in ('loc', 'target') else c[q]) for q in ('loc', 'target', 'lens', 'fstop', 'focus')}, purpose=purpose, chars=chars or [], note=f"crane pitch {c['pitch']}")
def ch(cid, x, y, act='stand', expr='neutral', face=None): return dict(id=cid, act=act, expr=expr, pos=[x, y, 0.0], face=face or [x + 5, y])

SPECS = {}
# 1 ---- 1905 street: cobbles, gas lamps, shopfronts, telegraph, horse carriage, hand cart, churns. No motor car (Model T is 1908+)
shops = [dict(kind='period_shopfront', at=[x, 6.6], yaw=0, opts=dict(seed=i + 1), clear=0.0) for i, x in enumerate((-24, -17, -10, -3, 4, 11, 18))]
street = dict(id='street_1905', template='village', theme='warm_afternoon', seed=51, res=[540, 960], road=dict(kind='cobble_road', L=100, W=6.0), veg_area=[-50, 50, 16, 60], bg_trees=False, fg_cover=False, ridge_opts=dict(dist=210, base='#8a9a78', far='#c8c4b8'),
    design=dict(purpose='an English-style high street c.1905: cobbles, gas light, shopfronts, a horse carriage', mood='warm afternoon', layers='cobbles+pavement (terrain), shopfronts (main), lamps poles carts churns (support), ridge (background)'), subject_clear=1.0, corridor=0.9, clear_view=False,
    assets=shops + [dict(kind='period_shopfront', at=[x, -9.6], yaw=180, opts=dict(seed=i + 11, wall_col=c, fascia=f, sign=t)) for i, (x, c, f, t) in enumerate(((-6, '#9a5a40', '#5a1f1f', 'E. PRICE  DRAPER'), (1, '#8a7a60', '#1f2f4a', 'BELL & SON  CHEMIST'), (8, '#a0563e', '#3a2a1a', 'J. COLE  BAKER'), (15, '#7a4236', '#1f3a2c', 'HART  IRONMONGER'), (22, '#93583f', '#4a2a10', 'T. WARD  TOBACCO')))] + [dict(kind='gas_lamp', at=[x, -3.7], yaw=0) for x in (-16, -2, 12)] + [dict(kind='gas_lamp', at=[x, 3.7], yaw=180) for x in (-9, 5, 19)] + [dict(kind='telegraph_pole', at=[x, 4.9], yaw=0) for x in (-20, 14)]
        + [dict(kind='horse_carriage', at=[2.0, -1.4], yaw=0, subject=True, clear=3.0), dict(kind='hand_cart', at=[-8.0, 4.0], yaw=15), dict(kind='milk_churn', at=[-10.4, 4.2]), dict(kind='milk_churn', at=[-10.9, 4.0]), dict(kind='barrel', at=[7.2, 4.3])],
    subjects=dict(street=box(-24, -4, 0, 20, 8, 8), carriage=box(-0.5, -2.5, 0, 6.2, -0.3, 2.4), shopfront=box(-5, 6, 0, 6, 8, 5), gent=person(-4.5, 3.6), lamp=box(-2.4, -4.2, 0, -1.6, -3.2, 4.1)))
gent = ch('gentleman', -4.6, 3.6, 'stand', 'neutral', face=[0.0, 0.0]); lady = ch('lady', -3.4, 3.6, 'stand', 'happy', face=[-4.6, 3.6])
street['_shots'] = [wide('wide', 'street', (-8, 0), (24, 0), 'geography of the street: both rows, lamps, depth', chars=[gent, lady], height=5.5, back=8, horizon=0.78, side=0.6), shot('medium', 'MWS', 'carriage', street['subjects']['carriage'] + [tuple(p) for p in street['subjects']['gent']], -58, 3, 'carriage and the couple on the pavement', chars=[gent, lady]),
                    shot('close', 'MCU', 'gent', street['subjects']['gent'], -20, 2, 'the gentleman, shopfront behind him', chars=[gent, lady])]
SPECS['street_1905'] = street
# 2 ---- 1940s living room
roomB = [-2.3, 2.3, -3.6, 3.8, 0.25, 2.3]
room = dict(id='interior_1940s', template='interior', theme='warm_interior', seed=52, res=[540, 960], room=[5.0, 4.6, 2.7], floor='wood', floor_col='#8a5a34', wall_col='#c9b48a', window=['right', 2.0, 0.95, 1.5, 1.2],
    design=dict(purpose='a 1940s parlour with a wireless set, telephone, tungsten lamps', mood='warm evening domestic', layers='room shell (geography), sideboard armchair (main), radio phone lamp (props), pendant (lighting)'), subject_clear=0.8, corridor=0.8,
    assets=[dict(kind='sideboard', at=[-1.0, 4.2], yaw=0, clear=0.3), dict(kind='bakelite_radio', at=[-1.3, 4.2], z=0.9), dict(kind='rotary_phone', at=[-0.4, 4.2], z=0.9), dict(kind='table_lamp_tungsten', at=[0.1, 4.2], z=0.9), dict(kind='armchair_1940s', at=[1.4, 2.4], yaw=200, clear=0.3), dict(kind='pendant_lamp', at=[0.0, 2.3], z=2.7),
            dict(kind='rug', at=[0.0, 2.4], opts=dict(w=2.6, d=1.8)), dict(kind='picture', at=[-1.0, 4.45], z=1.5), dict(kind='plant', at=[-2.0, 3.9])],
    subjects=dict(room=box(-1.8, 1.0, 0, 1.8, 4.3, 2.3), radio=box(-1.6, 4.0, 0.9, -1.0, 4.4, 1.2), wife=person(-0.6, 2.8, 1.62)))
wife = ch('housewife', -0.6, 2.9, 'stand', 'neutral', face=[-1.3, 4.2]); husb = ch('husband', 1.4, 1.9, 'stand', 'neutral', face=[-0.6, 2.9])
room['_shots'] = [shot('wide', 'MWS', 'room', room['subjects']['room'], 8, 6, 'the whole parlour: sideboard, armchair, rug, lamp', bounds=roomB, chars=[wife, husb]), shot('medium', 'MS', 'wife', room['subjects']['wife'], 75, 3, 'the housewife listening to the radio', bounds=roomB, chars=[wife, husb]),
                  shot('close', 'CU', 'radio', room['subjects']['radio'], 12, 8, 'the Bakelite wireless set', bounds=roomB, chars=[])]
SPECS['interior_1940s'] = room
# 3 ---- modern urban street (roadside template, kerbs added by assets)
mod = dict(id='street_modern', template='roadside', theme='bright_day', seed=53, res=[540, 960], road=dict(L=120, W=7.0, urban=True), clear_view=False, bg_trees=False, fg_cover=False, veg_area=[-60, 60, 12, 60], ridge_opts=dict(dist=200, base='#8c9aa6', far='#c4ced8'),
    design=dict(purpose='a modern city street: traffic light, LED lamps, glass towers, bus stop, cars', mood='bright day', layers='asphalt (terrain), cars towers (main), signals lamps stop bin cafe (support), ridge (background)'), subject_clear=1.0, corridor=0.9,
    assets=[dict(kind='modern_sedan', at=[-4.0, -1.8], yaw=0, subject=True, clear=3.0, opts=dict(color='#b3342a')), dict(kind='modern_sedan', at=[9.0, 1.8], yaw=180, opts=dict(color='#2f4f7f')), dict(kind='traffic_light', at=[6.0, -4.7], yaw=0), dict(kind='street_light_led', at=[-12, -4.9], yaw=0), dict(kind='street_light_led', at=[16, -4.9], yaw=0),
            dict(kind='glass_tower', at=[-14, 26]), dict(kind='glass_tower', at=[12, 32]), dict(kind='glass_tower', at=[34, 24]), dict(kind='bus_stop', at=[-6, -5.6], yaw=0), dict(kind='bin_street', at=[-1.8, -5.4]), dict(kind='cafe_table', at=[2.4, -6.2]), dict(kind='cafe_table', at=[3.6, -6.4]), dict(kind='neon_sign', at=[-5.8, -6.4], z=2.4)],
    subjects=dict(street=box(-18, -7, 0, 20, 8, 12), sedan=box(-6.3, -2.8, 0, -1.7, -0.8, 1.7), signal=box(5.5, -5.2, 0, 6.5, -4.2, 5.2), dad=person(0.0, -5.6, 1.78)))
dad = ch('dad', 0.0, -5.6, 'walk', 'neutral', face=[10, -5.6]); maya = ch('maya', -1.2, -5.6, 'walk', 'happy', face=[10, -5.6])
mod['_shots'] = [wide('wide', 'street', (-8, 0), (30, 0), 'the street: cars, signals, towers, bus stop', chars=[dad, maya], height=6.0, back=9, horizon=0.75, side=1.0), shot('medium', 'MWS', 'sedan', mod['subjects']['sedan'], -55, 3, 'the red sedan at the lights', chars=[dad, maya]), shot('close', 'MCU', 'dad', mod['subjects']['dad'], -20, 2, 'father and daughter walking by', chars=[dad, maya])]
SPECS['street_modern'] = mod
# 4 ---- woodland (existing forest generator, new walker + shots)
fo = json.load(open(os.path.join(HERE, '..', 'forest', 'forest_summer.json'))); fo = copy.deepcopy(fo); fo['id'] = 'woodland'; fo['seed'] = 54
fo['design']['purpose'] = 'a summer woodland path: oak maple birch, shrubs, grass, light litter'; fo['_shots'] = None
SPECS['woodland'] = fo
# 5 ---- industrial hall (brick mill): shafting, belt machines, boiler, workbench, storage
hall = dict(id='factory_hall', template='interior', theme='factory_daylight', seed=55, res=[540, 960], room=[14, 36, 7.0], shell=dict(type='factory_hall', w=14, d=36, h=7.0, variant='brick_mill', seed=21),
    design=dict(purpose='a brick-mill workshop with belt-driven machinery, a boiler and a workbench', mood='dusty daylight', layers='hall shell (geography), machines boiler (main), bench storage tools (support), shafting pipes (overhead)'), subject_clear=1.0, corridor=0.9,
    assets=[dict(kind='belt_machine', at=[-5.5, y], yaw=90) for y in (8, 13, 18)] + [dict(kind='belt_machine', at=[5.5, y], yaw=-90) for y in (10, 16)] + [dict(kind='boiler', at=[0, 33.0], yaw=90, subject=True), dict(kind='workbench', at=[5.6, 24], yaw=-90), dict(kind='parts_bin', at=[4.0, 12]), dict(kind='crate_stack', at=[-5.7, 25], yaw=8), dict(kind='barrel', at=[-5.8, 28]), dict(kind='tool_rack', at=[6.4, 27], yaw=-90), dict(kind='factory_clock', at=[0, 35.8], z=4.8, opts=dict(r=0.5))],
    subjects=dict(hall=box(-5, 4, 0, 5, 30, 4), machine=box(-6.4, 12.3, 0, -4.6, 13.7, 2.2), boiler=box(-2.4, 31.5, 0, 2.4, 34.5, 3.0), worker=person(-3.4, 13.0, 1.7)))
wk = ch('worker', -3.4, 13.0, 'point', 'neutral', face=[-5.5, 13])
hb = [-6.0, 6.0, 0.9, 34.5, 0.25, 5.8]
hall['_shots'] = [shot('wide', 'WS', 'hall', hall['subjects']['hall'], -6, 3, 'the working hall: shafting, machines, boiler at the end', bounds=hb, chars=[wk]), shot('medium', 'MWS', 'machine', hall['subjects']['machine'] + [tuple(p) for p in hall['subjects']['worker']], 25, 3, 'the worker at his belt-driven machine', bounds=hb, chars=[wk]),
                  shot('close', 'MS', 'boiler', hall['subjects']['boiler'], 38, 3, 'the boiler: riveted shell, gauge, pipework', bounds=hb)]
SPECS['factory_hall'] = hall
# 6 ---- 1905 railway: canopy platform, locomotive, carriage, semaphore, water tower
rw = dict(id='railway_1905', template='village', theme='warm_afternoon', seed=56, res=[540, 960], road=dict(kind='cobble_road', L=0.2, W=0.2), veg_area=[-60, 60, 18, 60], bg_trees=False, fg_cover=False, ridge_opts=dict(dist=220, base='#7d9468', far='#b3c0cc'),
    design=dict(purpose='a country station c.1905: platform canopy, steam locomotive, carriage, semaphore signal, water tower', mood='soft afternoon', layers='track platform (terrain), loco carriage canopy (main), signal tower (support), ridge (background)'), subject_clear=1.0, corridor=0.9,
    assets=[dict(kind='station_canopy', at=[0, 7.5], yaw=0), dict(kind='steam_loco', at=[-9.0, 0.0], yaw=0, subject=True, clear=4.0), dict(kind='carriage', at=[7.0, 0.0], yaw=0), dict(kind='semaphore_signal', at=[-24, -3.2]), dict(kind='water_tower', at=[22, 12]), dict(kind='milk_churn', at=[-3.0, 5.0]), dict(kind='hand_cart', at=[3.0, 5.2], yaw=10), dict(kind='gas_lamp', at=[-8, 4.2]), dict(kind='gas_lamp', at=[10, 4.2])],
    subjects=dict(station=box(-22, -4, 0, 18, 10, 9), loco=box(-14, -1.5, 0, -3.5, 1.5, 4.2), cab=box(-10, -1.4, 0.8, -6, 1.4, 3.8), man=person(-2.0, 4.6, 1.78)))
rg = ch('gentleman', -2.0, 4.6, 'stand', 'neutral', face=[-9, 0])
rw['_shots'] = [wide('wide', 'station', (-14, 2.5), (14, 2.5), 'the station: loco, carriage, canopy, signal, water tower', chars=[rg], height=6.5, back=6, horizon=0.82, side=1.0), shot('medium', 'MWS', 'loco', rw['subjects']['loco'], -35, 3, 'the locomotive at the platform', chars=[rg]),
                shot('close', 'MCU', 'cab', rw['subjects']['cab'], -50, 2, 'the cab: boiler end, brass, handrails')]
SPECS['railway_1905'] = rw


BOUNDS = {'interior_1940s': roomB, 'factory_hall': hb}


def woodland_shots():
    fo = SPECS['woodland']; sub = fo['subjects']['walker']
    S = [shot('wide', 'WS', 'walker', sub, 14, 4, 'the path through the wood', chars=[ch('dad', 0.0, 8.0, 'walk', 'neutral', face=[10, 8.0])]), shot('medium', 'MWS', 'walker', sub, -6, 2, 'dad walking', chars=[ch('dad', 0.0, 8.0, 'walk', 'neutral', face=[10, 8.0])]), shot('close', 'MCU', 'walker', sub, 10, 2, 'a close look', chars=[ch('dad', 0.0, 8.0, 'walk', 'neutral', face=[10, 8.0])])]
    fo['_shots'] = S; fo['characters'] = []; return S


def main():
    woodland_shots(); os.makedirs(os.path.join(OUT, 'scene_specs'), exist_ok=True); allshots = []
    for sid, sp in SPECS.items():
        sp = copy.deepcopy(sp); S = sp.pop('_shots'); sp['cast_dir'] = CAST_DIR; sp['characters'] = []; sp['bounds'] = BOUNDS.get(sid)
        sp['shots'] = [dict(id=s['id'], shot=s['shot'], subject=s['subject'], camera=s['camera'], purpose=s['purpose'], chars=s['chars']) for s in S]
        json.dump(sp, open(os.path.join(OUT, 'scene_specs', sid + '.json'), 'w'), indent=1)
        for s in S: allshots.append(dict(id=f'{sid}__{s["id"]}', camera=dict(loc=s['camera']['loc']), characters={c['id']: dict(act=c['act'], expr=c['expr'], pos=c['pos'], face=c['face']) for c in s['chars']}, note=s['note']))
        print(sid, [(s['id'], s['camera']['lens'], s['note']) for s in S])
    json.dump(allshots, open(os.path.join(OUT, 'shots.json'), 'w'), indent=1); json.dump(CAST, open(os.path.join(OUT, 'cast.json'), 'w'), indent=1)
if __name__ == '__main__': main()
