# Real-world rendering (v4): photo materials, HDRI light, scanned objects, ref-matched grade

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Why: Forma boxes with procedural noise read as toys. Every ref frame (seen at full res: Ref-1, Ref-3) has real material detail, strong contrast, saturated colour, hot highlights/bloom, foreground objects overlapping the subject, and a camera that is always moving.

## Pipeline (all in `stickworld/`)
1. `python3 tools/fetch_real.py` : CC0 assets from Poly Haven into `assets/real/` (gitignored, ~100 MB): photo PBR sets (brick, plaster, asphalt, paving, roof tile, planks, bark, grass), HDRIs, scanned models (tree, street lamp, hydrant, bench). Needs a descriptive User-Agent (the default python UA gets 403; do NOT fake a browser/curl UA).
2. `web/formaAssets.js` `REAL` table: Forma material role -> photo set + metres per tile + tint flag. Plaster is pulled toward warm white; brick/asphalt/roof/wood use the photo colour. Normal map is skipped on meshes with sliver triangles (NaN -> black bloom). Role `paint_*` -> clearcoat car paint, `glass*` -> reflective.
3. `web/realEnv.js`: `realSky(ctx, hdri)` = HDRI background + IBL + the shadow sun aligned to the HDRI's brightest pixel (removes the stylised sun; keeps rim/fill kicks for cards). `realModel(name,{h,x,z,yaw})` scaled scanned glTF. `realGround`.
4. World ink OFF (`__PASSES.inkPass.uniforms.strength = 0`); cards keep their own ink. Cards `receiveShadow` (tree/building shadows fall on characters) and `selfLight` 0.12 so they sit in the scene light.
5. Fixed grade for A/B and stories: `LOOK = { fixed: { exposure, sat, con } }`. Auto-look pushed saturation to 1.9x on photo textures; use fixed. Story I uses exposure 0.85, sat 1.3, con 1.3.
6. Garment fix: `outfit.hem: 'knee'` on coats (floor-length coat = yellow pill); apron follows `bottom`.

## Measured vs refs (`tools/compare_ref.py`, 1 frame/2 s, captions masked)
| video | sat | contrast | detail | highlights | motion |
|---|---|---|---|---|---|
| Ref-1 | 0.41 | 0.18 | 0.046 | 0.028 | 0.090 |
| Ref-3 | 0.28 | 0.19 | 0.039 | 0.021 | 0.095 |
| Ref-6 | 0.52 | 0.19 | 0.043 | 0.015 | 0.099 |
| ours before grade fix (storyH) | 0.35 | 0.11 | 0.040 | 0.000 | 0.060 |
| ours story I (30 s) | 0.50 | 0.16 | 0.058 | 0.027 | 0.100 |
Rule: a look is not done until contrast >= 0.16, highlights >= 0.015, motion >= 0.09. Ours was flat (contrast 0.11, no highlights) before `con`.

## Story I: what the 30 s test showed (honest)
Matches refs: contrast/saturation/highlights/motion, a story with 10 cut shots, moving cameras with hand-held drift and roll, burned-in captions, close-ups of faces.
Still below refs: ONE location for 30 s (refs change set every 4 s); no foreground objects between camera and subject; sky never shown; props appear early (baker holds the box before "spots it"); two hydrants; houses are still boxes; clouds absent; cars/bus Forma shapes; characters still flat cards; cuts/min 52 vs 65-118 (refs also whip-blur between moves); no audio.
Next gains in order: 4+ distinct sets per 30 s, foreground dressing in every shot (leaves, railings, signs with text), stylised sky/clouds, whip-blur transitions, real car/house models, then character redesign.

## Shot-timeline pattern (`scenes/storyI_lunch.js`)
Actors = functions of time (positions continuous across cuts); each shot = {t0,t1, focus, from/to offset+look+fov, caption}; camera = focus(t)+offset(t) with smoothstep, drift sin(), roll sin(). Render 4 chunks in parallel (about 14 min for 900 frames at 720x1280 on 4 cores).
Traps: canopy of a scanned tree fills the lens when the camera is behind it (approach from the other side); a 3D lamp/hydrant in the camera line; two characters at nearly the same x overlap as flat cards (offset z or x by >= 0.8 m).
