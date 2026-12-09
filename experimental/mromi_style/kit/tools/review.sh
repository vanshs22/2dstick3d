#!/bin/bash
# usage: tools/review.sh <video>   the eyes step: the direction sheet, one still per shot (+ one per story noun), a labelled contact sheet and a fresh
# review.json to fill in. render.sh refuses to render until every shot in it is PASS for the current plan (tools/review.py ok).
#   NOGATE=1 tools/review.sh <video>   LOOK MODE: renders although hard gates fail (banner, review/NOGATE flag): review.py ok will not accept such a review.
#   After the sheet, tools/still_qa.py checks every still for BLACK / BLOWN / FLAT / BLUR_BLOB (review/QA.md). A crashed renderer exits 1 here.
#   REVIEW_OUT=<dir> stills dir (default build/<video>.review); BUNDLE_DIR=<dir> bundle dir (default build/<video>).
cd "$(dirname "$0")/.."; V=$1; O=${REVIEW_OUT:-build/$V.review}; mkdir -p $O
bash tools/direction.sh $V || exit 1   # review/DIRECTION.md: the camera's moves and every person's changes, read with the stills
python3 tools/panel_prep.py . $V   # review/PANEL_TIMELINE.md: the viewer panel reads it (references/VIEWER_PANEL.md)
python3 tools/review.py frames $V > $O/frames.txt || exit 1   # 'frame label' lines; still_qa.py maps frames to shots with it
F=$(awk '{print $1}' $O/frames.txt | sort -n | uniq)
tools/stills.sh $V $O $F; r=$?; [ $r = 0 ] || [ $r = 3 ] || exit 1   # 3 = some stills tiny/black: still build the sheet, still_qa flags them
python3 tools/review.py sheet $V $O || exit 1
python3 tools/still_qa.py $V $O
[ -f $O/NOGATE ] && { echo "################################################################"; echo "# $(cat $O/NOGATE)"; echo "################################################################"; }
exit 0
