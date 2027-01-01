#!/bin/bash
# photo-real stills: scenes/photo.sh <film dir with export x/> <out dir> shot_001 [shot_002 ...]     (about 5 minutes a shot on 4 cores)
W=$1; O=$2; shift 2; H="$(cd "$(dirname "$0")" && pwd)"; F="$H/../../rick-stickman-3d/film3d"; . ~/.cache/film3d/env.sh; export NODE_PATH=$(npm root -g)
for id in "$@"; do d=$O/$id; mkdir -p $d
  node $F/render.mjs $W/x --stills $id --n 8 --w 1080 --h 1920 --out $d/r > $d/full.log 2>&1 && cp $d/r/$id.png $d/full.png
  node $F/render.mjs $W/x --stills $id --matte --w 1080 --h 1920 --out $d/r > $d/matte.log 2>&1 && cp $d/r/$id.png $d/matte.png
  MASK=1 $BPY $H/photoreal.py $W $W/x $id $d/mask.png > $d/mask.log 2>&1
  TARGET=$d/full.png $BPY $H/photoreal.py $W $W/x $id $d/l5.png > $d/l5.log 2>&1
  [ -n "$DIRECTION" ] && MASK=front $BPY $H/photoreal.py $W $W/x $id $d/front.png > $d/front.log 2>&1
  $BPY $H/photo_finish.py $O $W $id 2>/dev/null | grep "^shot" || echo "$id NO PICTURE: $(grep -hE 'Error|Traceback' $d/*.log | head -2)"
done
echo DONE
