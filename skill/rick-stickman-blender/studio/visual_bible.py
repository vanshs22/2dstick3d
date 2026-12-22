"""visual_bible: decide the render style from the story and write VISUAL_BIBLE.md + visual_bible.json. Pure python."""
import json, os
from period_db import spec as period_spec
STYLE_RULES = [  # (test, style, why)
 (lambda b: b.get('audience') == 'kids' or b.get('tone') == 'playful', 'stylised_3d', 'playful tone: simplified forms, saturated clean colour'),
 (lambda b: b.get('realism') == 'high', 'photoreal_3d', 'author requested high realism'),
 (lambda b: b.get('year', 2026) < 1950 and b.get('kind') in ('history', 'invention', 'engineering', 'transportation', 'true_event'), 'cinematic_semi_realistic', 'historical reconstruction: believable period construction, painterly grade, cartoon characters kept as the one stylised layer'),
]
CORE = [   # layer 1: true in every film of the studio, whatever the story. A film adds layers above it and may never contradict it
 'people are the studio cast cards: round head, thick ink line, cloth that takes light; the world around them is real 3D',
 'one key light per place, a visible source for it, soft bounce everywhere else, a contact shadow under everything that stands',
 'every surface has a picture, roughness and relief; glass is see-through and mirrors; leaves are single leaves; closed shapes have rounded edges',
 'three depths in every wide: something near, the subject, something far in haze', 'vertical 9:16; face and hands clear of the caption band', 'one idea per shot; the picture shows the word as it is said']
MOVES = ['every action has four parts: prepare, act, react, settle', 'feet stay on the ground they stand on; a hand touches what it holds', 'nobody freezes: breath, blink and weight shift while listening', 'the camera moves for a reason named in the shot, and eases in and out']
def layers(b, per, g, style, story, chars, locs, forbidden):
    """ten layers, general to particular. Each names what it fixes and what checks it; a later layer refines, never overrules, the one above"""
    L = lambda name, rules, check: dict(layer=name, rules=rules, checked_by=check); light = sorted({str(l.get('light', g['rig'])) for l in locs}); yr = sorted({l.get('year', b['year']) for l in locs})
    return [L('core identity', CORE, 'film3d/gate.py and a look at every frame'), L('character', [c['id'] + ': ' + c['costume'] + (f" ({c['distinctive']})" if c.get('distinctive') else '') for c in chars] + ['hat or hair plus one colour tells each person apart at thumbnail size'], 'cast sheet, tools/contacts.py'),
        L('world', [l['id'] + ': ' + l['summary'] for l in locs], 'tools/qa_gates.py, film3d/gate.py'), L('object', ['hero objects are modelled from a reference in twelve steps and seen from four sides before use', 'moving parts are separate and pivot where the real ones do'], 'tools/asset_review.py'),
        L('materials', ['period materials: ' + ', '.join(per['materials']), 'wear where hands, feet and weather reach'], 'film3d/gate.py: plain, soft, tiled, glass'), L('lighting', ['light per place: ' + ', '.join(light), 'sources that exist here: ' + ', '.join(per['light'])] + ([f'places of another year ({max(yr)}) use their own sources'] if len(yr) > 1 else []), 'lighting.json'),
        L('cinematography', ['wide for where, close for what matters, low for power or danger, over the shoulder for who faces whom', 'neighbouring shots differ by size or by at least 30 degrees'], 'studio/style_rules.py, studio/craft.py lint'), L('animation', MOVES, 'tools/contacts.py, studio/craft.py MOTION'),
        L('genre and period', [f"{style}, {per['era']}", 'grade: ' + g['grade']] + ['never: ' + x for x in forbidden], 'studio/period_db.py'), L('story', [f"the film is about: {b['logline']}"] + [f"the object to remember: {x}" for x in ([b['motif']] if b.get('motif') else [])] + [f"feeling at the end: {b.get('ending_emotion', b.get('tone', 'earned'))}"], 'studio/direction.py lint')]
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
    vb['layers'] = layers(brief, per, g, style, story, characters, locations, vb['forbidden'])
    os.makedirs(out_dir, exist_ok=True); json.dump(vb, open(os.path.join(out_dir, 'visual_bible.json'), 'w'), indent=1)
    md = f"# VISUAL BIBLE: {story['title']}\n\nYear {brief['year']} ({per['era']}), {brief.get('region','')}.\n\n**Style:** {style}. {why}.\n\n"
    md += '**Palette:** ' + ', '.join(per['palette']) + '\n\n' + ''.join(f"## {i}. {l['layer'].capitalize()}\n" + '\n'.join('- ' + str(r) for r in l['rules']) + f"\n\nChecked by: {l['checked_by']}\n\n" for i, l in enumerate(vb['layers'], 1))
    open(os.path.join(out_dir, 'VISUAL_BIBLE.md'), 'w').write(md); return vb
