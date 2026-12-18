# Forest QA report

Renders: `output/forest_validation/` (GPU Cycles, 540x960, 96 samples, round `gpu_fv5`). Contact sheets viewed by eye, not only by the automated gates.

Automated shot gates: 15/15 PASS (0 fail, 0 warn). That proves no empty regions or z-fight. It does not prove realism, so the table below is visual judgement.

| Forest | Verdict | Seen on the sheet |
|---|---|---|
| summer | good | layered green canopy, readable trunks, grass floor, fallen logs. Floor is mostly grass, litter sparse. |
| dense | acceptable | dark mixed woodland, rocks, mushrooms, twigs. Conifer boughs now read as bushy foliage, not spruce. Small flat green moss patches still visible in the wide shot. |
| autumn | best | orange/yellow maples, leaf litter, rocks, clear depth. |
| misty | acceptable | haze separates depth, pale birch trunks. A few round dark-green shrub balls look artificial. |
| attached scene (walker) | much better than BEFORE | no cone/blob trees, no flat pebble ground. Character sits on soil with grass and litter. |

## Known weaknesses (not fixed)
- Still stylised low-poly leaf clusters, not photoreal. Close shots show large leaf polygons.
- Grass blade shape is the same everywhere.
- Soil under the character is a flat dark patch.
- Conifers (pine/spruce) are the weakest species.
- Gates were run on 540x960 stills only. No full-film render was done.

## Reproduce
Specs: `skill/rick-stickman-blender/film_spec/forest/make_forests.py`. Generator: `tools/forest_lib.py`. Round: `experimental/mromi_style/tools/vast_round.sh` with `SCENE=validate_scenes.py SPECS=film_spec/forest`.
