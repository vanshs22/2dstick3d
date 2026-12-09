#!/bin/bash
# usage: tools/stills.sh <video> <outdir> [--full] frame...   (refuses when a hard gate fails, unless NOGATE=1)
#   default composition Preview (540x960) for logic checks; --full = Video (1080x1920) for look/sharpness checks.
#   Bundles ONCE per call (build/<video>; BUNDLE_DIR=<dir> puts it elsewhere), then renders 3 stills at a time (4 cores) from the bundle.
#   NOGATE=1  LOOK MODE: render although hard gates fail, so you can LOOK at the frame a gate complains about. Prints a banner and writes
#             <outdir>/NOGATE; review.py ok refuses a review made from such stills. render.sh does not honour NOGATE.
#   Every PNG is checked afterwards: a missing / undecodable still (renderer crash) prints its log and exits 1; a decodable PNG under 20 KB
#   (a black frame with only the caption is ~9 KB) prints TINY and exits 3, so the caller can still look at it and still_qa.py flags it BLACK.
cd "$(dirname "$0")/.."; V=$1; O=$2; shift 2; COMP=Preview; [ "$1" = "--full" ] && { COMP=Video; shift; }
mkdir -p $O
if [ -n "$NOGATE" ]; then
  tools/gate.sh $V >$O/gates.txt 2>&1 && rm -f $O/NOGATE || {
    M="GATES NOT CLEAN: stills are for looking only, review.json cannot be marked PASS from them"
    echo "################################################################"; echo "# $M"; grep -E '^(FAIL by gate|GAMING)' $O/gates.txt | sed 's/^/# /'; echo "################################################################"
    echo "$M" > $O/NOGATE; }
else
  tools/gate.sh $V >/dev/null || { echo "GATES FAIL - fix before rendering (tools/gate.sh $V), or look anyway with NOGATE=1 (not a review)"; exit 1; }
  rm -f $O/NOGATE
fi
. tools/env.sh || exit 1
B=${BUNDLE_DIR:-build/$V}
VIDEO=$V npx remotion bundle src/index.ts --out-dir $B >$O/bundle.log 2>&1 || { tail -5 $O/bundle.log; exit 1; }
n=0
for f in "$@"; do rm -f $O/f$f.png   # a stale PNG must not hide a crash
  npx remotion still $B $COMP $O/f$f.png --frame=$f ${PROPS:+--props=$PROPS} --browser-executable=$CH --chrome-mode=headless-shell --gl=$GLF $SC --timeout=300000 >$O/log$f.txt 2>&1 &
  n=$((n+1)); [ $((n % 3)) = 0 ] && wait; done; wait
# check every expected PNG: exists, > 20 KB, decodes
ST=$(python3 - $O "$@" <<'EOF'
import os, sys
from PIL import Image
d = sys.argv[1]
for f in sys.argv[2:]:
    p = os.path.join(d, f'f{f}.png')
    if not os.path.exists(p): print(f, 'missing'); continue
    try: Image.open(p).load()
    except Exception: print(f, 'undecodable'); continue
    print(f, 'tiny' if os.path.getsize(p) < 20480 else 'ok')
EOF
)
crash=$(echo "$ST" | awk '$2=="missing"||$2=="undecodable"{print $1}'); tiny=$(echo "$ST" | awk '$2=="tiny"{print $1}')
if [ -n "$crash" ]; then
  echo "STILLS CRASHED: $(echo $crash | wc -w) of $# frames have no usable PNG (frames: $(echo $crash))"
  e=$(for f in $crash; do grep -m1 -E 'Error|error|Exception' $O/log$f.txt; done | sort | uniq -c | sort -rn | head -1 | sed 's/^ *//')
  [ -n "$e" ] && echo "FIRST RENDERER ERROR (x count): $e"
  for f in $(echo $crash | tr ' ' '\n' | head -3); do echo "--- last lines of $O/log$f.txt"; tail -n 6 $O/log$f.txt | cut -c1-240; done
  exit 1
fi
echo "$(echo "$ST" | grep -c ' ok') of $# stills ok in $O"
if [ -n "$tiny" ]; then echo "TINY: f$(echo $tiny | sed 's/ /, f/g') under 20 KB (nearly empty or black: look, tools/still_qa.py will say)"; exit 3; fi
