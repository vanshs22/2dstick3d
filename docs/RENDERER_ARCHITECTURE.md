# Renderer architecture

One film spec, two renderers, one asset library.

| Layer | Blender (primary for assets and stills) | Remotion + three.js kit |
|---|---|---|
| Spec | `film/<id>/*.json` (shared) | same files, mapped x→x, y→−z, z→y. **Not built yet:** a kit reader for `film/<id>/shots.json`. Today the kit scene `26_rail` places the GLBs by hand. |
| Assets | built in code: `tools/rail_assets.py`, `tools/world_real.py`, `tools/character_rig.py` (cast on `sbl.Stick`) | `public/models/*.glb` exported from the same builders (`scenes/export_assets.py` → `assets/glb/`) |
| Characters | `sbl.Stick` with the canonical goldman spec, two-bone IK and 14 expressions | the kit's own character from the same `shared/character-specs/goldman.json` |
| Gates | el4cteo `camera_frame`, occlusion ray, facing lint, `film_spec_check` | kit plan lint, HEADFILL, SHOTLEN |
| Output now | storyboard stills (Cycles CPU, 720x1280, 24 spp, OIDN) | 26_rail test scene with the same GLBs |
| Output after approval | animation (EEVEE or Cycles, chosen by A/B) | animation (Chromium/WebGL) |

## Engine choice for stills

- Cycles CPU at 24 spp with OIDN takes about 80 s per 720x1280 frame on 4 cores, for the whole outdoor scene: 90 trees, 9k grass blades, haze.
- EEVEE was not benchmarked here. The `bpy` wheel runs headless without a GPU context for EEVEE Next, so the benchmark is owed on a GPU box, after approval (Part 16).

## Modules (Part 10 mapping)

| Part 10 module | File |
|---|---|
| character | `character_rig.py` (CAST, Actor) on `sbl.Stick` |
| rig and animation | `sbl.Stick.pose` (IK) and `Actor.pose_frame` (action library) |
| environment | `world_real.py` |
| props and vehicles | `rail_assets.py` (car2, locomotive + loco_details, carriage, crossing, track) |
| materials | `rail_assets.M` and the PBR values in `BLENDER_SKILLS_AUDIT.md` |
| lighting | `world_real.sun_haze`, `asset_preview` studio rig |
| camera | spec cameras and the `camera_frame` gate |
| assembly | `scenes/storyboard.py` |
| render | `sbl.render_settings` |
| QA | the gates, `film_spec_check.py` and vendored `qa_check` / `check_export` |
