# one lab shot through export, light and stills. Usage: SHOTS=shot_018 LM=1024 bash lab.sh
. ~/.cache/film3d/env.sh; export NODE_PATH=$(npm root -g); SB=/home/user/2dstick3d/skill/rick-stickman-blender; F=$SB/../rick-stickman-3d/film3d; W=/tmp/lm
rm -rf $W/x; cd $SB/scenes; LIGHTMAP_PX=${LM:-1024} LIGHTMAP_SAMPLES=${SMP:-24} $BPY export_shots.py /tmp/dd7 ${SHOTS:-shot_018} $W/x > $W/export.log 2>&1; grep -E "LIGHTMAP|Traceback|Error:|^ENV|FAIL" $W/export.log | head -6
$GEO $F/bake.py $W/x --rays 24 > $W/bake.log 2>&1 || tail -5 $W/bake.log
node $F/render.mjs $W/x --stills all --n ${N:-6} --w 540 --h 960 --out $W/on > $W/on.log 2>&1; grep -E "PAGE ERROR|Shader" $W/on.log | head -3
