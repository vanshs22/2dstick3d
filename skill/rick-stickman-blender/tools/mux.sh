#!/bin/bash
# frames or a ready mp4 -> captioned mp4 with the voice mix.   bash mux.sh <in.mp4> <audio mix.wav> <words.json> <out.mp4> [seconds]
# captions: one word at a time, white, black edge, 70 % down, Poppins ExtraBold, ffmpeg drawtext (the filter list is built from words.json)
set -e; IN=$1; WAV=$2; W=$3; OUT=$4; SEC=${5:-12}
FONT=$(cd "$(dirname "$0")/../../.." && pwd)/.claude/skills/rick-clips-shorts/templates/public/fonts/Poppins-ExtraBold.ttf
python3 - "$W" "$SEC" "$FONT" > /tmp/mux_filter.txt <<'PY'
import json, sys
w = json.load(open(sys.argv[1])); sec = float(sys.argv[2]); font = sys.argv[3]
parts = []
for i, (t, a, b) in enumerate(w):
    if a >= sec: break
    end = min(b + 0.12, w[i + 1][1] if i + 1 < len(w) else b + 0.3, sec)
    t = t.replace("'", "\u2019").replace(':', '\\:').replace('%', '\\%')
    parts.append(f"drawtext=fontfile='{font}':text='{t}':fontsize=52:fontcolor=white:borderw=7:bordercolor=black:shadowcolor=black@0.5:shadowx=2:shadowy=3:x=(w-text_w)/2:y=h*0.70:enable='between(t,{a:.3f},{end:.3f})'")
import os
grade = os.environ.get('MUX_EQ', "selectivecolor=greens='0.15 0.30 0.35 0.10':yellows='0 0.10 0.25 0':correction_method=relative,eq=brightness=-0.07:contrast=1.14:saturation=1.05")   # the Blender frames measured brightness 148 / contrast 172 / saturation 0.38; the references sit at 60-129 / 165-201 / 0.31-0.57
print('[0:v]' + (grade + ',' if grade else '') + ','.join(parts) + '[v]')
PY
ffmpeg -y -loglevel error -i "$IN" -i "$WAV" -t $SEC -/filter_complex /tmp/mux_filter.txt -map "[v]" -map 1:a -af "loudnorm=I=-14:TP=-1.5:LRA=3" -c:v libx264 -crf 17 -pix_fmt yuv420p -ac 2 -ar 48000 -c:a aac -b:a 160k -shortest "$OUT"
