# Progress

## Milestone 1: story + full storyboard, ready for review

| Phase | Status |
|---|---|
| A Reference analysis | done: `docs/REFERENCE_FILM_BIBLE.md`, `docs/reference_analysis/SHOT_BY_SHOT_REFS.md`, contact sheets, transcripts |
| Blender skills integration | done: `docs/BLENDER_SKILLS_AUDIT.md`, 5 el4cteo tools vendored and used |
| B Story, C Narration | done: `storyboard/wrong_way/story/`, facts with sources |
| D Film direction | done: `film/stalled_crossing/*.json` (24 shots, all fields), `film_spec_check` 0 errors |
| E Character and environment design | done with gaps: `CHARACTER_BIBLE.md`, `ENVIRONMENT_BIBLE.md` |
| F Blender assets | done: car2 (closed and convertible), loco with open cab, carriage, crossing with pivoting arms and lamp switch |
| G Shared asset export | done: `assets/glb/*.glb` + `assets/manifest.json`, all pass `check_export`, synced to the kit `public/models` (gitignored there) |
| H–J Storyboard, stills, contact sheet | done: 24 stills + keyframes, `contact_sheets/full_film.jpg` and per-scene sheets |
| K QA and correction | done: `storyboard/wrong_way/reports/storyboard_qa.md` (no S1 open) |
| Rigging and animation production | **not started: waiting for approval** |

## Problems still open

- S2: small figures in 003, 012 and 013; weak debris in 015; wreck not in frame in 016; the rail barely reads in 004.
- Patchy grass and sparse trees.
- Loco drivers read as solid discs.
- No back-view or expression sheet for Maya or the driver.
- The crossing preview image predates the arm pivot.
- No kit reader for `film/<id>/shots.json`.
- EEVEE benchmark owed.

## Files changed this milestone

**Assets and pipeline** (`skill/rick-stickman-blender/`):
- `tools/rail_assets.py`
- `tools/character_rig.py`
- `tools/film_spec_check.py`
- `scenes/asset_preview.py`
- `scenes/storyboard.py`
- `scenes/contact_sheet.py`
- `scenes/storyboard_meta.py`
- `scenes/export_assets.py`
- `vendor/el4cteo/*`

**Film spec, library and storyboard:**
- `film/stalled_crossing/*`
- `assets/*`
- `storyboard/wrong_way/*`

**Docs** (`docs/`):
- `BLENDER_SKILLS_AUDIT.md`
- `MASTER_AUDIT.md`
- `STORY_PRODUCTION_GUIDE.md`
- `CHARACTER_BIBLE.md`
- `ENVIRONMENT_BIBLE.md`
- `ASSET_PRODUCTION_GUIDE.md`
- `CAMERA_GRAMMAR.md`
- `ANIMATION_GRAMMAR.md`
- `RENDERER_ARCHITECTURE.md`
- `STORYBOARD_PIPELINE.md`
- `QUALITY_STANDARDS.md`
- `PROGRESS.md`

## Tests run

- `film_spec_check` on the spec: 0 errors.
- `film_spec_check` on a deliberately broken copy: exit 1, errors found.
- Storyboard gates: 32/33 OK; the one fail (007 start) is intended.
- `check_export`: 4/4 GLBs pass.
- Vendored tool tests are listed in `BLENDER_SKILLS_AUDIT.md` section 8.

## Latest sheet

`storyboard/wrong_way/contact_sheets/full_film.jpg`

## Costs

Local CPU only: about 15 min for the final storyboard render plus about 3 min to re-render 5 frames. No GPU was rented. The Vast budget left is unchanged, about $5.1.

## Next actions (after approval)

1. Fix the S2 items.
2. Build the kit `shots.json` reader.
3. Animation tests: run/walk cycles, train motion blur, debris simulation.
4. A/B on one scene, EEVEE vs Cycles and kit vs Blender. Verify retrieval with one small frame before any remote job.
