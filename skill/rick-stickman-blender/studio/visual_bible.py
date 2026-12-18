"""visual_bible: decide the render style from the story and write VISUAL_BIBLE.md + visual_bible.json. Pure python."""
import json, os
from period_db import spec as period_spec
STYLE_RULES = [  # (test, style, why)
 (lambda b: b.get('audience') == 'kids' or b.get('tone') == 'playful', 'stylised_3d', 'playful tone: simplified forms, saturated clean colour'),
 (lambda b: b.get('realism') == 'high', 'photoreal_3d', 'author requested high realism'),
 (lambda b: b.get('year', 2026) < 1950 and b.get('kind') in ('history', 'invention', 'engineering', 'transportation', 'true_event'), 'cinematic_semi_realistic', 'historical reconstruction: believable period construction, painterly grade, cartoon characters kept as the one stylised layer'),
]
def decide(b):
    for t, s, why in STYLE_RULES:
        if t(b): return s, why
    return 'stylised_3d', 'default'
GRADES = {'edwardian_1900s': dict(grade='warm sepia-leaning, lifted blacks, low saturation (0.8), soft haze', haze='#cdbfa6', rig='golden_hour', sat=0.82),
          '1940s': dict(grade='warm tungsten interiors, muted teal shadows', haze='#bfb7a4', rig='interior_warm', sat=0.85), 'modern': dict(grade='neutral, clean contrast', haze='#c8d4e0', rig='bright_day', sat=1.0),
          'victorian': dict(grade='cold grey-brown, soot haze', haze='#a8a49a', rig='overcast', sat=0.7), '1970s': dict(grade='warm saturated, slightly faded', haze='#d8c8a0', rig='bright_day', sat=0.95)}
def make(brief, story, characters, locations, out_dir):
    per = period_spec(brief['year'], brief.get('region', '')); style, why = decide(brief); g = GRADES.get(per['era'], GRADES['modern'])
    vb = dict(style=style, style_reason=why, period=per['era'], year=brief['year'], palette=per['palette'], grade=g, character_style='existing illustrated cast cards (kit_cast); costume props from the period list', environment_style='procedural hero construction with real materials; period asset families only',
        material_rules=['no flat single-colour props: every surface has roughness + normal/bump', 'period materials: ' + ', '.join(per['materials'])], lighting=g['rig'] + ' ; sources allowed: ' + ', '.join(per['light']),
        camera_language='shot size follows information: wide for geography, close for faces and mechanisms; slow pushes for dread, static for facts', detail='hero objects 12-step modelling; background simplified at distance',
        continuity=['same light direction within a location', 'one colour grade per film', 'characters keep costume per scene'], forbidden=['modern vehicles', 'modern signage', 'plastic objects', 'LED lighting'] if brief['year'] < 1950 else [],
        characters=[c['id'] + ': ' + c['costume'] for c in characters], locations=[l['id'] + ': ' + l['summary'] for l in locations])
    os.makedirs(out_dir, exist_ok=True); json.dump(vb, open(os.path.join(out_dir, 'visual_bible.json'), 'w'), indent=1)
    md = f"# VISUAL BIBLE: {story['title']}\n\nYear {brief['year']} ({per['era']}), {brief.get('region','')}.\n\n**Style:** {style}. {why}.\n\n"
    for k in ('palette', 'grade', 'character_style', 'environment_style', 'material_rules', 'lighting', 'camera_language', 'detail', 'continuity', 'forbidden', 'characters', 'locations'):
        v = vb[k]; md += f"## {k.replace('_', ' ').title()}\n" + ('\n'.join('- ' + str(x) for x in v) if isinstance(v, list) else (json.dumps(v) if isinstance(v, dict) else str(v))) + '\n\n'
    open(os.path.join(out_dir, 'VISUAL_BIBLE.md'), 'w').write(md); return vb
