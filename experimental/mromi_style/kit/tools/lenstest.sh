#!/bin/bash
# Self-check for the physical lens, handheld rig and shot types (camera/direct.ts, camera/handheld.ts). No story needed.
cd "$(dirname "$0")/.."; npx tsx src/engine/camera/fixtures/lenstest.ts && echo "LENSTEST PASS" || { echo "LENSTEST FAIL"; exit 1; }
