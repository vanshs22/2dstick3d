# Asset production guide

Every production asset is built in code, reviewed in renders, exported once, and used by both renderers.

## Steps

1. **Proportions first** (arjun988 vehicle-artist). Draw the side profile as numbers. Check its length, height and wheelbase against the real object. Example: the hatchback is 3.96 m long and 1.45 m tall with a 2.46 m wheelbase.
2. **Separate parts:** body, glass, wheels (tyre, rim, spokes, hub), lights, trim. Use one named material per surface, with PBR start values from el4cteo `pbr-values.md`.
3. **Hard-surface finish.** Run the vendored el4cteo `apply_stack` (bevel, weighted normals). Openings are boolean cutters (wheel arches, cabin, windows), not painted shapes.
4. **Asset review render** (`scenes/asset_preview.py --asset <id>`): Cycles studio front, side and 3/4 views plus a detail view, in a 2x2 sheet. Look at every view before the asset goes into a shot. Fix and re-render.
5. **Export** (`scenes/export_assets.py --out assets`). One GLB per asset, Z-up to Y-up, modifiers applied, cutters removed. Verify with the vendored `check_export`. Write `assets/manifest.json` with id, source, glb, dimensions, origin, materials, licence, version and previews.
6. **Kit sync.** Copy the GLBs into the kit's `public/models/<name>/`.

## Library (`assets/manifest.json`, v2.0.0)

| ID | Dimensions (m) | check_export |
|---|---|---|
| vehicle_car_hatchback | 4.17 × 2.05 × 1.45 (mirrors and bumpers included) | pass |
| vehicle_car_convertible | 4.17 × 2.05 × 1.42 | pass |
| railway_steam_loco (with tender) | 16.2 × 3.08 × 4.94 | pass |
| railway_carriage | 11.56 × 2.83 × 3.6 | pass |

The crossing, track and world are built per scene and are not exported. Their GLB export is still to do.

## Review findings that changed assets this round

- **Car sill strip crossed the wheels.** Shortened it between the arches.
- **Loco wheel spokes were hidden.** Made the dark disc thinner and offset it. The big drivers still read as solid red at a distance.
- **Closed cab hid the driver.** Rebuilt it as an open-backed cab with side cut-outs and a raised footplate.
- **Story car could not hold the cast.** Added the convertible variant (see `CHARACTER_BIBLE.md`).
- **Barrier arms could not move.** Gave them a pivot rig (`barrier_state`).
- **Crossing lamps were always lit.** Added a lamp switch (`lamps`).
