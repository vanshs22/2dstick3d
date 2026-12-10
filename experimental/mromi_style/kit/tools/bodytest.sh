#!/bin/bash
# Fixture test for reach2 (two-hand IK with catalog grips), the three sit poses and the CONTACT gate's both-hands check.
#   runs on the _bodytest video (plan/: a kettle lifted with two hands, three seated poses at desks, seat heights from the catalog probe).
#   pure checks: probe scaling, carry2 (the object follows the hands), hands within 1.5 cm of the grips, elbows >= 35 deg, hips on the seat,
#   thigh / lean per pose. Gate checks: the clean video has no SEAT / CONTACT issue; a contact whose left (or right) grip is 15 cm off fails.
cd "$(dirname "$0")/.."; export VIDEO=_bodytest
node ../../../skill/rick-stickman-3d/tools/plan_build.mjs . $VIDEO >/dev/null || { echo "BODYTEST FAIL (plan_build)"; exit 1; }
npx tsx --tsconfig src/videos/$VIDEO/tsconfig.json src/engine/check/fixtures/body/bodytest.ts 2>&1 | grep -v "getInputProps\|To hide this\|typeof window\|THREE_CJS\|Replace .const THREE\|trace-deprecation" || exit 1
