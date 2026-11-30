#!/usr/bin/env bash
# Set up a render project: engine (animated-shorts-kit v2, "Video 2 - Premium Light Kit") + our patches.
# usage: bash tools/setup.sh <project_dir>
# Verified 2026-11-30 in a Linux container: npm install OK, gates PASS, `remotion still` renders with swangle.
set -euo pipefail
DEST=${1:?usage: setup.sh <project_dir>}
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
KIT_FOLDER=17jwIfKiQ4fQHhkHZQNXXd40kh7yYX9HJ   # public Drive folder holding animated-shorts-kit.zip (v2)
mkdir -p "$DEST"; cd "$DEST"
if [ ! -f package.json ]; then
  python3 -m pip -q install gdown >/dev/null 2>&1 || true
  [ -f /tmp/kitA.zip ] || { gdown -q --folder "https://drive.google.com/drive/folders/$KIT_FOLDER" -O /tmp/kitA_dl && cp /tmp/kitA_dl/animated-shorts-kit.zip /tmp/kitA.zip; }
  rm -rf /tmp/kitA_x && mkdir -p /tmp/kitA_x && unzip -q /tmp/kitA.zip -d /tmp/kitA_x
  cp -r /tmp/kitA_x/animated-shorts-kit/code/. .
  cp -r /tmp/kitA_x/animated-shorts-kit/references ./kit_references
fi
npm install --no-audit --no-fund --loglevel=error
node "$SKILL/tools/kit_patch_look.mjs" .
npm run gates | tail -2
# Chromium: the pre-installed Playwright browser; CPU WebGL via swangle (GPU machines can drop --gl)
CHROME=${CHROME:-$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome 2>/dev/null | head -1)}
echo "setup ok: $DEST"
echo "still:  npx remotion still src/index.ts Preview out/still.png --frame=60 ${CHROME:+--browser-executable=$CHROME} --gl=swangle"
