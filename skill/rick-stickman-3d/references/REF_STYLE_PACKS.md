# Style packs learned (Stick3D pack, shorts kit, history-bean kit, Blender skill guide, freshstack, cinematic-skills)

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Honest limit stated by the packs: the reference look is inked cartoon-3D with FLAT stickman sprites in a 3D set, not volumetric photoreal people.

## Look
- Ink outlines everywhere; thick bottom-right, warm brown-black. Saturated cohesive palette per scene (orange/violet sunsets). Wide lens (fov 55-65), DoF, light shafts, only true lights bloom.
- Stickman: egg head about 1/3 of height, dot eyes, wedge brows, arc/teeth-grid mouth, thin black tapered limbs, wedge brown shoes, small torso with real shaded clothes. 3 asymmetric cues max. New cast per video.
- Premium-light method: measure 20 reference vs 20 our frames (brightness, shadow area, saturation, contrast, line thickness) with `tools/compare_ref.py`; fix the biggest gap first. Shadows across the whole frame; face ball-shading follows the sun.

## Blender kit -> our stack
| Blender step | Ours |
|---|---|
| modelling props/sets | Forma generators (`stickworld/forma`), external process only (GPL) |
| armature, weights, walk cycle | BoneDry (`char3d/gen.mjs`), own FK/IK in `web/pose.js` |
| shader / toon ramp / freestyle outline | `web/toon.js` (4-step ramp + inverted hull), screen-space ink pass in `main.js` |
| HDRI + sun, area lights | `web/lightrig.js`, Jolteon plate as optional lighting/shadow layer |
| camera rigs, DoF | `web/cinema.js`, `web/camdir.js`, DoF pass |
| render/encode | `render.mjs` (Playwright) + ffmpeg |

## Story
Hook contradiction within 1.7-5 s; arc: looks stupid, laughed at, worse, was right, karma. Small exact numbers, threes. 145-250 words at 3.3-3.8 words/s; end 0.1-0.5 s after the last word. Captions 1-3 words. Audio: -14 LUFS, TP -1.5, voice leads, sparse real SFX 10-16 dB under voice with sidechain duck. If you cannot hear it, say so.

## Cartoon world (verified)
`web/toonworld.js` `toonWorld(ctx,{sat,ink})` after build: every mesh -> average texture colour, saturation boost, 3-step toon ramp, constant-width back-face ink hull. Turns Forma street/kitchen/beach into the flat saturated reference look. Characters stay inked 2D cards (`web/char.js`); 3D rigged characters (BoneDry) are dropped for the reference look. **REJECTED by the user: the storyK street/kitchen/beach demo (`scenes/storyK_*.js`, `storyK_sheet.jpg`) is too weak. Never use it as a quality reference, a template or a proof. Build scenes with the Remotion kit instead (see `experimental/mromi_style/`).**

## Status
Characters, ink pass, camera director: implemented. Jolteon: static plates only, 16 s import, `pt` engine broken. Palette/FOV/DoF/shaft tuning against the reference: not measured yet. Audio and story planner: documented, not implemented.

## Match rows (recreate a pack's shots, compare)
`scenes/match_lib.js` + `matchA_heist` (Stick3D heist), `matchB_office` (competitor reference), `matchC_norunning` (gigabyte-blender), `matchD_ice` (history-bean). Sheet: `python3 stickworld/tools/match_sheet.py out.jpg` -> `stickworld/proof/master/match_sheet.jpg`. Only A and B ship rendered video; C and D ship shot specs only, so no frame comparison is possible. Best match: B (office).
