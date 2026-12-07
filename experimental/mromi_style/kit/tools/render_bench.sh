#!/bin/bash
# usage: tools/render_bench.sh <video> <frame> [n=30]   Prints the 1080x1920 ("Video") render cost: seconds per frame and startup.
# Renders <frame> alone (t1) and <frame>..<frame>+n-1 (tn) with `remotion render` (not `still`: a still is mostly cold start), then
#   s/frame = (tn - t1) / (n - 1), startup = t1 - s/frame, 900-frame projection = startup + 900 * s/frame.
# Same flags as tools/render.sh. Env: GL (renderer), CONC (concurrency), PROPS (e.g. '{"exp":"msaa=0"}' for A/B), FAST=1 (animatic look).
# Fails loudly (exit 1 + message) when the bundle or a render fails or a render does not hold the frames asked for.
cd "$(dirname "$0")/.."; V=$1; F=$2; N=${3:-30}
[ -n "$V" ] && [ -n "$F" ] || { echo "usage: tools/render_bench.sh <video> <frame> [n=30]"; exit 1; }
CH=${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
O=out/bench/$V; mkdir -p $O
VIDEO=$V npx remotion bundle src/index.ts --out-dir build/$V >$O/bundle.log 2>&1 || { tail -5 $O/bundle.log; echo "BENCH FAIL: bundle of '$V' failed ($O/bundle.log)"; exit 1; }
P=${PROPS:-{\}}; [ "$FAST" = 1 ] && P=$(node -e 'const p=JSON.parse(process.argv[1]);p.fast=true;console.log(JSON.stringify(p))' "$P")
run() {   # run <frames> <count> -> prints seconds
  local s=$(date +%s.%N) m=$O/f$1.mp4
  npx remotion render build/$V Video $m --frames=$1 --props="$P" --browser-executable=$CH --chrome-mode=headless-shell --gl=${GL:-swangle} \
    --concurrency=${CONC:-3} --timeout=300000 --crf=16 --log=info >$O/render_$1.log 2>&1 || { tail -5 $O/render_$1.log >&2; echo "BENCH FAIL: render $1 of '$V' failed ($O/render_$1.log)" >&2; return 1; }
  local e=$(date +%s.%N) k=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of default=nw=1:nk=1 $m 2>/dev/null)
  [ "$k" = "$2" ] || { echo "BENCH FAIL: render $1 of '$V' holds ${k:-no} frames, expected $2 ($m)" >&2; return 1; }
  echo "$e - $s" | bc
}
T1=$(run $F-$F 1) || exit 1
TN=$(run $F-$((F + N - 1)) $N) || exit 1
python3 -c "import sys; t1,tn,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]); pf=(tn-t1)/(n-1); st=t1-pf
print(f'{sys.argv[4]} frame {sys.argv[5]} gl={sys.argv[6]} conc={sys.argv[7]} props={sys.argv[8]}: t1={t1:.1f}s t{n}={tn:.1f}s')
print(f's/frame {pf:.2f}  startup {st:.1f}s  900 frames ~ {(st+900*pf)/60:.1f} min')" $T1 $TN $N $V $F ${GL:-swangle} ${CONC:-3} "$P"
