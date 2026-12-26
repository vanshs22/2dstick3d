# the whole film -> cast -> models -> logic      (STILLS=1 goes on to light and one still a shot)
set -e -o pipefail
. ~/.cache/film3d/env.sh; export NODE_PATH=$(npm root -g); SB=/home/user/2dstick3d/skill/rick-stickman-blender; W=/tmp/dd7; S=/tmp/claude-0/s/171079419859/scratchpad
cd $SB; rm -rf $W/x $W/scene_specs; python3 film_spec/dirty_dish/shoot.py $W $S/vf/words.json
[ -n "$NOCAST" ] || python3 studio/studio.py cast $W $W/cast $W --motion > $W/cast.log 2>&1
cd scenes; $BPY export_shots.py $W all $W/x > $W/export.log 2>&1 || [ -f $W/x/manifest.json ]; grep -E "Error|Trace|FAIL|ENV " $W/export.log | grep -v "shader node" | head -20 || true
cd ../../rick-stickman-3d/film3d; $GEO logic.py $W/x > $W/logic.log 2>&1 || true; grep -c FAULT $W/logic.log || true
[ -n "$STILLS" ] || exit 0
$GEO bake.py $W/x --rays 24 > $W/bake.log 2>&1
node render.mjs $W/x --stills all --n 8 --w 540 --h 960 --out $W/st > $W/st.log 2>&1; grep -E "PAGE ERROR|Shader" $W/st.log | head -5 || true
montage $W/st/shot_*.png -tile 8x -geometry 270x480+4+4 -depth 8 PNG24:$S/sheet7.png
echo DONE
