#!/bin/bash
# Run the hard gates for a video; exit 1 on any failure. Every still / render wrapper calls this first.
cd "$(dirname "$0")/.."; V=$1
VIDEO=$V npx tsx --tsconfig src/videos/$V/tsconfig.json src/engine/check/gates.ts 2>/dev/null | tail -25
exit ${PIPESTATUS[0]}
