#!/usr/bin/env bash
# Scaffolds every place recipe and --checks it, then builds a copy of 18_coffee's plan with its "lab" place replaced by the
# scaffolded lab recipe (same ids the story references: coffee_pot, cam_obj, monitor_1, monitor_2, work_a, work_b, coffee_table,
# cam_stand, window) and runs plan_lint.mjs on it. plan_lint failures from rules this recipe doesn't own are expected and listed,
# not asserted on: this script only asserts the scaffold itself (place_scaffold --check) passes for all six recipes.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
KIT="${KIT:-$here/../../../experimental/mromi_style/kit}"
WORK="${WORK:-/projects/sandbox/work/recipes/plan}"
RECIPES="office lab kitchen diner street park"
bad=0

echo "== scaffold --check =="
for r in $RECIPES; do
  out="$(node "$here/place_scaffold.mjs" "$r" --id "test_$r" --origin 0,0 --kit "$KIT" --check 2>&1)"
  if echo "$out" | grep -q '^place_scaffold --check: PASS$'; then echo "$r: PASS"
  else echo "$r: FAIL"; echo "$out"; bad=1; fi
done

echo "== lab plan build (18_coffee copy) =="
rm -rf "$WORK"; mkdir -p "$WORK"
cp -r "$KIT/src/videos/18_coffee/audio" "$WORK/audio"
cp -r "$KIT/src/videos/18_coffee/plan" "$WORK/plan"
node "$here/place_scaffold.mjs" lab --id "" --origin 0,0 --kit "$KIT" --merge "$WORK/plan/world.json" --check
rc=$?
if [ $rc -ne 0 ]; then echo "lab scaffold --check: FAIL"; bad=1; fi

echo "== plan_lint on the copy (failures outside this recipe's rules are expected; listed, not asserted) =="
node "$here/plan_lint.mjs" "$WORK" --kit "$KIT"

[ $bad -eq 0 ] && echo "PLACE SCAFFOLD TEST: PASS" || { echo "PLACE SCAFFOLD TEST: FAIL"; exit 1; }
