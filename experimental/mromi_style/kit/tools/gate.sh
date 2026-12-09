#!/bin/bash
# Run the hard gates for a video; exit 1 on any failure. Every still / render wrapper calls this first.
# Anti-gaming: after a FAIL the failing gate names + a copy of plan/shots.json go to build/<v>.lastfail*. If the next run follows a fail
# and the only plan change is `angle` / `amount` values, it is relabelling, not fixing the picture: print GAMING and exit 1.
cd "$(dirname "$0")/.."; V=$1; S=src/videos/$V/plan/shots.json; mkdir -p build
if [ -f build/$V.lastfail ] && [ -f build/$V.lastfail.json ] && [ -f $S ] && ! cmp -s $S build/$V.lastfail.json; then
  node -e 'const f=require("fs"),r=(p)=>JSON.parse(f.readFileSync(p)),z=(a)=>JSON.stringify(a.map((s)=>{s=Object.assign({},s);delete s.angle;delete s.amount;return s}));
    process.exit(z(r(process.argv[1]))===z(r(process.argv[2]))?0:1)' build/$V.lastfail.json $S &&
  { echo "GAMING: only angle/amount changed after a gate fail; fix the camera/staging, not the label"; exit 1; }
fi
O=$(VIDEO=$V npx tsx --tsconfig src/videos/$V/tsconfig.json src/engine/check/gates.ts 2>/dev/null); R=$?
echo "$O" | tail -25
if [ $R != 0 ]; then echo "$O" | grep '^FAIL' | awk '{print $2}' | sort -u | tr '\n' ' ' > build/$V.lastfail; [ -f $S ] && cp $S build/$V.lastfail.json; else rm -f build/$V.lastfail build/$V.lastfail.json; fi
exit $R
