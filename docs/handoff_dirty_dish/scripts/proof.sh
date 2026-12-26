set -e -o pipefail
. ~/.cache/film3d/env.sh; export NODE_PATH=$(npm root -g); SB=/home/user/2dstick3d/skill/rick-stickman-blender; F=$SB/../rick-stickman-3d/film3d; W=/tmp/proof; S=/tmp/claude-0/s/171079419859/scratchpad
python3 $S/proof.py; rm -rf $W/cast $W/x; cd $SB; python3 studio/studio.py cast $W $W/cast $W --motion > $W/cast.log 2>&1
cd scenes; LIGHTMAP_PX=${LM:-1024} LIGHTMAP_SAMPLES=24 $BPY export_shots.py $W all $W/x > $W/export.log 2>&1 || [ -f $W/x/manifest.json ]; grep -E "Traceback|CAST_FALLBACK|^FAIL" $W/export.log | head -5 || true
$GEO $F/logic.py $W/x > $W/logic.log 2>&1 || true; grep -m5 FAULT $W/logic.log || true
$GEO $F/bake.py $W/x --rays 24 > $W/bake.log 2>&1
for a in 0 .3 .55 .78 .99; do node $F/render.mjs $W/x --stills shot_007 --at $a --n 6 --w 540 --h 960 --out $W/a$a > $W/st.log 2>&1; done
montage $W/a0/shot_007.png $W/a.3/shot_007.png $W/a.55/shot_007.png $W/a.78/shot_007.png $W/a.99/shot_007.png -tile 5x -geometry 360x640+4+4 -depth 8 PNG24:$S/proof.png
