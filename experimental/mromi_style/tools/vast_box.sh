#!/bin/bash
# Runs ON the rented Vast.ai box (started by vast_round.sh). Fetches the branch, builds the kit, then for every video in $VIDEOS:
#   voice (new_video.sh) when the folder has script.txt and no audio yet; plan_build --check, gate log, review stills + sheet (look mode)
#   and a 720x1280 test draft when the folder has a plan.
# Results: each file is written to /out and served over HTTP on port 8000 at /<TOKEN>/<name> (vast_round.sh downloads them), and a
# ==OUT== <name> <bytes> line goes to the log. Progress: ==LOG== lines. After ==DONE== every /out file is also dumped into the log as
# base64 (==FILE <name>== ... ==END==, then ==DUMPED==) as a fallback when HTTP does not work.
# Time: everything stops at BOX_MIN minutes after start (default 75); a step that cannot finish in the time left is skipped.
# env: BRANCH (git branch), VIDEOS (space separated folder names under kit/src/videos), MODE=all|voice|stills|render (default all;
#      render = checks + draft only, no review stills, LOOK_TIER=preview: the cheap proof run;
#      demo = like render but only the first FRAMES frames (default 150 = 5 s) at the final look), BOX_END_EPOCH (stop time, unix seconds)
#      TOKEN (random path part for the HTTP server), BOX_MIN (default 75)
#      GL=<flag set> skips the GL probe (use the one an earlier round found working)
# Fast setup: a small base image (nvidia/cuda base, ~100 MB, pulls in seconds); Node comes as the nodejs.org tarball, Chrome's
# libraries from one short apt step. Everything else runs side by side: npm ci + the remotion browser, ffmpeg (apt, small), uv for the
# Python venv (voice packages only when a video needs a voice), the voice model, PBR maps and the ~105 models (12 downloads at once).
set -u; exec 2>&1
T0=$(date +%s); log() { echo "==LOG== [$(( $(date +%s) - T0 ))s] $*"; }
MODE=${MODE:-all}; [ "$MODE" = render ] && export LOOK_TIER=${LOOK_TIER:-preview}; [ "$MODE" = demo ] && export FRAMES=${FRAMES:-150}; GH=vanshs22/2dstick3d
log "start branch=$BRANCH videos=$VIDEOS mode=$MODE"; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || log "no nvidia-smi"
export DEBIAN_FRONTEND=noninteractive
# 1. small apt step in the background (ffmpeg; xz for the static fallback); the playwright image has the Chrome libraries and fonts
# (small base image: Chrome's system libraries and fonts come from here; --no-install-recommends keeps it short)
( timeout 400 bash -c 'apt-get update -qq && apt-get install -y -qq --no-install-recommends ca-certificates ffmpeg xz-utils fonts-dejavu-core libnss3 libatk1.0-0 \
  libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxrandr2 libxfixes3 libgbm1 libpango-1.0-0 libcairo2 \
  libasound2 libegl1 libgl1 libgles2 libvulkan1 mesa-vulkan-drivers'; r=$?; touch /tmp/st.apt; exit $r ) >/tmp/apt.log 2>&1 & P_APT=$!
# heartbeat: every 40 s during setup, which steps are still running and how far they are (a stall shows within a minute)
hb() { while [ -f /tmp/setup.running ]; do sleep 40; [ -f /tmp/setup.running ] || break
  R=""; for n in $(cat /tmp/setup.running); do [ -f /tmp/st.$n ] || R="$R $n"; done
  log "still running:${R:- none} | node_modules $(du -sm /w/$K/node_modules 2>/dev/null | cut -f1)MB, chrome $(du -sm /root/.cache/chrome /w/$K/node_modules/.remotion 2>/dev/null | awk '{s+=$1}END{print s+0}')MB, models $(ls /w/$K/public/models 2>/dev/null | wc -l), pbr $(ls /w/$K/public/pbr 2>/dev/null | wc -l), last npm: $(tail -c 120 /tmp/npm.log 2>/dev/null | tr '\n' ' ')"; done; }
step() { touch /tmp/st.$1; }   # marks a background step finished
echo "apt node npm chrome python assets" > /tmp/setup.running; K=experimental/mromi_style/kit
( timeout 240 bash -c 'command -v node >/dev/null || curl -fsSL -m 200 https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.gz | tar xz -C /usr/local --strip-components=1' ) >/tmp/node.log 2>&1 & P_NODE=$!
# 2. source: a tarball from codeload (no git needed)
log "source download"; mkdir -p /w && curl -fsSL -m 240 "https://codeload.github.com/$GH/tar.gz/refs/heads/$BRANCH" | tar xz -C /w --strip-components=1 \
  || { log "source download failed"; echo "==DONE=="; sleep infinity; }
log "source ok ($(curl -fsS -m 15 https://api.github.com/repos/$GH/commits/$BRANCH 2>/dev/null | grep -m1 '"sha"' | cut -c13-19))"
cd /w; SK=skill/rick-stickman-3d; hb & P_HB=$!
wait $P_NODE; step node; log "node $(node -v 2>/dev/null || echo MISSING: $(tail -2 /tmp/node.log))"
# result server: only /<TOKEN>/<file> from /out, nothing else
mkdir -p /out; TOKEN=${TOKEN:-t$RANDOM$RANDOM}
node -e "const h=require('http'),f=require('fs'),p=require('path');h.createServer((q,r)=>{const m=q.url.match(/^\/([^/]+)\/([A-Za-z0-9._-]+)\$/);
if(!m||m[1]!==process.env.TOKEN){r.statusCode=404;return r.end()}const n=p.join('/out',m[2]);if(!f.existsSync(n)){r.statusCode=404;return r.end()}
r.setHeader('content-length',f.statSync(n).size);f.createReadStream(n).pipe(r)}).listen(8000)" >/tmp/srv.log 2>&1 &
BOX_END=${BOX_END_EPOCH:-$(( T0 + ${BOX_MIN:-75} * 60 ))}; left() { echo $(( BOX_END - $(date +%s) )); }
tmo() { local l=$(( $(left) - 120 )); [ $l -gt $1 ] && echo $1 || echo $(( l > 0 ? l : 1 )); }
# does any video in the batch need a voice?
NV=0; for V in $VIDEOS; do D=$K/src/videos/$V; [ -f $D/script.txt ] && [ ! -f $D/audio/words.json ] && [ "$MODE" != stills ] && NV=1; done
# 3. node deps + the remotion headless shell
( cd $K && for try in 1 2 3; do timeout 480 npm ci --no-audit --no-fund --fetch-timeout=60000 --fetch-retries=3 --loglevel=http; r=$?; [ $r = 0 ] && break; echo "npm ci attempt $try failed ($r); log: $(tail -c 600 $(ls -t /root/.npm/_logs/*.log 2>/dev/null | head -1) 2>/dev/null | tr '\n' ' ')"; rm -rf node_modules; sleep 5; done; touch /tmp/st.npm; exit $r ) >/tmp/npm.log 2>&1 & P_NPM=$!
# 4. python: uv (fast installer) makes a venv with its own python 3.10 (the image's python is not needed); packages install in the background
curl -LsSf -m 60 https://astral.sh/uv/install.sh 2>/dev/null | timeout 90 sh >/tmp/uv.log 2>&1; export PATH=/opt/py/bin:/root/.local/bin:$PATH
PK="numpy pillow opencv-python-headless pandas jsonschema"; [ $NV = 1 ] && PK="$PK cmudict piper-tts faster-whisper"
if timeout 120 uv venv -q --python 3.10 /opt/py >>/tmp/uv.log 2>&1; then log "venv ok (uv)"; ( VIRTUAL_ENV=/opt/py timeout 400 uv pip install -q $PK; r=$?; touch /tmp/st.python; exit $r ) >/tmp/pip.log 2>&1 & P_PY=$!
else log "uv failed ($(tail -1 /tmp/uv.log)), falling back to apt python + pip"; while kill -0 $P_APT 2>/dev/null; do sleep 2; done; apt-get install -y -qq python3-venv python3-pip >/dev/null 2>&1
  python3 -m venv /opt/py; ( timeout 400 /opt/py/bin/pip install -q $PK; r=$?; touch /tmp/st.python; exit $r ) >/tmp/pip.log 2>&1 & P_PY=$!; fi
# 5. voice model (only when needed)
export PIPER_MODEL=/root/.cache/toolchain/voices/en_US-ryan-high.onnx HF_HOME=/root/.cache/hf
if [ $NV = 1 ]; then ( mkdir -p /root/.cache/toolchain/voices && cd /root/.cache/toolchain/voices && for f in en_US-ryan-high.onnx en_US-ryan-high.onnx.json; do
  curl -fsSL -m 180 -o $f https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ryan/high/$f & done; wait ) >/tmp/voice.log 2>&1 & P_VO=$!; else P_VO=; fi
# 6. assets: the models the batch's videos name, plus PBR sets, 12 downloads at once, every curl time-limited
( export VIDEOS; cd $K && timeout 600 python3 - <<'PY'
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cat = json.load(open('assets/catalog.json'))
import os, re
txt = ''.join(open(os.path.join(r, f), errors='ignore').read() for v in os.environ['VIDEOS'].split() for r, _, fs in os.walk('src/videos/' + v) for f in fs if f.endswith(('.json', '.ts', '.tsx')))
ids = [e['id'] for e in cat if e['src'] == 'polyhaven' and re.search(r'\b' + re.escape(e['id']) + r'\b', txt)]
sc = [e for e in cat if e['src'] == 'sculta' and re.search(r'\b' + re.escape(e['id']) + r'\b', txt)]   # in-house Sculta props: committed GLBs, copied, not downloaded
import shutil
for e in sc: os.makedirs('public/models/' + e['id'], exist_ok=True); shutil.copy(e['file'], 'public/models/%s/%s.glb' % (e['id'], e['id']))
print('sculta props copied:', len(sc), flush=True)
print('models used by the batch:', len(ids), flush=True)
def one(i): return subprocess.run([sys.executable, '../fetch_models.py', 'public/models', i], capture_output=True, text=True).stdout.strip()
with ThreadPoolExecutor(12) as ex: out = list(ex.map(one, ids))
for attempt in range(3):   # a download that failed (12 at once, flaky hosts: shrub_01 in gpu10) is retried one by one before the count is printed
    bad = [i for i, o in zip(ids, out) if not o.startswith('ok')]
    if not bad: break
    out = [o if o.startswith('ok') else one(i) for i, o in zip(ids, out)]
print(sum(o.startswith('ok') for o in out), 'of', len(ids), 'models ok'); [print(o) for o in out if not o.startswith('ok')]
PY
  python3 - public/pbr <<'PY'
import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import ast; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ns = {t.targets[0].id: ast.literal_eval(t.value) for t in ast.parse(open('../fetch_pbr.py').read()).body if isinstance(t, ast.Assign) and getattr(t.targets[0], 'id', '') in ('TEX', 'HDR')}
curl = lambda u, o=None: subprocess.run(['curl', '-s', '-m', '120', '-L', u] + (['-o', o] if o else []), capture_output=True).stdout
jobs = []
for k, a in ns['TEX'].items():
    f = json.loads(curl('https://api.polyhaven.com/files/' + a)); jobs += [(f[m]['1k']['jpg']['url'], f'{out}/{k}_{m}.jpg') for m in ['Diffuse', 'nor_gl', 'Rough', 'AO']]
for k, a in ns['HDR'].items():
    f = json.loads(curl('https://api.polyhaven.com/files/' + a)); jobs.append((f['hdri']['2k']['hdr']['url'], f'{out}/hdri_{k}.hdr'))
with ThreadPoolExecutor(12) as ex: list(ex.map(lambda j: curl(*j), jobs))
print(len(jobs), 'pbr files')
PY
touch /tmp/st.assets ) >/tmp/assets.log 2>&1 & P_AS=$!
w() { wait $2 && log "$1 ok" || { log "$1 FAILED: $(tail -3 $3 | tr '\n' ' ' | cut -c1-300)"; }; }
w npm $P_NPM /tmp/npm.log
# chrome headless shell: remotion's own download (2 min limit), else straight from Chrome for Testing (3 min limit)
log "chrome download"; (cd $K && timeout 120 npx remotion browser ensure) >/tmp/chrome.log 2>&1 || {
  log "remotion browser ensure failed or slow, trying Chrome for Testing"; U=$(curl -fsS -m 30 https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json | \
  python3 -c "import sys,json;print([d['url'] for d in json.load(sys.stdin)['channels']['Stable']['downloads']['chrome-headless-shell'] if d['platform']=='linux64'][0])")
  mkdir -p /root/.cache/chrome && curl -fsSL -m 180 -o /tmp/chs.zip "$U" && python3 -c "import zipfile;zipfile.ZipFile('/tmp/chs.zip').extractall('/root/.cache/chrome')" && chmod +x /root/.cache/chrome/*/chrome-headless-shell; } >>/tmp/chrome.log 2>&1
step chrome; w apt $P_APT /tmp/apt.log; w python $P_PY /tmp/pip.log; [ -n "$P_VO" ] && w voice-model $P_VO /tmp/voice.log; w assets $P_AS /tmp/assets.log
export VIRTUAL_ENV=/opt/py; grep -m1 'models ok' /tmp/assets.log | sed 's/^/==LOG== /'
log "assets: $(ls $K/public/models | wc -l) models, $(ls $K/public/pbr | wc -l) pbr files ($(du -sh $K/public | cut -f1))"
export CHROME=$(find /w/$K/node_modules/.remotion /root/.cache -name chrome-headless-shell -type f 2>/dev/null | head -1)
[ -x "$CHROME" ] || export CHROME=$(ls -d /ms-playwright/chromium_headless_shell-*/chrome-linux/headless_shell 2>/dev/null | head -1)
rm -f /tmp/setup.running; kill $P_HB 2>/dev/null; log "setup done: chrome=${CHROME:-MISSING}"
# GL: the first flag set that renders a non-black still on the GPU wins; else software (swangle). GL=<set> in the env skips this.
# P = render workers. nproc is the HOST's core count in a container (72 on gpu1: P=24 hit the process limit, 'fork: Resource temporarily unavailable', and hung the render for 14 min), so cap it at 4
export RES=720 P=${P:-4}
V1=; for V in $VIDEOS; do [ -f $K/src/videos/$V/plan/shots.json ] && { V1=$V; break; }; done; GLOK=${GL:-}
log "nvidia graphics libs: egl vendor files: $(ls /usr/share/glvnd/egl_vendor.d /etc/glvnd/egl_vendor.d 2>/dev/null | tr '\n' ' ') | $(ls /usr/lib/x86_64-linux-gnu 2>/dev/null | grep -E 'libEGL_nvidia|libGLX_nvidia|libnvidia-glcore' | tr '\n' ' ') | vulkan icd: $(ls /usr/share/vulkan/icd.d /etc/vulkan/icd.d 2>/dev/null | tr '\n' ' ')"
if [ -z "$GLOK" ] && [ -n "$V1" ]; then
  s=$(date +%s); log "GL probe: bundle $V1"; (cd $K && VIDEO=$V1 timeout 240 npx remotion bundle src/index.ts --out-dir build/$V1 >/tmp/gl_bundle.log 2>&1) && log "bundle $(( $(date +%s) - s ))s" || log "bundle FAILED: $(tail -3 /tmp/gl_bundle.log | tr '\n' ' ' | cut -c1-300)"
  for g in angle-egl egl vulkan; do log "GL probe $g"; s=$(date +%s)
    (cd $K && timeout 100 npx remotion still build/$V1 Preview /tmp/gl_$g.png --frame=30 --browser-executable=$CHROME --chrome-mode=headless-shell --gl=$g --timeout=90000 --log=verbose >/tmp/gl_$g.log 2>&1); r=$?
    if [ -s /tmp/gl_$g.png ] && python3 -c "import sys;from PIL import Image;import numpy as n;a=n.asarray(Image.open('/tmp/gl_$g.png').convert('L'));sys.exit(0 if a.mean()>8 else 1)"; then
      GLOK=$g; cp /tmp/gl_$g.png /out/$V1.glstill.png && echo "==OUT== $V1.glstill.png $(stat -c %s /out/$V1.glstill.png)"; log "GL $g works ($(( $(date +%s) - s ))s for one still)"; break
    else log "GL $g failed (exit $r, $(( $(date +%s) - s ))s): $(grep -iE 'error|fail|gpu|webgl|egl|vulkan' /tmp/gl_$g.log | tail -4 | tr '\n' ' ' | cut -c1-500)"; cp /tmp/gl_$g.log /out/gl_$g.log; echo "==OUT== gl_$g.log $(stat -c %s /out/gl_$g.log)"; fi
  done
fi
export GL=${GLOK:-swangle}; [ "$GL" = swangle ] && [ "$MODE" = demo ] && { export FRAMES=60 LOOK_TIER=preview; log "software GL in a demo: 60 frames at preview look"; }; log "using GL=$GL P=$P"
emit() { [ -f "$1" ] || return; cp "$1" /out/$2; echo "==OUT== $2 $(stat -c %s /out/$2)"; echo "==OUT== $2 $(stat -c %s /out/$2)" >> /tmp/outs.txt; }
for V in $VIDEOS; do
  D=$K/src/videos/$V; [ -d $D ] || { log "$V: no folder"; continue; }
  if [ -f $D/script.txt ] && [ ! -f $D/audio/words.json ] && [ "$MODE" != stills ]; then
    s=$(date +%s); log "$V: voice"; bash $SK/tools/new_video.sh $K $V $D/script.txt > /tmp/$V.voice.log 2>&1 || log "$V: voice FAILED"; tail -8 /tmp/$V.voice.log
    log "$V: voice $(( $(date +%s) - s ))s"; tar czf /tmp/$V.audio.tgz -C $D audio words.gen.ts; emit /tmp/$V.audio.tgz $V.audio.tgz
  fi
  [ "$MODE" = voice ] && continue
  [ $(left) -lt 400 ] && { log "$V: skipped, out of time"; continue; }
  [ -f $D/plan/shots.json ] || { log "$V: no plan yet"; continue; }
  node $SK/tools/plan_build.mjs $K $V --check > /tmp/$V.build.log 2>&1; log "$V: $(grep -m1 'PLAN BUILD' /tmp/$V.build.log)"
  if [ "$MODE" = demo ]; then : > /tmp/$V.gate.log; else (cd $K && GATE_WARN=1 bash tools/gate.sh $V > /tmp/$V.gate.log 2>&1); log "$V: $(tail -1 /tmp/$V.gate.log)"; fi   # demo: render.sh runs the gates itself
  cat /tmp/$V.build.log /tmp/$V.gate.log > /tmp/$V.checks.txt; emit /tmp/$V.checks.txt $V.checks.txt
  if [ "$MODE" != render ] && [ "$MODE" != demo ]; then s=$(date +%s); (cd $K && NOGATE=1 timeout $(tmo 2400) bash tools/review.sh $V > /tmp/$V.review.log 2>&1); log "$V: review stills $(( $(date +%s) - s ))s"
  [ -f $D/review/sheet.jpg ] && python3 -c "from PIL import Image;i=Image.open('$D/review/sheet.jpg');i.thumbnail((1400,4000));i.save('/tmp/$V.sheet.jpg',quality=80)" && emit /tmp/$V.sheet.jpg $V.sheet.jpg; fi
  [ "$MODE" = stills ] && continue
  [ $(left) -lt $([ "$MODE" = demo ] && echo 120 || echo 600) ] && { log "$V: render skipped, out of time ($(left)s left)"; continue; }
  s=$(date +%s); (cd $K && TEST_DRAFT=1 timeout $(tmo $([ "$MODE" = demo ] && echo 1500 || echo 3600)) bash tools/render.sh $V /tmp/$V.full.mp4 > /tmp/$V.render.log 2>&1); log "$V: render $(( $(date +%s) - s ))s: $(tail -1 /tmp/$V.render.log)"
  if [ -f /tmp/$V.full.mp4 ]; then ffmpeg -y -loglevel error -i /tmp/$V.full.mp4 -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 128k /tmp/$V.mp4; emit /tmp/$V.mp4 $V.mp4
  else log "$V: no video from render.sh; render.log tail and first chunk log follow"; tail -30 /tmp/$V.render.log
    # the chunk logs hold the real error (bundle.log sorts first and says nothing): print each distinct error line, and ship the logs as one file
    for L in $K/build/$V.parts/c*.log; do [ -f "$L" ] && grep -m3 -E "Error|error|Timeout|abort|Aborted|WebGL|GPU|context" "$L" | cut -c1-300 | sed "s#^#$(basename $L): #"; done | sort | uniq -c | sort -rn | head -12
    ( cd $K/build/$V.parts && for L in c*.log; do echo "=== $L"; grep -v "RGBELoader\|^Bundling" $L | tail -25 | cut -c1-300; done ) > /tmp/$V.chunk_errors.txt 2>/dev/null; emit /tmp/$V.chunk_errors.txt $V.chunk_errors.txt
    : > /tmp/$V.plist; for p in $(ls /w/$K/build/$V.parts/*.mp4 2>/dev/null | sort -V); do ffprobe -v error "$p" >/dev/null 2>&1 && [ -s "$p" ] && echo "file '$p'" >> /tmp/$V.plist; done
    if [ -s /tmp/$V.plist ]; then ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/$V.plist -c:v libx264 -crf 30 -preset veryfast -an /tmp/$V.partial.mp4 && emit /tmp/$V.partial.mp4 $V.partial.mp4; log "$V: partial video from $(wc -l < /tmp/$V.plist) finished chunks"; fi; fi
done
log "all done"; echo "==DONE=="
sleep 20
# base64 dump (fallback when HTTP fails): only small files. A video is megabytes of base64: far longer than any log window, and useless there (gpu6, gpu7)
# HTTP to the box is closed from the sandbox that runs vast_round.sh, so every result must come back through the log (tail 20000 lines of 120 chars = 2.4 MB of base64).
# Big videos get a small copy first (360 px wide, crf 36); files are dumped smallest first until about 17000 lines are used.
for f in /out/*.mp4; do [ -f "$f" ] && [ $(stat -c %s "$f") -gt 900000 ] && ffmpeg -y -loglevel error -i "$f" -vf scale=360:-2 -c:v libx264 -crf 36 -preset veryfast -an "${f%.mp4}_ds.mp4" 2>/dev/null; done
LINES=0; for f in $(ls -S -r /out/* 2>/dev/null); do [ -f "$f" ] || continue; sz=$(stat -c %s "$f"); n=$(( sz * 4 / 3 / 120 + 3 )); [ $(( LINES + n )) -gt 17000 ] && continue; case "$f" in *.mp4) [ $sz -gt 900000 ] && continue;; esac; LINES=$(( LINES + n )); echo "==FILE $(basename $f)=="; base64 -w 120 "$f"; echo "==END=="; done; echo "==DUMPED== ($LINES lines)"
# keep printing the marker and the file list: vast_round.sh reads the LAST lines of the log once a minute, so both must stay inside that window
while true; do echo "==DONE== (files are in /out, port 8000)"; cat /tmp/outs.txt 2>/dev/null; sleep 15; done
