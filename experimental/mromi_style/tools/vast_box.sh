#!/bin/bash
# Runs ON the rented Vast.ai box (started by vast_round.sh). Clones the branch, builds the kit, then for every video in $VIDEOS:
#   voice (new_video.sh) when the folder has script.txt and no audio yet; plan_build --check, gate log, review stills + sheet (look mode)
#   and a 720x1280 test draft when the folder has a plan.
# Results go to the instance log as base64 between ==FILE <name>== / ==END== lines (vast_round.sh decodes them). Ends with ==DONE==.
# env: BRANCH (git branch), VIDEOS (space separated folder names under kit/src/videos), MODE=all|voice|stills (default all)
set -u; exec 2>&1
T0=$(date +%s); log() { echo "==LOG== [$(( $(date +%s) - T0 ))s] $*"; }
MODE=${MODE:-all}; REPO=https://github.com/vanshs22/2dstick3d.git
log "start branch=$BRANCH videos=$VIDEOS mode=$MODE"; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || log "no nvidia-smi"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq curl ca-certificates git ffmpeg python3 python3-pip python3-venv xz-utils fonts-dejavu-core libnss3 libatk1.0-0 libatk-bridge2.0-0 \
  libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxrandr2 libxfixes3 libgbm1 libpango-1.0-0 libcairo2 libasound2 libegl1 libgl1 libvulkan1 \
  mesa-vulkan-drivers libgles2 >/dev/null 2>&1 || log "apt partly failed"
curl -fsSL https://deb.nodesource.com/setup_22.x | bash - >/dev/null 2>&1; apt-get install -y -qq nodejs >/dev/null 2>&1; log "node $(node -v)"
python3 -m venv /opt/py && . /opt/py/bin/activate && pip install -q numpy pillow opencv-python-headless pandas cmudict piper-tts faster-whisper >/dev/null 2>&1 || log "pip partly failed"
mkdir -p /root/.cache/toolchain/voices && cd /root/.cache/toolchain/voices && for f in en_US-ryan-high.onnx en_US-ryan-high.onnx.json; do
  curl -fsSL -o $f https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ryan/high/$f || log "voice download failed: $f"; done
export PIPER_MODEL=/root/.cache/toolchain/voices/en_US-ryan-high.onnx HF_HOME=/root/.cache/hf
git clone -q --depth 1 -b "$BRANCH" $REPO /w && cd /w || { log "clone failed"; echo "==DONE=="; sleep infinity; }
log "commit $(git rev-parse --short HEAD)"
K=experimental/mromi_style/kit; SK=skill/rick-stickman-3d
(cd $K && npm install --no-audit --no-fund >/tmp/npm.log 2>&1 && npx remotion browser ensure >>/tmp/npm.log 2>&1) || { log "npm/browser failed"; tail -5 /tmp/npm.log; }
export CHROME=$(find /w/$K/node_modules/.remotion /root/.cache -name chrome-headless-shell -type f 2>/dev/null | head -1); log "chrome=$CHROME"
(cd $K && python3 ../fetch_pbr.py public/pbr >/tmp/assets.log 2>&1; python3 tools/fetch_assets.py >>/tmp/assets.log 2>&1; python3 tools/ph_dims.py >>/tmp/assets.log 2>&1) || log "assets: $(tail -2 /tmp/assets.log)"
log "assets done ($(du -sh $K/public | cut -f1))"
# GL: the first flag set that renders a non-black still on the GPU wins; else software (swangle)
export RES=720 P=${P:-$(( $(nproc) / 3 > 1 ? $(nproc) / 3 : 2 ))}
V1=${VIDEOS%% *}; GLOK=swangle
if [ -f $K/src/videos/$V1/plan/shots.json ]; then
  for g in angle-egl egl vulkan; do
    s=$(date +%s); (cd $K && NOGATE=1 GL=$g timeout 400 bash tools/stills.sh $V1 /tmp/gl_$g 30 >/tmp/gl_$g.log 2>&1); cp /tmp/gl_$g/f30.png /tmp/gl_$g.png 2>/dev/null
    if [ -s /tmp/gl_$g.png ] && python3 -c "import sys;from PIL import Image;import numpy as n;a=n.asarray(Image.open('/tmp/gl_$g.png').convert('L'));sys.exit(0 if a.mean()>8 else 1)"; then
      GLOK=$g; log "GL $g works ($(( $(date +%s) - s ))s for one still)"; break; else log "GL $g failed: $(grep -i -m1 'error' /tmp/gl_$g/log30.txt /tmp/gl_$g.log 2>/dev/null | cut -c1-200)"; fi
  done
fi
export GL=$GLOK; log "using GL=$GL P=$P"
emit() { [ -f "$1" ] || return; echo "==FILE $2=="; base64 -w 120 "$1"; echo "==END=="; }
for V in $VIDEOS; do
  D=$K/src/videos/$V; [ -d $D ] || { log "$V: no folder"; continue; }
  if [ -f $D/script.txt ] && [ ! -f $D/audio/words.json ] && [ "$MODE" != stills ]; then
    log "$V: voice"; bash $SK/tools/new_video.sh $K $V $D/script.txt > /tmp/$V.voice.log 2>&1 || log "$V: voice FAILED"; tail -8 /tmp/$V.voice.log
    tar czf /tmp/$V.audio.tgz -C $D audio words.gen.ts; emit /tmp/$V.audio.tgz $V.audio.tgz
  fi
  [ "$MODE" = voice ] && continue
  [ -f $D/plan/shots.json ] || { log "$V: no plan yet"; continue; }
  node $SK/tools/plan_build.mjs $K $V --check > /tmp/$V.build.log 2>&1; log "$V: $(grep -m1 'PLAN BUILD' /tmp/$V.build.log)"
  (cd $K && GATE_WARN=1 bash tools/gate.sh $V > /tmp/$V.gate.log 2>&1); log "$V: $(tail -1 /tmp/$V.gate.log)"
  cat /tmp/$V.build.log /tmp/$V.gate.log > /tmp/$V.checks.txt; emit /tmp/$V.checks.txt $V.checks.txt
  s=$(date +%s); (cd $K && NOGATE=1 timeout 3600 bash tools/review.sh $V > /tmp/$V.review.log 2>&1); log "$V: review stills $(( $(date +%s) - s ))s"
  [ -f $D/review/sheet.jpg ] && python3 -c "from PIL import Image;i=Image.open('$D/review/sheet.jpg');i.thumbnail((1400,4000));i.save('/tmp/$V.sheet.jpg',quality=80)" && emit /tmp/$V.sheet.jpg $V.sheet.jpg
  [ "$MODE" = stills ] && continue
  s=$(date +%s); (cd $K && TEST_DRAFT=1 timeout 5400 bash tools/render.sh $V /tmp/$V.full.mp4 > /tmp/$V.render.log 2>&1); log "$V: render $(( $(date +%s) - s ))s: $(tail -1 /tmp/$V.render.log)"
  if [ -f /tmp/$V.full.mp4 ]; then ffmpeg -y -loglevel error -i /tmp/$V.full.mp4 -c:v libx264 -crf 30 -preset slow -c:a aac -b:a 64k /tmp/$V.mp4; emit /tmp/$V.mp4 $V.mp4
  else tail -20 /tmp/$V.render.log; ls $K/build/$V.parts/*.log 2>/dev/null | head -1 | xargs -r tail -15; fi
done
log "all done"; echo "==DONE=="; sleep infinity
