#!/bin/bash
# usage: tools/looktest.sh <video> <outdir> <frame[,frame...]> <variant>...   A/B stills of ONE frame from ONE bundle (no gate, no review: a look tool).
#   variant = exp string, e.g. base | nolut | nobloom | nolut+nobloom ; "@N" appends the sub-frame (motion blur): base@0 base@1 ...
#   Output <outdir>/<video>_f<frame>_<variant>.png  (variant name with @ -> _sf). Env as render.sh (RES, LOOK_TIER, GL). Bundle: build/looktest_<video>.
#   Prints the seconds each still took. Example: tools/looktest.sh 20_millends $W 330 base nolut
cd "$(dirname "$0")/.."; V=$1; O=$2; FRAMES=$3; shift 3; mkdir -p $O
. tools/env.sh || exit 1
B=build/looktest_$V; [ -n "$NOBUNDLE" ] && [ -d $B ] || VIDEO=$V npx remotion bundle src/index.ts --out-dir $B >$O/bundle.log 2>&1 || { tail -5 $O/bundle.log; exit 1; }
n=0
for F in ${FRAMES//,/ }; do for v in "$@"; do e=${v%@*}; s=; [ "$e" != "$v" ] && s=${v#*@}; [ "$e" = base ] && e=
  x=$e; [ "$LOOK_TIER" = preview ] && x="preview${e:++$e}"; P="{\"exp\":\"$x\"${s:+,\"subframe\":$s}}"; out=$O/${V}_f${F}_${v/@/_sf}.png
  [ -s $out ] && [ -z "$FORCE" ] && continue   # FORCE=1 re-renders
  ( t=$(date +%s%N); npx remotion still $B Video $out --frame=$F --props="$P" --browser-executable=$CH --chrome-mode=headless-shell --gl=$GLF $SC --timeout=${TMO:-600000} >$out.log 2>&1 \
    && echo "$out $(( ($(date +%s%N)-t)/1000000000 ))s" || { echo "FAILED $out (see $out.log)"; } ) &
  n=$((n+1)); [ $((n % ${PAR:-3})) = 0 ] && wait; done; done; wait
