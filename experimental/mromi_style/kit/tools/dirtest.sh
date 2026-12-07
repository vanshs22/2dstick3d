#!/bin/bash
# Negative test for the direction gates: the _dirtest fixture breaks each rule once; every rule must FAIL by name.
cd "$(dirname "$0")/.."; o=$(timeout 900 npx tsx --tsconfig src/videos/_dirtest/tsconfig.json src/engine/check/gates.ts 2>&1); bad=0
for r in MOTIVE VARIETY LANDING STILL LENGTH; do echo "$o" | grep -q "^FAIL   DIRECT.*$r" && echo "ok   $r fails" || { echo "MISS $r did not fail"; bad=1; }; done
[ $bad = 0 ] && echo "DIRTEST PASS" || { echo "$o" | grep -E "FAIL|warn" | head -20; echo "DIRTEST FAIL"; exit 1; }
