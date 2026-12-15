#!/bin/bash
# direction_test.sh [videoDir]  : negative tests of the DIRECTION lint rules (cut, emotion, placement, depth, beats).
# Copies a passing video's plan to /tmp, breaks ONE thing per case and checks that plan_lint fails with exactly that rule. Run from the repo root.
#   source /root/.cache/env.sh; bash skill/rick-stickman-3d/tools/direction_test.sh experimental/mromi_style/kit/src/videos/25_toaster
V=${1:-experimental/mromi_style/kit/src/videos/25_toaster}; K=${KIT:-experimental/mromi_style/kit}; SK=$(cd "$(dirname "$0")" && pwd)
T=/tmp/direction_test; rm -rf $T; mkdir -p $T
ok=0; bad=0
run() {  # name rule python-mutation
  rm -rf $T/v; mkdir -p $T/v; cp -r $V/plan $T/v/plan; cp -r $V/audio $T/v/audio 2>/dev/null
  python3 - "$T/v/plan" <<EOF
import json, sys
d = sys.argv[1]
def L(n): return json.load(open(f"{d}/{n}.json"))
def S(n, x): json.dump(x, open(f"{d}/{n}.json", "w"), indent=1)
$3
EOF
  out=$(node $SK/plan_lint.mjs $T/v --kit $K 2>&1)
  if echo "$out" | grep -q "LINT FAIL $2 "; then echo "ok   $1 -> $2"; ok=$((ok+1)); else echo "MISS $1: expected a $2 failure"; echo "$out" | head -5; bad=$((bad+1)); fi
}
run "jump cut"          cut        'a=L("shots"); a[1]["sub"]=a[0]["sub"]; a[1]["scene"]=a[0]["scene"]; a[1].pop("type",None); a[1]["from"]=a[0].get("to",a[0]["from"]); a[1]["side"]=a[0].get("side",0); a[1]["angle"]=a[0].get("angle","eye"); S("shots",a)'
run "same size x3"      cut        'a=L("shots"); [a[i].update({"from":"MS","to":"MS","scene":a[3]["scene"]}) for i in (3,4,5)]; S("shots",a)'
run "line crossed"      cut        'a=L("shots"); i=[k for k,s in enumerate(a) if s["name"]=="s8"][0]; a[i]["side"]=20; a[i+1]["scene"]=a[i]["scene"]; a[i+1]["sub"]=a[i]["sub"]; a[i+1]["side"]=-20; a[i+1]["from"]="CU"; S("shots",a)'
run "orphan insert"     cut        'a=L("shots"); w=L("world"); [o.update({"p":[o["p"][0]+40,o["p"][1],o["p"][2]]}) for p in w["places"].values() for o in p["objects"] if o["id"] in ("snail_1","potato_1")]; S("world",w)'
run "smile at died"     emotion    'a=L("acting"); sh=L("shots"); [x.update({"sub":"goldman+prop:home_toaster_k"}) for x in sh if x["name"]=="s9"]; [x.pop("type",None) for x in sh if x["name"]=="s9"]; S("shots",sh)
for r in a:
    r["faces"]=[[t,"happy"] if (isinstance(t,(int,float)) and 20.0<=t<=24.5) else [t,e] for t,e in r["faces"]]
S("acting",a)'
run "stand in a prop"   placement  'a=L("acting"); r=[r for r in a if r["who"]=="goldman"][0]; r["blocking"]=[[0,[-3.2,6.0]]]; r["gaze"]=[[0,"cam"]]; r["contacts"]=[]; S("acting",a)'
run "people overlap"    placement  'a=L("acting"); g=[r for r in a if r["who"]=="goldman"][0]; w=[r for r in a if r["who"]=="grandma"][0]; w["blocking"]=[[0,[g["blocking"][0][1][0]+0.2,g["blocking"][0][1][1]]]]; S("acting",a)'
run "flat set"          depth      'w=L("world"); [o.pop("layer",None) for p in w["places"].values() for o in p["objects"]]; S("world",w)'
run "no horizon"        depth      'w=L("world"); p=w["places"]["garden"]; p["objects"]=[o for o in p["objects"] if o.get("kit")!="Land" and not any(k in (o["id"]+" "+str(o.get("model",""))).lower() for k in ("hill","tree","building","mountain","forest","sea","facade","skyline"))]; S("world",w)'
run "no role mapped"    roles      's=L("story"); s.pop("roles",None); S("story",s)'
run "one role two people" roles    's=L("story"); s["roles"]={"grandma":"mother","woman":"mother"}; S("story",s)'
run "mother not on screen" roles   'a=L("acting"); a=[r for r in a if not (r["who"]=="grandma" and r["beat"]=="melt")]; S("acting",a)'
run "price with no sign" numbers   'w=L("world"); [p.__setitem__("objects",[o for o in p["objects"] if o["id"] not in ("tag_shop","tag_home")]) for p in w["places"].values()]; S("world",w)'
run "parts with wrong sign" numbers 'w=L("world"); [o["props"].__setitem__("text","700 PARTS") for p in w["places"].values() for o in p["objects"] if o["id"]=="tag_parts"]; S("world",w)'
run "seven empty seconds" empty    's=L("shots"); [x.update({"sub":"prop:shop_toaster"}) for x in s if x["name"] in ("s2b","s4","s5")]; S("shots",s)'
# beats: a full valid beats.json, then one lie
BEATS=$(mktemp); node $SK/plan_beats.mjs --derive $V --print > $BEATS 2>/dev/null
if [ -s $BEATS ]; then
run "beat: ghost subject" beats    "b=json.load(open('$BEATS')); b[2]['subjects']=['ghost_object']; S('beats', b)"
run "beat: wrong action"  beats    "b=json.load(open('$BEATS')); b[3]['action']=['flex']; S('beats', b)"
run "beat: no link why"   beats    "b=json.load(open('$BEATS')); b[1]['link']={'kind':'match','why':''}; S('beats', b)"
run "beat: count"         beats    "b=json.load(open('$BEATS')); S('beats', b[:-1])"
else echo "SKIP beats cases: plan_beats.mjs --derive --print produced nothing"; fi
echo "direction_test: $ok failed as expected, $bad missed"; [ $bad = 0 ]
