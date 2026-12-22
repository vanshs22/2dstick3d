#!/bin/bash
# After film.sh: everything a producer signs before a video is rendered (contact sheet, script, cast from three sides, objects, places, camera, animation, light and sound plans, checks).
#   bash package.sh <film dir> <work dir of film.sh> <out dir>        film dir = film/<name> of the repository
set -e -o pipefail
F3D=$(cd "$(dirname "$0")" && pwd); SB=$F3D/../../rick-stickman-blender; E=${STUDIO_HOME:-$HOME/.cache/film3d}/env.sh; [ -n "$BPY" ] && [ -n "$GEO" ] || . "$E"
FILM=$(realpath "$1"); W=$(realpath "$2"); OUT=$(realpath -m "$3"); C=$W/cast; X=$W/castx; export NODE_PATH=${NODE_PATH:-$(npm root -g)}; trap 'echo "STOPPED at: $STAGE"' ERR
cd "$SB"
STAGE="cast from three sides"; echo "== $STAGE"; python3 studio/sheets.py castfilm "$FILM" "$C"; python3 studio/studio.py cast "$C" "$C/cast" | tail -1
(cd scenes && "$BPY" export_shots.py "$C" all "$X" > "$W/castx.log" 2>&1) || [ -f "$X/manifest.json" ]
"$GEO" "$F3D/bake.py" "$X" studio --rays "${RAYS:-24}" | tail -1; node "$F3D/render.mjs" "$X" --stills all --n "${N:-16}" --w 1920 --h 405 --out "$X/st" | grep -a STILL
STAGE="objects and places"; echo "== $STAGE"; python3 studio/sheets.py views "$FILM" "$W/x" "$W/views.json"; node "$F3D/render.mjs" "$W/x" --views "$W/views.json" --stills all --n "${N:-16}" --w 960 --h 540 --out "$W/x/views" | grep -ac STILL
STAGE="package"; python3 studio/sheets.py package "$FILM" "$W/x/st" "$X/st" "$W/x/views" "$W/check" "$OUT"
