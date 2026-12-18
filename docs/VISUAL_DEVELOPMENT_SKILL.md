# Visual development skill
Module: `studio/visual_bible.py`. Output: `VISUAL_BIBLE.md` / `visual_bible.json` per film: palette per location, light rig, material list, lens language, forbidden anachronisms.
Rule: choose a lighting rig per location from `tools/lighting_rigs.py` (add one if none fits: `factory_daylight`, `industrial_day` were added for the factory). Interiors: area key plus world ambient. Exteriors: low haze (<= 0.25) unless the story needs fog.
