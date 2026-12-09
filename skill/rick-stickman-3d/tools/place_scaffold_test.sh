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
# the new spelling: the place key and the id prefix are separate flags
node "$here/place_scaffold.mjs" lab --place lab --no-prefix --origin 0,0 --kit "$KIT" --merge "$WORK/plan/world.json" --check
rc=$?
if [ $rc -ne 0 ]; then echo "lab scaffold --check: FAIL"; bad=1; fi
# the old spelling still works and no longer creates a place whose key is ""
cp "$WORK/plan/world.json" "$WORK/world.new.json"
node "$here/place_scaffold.mjs" lab --id "" --origin 0,0 --kit "$KIT" --merge "$WORK/plan/world.json" --check 2>/dev/null
if [ $? -ne 0 ]; then echo "lab --id \"\": FAIL"; bad=1; fi
if node -e 'const w=require(process.argv[1]);const n=require(process.argv[2]);process.exit(!("" in w.places)&&JSON.stringify(w.places.lab)===JSON.stringify(n.places.lab)?0:1)' "$WORK/plan/world.json" "$WORK/world.new.json"; then echo "lab --id \"\" == --place lab --no-prefix, no \"\" key: PASS"; else echo "lab --id \"\": FAIL (empty key or different place)"; bad=1; fi
# --room: a bigger room keeps furniture near the back wall at the same positions and the same heights
node "$here/place_scaffold.mjs" office --room 30,60,6 --origin 0,0 --kit "$KIT" > "$WORK/big.json" 2>/dev/null
node "$here/place_scaffold.mjs" office --origin 0,0 --kit "$KIT" > "$WORK/def.json" 2>/dev/null
if node -e '
const big=require(process.argv[1]).places.office.objects,def=require(process.argv[2]).places.office.objects,R=require(process.argv[3]).room;let bad=[];
for(const o of def){const b=big.find(q=>q.id===o.id);if(o.kind==="ground"||["back_wall","wall_left","wall_right","ceiling","baseboard"].some(k=>o.id.endsWith("_"+k)))continue;
 const side=Math.abs(o.p[0])>R.w/2-1,hung=o.on==="wall"&&o.p[1]>0.9*R.h;
 if(o.p[2]!==b.p[2])bad.push(o.id+" z moved");if(!hung&&o.p[1]!==b.p[1])bad.push(o.id+" y moved");if(!side&&!o.on&&o.p[0]!==b.p[0])bad.push(o.id+" x moved")}
const fl=big.find(o=>o.kind==="ground");if(fl.s[0]!==30||fl.s[1]!==60)bad.push("floor not 30x60");
if(bad.length){console.error(bad.join("; "));process.exit(1)}' "$WORK/big.json" "$WORK/def.json" "$KIT/src/engine/kits/recipes/office.json"; then echo "office --room 30,60,6 keeps the action strip: PASS"; else echo "office --room: FAIL"; bad=1; fi

echo "== plan_lint on the copy (failures outside this recipe's rules are expected; listed, not asserted) =="
node "$here/plan_lint.mjs" "$WORK" --kit "$KIT"

[ $bad -eq 0 ] && echo "PLACE SCAFFOLD TEST: PASS" || { echo "PLACE SCAFFOLD TEST: FAIL"; exit 1; }
