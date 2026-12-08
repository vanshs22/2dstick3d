#!/bin/bash
# usage: tools/stills.sh <video> <outdir> [--full] frame...   (refuses when a hard gate fails)
#   default composition Preview (540x960) for logic checks; --full = Video (1080x1920) for look/sharpness checks.
#   Bundles ONCE per call (build/<video>), then renders 3 stills at a time (4 cores) from the bundle.
cd "$(dirname "$0")/.."; V=$1; O=$2; shift 2; COMP=Preview; [ "$1" = "--full" ] && { COMP=Video; shift; }
tools/gate.sh $V >/dev/null || { echo "GATES FAIL - fix before rendering (tools/gate.sh $V)"; exit 1; }
CH=${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
mkdir -p $O; VIDEO=$V npx remotion bundle src/index.ts --out-dir build/$V >$O/bundle.log 2>&1 || { tail -5 $O/bundle.log; exit 1; }
n=0
for f in "$@"; do npx remotion still build/$V $COMP $O/f$f.png --frame=$f ${PROPS:+--props=$PROPS} --browser-executable=$CH --chrome-mode=headless-shell --gl=swangle --timeout=300000 >$O/log$f.txt 2>&1 &
  n=$((n+1)); [ $((n % 3)) = 0 ] && wait; done; wait
ls $O/*.png | wc -l
