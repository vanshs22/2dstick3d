# Forest generation skill

Code: `skill/rick-stickman-blender/tools/forest_lib.py` (every function below exists and is called by the template). Specs: `film_spec/forest/make_forests.py`. Render: `scenes/validate_scenes.py --specs film_spec/forest --out output/forest_validation [--gpu]`.

## 1. Method (art direction first)
1. Pick a forest **type** (`FOREST_TYPES`: `summer`, `dense`, `autumn`, `misty`) or override per field: `spec['forest'] = {'type':'summer', 'zones':{...}, 'floor':{...}, 'density':0.9, 'autumn':0.0, 'theme':'forest_bright'}`.
2. Decide silhouette per zone, not per tree: edge = readable trunks + shrubs, mid = overlapping crowns, dense = mature layered mass, far = canopy masses.
3. Build the **skeleton before the foliage**: trunk (continuous loft, root flare, buttress roots) → primary branches (golden-angle spiral, species polar angle) → secondary → tertiary. Foliage only grows at branch nodes.
4. Foliage = **leaf polygons**, never primitives: `_cluster` = smooth lumpy core (closes gaps) + species-shaped leaves (`LEAF`: oak, maple, birch, poplar, willow, frond) on a noisy shell, bent along the midrib, light on top / dark underneath, 5 tonal materials with per-tree hue jitter.
5. Floor last: exposed soil first, then patches (moss, litter blotches, twigs, roots, rocks, mushrooms), then grass clumps in three heights.
6. View it. A forest is accepted by the gates in section 7, not by running code.

## 2. Species (each its own build)
| species | structure | foliage |
|---|---|---|
| `oak` | wide round crown, flared trunk, 5-7 primaries, 3 levels | lobed leaves, 60 per cluster |
| `birch` | slim leaning white trunk, narrow airy crown, drooping tips | small diamond leaves, light |
| `maple` | dense round crown | 5-lobe palmate leaves |
| `poplar` | columnar, 11-15 steep primaries | round-triangular leaves stacked |
| `willow` | short thick leaning trunk, arching limbs | long hanging strands |
| `pine` | tall bare trunk, umbrella of whorls high up | flat needle sprays |
| `spruce` | straight trunk, many drooping whorls, cone silhouette | needle sprays along each bough |
Variation per seed: height, trunk curvature and lean, branch azimuth / angle / length, leaf size, hue, autumn amount. `mature=True` = thicker, taller (dense zone).

## 3. LOD (camera-aware)
`tree(..., lod=)`: `hi` hero (any angle, most leaves), `mid` detailed canopy, `lo` bigger leaf cards and 2 branch levels, `far` = `canopy_mass` (noisy leafy masses with a species silhouette, tinted toward the haze). The layout picks: framing trunks and edge zone `hi`, mid zone `mid`, dense zone `lo`, beyond 85 m `far`.

## 4. Layout (`build_forest`)
Zones around the focus: edge 4-14 m, mid 14-38, dense 38-85, far 85-210. Density follows a noise field (clearings and thickets), Poisson spacing, two framing trunks per camera at the screen sides, crowns kept 6.5 m from every camera and 3.6 m off the camera→subject line, understory in a 80° fan 1-13 m ahead of each camera. Instancing uses `Pool` (N seeded variants per species+LOD, then linked duplicates).

## 5. Floor
`forest_ground` (soil with large-scale variation) + `leaf_litter` (species-shaped real leaves, clustered in blotches), `moss`, `root`, `twig`, `rock` (smooth, moss cap), `log`, `mushroom`, `grass_clump` (curved tapered blades; heights .12 / .3 / .5), `fern`, `shrub`, `sapling`.

## 6. Light and depth
Presets added to `lighting_rigs.RIGS`: `forest_bright`, `forest_dense`, `forest_autumn`, `forest_misty`, `forest_golden` (plus the generic `bright_day`, `warm_afternoon`, `golden_hour`, `overcast`). Canopy shadows come from the real leaf geometry (no fake textures). Depth = zone scale + far masses tinted toward the haze colour; never use heavy fog to hide geometry.

## 7. Visual acceptance gates (look at the contact sheet)
Reject if: trees read as cubes or repeated spheres; branches do not carry the crown; all trees identical; flat wall of trees; oversized triangular litter; uniform artificial floor; vegetation blocks the subject; light destroys material definition; no depth; fine from one angle only. `qa_gates.image` still measures empty region, clipping and palette per shot; it does not replace the look check.

## 8. Test it
`scenes/asset_sheet.py --only tree_oak,tree_birch,...` (species sheet), then the four forest specs in `film_spec/forest/`. Lead time on a rented RTX 3060: about 15 s per shot at 405x720 / 64 samples (`experimental/mromi_style/tools/vast_round.sh` with `BOX_SCRIPT=vast_box_blender.sh` and `EXTRA_ENV='{"SCENE":"validate_scenes.py","SPECS":"film_spec/forest",...}'`).
