#!/bin/bash
# Fixture test for the camera gates' rules (THIRDS HEADROOM LEADROOM MOTIVATED VARIETY): each FAILs a bad case and PASSes a good one. No story needed.
cd "$(dirname "$0")/.."; npx tsx src/engine/check/fixtures/cam/camtest.ts && echo "CAMTEST PASS" || { echo "CAMTEST FAIL"; exit 1; }
