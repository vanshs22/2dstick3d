#!/bin/bash
# usage: tools/direction.sh <video>   writes src/videos/<v>/review/DIRECTION.md: the film second by second, read back from the real
# camera and stage (camera segments with times, distance, lens, height; every character change). Read it before stills.
cd "$(dirname "$0")/.."; V=$1; mkdir -p src/videos/$V/review
VIDEO=$V npx tsx --tsconfig src/videos/$V/tsconfig.json src/engine/check/direction.ts 2>/dev/null | sed -n '/^# Direction sheet/,$p' > src/videos/$V/review/DIRECTION.md || exit 1
echo "direction: src/videos/$V/review/DIRECTION.md ($(grep -c '^## ' src/videos/$V/review/DIRECTION.md) shots)"
