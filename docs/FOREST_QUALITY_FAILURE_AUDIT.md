# Forest quality failure audit

Evidence: `output/forest_validation/before_old_generator.jpg` (wide / side / close of the scene the user rejected: block foliage, pole trunks, an empty path, large triangular litter).

## Diagnosis, symptom → cause → code

| Symptom in the render | Actual cause | Where |
|---|---|---|
| Cube / block foliage, faceted lumps | Foliage was a **faceted icosphere** (`_blob`, `rough=0.38`, flat shaded, `sub=1`): every crown = 26 identical-looking polyhedra | `tools/assets_lib.py` `_clump` → `_blob` (lines 29-33, 142-146) |
| Visible gaps between clusters, "balls on sticks" | Clusters sat at branch tips with no core mass and no leaves; nothing overlaps | `assets_lib.tree` crown loop (`rr = h*0.10..0.17`) |
| Thin pole trunks, branches that do not hold the crown | `_limb` is a 6-sided constant-radius tube per segment; no root flare, no continuous loft, branches thinner than 2 cm at the junction | `assets_lib._limb`, `tree` trunk |
| Same tree everywhere | Four species built from one skeleton recipe; `scatter` builds **3 prototypes per kind** then clones them | `assets_lib.scatter` (3 variants), `tree` |
| Same low-LOD tree at every distance | `scatter(lod='lo')` is the only LOD; hero, mid and background trees are the same prototype | `scene_templates.background_belt`, `scatter` |
| Wall of vegetation | Uniform random scatter over an area with only density zones; no framing trunks, no clearings, no spacing rule, no depth zones | `scene_templates.vegetation_layers`, `background_belt` |
| Empty dirt clearing around the character | `ctx.avoid` removes everything inside the camera→subject corridor **and** the subject clear radius; floor items used the same big-object avoid | `scene_templates.Ctx.avoid`, `foreground_fan` |
| Oversized triangular litter | `litter()` made 3-5 vertex polygons 5-10 cm, instanced at scale 1.0-2.4 and pale grey pebbles at scale 2.4; leaves were flat triangles, not leaf shapes | `assets_lib.litter`, `foreground_fan` (scale 1.0-2.4) |
| Artificial floor | One soil plane + tufts; litter as a uniform carpet; no moss, roots, twigs, stones, mushrooms | `scene_templates.ground`, `forest_floor` |
| Grass like identical spikes | `tuft` = 9 straight 3-vertex blades, one height | `assets_lib.tuft` |
| Flat, washed-out light | forest used rig `overcast` (key 14 m soft, haze 0.55, sat 0.82) with no canopy-aware fill and no tonal separation in foliage (3 close greens) | `lighting_rigs.RIGS['overcast']`, `tree` leaf mats |
| Skill instructions sent the agent here | `SKILL.md` and `references/ENVIRONMENTS.md` told the agent to use `veg=[tree_*]` scatter + `cover` tufts; there was no forest workflow, no LOD rule, no floor rule | `SKILL.md` line 17-18, `ENVIRONMENTS.md` vegetation section |

Not responsible: `world_v2.py` (the legacy Blender world used by the wrong_way film) is not on the path of these scenes; the failure sits in `assets_lib` + `scene_templates` + the skill text. Materials were fine (the swatch tests showed correct leaf and bark colours); the problem was form, distribution and light.

## What changed (see `docs/FOREST_GENERATION_SKILL.md`)

* `tools/forest_lib.py`: leaf-polygon foliage on a 3-level branch skeleton, 7 species with distinct structure, 4 LODs, understory + floor assets, zoned camera-aware layout, forest lighting presets.
* `tools/scene_templates.py`: `forest` template uses it when `spec['forest']` is set.
* Floor: real leaf shapes, clustered litter blotches, moss, roots, twigs, rocks, mushrooms, curved grass clumps in three heights.
* Visual acceptance gates and the validation scenes: `output/forest_validation/`.
