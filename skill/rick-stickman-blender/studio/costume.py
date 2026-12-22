"""costume: story year -> the kit wardrobe era + outfit per role, so characters wear what the period wore (kit: src/engine/chars/wardrobe/<era>.json via castparts.ts).
   costume.cast_for(year, roles) -> {who: dict(who=<kit character id>, cast=dict(era, outfit, body))} (goes into tools/kit_cast.CAST);  costume.check(cast, year) -> problems."""
import json, os, re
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
KIT_WHO = {'man': 'man', 'woman': 'youngwoman', 'kid': 'kid', 'cop': 'cop'}
def cast_for(year, roles):
    """roles = {id: dict(outfit='factory_worker', who='man', body={...})}"""
    era, gap = era_for_year(year); E = eras()[era]; out = {}
    for cid, r in roles.items():
        era = era_for_year(r.get('year', year))[0]; E = eras()[era]
        o = r.get('outfit') or list(E['outfits'])[0]
        if o not in E['outfits']: raise ValueError(f'{cid}: outfit {o} not in era {era}: {list(E["outfits"])}')
        out[cid] = dict(who=KIT_WHO.get(r.get('who', 'man'), r.get('who')), cast=dict(era=era, outfit=o, body=r.get('body', {})))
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
