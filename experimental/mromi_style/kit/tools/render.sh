#!/bin/bash
# MB=1 = MOTION BLUR (REALISM_PLAN 1.9, final tier only): every chunk is rendered 4 times with composition prop subframe=0..3 (time f+(k-1.5)/4 frame, 180 deg shutter),
#   as lossless PNG-frame/crf 0 intermediates, then tools/motion_blur.py averages the 4 in linear light. 4x the render time. Ignored (with a note) on LOOK_TIER=preview or --draft.
# RESUME=1 keeps finished chunks (set CHUNK=<n> so the chunk edges stay the same when P changes).
# usage: [FRAMES=150] tools/render.sh <video> <out.mp4> [--draft]   FRAMES = render only the first N frames (a short demo/test clip).   Final = composition "Video" (1080x1920). --draft = Preview (540x960, blurry - never ship).
# Refuses when a hard gate fails (TEST_DRAFT=1: renders anyway, for the GPU analysis rounds only). Muxes src/videos/<video>/audio/voice.wav when present (picture is timed to the natural-tempo voice).
cd "$(dirname "$0")/.."; V=$1; OUT=$2; COMP=Video; [ "$3" = "--draft" ] && COMP=Preview
if [ "$TEST_DRAFT" = 1 ]; then echo "TEST_DRAFT=1: gates and review NOT required (analysis draft only, never ship)"; tools/gate.sh $V; else
tools/gate.sh $V || { echo "GATES FAIL - not rendering"; exit 1; }
python3 tools/review.py ok $V || { echo "REVIEW not passed - look at every shot first (tools/review.sh $V), then render"; exit 1; }   # the eyes step: gates check numbers, not pictures
fi
. tools/env.sh || exit 1
# Speed: P separate render processes (concurrency 1 each) working through a queue of frame chunks, then a lossless concat. On 4 CPU cores with no GPU
# this was 2.8x faster than one process at concurrency 3 (30 frames: 156 s vs 438 s): the tabs of one process share one software-GL
# GPU process and wait on each other. P=1 = the old single-process path.
P=${P:-3}; B=build/$V; mkdir -p $B.parts; rm -f $B.parts/*_s?.mp4
SUBS=""; if [ "$MB" = 1 ]; then if [ "$LOOK_TIER" = preview ] || [ "$COMP" = Preview ]; then echo "MB=1 ignored: motion blur is final tier only (LOOK_TIER unset, no --draft)"; else SUBS="0 1 2 3"; fi; fi
# props for one job: PROPS plus the sub-frame when motion blur is on
props_for() { if [ -z "$1" ]; then echo "${PROPS:+--props=$PROPS}"; elif [ -z "$PROPS" ]; then echo "--props={\"subframe\":$1}"; else echo "--props=$(echo "$PROPS" | sed "s/}\$/,\"subframe\":$1}/")"; fi; }
VIDEO=$V npx remotion bundle src/index.ts --out-dir $B >$B.parts/bundle.log 2>&1 || { tail -5 $B.parts/bundle.log; exit 1; }
printf "import {TOTAL} from './engine/core/clock';\nconsole.log(TOTAL);\n" > src/_total.ts
N=$(npx tsx --tsconfig src/videos/$V/tsconfig.json src/_total.ts) || { rm -f src/_total.ts; echo "could not read TOTAL"; exit 1; }; rm -f src/_total.ts
[ -n "$N" ] || { echo "could not read TOTAL"; exit 1; }
[ -n "$FRAMES" ] && [ "$FRAMES" -lt "$N" ] && { echo "FRAMES=$FRAMES: first $FRAMES of $N frames only (demo / test)"; N=$FRAMES; }
# chunks: about 3 per worker (heavy scenes no longer hold one worker back); each worker takes the next chunk when it is free
C=${CHUNK:-$(( (N + 3*P - 1) / (3*P) ))}; : > $B.parts/list.txt; i=0; fail=0
for a in $(seq 0 $C $((N-1))); do b=$((a+C-1)); [ $b -ge $N ] && b=$((N-1))
  while [ $(jobs -rp | wc -l) -ge $P ]; do wait -n || fail=1; done
  for sf in ${SUBS:-""}; do   # one job per chunk, or per chunk and sub-frame with MB=1
    n=c$i${sf:+_s$sf}; q=; [ -n "$sf" ] && q="--image-format=png --crf=0" || q="--crf=16"
    while [ $(jobs -rp | wc -l) -ge $P ]; do wait -n || fail=1; done
    # RESUME=1: a chunk that already decodes to its full frame count is kept (a CPU render takes longer than one tool call / session; re-run the same command with the same FRAMES, P-independent CHUNK)
    if [ "$RESUME" = 1 ] && [ "$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $B.parts/$n.mp4 2>/dev/null | tr -d ,)" = "$((b-a+1))" ]; then echo "RESUME: $n kept (frames $a-$b)"; continue; fi
    : > $B.parts/$n.mp4; npx remotion render $B $COMP $B.parts/$n.mp4 --frames=$a-$b --browser-executable=$CH --chrome-mode=headless-shell --gl=$GLF $SC $(props_for $sf) --concurrency=1 --timeout=300000 $q >$B.parts/$n.log 2>&1 &
  done
  echo "file '$PWD/$B.parts/c$i.mp4'" >> $B.parts/list.txt; i=$((i+1)); done
while [ $(jobs -rp | wc -l) -gt 0 ]; do wait -n || fail=1; done
for k in $(seq 0 $((i-1))); do for sf in ${SUBS:-""}; do [ -s $B.parts/c$k${sf:+_s$sf}.mp4 ] || fail=1; done; done   # a chunk reaped before wait -n saw it still counts
# RETRY: a chunk can fail for a reason that is not the plan (a lost WebGL context or a black-frame guard trip when 6 browsers share one 12 GB GPU: gpu11 lost chunk 13 once and the
# same frame rendered fine in the run before). Each failed chunk is rendered again, alone, up to twice, before the render is called failed.
if [ $fail = 1 ]; then for k in $(seq 0 $((i-1))); do for sf in ${SUBS:-""}; do n=c$k${sf:+_s$sf}
  if [ ! -s $B.parts/$n.mp4 ]; then a=$((k*C)); b=$((a+C-1)); [ $b -ge $N ] && b=$((N-1)); [ -n "$sf" ] && q="--image-format=png --crf=0" || q="--crf=16"
    for try in 1 2; do echo "RETRY $n (frames $a-$b) attempt $try"; npx remotion render $B $COMP $B.parts/$n.mp4 --frames=$a-$b --browser-executable=$CH --chrome-mode=headless-shell --gl=$GLF $SC $(props_for $sf) --concurrency=1 --timeout=300000 $q >$B.parts/$n.retry$try.log 2>&1 && [ -s $B.parts/$n.mp4 ] && break; done; fi; done; done
  fail=0; for k in $(seq 0 $((i-1))); do for sf in ${SUBS:-""}; do [ -s $B.parts/c$k${sf:+_s$sf}.mp4 ] || fail=1; done; done; fi
[ $fail = 0 ] || { echo "render chunk failed: see $B.parts/c*.log"; exit 1; }
if [ -n "$SUBS" ]; then for k in $(seq 0 $((i-1))); do python3 tools/motion_blur.py --video $B.parts/c$k.mp4 $B.parts/c${k}_s0.mp4 $B.parts/c${k}_s1.mp4 $B.parts/c${k}_s2.mp4 $B.parts/c${k}_s3.mp4 || exit 1; done; fi
ffmpeg -y -loglevel error -f concat -safe 0 -i $B.parts/list.txt -c copy $OUT.silent.mp4 || exit 1
# first-frame guard: a chunk's first frame is sometimes captured before the scene has loaded (gpu17: a blank blue frame 0 with one tiny character; checker P025 saw 64.7 luma levels between frame 0 and 1).
# When frame 0 differs from frame 1 by more than a camera move can explain, frame 1 is written over it (same length, so the voice stays in sync).
D0=$(ffmpeg -loglevel error -i $OUT.silent.mp4 -vf "select='lt(n,2)',scale=90:160,format=gray" -frames:v 2 -f rawvideo - 2>/dev/null | python3 -c "import sys;b=sys.stdin.buffer.read();n=90*160;print(0 if len(b)<2*n else sum(abs(b[i]-b[n+i]) for i in range(n))/n)")
if python3 -c "import sys;sys.exit(0 if float('${D0:-0}')>25 else 1)"; then echo "first frame glitch (frame 0 vs 1 differ by $D0 levels): frame 1 is written over frame 0"
  ffmpeg -y -loglevel error -i $OUT.silent.mp4 -filter_complex "[0:v]trim=start_frame=1:end_frame=2,setpts=PTS-STARTPTS[a];[0:v]trim=start_frame=1,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]" -map "[v]" -c:v libx264 -crf 16 -pix_fmt yuv420p $OUT.fix.mp4 && mv $OUT.fix.mp4 $OUT.silent.mp4; fi
# the mux normalises loudness to -14 LUFS / -1.5 dBTP, stereo 48 kHz (references: -15.6..-14 LUFS, stereo; the raw voice measured -16.6)
# 6-frame dissolves (takes.ts DISSOLVES: shots with transition dissolve4, or every join when story.json joins is dissolve4, the default): a pass on the picture before the voice is muxed
printf "import * as T from '@story/takes';\nconsole.log(((T as any).DISSOLVES ?? []).join(' '));\n" > src/_dissolves.ts
DS=$(npx tsx --tsconfig src/videos/$V/tsconfig.json src/_dissolves.ts) || { rm -f src/_dissolves.ts; echo "could not read DISSOLVES"; exit 1; }; rm -f src/_dissolves.ts
if [ -n "$DS" ]; then python3 tools/dissolve.py $OUT.silent.mp4 $OUT.dis.mp4 $DS && mv $OUT.dis.mp4 $OUT.silent.mp4 || exit 1; fi
# finishing pass on the picture (FINISH=0 skips it): a slow light drift (a cloud passing: brightness +-3 % on mismatched 3.1 s / 1.7 s periods; the references move 6-13 Y' inside a shot, we measured 3) and a mild unsharp (Laplacian variance 312-380 -> inside the references' 527-2499)
if [ "${FINISH:-1}" != 0 ]; then ffmpeg -y -loglevel error -i $OUT.silent.mp4 -vf "eq=brightness='0.020*sin(2*PI*t/3.1+0.7)+0.012*sin(2*PI*t/1.7)':eval=frame,unsharp=5:5:0.9:5:5:0" -c:v libx264 -crf 16 -pix_fmt yuv420p $OUT.fin.mp4 && mv $OUT.fin.mp4 $OUT.silent.mp4 || exit 1; fi
A=src/videos/$V/audio/voice.wav; [ -f src/videos/$V/audio/mix.wav ] && A=src/videos/$V/audio/mix.wav   # mix.wav = the untouched voice + a quiet music bed + action sounds (skill tools/kit_sound.py)
if [ -f $A ]; then ffmpeg -y -loglevel error -i $OUT.silent.mp4 -i $A -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=3 -ac 2 -ar 48000 -c:a aac -b:a 192k -shortest $OUT && rm $OUT.silent.mp4; else mv $OUT.silent.mp4 $OUT; fi
echo "Saved $OUT"
