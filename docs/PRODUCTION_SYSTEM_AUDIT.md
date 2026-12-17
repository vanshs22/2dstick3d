# Production system audit (round 3, master prompt Parts 3 and 21)

Branch `claude/peaceful-maxwell-y030s6`, audited at commit `55f65f1` (storyboard v2). The evidence is the files named below and the frames viewed in `storyboard/wrong_way/contact_sheets/full_film.jpg` and `ref_side.jpg`.

## 1. What currently works (keep)
| Part | Evidence |
|---|---|
| Staged world build `tools/world_v2.py`: analytic `height(x,y)`, GN scatter of 10 tree / 4 bush / 5 grass / 3 flower prototypes, layered ground, ridges, clouds, mist haze masked off the sky | stage renders 1-5 in `docs/blender_build_guide/stages.jpg`; storyboard frames 001, 003, 008 |
| Leaf material by vertex tag (`v.tag=True` at creation in `_noisy_blob` and `_cone`) | crowns get leaf colour on every blob (stage 2 render) |
| Kit cast in Blender: `tools/kit_cast.py` + `tools/chardump_pack.py` (cards keyed by mesh **plus** part md5, `secCache` parts exported, billboard angle without +pi) | cast close-up sheet; storyboard 002, 009, 023 faces correct |
| Storyboard renderer `scenes/storyboard.py` with framing, occlusion and facing gates | `metadata/render_log.json`: 26 of 33 keys pass |
| REF / OURS sheet `scenes/ref_side.py` (sat, val, warm, detail, sky) | `contact_sheets/ref_side.jpg` |
| Hero asset builders `tools/rail_assets.py` (loco + tender, carriage, `car2` closed/convertible, crossing with barrier and lamps, track) and GLB export shared with the kit | kit scene `26_rail` loads `rail_loco/carriage/car.glb` (commit `1818c91`) |
| Story and spec: `storyboard/wrong_way/` (story beats, 24-shot list, timing, camera plan, asset manifest, approval note) | `metadata/shot_list.json` |
| Reference forensics: rea-video breakdowns, transcripts, shot-by-shot notes | `docs/reference_analysis/` |

## 2. Partially implemented
- **Car:** `car2` has a lofted body, glass, interior and a closed option, but the storyboard uses `cabin='open'` (convertible) so the faces show; the closed car was never framed from inside.
- **Locomotive:** rods and wheels exist but are static parts; nothing turns the wheels or drives the rods from the train position.
- **Barrier:** `barrier_state()` swings the arms, but only per still, not animated.
- **Themes:** one hard-coded grade (`grade()`), one palette per season; no interior, overcast or sunset look.
- **Characters:** front, side and back views exist; no action timing, the act is a still pose per shot.
- **Kit (Remotion/three.js):** loads the shared GLBs in `26_rail`, but has no reader for our shot spec, no wheel/rod animation, no steam.
- **Film spec:** lives as `storyboard/wrong_way/metadata/*.json`; the per-domain files of Part 11 (characters, locations, props, camera, lighting, audio, subtitles, render config) do not exist as such.

## 3. Visually inadequate (seen in the v2 frames)
1. Steam is a stack of white spheres (008, 015, 018).
2. Car reads as a toy box with no roof in the story shots (005, 007, 009-011): roofless when the story needs a closed car.
3. Faces cropped at the frame edge in the close shots (002, 009, 010, 011: the gate's six failures).
4. Backs of the characters in 016 and 021 where the shot needs their faces.
5. Shot 017 explanation zones read as flat colour planes on the ground.
6. Clouds are blocky lumps; the horizon on wide shots is bright and flat.
7. Grade: 014 and 016 over-saturated (sat 0.85 and 0.63 vs ref 0.62 and 0.34), warmth low on 003, 009, 024 (0.13-0.2 vs ref 0.48-0.7).
8. Foreground grass blades fill the lower third of 003 and 016 (camera at 1.7 m in 0.5 m grass).

## 4. Technically broken
- `world_v2.depth()` read `cam.location`, which is wrong for a parented or animated camera (the matrix_world bug was dodged, not fixed); there is no validation of the focus distance and no test.
- No regression tests for the packer (mesh+part keys) or the billboard angle; both bugs were fixed by eye only.
- The whole Blender code base fails on Blender 5.x at the first sky node (`sky_type='NISHITA'` removed) and at the compositor (`scene.node_tree` removed). See `BLENDER_VERSION_COMPATIBILITY.md`.

## 5. Retain
`world_v2` stages and its scatter, `rail_assets` part rigs and `export_glb`, `kit_cast` + `chardump_pack`, the storyboard gates, `ref_side`, the kit's GLB loader and `CastDump` composition, the rea-video reference data.

## 6. Improve
Grade (themes), haze amount per theme, DOF (evaluated camera + validation), shot cameras for the cropped close-ups and back views, foreground vegetation masks around the subjects, the REF/OURS metrics (subject size, horizon, colour distribution, layer balance).

## 7. Rebuild
Steam (volume, not spheres), the car as the story car (closed cabin, interior, seated actors), the loco motion (wheels and rods from distance travelled), the explanation-zone graphic of 017, the clouds.

## 8. Dependencies and versions
| Dependency | Version in use | Note |
|---|---|---|
| Blender (bpy wheel) | 4.2.0 in `/tmp/bpyenv`, Python 3.11 | known-good for all scripts |
| Blender 5.x | bpy 5.0.1 tested in `/tmp/bpy5env` | 5.3.1 is not published on PyPI (latest wheel 5.0.1); scripts now run on both through `tools/bcompat.py` |
| Remotion + three.js kit | `/tmp/rk/animated-shorts-kit/code` (local working copy, models and textures gitignored) | `experimental/mromi_style/kit` holds the tracked source |
| el4cteo blender-skills (MIT) | vendored under `vendor/el4cteo` | hard-surface helpers |
| arjun988 blender-skills (MIT) | read, patterns adopted | |
| mcp-for-blender (GPL-3.0 from v2.4.0, telemetry) | dev-only, no code copied | not a render dependency |

## 9. Risks to the existing pipeline
- Changing the grade or the theme changes every frame: compare REF/OURS numbers before and after (done for each change in `docs/STATUS.md`).
- A closed car hides the actors behind glass: interior cameras are needed, and glass must not darken the faces.
- 5.x sky (multiple scattering) is brighter than 4.2 Nishita; scatter seeds give different tree positions; a 4.2-tuned frame is not identical in 5.x.
- Full storyboard renders take about 30 minutes on the 4-core CPU at 720x1280, 24 spp: re-render only after shot tests pass.

## 10. Highest-impact fixes, in order
1. DOF from the evaluated camera, with validation and a test (small, safe, foundation).
2. Regression tests for the packer keys and billboard angle (protect what works).
3. Theme presets for light and grade (fixes the saturation/warmth misses across all shots at once).
4. Closed story car with interior, seated actors and interior cameras (biggest visual miss in 6 shots).
5. Volume steam (3 shots), animated loco rods and wheels, barrier animation.
6. Re-directed cameras for the six cropped keys and the two back views.
7. Shared film-spec files, labelled storyboard, kit A/B on three shots, REF/OURS sheet.
