#!/bin/bash
# all regression tests: plain-python card tests, then the Blender tests in every installed bpy (4.2 known-good, 5.x candidate)
cd "$(dirname "$0")/.." || exit 1; rc=0
python3 studio/motion.py || rc=1
python3 studio/camera_path.py || rc=1
python3 studio/cine.py || rc=1
python3 studio/story_gate.py || rc=1
python3 studio/storyboard.py || rc=1
python3 studio/story_gate.py film_spec/dirty_dish || rc=1
python3 studio/voice.py --self-test || rc=1
for T in test_cards test_film3d test_craft_env test_studio test_tale test_checks test_physics test_sfx; do python3 -W ignore tests/$T.py || rc=1; done
E=${STUDIO_HOME:-$HOME/.cache/film3d}/env.sh; [ -f "$E" ] && { . "$E"; "$GEO" tests/test_auto_direct.py || rc=1; "$GEO" tests/test_logic.py || rc=1; }
for PY in "$BPY" /tmp/bpyenv/bin/python /tmp/bpy5env/bin/python; do
  [ -x "$PY" ] || continue
  "$PY" tests/test_handover.py || rc=1
  "$PY" tests/test_render_bpy.py "${TMPDIR:-/tmp}/rs_tests_$(basename "$(dirname "$(dirname "$PY")")")" 2>&1 | grep -E "^(FACE|MASK|OK|FAILED|Ran)|Error:" || rc=1
done
exit $rc
