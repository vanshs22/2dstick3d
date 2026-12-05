#!/bin/bash
# usage: tools/mkfilm.sh scene totalFrames name seconds  -> out/<name>.mp4 (720x1280 HQ render in 4 parallel chunks + SFX from the measured QCX state)
cd "$(dirname "$0")/.."; S=$1; N=$2; NAME=$3; SEC=$4; k=4; w=$(( (N+k)/k )); rm -rf out/${NAME}_hq
for i in 0 1 2 3; do a=$((i*w)); b=$(( (i+1)*w-1 )); [ $b -gt $N ] && b=$N; [ $a -le $N ] && VW=720 VH=1280 node render.mjs $S $a-$b out/${NAME}_hq > out/${NAME}_hq$i.log 2>&1 & done; wait
ffmpeg -y -loglevel error -framerate 30 -i out/${NAME}_hq/${S}_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 out/${NAME}_silent.mp4
python3 tools/audio.py out/${NAME}_qc.qcx $SEC out/${NAME}_sfx.wav ambience_harbour.mp3 > out/${NAME}_audio.log
ffmpeg -y -loglevel error -i out/${NAME}_silent.mp4 -i out/${NAME}_sfx.wav -c:v copy -c:a aac -shortest out/${NAME}.mp4; echo done $NAME
