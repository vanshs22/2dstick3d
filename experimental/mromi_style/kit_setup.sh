#!/bin/bash
# Rebuild the working kit from the repo copy (a fresh container has none): copy kit/ to $1 (default /tmp/rk/animated-shorts-kit/code),
# npm install, fetch the CC0 Poly Haven textures + HDRIs and models. Then: tools/gate.sh <video>, tools/stills.sh, tools/render.sh.
set -e
H="$(cd "$(dirname "$0")" && pwd)"; K=${1:-/tmp/rk/animated-shorts-kit/code}
mkdir -p "$K"; cp -a "$H/kit/." "$K/"
cd "$K"; [ -d node_modules/remotion ] || npm install --no-audit --no-fund
python3 tools/fetch_pbr.py public/pbr
python3 "$H/fetch_models.py" public/models island_tree_01 island_tree_02 pine_sapling_small shrub_01 grass_medium_01 rock_moss_set_01 \
  tree_stump_01 stone_fire_pit wooden_crate_02 Lantern_01 street_lamp_01 fire_hydrant painted_wooden_bench metal_trash_can trashbag \
  planter_box_01 wooden_bookshelf_worn WoodenChair_01 Rockingchair_01 potted_plant_01 tree_small_02 island_tree_03 fern_02 \
  quiver_tree_01 quiver_tree_02 namaqualand_cliff_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_rocks_01 \
  othonna_cerarioides wild_rooibos_bush searsia_lucida flower_gazania modular_wooden_pier coastal_cliff_01 coast_land_rocks_02 \
  coast_rocks_01 wooden_barrels_01 wooden_crate_01 wooden_lantern_01 ship_pinnace cannon_01 modular_urban_apartments_facade \
  modular_factory_facade street_lamp_02 utility_box_01 utility_box_02 modular_street_seating concrete_road_barrier covered_car \
  water_manhole_cover namaqualand_boulders_01
(cd "$K" && python3 tools/ph_dims.py)   # real model heights for <Mdl> without h
echo "kit ready at $K"
