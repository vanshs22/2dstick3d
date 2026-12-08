#!/bin/bash
# usage: tools/review.sh <video>   the eyes step: the direction sheet, one still per shot (+ one per story noun), a labelled contact sheet and a fresh
# review.json to fill in. render.sh refuses to render until every shot in it is PASS for the current plan (tools/review.py ok).
cd "$(dirname "$0")/.."; V=$1; O=build/$V.review; mkdir -p $O
bash tools/direction.sh $V || exit 1   # review/DIRECTION.md: the camera's moves and every person's changes, read with the stills
python3 tools/panel_prep.py . $V   # review/PANEL_TIMELINE.md: the viewer panel reads it (references/VIEWER_PANEL.md)
F=$(python3 tools/review.py frames $V | awk '{print $1}' | sort -n | uniq) || exit 1
tools/stills.sh $V $O $F >/dev/null || exit 1
python3 tools/review.py sheet $V $O
