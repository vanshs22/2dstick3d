#!/bin/bash
# usage: tools/lighttest.sh <outdir> [kind ...]   (REALISM_PLAN 1.11 light rig: exposure check per scene kind)
#   One final-tier still per scene kind, rendered twice from the same bundle: the previous rig (exp=oldrig) and the new rig, then the mean luma of both and
#   the ratio. Target: new within +-15 % of old. Interiors (office_day warm_interior dusk_window) are shot in the kitchen of 19_dishwasher (frame $FI, default 105),
#   exteriors in the street of 20_millends (frame $FE, default 150). Scratch stories src/videos/_lt_int and _lt_ext are copies whose SCENES come from the
#   `kind` prop; they are deleted at the end. LT_PAR=2 renders in parallel (default 2). Needs PIL (the toolchain venv on PATH, see tools/env.sh).
cd "$(dirname "$0")/.."; O=$1; shift; mkdir -p $O; O=$(cd $O && pwd)
INT="office_day warm_interior dusk_window"; EXT="overcast harsh_noon sunny_day golden_hour night_city dusk_outdoor forest_dusk forest_lantern tense_dark"
KINDS=${*:-$INT $EXT}; FI=${FI:-105}; FE=${FE:-150}; PAR=${LT_PAR:-2}
. tools/env.sh || exit 1
mk() { d=src/videos/$1; rm -rf $d; cp -r src/videos/$2 $d; rm -rf $d/audio $d/review
  # SCENES = one cue at 0 s with the kind from the render props; everything else of the story stays (world, shots, stage)
  sed -i "s|^export const SCENES: .*|import {getInputProps} from 'remotion';\nexport const SCENES: [number, string][] = [[0, (getInputProps() as any).kind]];|" $d/look.ts
  grep -q getInputProps $d/look.ts || { echo "lighttest: could not patch $d/look.ts"; exit 1; }; }
trap 'rm -rf src/videos/_lt_int src/videos/_lt_ext' EXIT
mk _lt_int 19_dishwasher; mk _lt_ext 20_millends
for v in int ext; do VIDEO=_lt_$v npx remotion bundle src/index.ts --out-dir $O/b_$v --browser-executable=$CH --chrome-mode=headless-shell >$O/bundle_$v.log 2>&1 || { tail -5 $O/bundle_$v.log; exit 1; }; done
n=0
for k in $KINDS; do case " $INT " in *" $k "*) v=int; fr=$FI;; *) v=ext; fr=$FE;; esac
  for rig in old new; do e=final; [ $rig = old ] && e=oldrig
    [ $rig = old ] && [ -s $O/${k}_old.png ] && continue   # the old rig does not change: keep its still (rm it to redo)
    npx remotion still $O/b_$v Video $O/${k}_$rig.png --frame=$fr --props="{\"kind\":\"$k\",\"exp\":\"$e\"}" --browser-executable=$CH --chrome-mode=headless-shell --gl=$GLF $SC --timeout=900000 >$O/${k}_$rig.log 2>&1 &
    n=$((n+1)); [ $((n % PAR)) = 0 ] && wait; done; done; wait
python3 - $O $KINDS <<'EOF'
import sys, numpy as np
from PIL import Image
O, ks = sys.argv[1], sys.argv[2:]
def luma(p):
    try: a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    except Exception: return None
    return float((a @ np.array([.2126, .7152, .0722], np.float32)).mean() * 255)
print(f"{'kind':16s} {'old':>7s} {'new':>7s} {'new/old':>8s}")
for k in ks:
    o, n = luma(f'{O}/{k}_old.png'), luma(f'{O}/{k}_new.png')
    print(f"{k:16s} {o or 0:7.1f} {n or 0:7.1f} {(n / o if o and n else 0):8.2f}" + ('' if o and n and abs(n / o - 1) <= 0.15 else '   <-- outside +-15 %'))
EOF
