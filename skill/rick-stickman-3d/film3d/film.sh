#!/bin/bash
# One run from a film module to stills that passed the checks. No Blender picture is rendered: bpy models and exports, three.js draws.
#   bash film.sh <make_story.py> <work dir>        stops at the first stage that fails, says which, and can be run again
#   BPY = python with bpy 4.2, GEO = python with embreex + scipy, SFX = python with earshot, VOICE = piper .onnx, N = samples per still (24)
set -e -o pipefail
SRC=$(realpath "$1"); W=$(realpath -m "$2"); F3D=$(cd "$(dirname "$0")" && pwd); SB=$F3D/../../rick-stickman-blender; mkdir -p "$W"; : "${BPY:?}" "${GEO:?}"; export NODE_PATH=${NODE_PATH:-$(npm root -g)}
say() { echo "== $*"; }; trap 'echo "STOPPED at: $STAGE"' ERR
cd "$SB"
if grep -q "^PLACES" "$SRC"; then STAGE="staging and directing"; say $STAGE; BPY="$BPY" "$GEO" studio/auto_direct.py "$SRC"; fi
STAGE="story and cameras"; say $STAGE; FILM=$(realpath "$(python3 studio/studio.py build "$SRC" | tee /dev/stderr | awk '/^built/{print $2}')"); python3 studio/studio.py check "$FILM"
STAGE="drawing the cast"; say $STAGE; python3 studio/studio.py cast "$FILM" "$(python3 -c "import json,glob,sys;print(json.load(open(sorted(glob.glob(sys.argv[1]+'/scene_specs/*.json'))[0]))['cast_dir'])" "$FILM")" | tail -3
STAGE="models"; say $STAGE; (cd scenes && "$BPY" export_shots.py "$FILM" all "$W/x" > "$W/export.log" 2>&1) || [ -f "$W/x/manifest.json" ]
cd "$F3D"
STAGE="realism gate"; say $STAGE; "$GEO" gate.py "$W/x"
STAGE="light"; say $STAGE; "$GEO" bake.py "$W/x" $(python3 -c "import json,sys;print(*json.load(open(sys.argv[1]))['places'])" "$W/x/manifest.json") --rays "${RAYS:-48}"
STAGE="pictures"; say $STAGE; node render.mjs "$W/x" --stills all --n "${N:-24}" $SIZE --out "$W/x/st"
if [ -n "$VOICE" ] && [ -n "$SFX" ]; then STAGE="voice, sound, final checks"; say $STAGE; (cd "$SB" && python3 studio/final_check.py "$FILM" "$W/x/st" "$W/check" --voice-model "$VOICE" --earshot "$SFX"); else say "voice and sound skipped: set VOICE and SFX"; fi
say "done. Now open every picture in $W/x/st: the gate finds missing, floating, flat and black things, it cannot see ugly"
