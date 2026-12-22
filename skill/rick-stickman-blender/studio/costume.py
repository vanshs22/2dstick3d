"""costume: story year -> the kit wardrobe era + outfit per role, so characters wear what the period wore (kit: src/engine/chars/wardrobe/<era>.json via castparts.ts).
   costume.cast_for(year, roles) -> {who: dict(who=<kit character id>, cast=dict(era, outfit, body))} (goes into tools/kit_cast.CAST);  costume.check(cast, year) -> problems."""
import hashlib, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); WD = os.path.join(HERE, '..', '..', '..', 'experimental', 'mromi_style', 'kit', 'src', 'engine', 'chars', 'wardrobe')
def eras():
    out = {}
    for f in sorted(os.listdir(WD)):
        d = json.load(open(os.path.join(WD, f))); out[d['era']] = d
    return out
def era_for_year(year):
    E = eras()
    for k, d in E.items():
        if d['from'] <= year <= d['to']: return k, 0
    k = min(E, key=lambda k: min(abs(year - E[k]['from']), abs(year - E[k]['to']))); return k, min(abs(year - E[k]['from']), abs(year - E[k]['to']))
KIT_WHO = {'man': 'man', 'woman': 'youngwoman', 'kid': 'kid', 'boy': 'kid', 'girl': 'kid', 'cop': 'cop'}
WOMEN = ('lady', 'housewife', 'poodle', 'sundress', 'power_suit', 'hippie', 'preppy', 'maid')
def default_outfit(who, outfits):
    """a role that names no outfit still gets clothes of its own kind and time"""
    if who == 'girl' and 'girl_child' in outfits: return 'girl_child'
    f = lambda o: any(w in o for w in WOMEN); c = [o for o in outfits if 'child' in o] if who in ('kid', 'boy', 'girl') else [o for o in outfits if f(o)] if who == 'woman' else [o for o in outfits if not f(o) and 'child' not in o]
    return (c or [o for o in outfits if who != 'man' or not f(o)] or list(outfits))[0]
HAIR = dict(man=('part', 'slick', 'buzz', 'curly', 'part'), woman=('bob', 'wave', 'bun', 'long', 'ponytail'), kid=('kid',), boy=('kid', 'part', 'curly'), girl=('pigtails', 'bob', 'ponytail'))
def looks(cid, r):
    """a role that says nothing about hair or skin still looks like somebody: hair of his own kind, never the chalk white of an empty face, always the same for the same name"""
    who = r.get('who', 'man'); b = dict(r.get('body', {})); h = hashlib.md5(str(b.get('seed', cid)).encode()).digest()
    if who in HAIR: b.setdefault('hair', HAIR[who][h[0] % len(HAIR[who])]); b.setdefault('skin', round(.2 + .65 * h[1] / 255, 2))
    return b
def cast_for(year, roles):
    """roles = {id: dict(outfit='factory_worker', who='man', body={...})}"""
    era, gap = era_for_year(year); E = eras()[era]; out = {}
    for cid, r in roles.items():
        era = era_for_year(r.get('year', year))[0]; E = eras()[era]
        o = r.get('outfit') or default_outfit(r.get('who', 'man'), E['outfits'])
        if o not in E['outfits']: raise ValueError(f'{cid}: outfit {o} not in era {era}: {list(E["outfits"])}. Leave outfit out to get one that fits')
        out[cid] = dict(who=KIT_WHO.get(r.get('who', 'man'), r.get('who')), cast=dict(era=era, outfit=o, body=looks(cid, r)))
    return out, dict(era=era, gap_years=gap)
def check(cast, year):
    """period gate for costume: the wardrobe era must contain the year (gap > 0 is reported as a warning level problem)"""
    p = []
    for cid, c in cast.items():
        e = c['cast'] and c['cast'].get('era')
        if not e: p.append(f'{cid}: no era set: the character wears the default modern outfit'); continue
        d = eras().get(e); y = c.get('year', year)
        if not d or not (d['from'] <= y <= d['to']): p.append(f'{cid}: wardrobe era {e} does not cover {y}')
    return p
