#!/bin/bash
# usage: tools/ship.sh <video> [--draft-mp4 path]   REALISM_PLAN 7.1: the last check before a final render is called finished.
# Runs: gates; review.py ok --final (draft hash); a draft MP4 with voice (default build/<video>.draft.mp4); the ricks-clips-check skill
# (measure.py + compare.py: >= 18 of 24 checks in the originals' range, none more than 2 range-widths out); review/judged.md (non-empty);
# review/viewers.json (>= 3 viewers, see skill references/VIEWER_PANEL.md). Every check runs even after one fails.
# Exit 0 = ship. 1 = a check failed. 2 = nothing failed but the clips-check reference data or python modules are missing (listed as MISSING).
# CLIPS_CHECK overrides the skill folder (default <repo>/.claude/skills/ricks-clips-check).
cd "$(dirname "$0")/.."; V=$1; D=build/$V.draft.mp4; [ "$2" = "--draft-mp4" ] && D=$3
[ -n "$V" ] || { echo "usage: tools/ship.sh <video> [--draft-mp4 path]"; exit 1; }
export DRAFT_MP4=$(realpath -m "$D"); VD=src/videos/$V; G=build/$V.gauge; F=0; M=()
CK=${CLIPS_CHECK:-$(realpath -m ../../../.claude/skills/ricks-clips-check)}
bad() { echo "FAIL: $*"; F=1; }; miss() { echo "MISSING: $*"; M+=("$*"); }

tools/gate.sh $V || bad "hard gates"
python3 tools/review.py ok $V --final || F=1
[ -s $VD/review/judged.md ] || bad "$VD/review/judged.md is missing or empty (judge the ricks-clips-check to_judge.md patterns, one line each)"

python3 - $VD/review/viewers.json <<'E' || F=1
import json, sys
try: a = json.load(open(sys.argv[1]))
except Exception as e: print(f"FAIL: viewers.json: {e}"); sys.exit(1)
K = {'viewer': str, 'saw': str, 'funny': str, 'looked_away': str}; e = []
if not isinstance(a, list) or len(a) < 3: e.append(f"needs >= 3 viewers, has {len(a) if isinstance(a, list) else 0}")
for i, v in enumerate(a if isinstance(a, list) else []):
    for k in K:
        if not (isinstance(v.get(k), str) and v[k].strip()): e.append(f"[{i}] {k} empty")
    if v.get('kind') not in ('human', 'agent'): e.append(f"[{i}] kind must be human or agent")
    if v.get('verdict') not in ('pass', 'fix'): e.append(f"[{i}] verdict must be pass or fix")
    elif v['verdict'] == 'fix': e.append(f"[{i}] {v.get('viewer')} says fix: {v.get('fixes')}")
    if not isinstance(v.get('fixes'), list): e.append(f"[{i}] fixes must be an array")
h = sum(1 for v in a if isinstance(v, dict) and v.get('kind') == 'human') if isinstance(a, list) else 0
print("VIEWERS: agent panel (no human viewers)" if h == 0 else f"VIEWERS: {h} human, {len(a) - h} agent")
for x in e: print("FAIL: viewers.json " + x)
sys.exit(1 if e else 0)
E

if [ ! -s "$D" ]; then bad "no draft MP4 at $D (render one with voice: tools/render.sh $V $D --draft)"
elif [ -z "$(ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$D")" ]; then bad "$D has no audio: the draft must carry the voice"
else
  # ricks-clips-check: needs its research data and numpy, scipy, pandas, Pillow. Measure needs no reference data; compare does.
  python3 -c "import numpy, scipy, pandas, PIL" 2>/dev/null || miss "python modules numpy scipy pandas Pillow (pip install -r $CK/requirements.txt)"
  R=$CK/research/results/stage_03_patterns
  for f in $R/data/shot_frame_aggregates.csv $R/data/transitions.csv $R/data/update_rate_per_shot.csv $R/data/videos.csv $R/data/audio_per_video.csv $R/registry/patterns.csv; do
    [ -s $f ] || miss "reference data $f"; done
  [ -f $CK/scripts/measure.py ] || miss "skill scripts in $CK/scripts"
  if ! printf '%s\n' "${M[@]}" | grep -q "python modules\|skill scripts"; then
    W=; python3 $CK/scripts/transcribe.py --check >/dev/null 2>&1 && W=--transcribe   # script patterns need whisper; the 24 checks do not
    python3 $CK/scripts/measure.py "$D" --out $G $W >$G.measure.log 2>&1 || { bad "measure.py failed: tail $G.measure.log"; tail -3 $G.measure.log; }
    if [ -f $G/summary.json ] && [ ${#M[@]} = 0 ]; then
      python3 $CK/scripts/compare.py $G >/dev/null 2>$G.compare.log || bad "compare.py failed: tail $G.compare.log"
      python3 - $G/report.json <<'E' || F=1
import json, sys
c = json.load(open(sys.argv[1]))['checks']; ok = [x for x in c if x['severity'] == 0]
far = [x for x in c if x['severity'] is not None and x['severity'] > 2]; nm = [x['check'] for x in c if x['severity'] is None]
print(f"CLIPS-CHECK: {len(ok)} of {len(c)} checks in the originals' range (need 18); {len(nm)} not measured: {', '.join(nm) or 'none'}")
for x in far: print(f"FAIL: {x['check']} is {x['severity']:.1f} range-widths out (max 2): yours {x['yours']:.3g}, theirs {x['ref_min']:.3g}-{x['ref_max']:.3g}")
if len(ok) < 18: print(f"FAIL: only {len(ok)} of {len(c)} checks in range (need 18); see report.md")
sys.exit(1 if far or len(ok) < 18 else 0)
E
    fi
  fi
fi

[ $F = 0 ] && [ ${#M[@]} = 0 ] && { echo "SHIP: PASS"; exit 0; }
[ $F = 0 ] && { echo "SHIP: INCOMPLETE (exit 2): ${#M[@]} missing, nothing failed"; exit 2; }
echo "SHIP: FAIL"; exit 1
