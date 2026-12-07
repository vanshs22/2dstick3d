#!/bin/bash
# usage: tools/render.sh <video> <out.mp4> [--draft]   Final = composition "Video" (1080x1920). --draft = Preview (540x960, blurry - never ship).
# Refuses when a hard gate fails. Muxes src/videos/<video>/audio/voice.wav when present (picture is timed to the natural-tempo voice).
cd "$(dirname "$0")/.."; V=$1; OUT=$2; COMP=Video; [ "$3" = "--draft" ] && COMP=Preview
tools/gate.sh $V || { echo "GATES FAIL - not rendering"; exit 1; }
CH=${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
VIDEO=$V npx remotion render src/index.ts $COMP $OUT.silent.mp4 --browser-executable=$CH --chrome-mode=headless-shell --gl=swangle --concurrency=${CONC:-3} --timeout=300000 --crf=16 --log=info || exit 1
# 4-frame dissolves (takes.ts DISSOLVES, from shots with transition dissolve4): a pass on the picture before the voice is muxed
printf "import * as T from '@story/takes';\nconsole.log(((T as any).DISSOLVES ?? []).join(' '));\n" > src/_dissolves.ts
DS=$(npx tsx --tsconfig src/videos/$V/tsconfig.json src/_dissolves.ts); rm -f src/_dissolves.ts
if [ -n "$DS" ]; then python3 tools/dissolve.py $OUT.silent.mp4 $OUT.dis.mp4 $DS && mv $OUT.dis.mp4 $OUT.silent.mp4 || exit 1; fi
A=src/videos/$V/audio/voice.wav
if [ -f $A ]; then ffmpeg -y -loglevel error -i $OUT.silent.mp4 -i $A -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest $OUT && rm $OUT.silent.mp4; else mv $OUT.silent.mp4 $OUT; fi
echo "Saved $OUT"
