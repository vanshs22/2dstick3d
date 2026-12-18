"""asset_plan: for every object a film needs decide REUSE / FIND_LICENSED / ADAPT / PROCEDURAL / MODEL / NEW_SPECIALISED (spec section 6.1), and attach the hero modelling checklist (6.2).
   plan(needs, year) -> list of decisions. needs = [{id, what, category, importance: hero|support|background, kind?, min_dist_m?}]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import catalogue as cat, period_db as pdb
HERO_STEPS = ['reference collection (period_reference.json)', 'object analysis (parts + how it is constructed)', 'silhouette design', 'proportion spec (dimensions_m)', 'primary geometry', 'secondary geometry', 'tertiary detail', 'material assignment (materials_lib kinds)',
              'texture work (bump/variation/wear)', 'lighting test (asset_sheet.py)', 'close-up validation (hero_preview.py)', 'multi-angle validation', 'export validation (export_assets.py + qa_gates.fix_zfight)']
EXTERNAL = [('EL4CTEO/blender-skills', 'MIT', 'workflow reference only'), ('InvincibleXray/blender-3d-asset', 'MIT', 'procedural asset recipes'), ('Poly Haven / ambientCG', 'CC0', 'textures and HDRIs when a texture beats a procedural one')]
def plan(needs, year):
    out = []
    for n in needs:
        k = n.get('kind'); hits = cat.search(category=n.get('category'), year=year)
        exact = [a for a in cat.load() if a['id'] == k]
        if exact and (exact[0]['era_window'] is None or exact[0]['era_window'][0] <= year <= exact[0]['era_window'][1]):
            d = dict(decision='REUSE', kind=k, why='approved catalogue asset valid for ' + str(year))
        elif exact:
            alt = [a['id'] for a in hits if a['id'] != k][:3]; d = dict(decision='ADAPT' if alt else 'NEW_SPECIALISED', kind=k, why=f'{k} is outside its era window for {year}', alternatives=alt)
        else:
            same = [a['id'] for a in hits if n.get('category') in a['tags']][:3]
            if same and n.get('importance') != 'hero': d = dict(decision='ADAPT', kind=same[0], why='close family member in catalogue', alternatives=same)
            elif n.get('importance') == 'hero': d = dict(decision='MODEL', kind=k or n['id'], why='no catalogue asset for a hero object: model it', steps=HERO_STEPS, references_needed=True)
            else: d = dict(decision='PROCEDURAL', kind=k or n['id'], why='background object: parametric builder')
        d.update(id=n['id'], what=n.get('what', ''), importance=n.get('importance', 'support'), licence='project-original' if d['decision'] != 'FIND_LICENSED' else 'CHECK: ' + EXTERNAL[0][1]); out.append(d)
    return out
