#!/bin/bash
# Runs ON a rented Vast box (started by vast_round.sh with BOX_SCRIPT=vast_box_blender.sh): renders a frame range of a Blender scene with Cycles on the GPU,
# encodes it to <TAG>.mp4 and serves /out over HTTP on port 8000 at /<TOKEN>/<name> (vast_collect.sh downloads it). Progress: ==LOG== lines, files: ==OUT== name bytes.
# env: SPEC (film spec name, with SCENE=film_from_spec.py), BRANCH, TOKEN, BOX_END_EPOCH, PART=<first>-<last> frames, TAG (output name), RES (720x1280), SAMPLES (48), SCENE (toaster_clip.py), GRASS (1.0)
set -u; exec 2>&1
T0=$(date +%s); log() { echo "==LOG== [$(( $(date +%s) - T0 ))s] $*"; }
GH=vanshs22/2dstick3d; PART=${PART:-1-180}; TAG=${TAG:-part}; RES=${RES:-720x1280}; SAMPLES=${SAMPLES:-48}; SCENE=${SCENE:-toaster_clip.py}; GRASS=${GRASS:-1.0}; TOKEN=${TOKEN:-t$RANDOM}
export DEBIAN_FRONTEND=noninteractive
log "start branch=$BRANCH part=$PART tag=$TAG res=$RES samples=$SAMPLES"; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || log "no nvidia-smi"
( apt-get update -qq && apt-get install -y -qq --no-install-recommends ca-certificates curl xz-utils ) >/tmp/apt0.log 2>&1   # xz first: the Blender tarball is piped into tar xJ
( apt-get install -y -qq --no-install-recommends ffmpeg python3 libxxf86vm1 libsm6 libice6 libxi6 libxkbcommon0 libgl1 libxrender1 libxfixes3 libegl1 libx11-6 libxext6 fonts-dejavu-core ) >/tmp/apt.log 2>&1 & PA=$!
mkdir -p /w /out /srv/$TOKEN /opt
( for U in https://mirrors.ocf.berkeley.edu/blender/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz; do curl -fsSL -m 420 "$U" | tar xJ -C /opt && break; done ) >/tmp/blender_dl.log 2>&1 & PB=$!
command -v curl >/dev/null || { wait $PA; }
for try in 1 2 3; do curl -fsSL -m 150 "https://codeload.github.com/$GH/tar.gz/refs/heads/$BRANCH" | tar xz -C /w --strip-components=1 && break; log "source download try $try failed"; done; [ -f /w/skill/rick-stickman-blender/SKILL.md ] || { log "source download failed"; echo "==DONE=="; sleep infinity; }
log "source ok"; wait $PA; log "apt $(tail -1 /tmp/apt.log | cut -c1-80)"; wait $PB; BL=$(ls -d /opt/blender-*/blender 2>/dev/null | head -1); log "blender: ${BL:-MISSING} $(cat /tmp/blender_dl.log | tail -1)"
[ -n "$BL" ] || { echo "==DONE=="; sleep infinity; }
( cd /srv && python3 -m http.server 8000 >/tmp/srv.log 2>&1 & )
export MODELS=/w/skill/rick-stickman-blender/assets LD_LIBRARY_PATH=${LD_LIBRARY_PATH:-}
SPECJ=/w/skill/rick-stickman-blender/film_spec/${SPEC:-25_toaster}.json
if [ "$SCENE" = film_from_spec.py ]; then export MODELS=/w/models PBR=/w/pbr; python3 /w/experimental/mromi_style/fetch_pbr.py /w/pbr 2>&1 | tail -2; python3 /w/experimental/mromi_style/tools/spec_models.py $SPECJ /w/models /w/experimental/mromi_style/kit 2>&1 | tail -4 | while read l; do log "models: $l"; done; fi
mkdir -p /out/fr_$TAG; A=${PART%-*}; B=${PART#*-}
LEFT=$(( ${BOX_END_EPOCH:-$(( $(date +%s) + 1500 ))} - $(date +%s) - 150 )); log "render $PART, $LEFT s allowed"
if [ "$SCENE" = film_from_spec.py ]; then XARGS="--spec $SPECJ"; else XARGS="--grass $GRASS"; fi
if [ "$SCENE" = validate_scenes.py ]; then
  PYB=$(ls /opt/blender-*/*/python/bin/python3* 2>/dev/null | head -1); [ -n "$PYB" ] && { $PYB -m ensurepip -q 2>&1 | tail -1; $PYB -m pip install -q pillow 2>&1 | tail -1; }; log "pillow: $($PYB -c 'import PIL;print(PIL.__version__)' 2>&1 | tail -1)"   # scene-template validation stills on the GPU (Cycles): ONLY=forest,kitchen; each shot comes back as a JPG
  ( timeout $LEFT $BL -b -noaudio -P /w/skill/rick-stickman-blender/scenes/validate_scenes.py -- --out /out/fr_$TAG --gpu ${SPECS:+--specs /w/skill/rick-stickman-blender/$SPECS} --only ${ONLY:-forest} --res $RES --samples $SAMPLES ) >/tmp/bl.log 2>&1 &
else
( timeout $LEFT $BL -b -noaudio -P /w/skill/rick-stickman-blender/scenes/$SCENE -- --out /out/fr_$TAG --gpu --frames $PART --res $RES --samples $SAMPLES $XARGS ${NOMB:+--nomb} ) >/tmp/bl.log 2>&1 &
fi
PR=$!
while kill -0 $PR 2>/dev/null; do sleep 30; log "frames $(ls /out/fr_$TAG 2>/dev/null | wc -l)/$(( B - A + 1 )) | $(grep -a -E '^\[t |cycles device|Error|Traceback' /tmp/bl.log | tail -2 | tr '\n' ' ' | cut -c1-200) | $(grep -a -o 'Time:[0-9:.]* ' /tmp/bl.log | tail -1)"; done
log "blender done: $(ls /out/fr_$TAG | wc -l) frames; $(grep -a -E 'Error|Traceback' /tmp/bl.log | head -3 | tr '\n' ' ' | cut -c1-300)"
grep -a -E "^\[t |cycles device|Saved:|Time:" /tmp/bl.log | tail -30 > /out/$TAG.render.log
for f in /out/fr_$TAG/*/shot_*.png; do [ -f "$f" ] && ffmpeg -y -loglevel error -i "$f" -q:v 5 "/out/${TAG}_$(basename $(dirname $f))_$(basename ${f%.png}).jpg"; done
for f in /out/fr_$TAG/*/qa/*.md; do [ -f "$f" ] && cp "$f" "/out/${TAG}_$(basename $(dirname $(dirname $f)))_qa_$(basename $f)"; done
N=$(ls /out/fr_$TAG/f_*.png 2>/dev/null | wc -l)
if [ "$N" -gt 0 ]; then ffmpeg -y -loglevel error -framerate 30 -start_number $A -i /out/fr_$TAG/f_%04d.png -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p /out/$TAG.mp4; fi
for f in $TAG.mp4 $TAG.render.log; do [ -f /out/$f ] && { ln -sf /out/$f /srv/$TOKEN/$f; echo "==OUT== $f $(stat -c %s /out/$f)"; echo "==OUT== $f $(stat -c %s /out/$f)" >> /tmp/outs.txt; }; done
[ -f /out/$TAG.mp4 ] && ffmpeg -y -loglevel error -i /out/$TAG.mp4 -vf "select='not(mod(n,10))',scale=216:-2,tile=6x2" -frames:v 1 -update 1 /out/$TAG.strip.jpg 2>/dev/null
for k in 0 1 2 3 4 5; do F=$(ls /out/fr_$TAG/f_*.png 2>/dev/null | awk -v k=$k 'BEGIN{n=0}{a[n++]=$0}END{if(n)print a[int((n-1)*k/5)]}'); [ -n "$F" ] && ffmpeg -y -loglevel error -i "$F" -vf scale=360:-2 -q:v 5 /out/$TAG.still$k.jpg 2>/dev/null; done
# HTTP to the box is closed from the sandbox that runs vast_round.sh: results come back through the log (tail 20000 lines of 120 chars), smallest first
for f in /out/*.mp4; do [ -f "$f" ] && [ $(stat -c %s "$f") -gt 900000 ] && ffmpeg -y -loglevel error -i "$f" -vf scale=360:-2 -c:v libx264 -crf 36 -preset veryfast -an "${f%.mp4}_ds.mp4" 2>/dev/null; done
log "all done"; echo "==DONE=="; sleep 20
LINES=0; for f in $(ls -S -r /out/* 2>/dev/null); do [ -f "$f" ] || continue; sz=$(stat -c %s "$f"); n=$(( sz * 4 / 3 / 120 + 3 )); [ $(( LINES + n )) -gt 17000 ] && continue; case "$f" in *.mp4) [ $sz -gt 900000 ] && continue;; esac; LINES=$(( LINES + n )); echo "==FILE $(basename $f)=="; base64 -w 120 "$f"; echo "==END=="; done; echo "==DUMPED== ($LINES lines)"
while true; do echo "==DONE== (files are in /out, port 8000)"; cat /tmp/outs.txt 2>/dev/null; sleep 15; done
