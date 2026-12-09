#!/bin/bash
# usage: tools/cams.sh <video>   the engine's camera per shot at the shot's middle frame (the frame DRESS / SETBLOCK / NOUNVIS look at):
#   camera x,y,z, look-at, focal, distance to the subject, subject height as a share of the frame height, place, the floor's extents and
#   whether the camera stands on it. Use it instead of shrinking the floor to make CAMROOM print camera positions. Judges nothing.
cd "$(dirname "$0")/.."; V=$1; [ -n "$V" ] && [ -d src/videos/$V ] || { echo "usage: tools/cams.sh <video>"; exit 2; }
cat <<'TXT'
# NAMES: the gates write a camera key = shot name + key index (+ '~' while the camera travels to the next key).
#   s10 = key 0 of shot s1;  s11~ = the move into key 1 of shot s1;  s100 = key 0 of shot s10.  tools/gate.sh prints 's10 (shot s1, key 0)'.
#   DRESS / DIRECT / NOUNVIS / LOGIC name the shot (or the place / the noun word) itself.
TXT
E=$(mktemp); VIDEO=$V npx tsx --tsconfig src/videos/$V/tsconfig.json src/engine/check/cams.ts 2>$E; r=$?
[ $r = 0 ] || { echo "cams.ts failed:"; tail -8 $E; }; rm -f $E; exit $r
