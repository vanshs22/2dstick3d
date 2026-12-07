#!/bin/bash
# Rebuild the working kit from the repo copy (a fresh container has none): copy kit/ to $1 (default /tmp/rk/animated-shorts-kit/code),
# npm install, fetch the CC0 Poly Haven textures + HDRIs and models. Then: tools/gate.sh <video>, tools/stills.sh, tools/render.sh.
set -e
H="$(cd "$(dirname "$0")" && pwd)"; K=${1:-/tmp/rk/animated-shorts-kit/code}
mkdir -p "$K"; cp -a "$H/kit/." "$K/"
cd "$K"; [ -d node_modules/remotion ] || npm install --no-audit --no-fund
python3 "$H/fetch_pbr.py" public/pbr
python3 "$H/fetch_models.py" public/models island_tree_01 island_tree_02 pine_sapling_small shrub_01 grass_medium_01 rock_moss_set_01 \
  tree_stump_01 stone_fire_pit wooden_crate_02 Lantern_01 street_lamp_01 fire_hydrant painted_wooden_bench metal_trash_can trashbag \
  planter_box_01 wooden_bookshelf_worn WoodenChair_01 Rockingchair_01 potted_plant_01
echo "kit ready at $K"
