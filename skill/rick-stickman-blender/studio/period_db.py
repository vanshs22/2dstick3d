"""period_db: era knowledge base + anachronism checker. Pure python (no bpy).
   period_db.era_for(year) -> era id;  period_db.spec(year, region) -> period.json dict;
   period_db.check_kinds(kinds, year) -> list of problems;  period_db.check_text(text, year) -> problems.
Every catalogue kind carries an era window in ERA_KINDS (None = timeless). A kind used outside its window is an anachronism error."""
ERAS = {
 'medieval':  dict(span=(900, 1500), light=['sun', 'candle', 'torch', 'oil lamp'], power='none',
    transport=['walking', 'horse', 'cart', 'sailing ship'], buildings=['timber frame', 'stone keep', 'thatch cottage'],
    clothing=['tunic', 'hose', 'cloak', 'hood', 'linen dress'], materials=['timber', 'stone', 'thatch', 'wool', 'iron'],
    signs='painted guild signs, no printed lettering', palette=['#7a6a50', '#5a6a45', '#8a7a62']),
 'victorian': dict(span=(1837, 1900), light=['sun', 'gas lamp', 'oil lamp', 'candle'], power='steam, gas',
    transport=['horse carriage', 'steam locomotive', 'steamship', 'omnibus'], buildings=['brick terrace', 'mill', 'railway station'],
    clothing=['frock coat', 'top hat', 'bustle dress', 'bonnet'], materials=['brick', 'cast iron', 'slate', 'wool'],
    signs='painted serif signboards', palette=['#6e5a48', '#4a4640', '#8c7a5c']),
 'edwardian_1900s': dict(span=(1900, 1914), light=['sun', 'gas lamp', 'early electric bulb (rare, urban)', 'oil lamp'], power='steam, gas, early electric',
    transport=['horse carriage', 'horse cart', 'early automobile (Model T class, open touring body)', 'steam locomotive', 'tram', 'bicycle'],
    buildings=['brick shopfront with cornice and sash windows', 'cobbled street', 'brick factory with saw-tooth roof', 'railway station with canopy'],
    clothing=['bowler hat', 'flat cap', 'waistcoat and jacket', 'long skirt', 'apron', 'boots'], materials=['brick', 'cast iron', 'cobblestone', 'wood', 'wool', 'brass'],
    signs='hand-painted serif lettering, gilt on dark fascia', palette=['#7a5a44', '#4a4a48', '#9a8a6a', '#3a3a38']),
 '1920s_30s': dict(span=(1920, 1939), light=['sun', 'electric bulb', 'neon (late)'], power='electric',
    transport=['sedan with running boards', 'bus', 'tram', 'steam locomotive', 'biplane'], buildings=['art deco facade', 'brick', 'cinema'],
    clothing=['fedora', 'cloche hat', 'suit with waistcoat', 'drop-waist dress'], materials=['brick', 'steel', 'bakelite', 'chrome'],
    signs='art deco lettering, enamel signs', palette=['#6a5a4a', '#3c4a52', '#a08a62']),
 '1940s': dict(span=(1940, 1949), light=['sun', 'tungsten bulb', 'table lamp', 'pendant lamp', 'blackout curtains'], power='electric (mains)',
    transport=['rounded sedan', 'truck', 'bus', 'steam locomotive', 'bicycle'], buildings=['terrace house', 'brick', 'prefab'],
    clothing=['tailored suit', 'trilby', 'tea dress', 'utility coat', 'headscarf'], materials=['wood', 'bakelite', 'enamel', 'wallpaper', 'linoleum'],
    signs='enamel signs, hand lettering, ration posters', palette=['#7a6a4c', '#6a7a68', '#9a5a44']),
 '1970s': dict(span=(1965, 1979), light=['tungsten', 'fluorescent', 'sodium streetlight'], power='electric',
    transport=['boxy sedan', 'estate car', 'diesel train', 'bus'], buildings=['concrete block', 'brick', 'high-rise estate'],
    clothing=['flared trousers', 'wide collars', 'knit sweater'], materials=['formica', 'vinyl', 'plastic', 'concrete', 'teak'],
    signs='sans-serif plastic signs', palette=['#a8743f', '#6a7a3a', '#c08a2a']),
 'modern': dict(span=(2000, 2100), light=['led', 'sodium', 'neon', 'daylight'], power='electric grid',
    transport=['sedan', 'suv', 'bus', 'tram', 'metro', 'bicycle', 'e-scooter'], buildings=['glass tower', 'concrete', 'apartment block', 'shopfront with LED signs'],
    clothing=['jeans', 'jacket', 'hoodie', 'sneakers', 'suit'], materials=['glass', 'steel', 'concrete', 'plastic', 'asphalt'],
    signs='LED signs, sans-serif brand typography, traffic signals', palette=['#5a6068', '#8a8e92', '#c4262a']),
}
ALIASES = {'edwardian': 'edwardian_1900s', '1905': 'edwardian_1900s', '1913': 'edwardian_1900s', '1950s': '1940s'}
# kind -> (first_year, last_year)  None = timeless. Used by check_kinds and by catalogue.json.
ERA_KINDS = {
 'kahn_factory': (1905, 1960), 'factory_clock': (1880, 1960), 'workbench': (1880, 1990), 'parts_bin': (1890, 1990), 'crate_stack': (1850, 2030), 'barrel': (1700, 2030), 'tool_rack': (1880, 2030), 'line_shaft': (1850, 1925), 'flywheel_magneto': (1905, 1935), 'horse_carriage': (1700, 1925), 'model_t_car': (1908, 1927), 'gas_lamp': (1815, 1930), 'period_shopfront': (1880, 1925), 'cobble_road': (1700, 1935),
 'telegraph_pole': (1850, 1960), 'milk_churn': (1850, 1960), 'hand_cart': (1500, 1960), 'sawtooth_factory': (1850, 1950), 'boiler': (1800, 2100),
 'belt_machine': (1850, 1935), 'assembly_line': (1913, 2100), 'chimney_stack': (1780, 2100), 'steam_loco': (1804, 1965), 'carriage': (1830, 1975),
 'station_canopy': (1850, 1950), 'semaphore_signal': (1840, 1980), 'water_tower': (1850, 2100), 'bakelite_radio': (1925, 1955), 'rounded_fridge': (1935, 1960),
 'enamel_cooker': (1920, 1960), 'armchair_1940s': (1930, 1955), 'sideboard': (1850, 1970), 'rotary_phone': (1920, 1985), 'pendant_lamp': (1900, 2100),
 'table_lamp_tungsten': (1900, 2100), 'modern_sedan': (1995, 2100), 'traffic_light': (1920, 2100), 'street_light_led': (2010, 2100), 'glass_tower': (1990, 2100),
 'bus_stop': (1950, 2100), 'bin_street': (1990, 2100), 'neon_sign': (1930, 2100), 'cafe_table': (1900, 2100), 'lamp_post': (1920, 2100), 'car': (1990, 2100),
 'truck': (1930, 2100), 'fridge': (1930, 2100), 'stove': (1900, 2100), 'mailbox': (1900, 2100), 'sign_post': (1920, 2100),
 'hoist': (1840, 1900), 'leaf_spring': (1800, 2100), 'lift_modern': (1970, 2100), 'church': (1200, 2100), 'shop_modern': (1970, 2100), 'cabin': (1700, 2100), 'barn': (1700, 2100), 'windpump': (1860, 2000), 'lighthouse': (1750, 2100), 'palm': (0, 2100), 'parasol': (1880, 2100), 'towel': (1850, 2100), 'rowboat': (1500, 2100), 'hay_bale': (1870, 2100), 'luggage': (1850, 1960), 'bench_lab': (1850, 2100), 'flasks': (1850, 2100), 'petri_dish': (1887, 2100), 'soda_glass': (1850, 2100), 'germ_wall': (0, 2100), 'bed': (1850, 2100), 'blackboard': (1801, 2100), 'shavings': (0, 2100), 'bookcase': (1600, 2100), 'letters': (1500, 2100),
}
FORBIDDEN_WORDS = {  # words in narration/props that cannot exist before a year
 'smartphone': 2007, 'television': 1930, 'tv': 1930, 'computer': 1946, 'plastic': 1907, 'asphalt road': 1900, 'traffic light': 1920, 'led': 1962, 'internet': 1983,
 'automobile': 1886, 'airplane': 1903, 'aeroplane': 1903, 'radio': 1895, 'jeans': 1873, 'zip': 1913, 'refrigerator': 1913, 'electric streetlight': 1880}
def era_for(year):
    year = int(year)
    for k, e in ERAS.items():
        if e['span'][0] <= year <= e['span'][1]: return k
    return min(ERAS, key=lambda k: min(abs(year - ERAS[k]['span'][0]), abs(year - ERAS[k]['span'][1])))
def spec(year, region='', notes=''):
    k = era_for(year); e = dict(ERAS[k]); e.update(year=int(year), era=k, region=region, notes=notes); return e
def check_kinds(kinds, year):
    out = []
    for k in kinds:
        w = ERA_KINDS.get(k)
        if w and not (w[0] <= year <= w[1]): out.append(f'ANACHRONISM {k}: exists {w[0]}-{w[1]}, scene year {year}')
        if not w and k not in ('tree_oak', 'tree_pine', 'tree_birch', 'tree_poplar', 'bush', 'flower_patch', 'table', 'chair', 'sofa', 'counter', 'shelf', 'fence', 'crate', 'barrel', 'bench', 'house', 'shop', 'warehouse', 'road', 'cup', 'pot', 'plant', 'picture', 'clock', 'rug', 'tiles', 'tuft', 'fern', 'log', 'stump', 'rock', 'sapling', 'litter'):
            out.append(f'UNCLASSIFIED {k}: no era window; add to ERA_KINDS')
    return out
def check_text(text, year):
    t = text.lower(); return [f'ANACHRONISM word "{w}" (first {y}) in text, scene year {year}' for w, y in FORBIDDEN_WORDS.items() if f' {w} ' in f' {t} ' and year < y]
