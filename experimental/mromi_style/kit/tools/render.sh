#!/bin/bash
# usage: tools/render.sh <video> <out.mp4> [--draft]   Final = composition "Video" (1080x1920). --draft = Preview (540x960, blurry - never ship).
# Refuses when a hard gate fails. Muxes src/videos/<video>/audio/voice.wav when present (picture is timed to the natural-tempo voice).
cd "$(dirname "$0")/.."; V=$1; OUT=$2; COMP=Video; [ "$3" = "--draft" ] && COMP=Preview
tools/gate.sh $V || { echo "GATES FAIL - not rendering"; exit 1; }
CH=${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
# Speed: P separate render processes (concurrency 1 each) on equal frame ranges, then a lossless concat. On 4 CPU cores with no GPU
# this was 2.8x faster than one process at concurrency 3 (30 frames: 156 s vs 438 s): the tabs of one process share one software-GL
# GPU process and wait on each other. P=1 = the old single-process path.
P=${P:-3}; B=build/$V; mkdir -p $B.parts
VIDEO=$V npx remotion bundle src/index.ts --out-dir $B >$B.parts/bundle.log 2>&1 || { tail -5 $B.parts/bundle.log; exit 1; }
printf "import {TOTAL} from './engine/core/clock';\nconsole.log(TOTAL);\n" > src/_total.ts
N=$(npx tsx --tsconfig src/videos/$V/tsconfig.json src/_total.ts); rm -f src/_total.ts
[ -n "$N" ] || { echo "could not read TOTAL"; exit 1; }
: > $B.parts/list.txt; pids=""
for i in $(seq 0 $((P-1))); do a=$((N*i/P)); b=$((N*(i+1)/P-1)); [ $b -lt $a ] && continue
  npx remotion render $B $COMP $B.parts/p$i.mp4 --frames=$a-$b --browser-executable=$CH --chrome-mode=headless-shell --gl=swangle --concurrency=1 --timeout=300000 --crf=16 >$B.parts/p$i.log 2>&1 &
  pids="$pids $!"; echo "file '$PWD/$B.parts/p$i.mp4'" >> $B.parts/list.txt; done
for p in $pids; do wait $p || { echo "render part failed: see $B.parts/p*.log"; exit 1; }; done
ffmpeg -y -loglevel error -f concat -safe 0 -i $B.parts/list.txt -c copy $OUT.silent.mp4 || exit 1
# 4-frame dissolves (takes.ts DISSOLVES, from shots with transition dissolve4): a pass on the picture before the voice is muxed
printf "import * as T from '@story/takes';\nconsole.log(((T as any).DISSOLVES ?? []).join(' '));\n" > src/_dissolves.ts
DS=$(npx tsx --tsconfig src/videos/$V/tsconfig.json src/_dissolves.ts); rm -f src/_dissolves.ts
if [ -n "$DS" ]; then python3 tools/dissolve.py $OUT.silent.mp4 $OUT.dis.mp4 $DS && mv $OUT.dis.mp4 $OUT.silent.mp4 || exit 1; fi
A=src/videos/$V/audio/voice.wav
if [ -f $A ]; then ffmpeg -y -loglevel error -i $OUT.silent.mp4 -i $A -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest $OUT && rm $OUT.silent.mp4; else mv $OUT.silent.mp4 $OUT; fi
echo "Saved $OUT"
