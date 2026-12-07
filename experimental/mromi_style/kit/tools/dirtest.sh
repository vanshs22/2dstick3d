#!/bin/bash
# Negative test for the direction gates: the _dirtest fixture breaks each rule once; each (shot, rule) must FAIL with its message.
cd "$(dirname "$0")/.."; o=$(timeout 900 npx tsx --tsconfig src/videos/_dirtest/tsconfig.json src/engine/check/gates.ts 2>&1); bad=0
chk() { echo "$o" | grep -q "^FAIL   DIRECT $1 .*$2" && echo "ok   $1 $2" || { echo "MISS $1 $2"; bad=1; }; }
chk a "MOTIVE"; chk b "LANDING"; chk e "three times in a row"; chk f "same move as b"; chk e "STILL"; chk f "LENGTH"
[ $bad = 0 ] && echo "DIRTEST PASS" || { echo "$o" | grep -E "^FAIL|^warn" | head -20; echo "DIRTEST FAIL"; exit 1; }
