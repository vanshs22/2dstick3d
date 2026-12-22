"""router: story brief -> the ordered skills/workflows a film needs, each with the actual tool files that implement it (verified to exist).
   router.route(brief) -> [{skill, why, tools:[path...], doc}]   router.verify() -> missing tool paths (a skill with a missing tool is a failure)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
S = lambda n, doc, tools, when=lambda b: True, why='': dict(skill=n, doc=doc, tools=tools, when=when, why=why)
SKILLS = [
 S('story_intelligence', 'docs/STORY_INTELLIGENCE_SKILL.md', ['studio/story_intel.py'], why='every film: classify, hook, structure, script lint, timing'),
 S('historical_research', 'docs/HISTORICAL_RESEARCH_SKILL.md', ['studio/period_db.py', 'studio/research.py'], lambda b: True, 'period spec + sourced references'),
 S('scriptwriting', 'docs/STORY_INTELLIGENCE_SKILL.md', ['studio/story_intel.py'], why='claims linked to facts, filler/generic lint'),
 S('visual_development', 'docs/VISUAL_DEVELOPMENT_SKILL.md', ['studio/visual_bible.py'], why='visual bible per film'),
 S('character_design', 'docs/CHARACTER_PRODUCTION_SKILL.md', ['tools/kit_cast.py', 'studio/costume.py', 'tools/chardump_pack.py'], lambda b: bool(b.get('characters')), 'cast + period costume'),
 S('character_animation', 'docs/ANIMATION_DIRECTION_SKILL.md', ['tools/animation_lib.py', 'tools/character_rig.py', 'studio/film_spec.py'], lambda b: bool(b.get('characters'))),
 S('object_modelling', 'docs/ASSET_PRODUCTION_SKILL.md', ['studio/asset_plan.py', 'tools/assets_lib.py', 'tools/period_assets.py', 'scenes/asset_sheet.py']),
 S('environment_building', 'docs/ENVIRONMENT_PRODUCTION_SKILL.md', ['tools/scene_templates.py', 'tools/forest_lib.py'], lambda b: True),
 S('architecture', 'docs/ENVIRONMENT_PRODUCTION_SKILL.md', ['tools/period_assets.py', 'tools/assets_lib.py'], lambda b: any(w in b.get('needs_text', '') for w in ('building', 'street', 'factory', 'station', 'house', 'shop'))),
 S('vehicle_modelling', 'docs/ASSET_PRODUCTION_SKILL.md', ['tools/hero_assets.py', 'tools/period_assets.py', 'tools/rail_assets.py'], lambda b: any(w in b.get('needs_text', '') for w in ('car', 'train', 'carriage', 'vehicle', 'locomotive'))),
 S('machinery_modelling', 'docs/ASSET_PRODUCTION_SKILL.md', ['tools/period_assets.py', 'tools/animation_lib.py'], lambda b: any(w in b.get('needs_text', '') for w in ('machine', 'factory', 'assembly', 'engine', 'boiler'))),
 S('vegetation', 'docs/FOREST_GENERATION_SKILL.md', ['tools/forest_lib.py'], lambda b: 'forest' in b.get('needs_text', '') or 'wood' in b.get('needs_text', '') or 'tree' in b.get('needs_text', '')),
 S('materials', 'docs/MATERIALS_AND_SHADING_SKILL.md', ['tools/materials_lib.py', 'scenes/material_eval.py']),
 S('texturing', 'docs/MATERIALS_AND_SHADING_SKILL.md', ['tools/materials_lib.py']),
 S('lighting', 'docs/LIGHTING_AND_COLOUR_SKILL.md', ['tools/lighting_rigs.py', 'tools/grade_diagnosis.py']),
 S('cinematography', 'docs/CINEMATOGRAPHY_SKILL.md', ['tools/camera_grammar.py', 'studio/shot_director.py']),
 S('scene_assembly', 'docs/PRODUCTION_PIPELINE.md', ['tools/scene_templates.py', 'scenes/validate_scenes.py', 'scenes/film_from_spec.py']),
 S('sound_design', 'docs/ANIMATION_DIRECTION_SKILL.md', ['studio/audio_plan.py']),
 S('storyboarding', 'docs/CINEMATOGRAPHY_SKILL.md', ['scenes/storyboard.py', 'studio/storyboard_sheet.py', 'tools/storyboard_schema.py']),
 S('blender_rendering', 'skill/rick-stickman-blender/SKILL.md', ['tools/sbl.py', 'scenes/validate_scenes.py', 'tools/bcompat.py']),
 S('remotion_threejs_rendering', 'skill/rick-stickman-3d/SKILL.md', ['tools/spec_to_kit.py', 'scenes/export_assets.py']),
 S('visual_qa', 'docs/PRODUCTION_QA_SKILL.md', ['tools/qa_gates.py', 'studio/qa_visual.py']),
 S('historical_consistency', 'docs/HISTORICAL_RESEARCH_SKILL.md', ['studio/period_db.py', 'studio/qa_visual.py'], lambda b: b.get('year', 2026) < 2000),
 S('production_management', 'docs/PRODUCTION_PIPELINE.md', ['studio/studio.py', 'studio/film_spec.py', 'studio/router.py']),
]
def route(brief):
    return [dict(skill=s['skill'], why=s['why'], tools=s['tools'], doc=s['doc']) for s in SKILLS if s['when'](brief)]
def film_skills():
    """the 15 working skills: skills/<name>/SKILL.md with the modules each one drives"""
    import json; return json.load(open(os.path.join(ROOT, 'skills', 'index.json')))
def verify():
    miss = [(k, t) for k, v in film_skills().items() for t in v + [f'skills/{k}/SKILL.md'] if not os.path.exists(os.path.join(ROOT, t))]
    for s in SKILLS:
        for t in s['tools']:
            if not os.path.exists(os.path.join(ROOT, t)): miss.append((s['skill'], t))
    return miss
if __name__ == '__main__': print(verify() or 'all skill tools exist')
