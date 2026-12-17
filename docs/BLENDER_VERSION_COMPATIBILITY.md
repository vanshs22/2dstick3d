# Blender version compatibility (4.x to 5.x)

## Status
- **Known-good:** Blender 4.2.0 (bpy wheel, Python 3.11, `/tmp/bpyenv`). All production renders in this repo were made with it.
- **Target 5.3.1:** not available as a bpy wheel (PyPI's newest is 5.0.1 on 2026-12-17), and no Blender binary is installed in the container. The 5.x line was tested with **bpy 5.0.1** (`/tmp/bpy5env`). Re-run the check below on 5.3.1 before switching; nothing here assumes 5.0.1 behaviour carries over unchanged.
- **Rule:** keep 4.2 for production until `scenes/compat_check.py` passes on the new version **and** a stage-5 render is compared by eye with the 4.2 one.

## Check
`<python with bpy> skill/rick-stickman-blender/scenes/compat_check.py <out_dir>` writes `compat.json` and prints one line per area.

| Area | 4.2.0 | 5.0.1 | What the check does |
|---|---|---|---|
| Geometry Nodes scatter | PASS (18289 instances) | PASS (18289 instances) | world_v2 terrain + prototypes + GN Distribute/Instance on Points, counted from the evaluated depsgraph |
| Shader nodes | PASS | PASS | ground and leaf node materials (noise, ramps, bump, object-info random) |
| Light + compositor | PASS | PASS (after port) | physical sky + sun, themed grade graph (mist haze, glare, colour balance, saturation, vignette) |
| Camera + DOF | PASS | PASS | focus from the evaluated camera; a zero distance raises |
| Headless render | PASS | PASS | Cycles CPU frame, non-flat image |
| GLB export | PASS (488 KB, 11 materials) | PASS (488 KB, 11 materials) | `rail_assets.car2` through `export_glb` |
| GLB import | PASS, all materials preserved | PASS, all materials preserved | re-import and compare material names |

## API changes found and how they are handled
All version-dependent calls go through `skill/rick-stickman-blender/tools/bcompat.py` (`V5 = bpy.app.version >= (5,0,0)`).

| 4.x | 5.0 | Where it broke | Handling |
|---|---|---|---|
| `scene.use_nodes`, `scene.node_tree` | removed; compositor is a node group in `scene.compositing_node_group` | `sbl.compositor`, `world_v2.grade` | `bcompat.comp_tree(sc)` returns (tree, output node) |
| `CompositorNodeComposite` | removed; the group's `NodeGroupOutput` with an `Image` interface socket | same | `comp_tree` creates the socket |
| `CompositorNodeMath`, `CompositorNodeMixRGB` | removed; shared `ShaderNodeMath`, `ShaderNodeMix` (RGBA) | same | `bcompat.math`, `bcompat.Mix` (.fac .a .b .out) |
| Glare `glare_type`, `quality`, `threshold`, `size`, `mix` properties | input sockets: `Type` menu ('Fog Glow'), `Quality` ('Medium'), `Threshold`, `Strength`, `Size` 0..1 | grade bloom | `bcompat.glare_fog(threshold, amount)` |
| Colour Balance `correction_method`, `lift/gamma/gain` | `Type` menu ('Lift/Gamma/Gain'), colour sockets `Lift`, `Gamma`, `Gain` | grade | `bcompat.color_balance` |
| Ellipse Mask `width/height`, Blur `size_x/size_y`, `filter_type` | `Size` vector sockets, `Type` menu ('Gaussian') | vignette | `bcompat.vignette_mask` |
| Sky `sky_type='NISHITA'`, `dust_density` | `'MULTIPLE_SCATTERING'` (also SINGLE_SCATTERING, PREETHAM, HOSEK_WILKIE), `aerosol_density` | `sbl.sky_and_sun`, `film_from_spec` | `bcompat.sky_physical` |
| `World.use_nodes`, `Material.use_nodes` | deprecated (removal planned for 6.0), still work | everywhere | warnings only; no change yet |

## Visual differences 4.2 vs 5.0.1 (same script, same seed)
Side by side in the scratch render `compat/v4v5.jpg` (stage 5, wide and mid cameras):
- The 5.0 multiple-scattering sky is whiter and brighter near the horizon than 4.2 Nishita at the same settings; the warm theme reads cooler.
- GN Distribute Points (Poisson) places trees differently with the same seed: compositions tuned in 4.2 (bush clearings, framing gaps) must be re-checked in 5.x.
- Compositor output otherwise matches (haze mask, grade, vignette all present).
To match on 5.x: lower `THEMES[*]['sky']` by about 20 % and re-check each storyboard camera for vegetation blocking the subject.

## Not yet tested on 5.x
EEVEE (we render Cycles only), Grease Pencil, animation export in GLB (wheels/rods animation is driven by script per frame, not exported), the vendored el4cteo `apply_stack` bevel tool on 5.x meshes beyond the car (it ran inside `car2`).
