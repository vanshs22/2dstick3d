#!/bin/bash
# all regression tests: plain-python card tests, then the Blender tests in every installed bpy (4.2 known-good, 5.x candidate)
cd "$(dirname "$0")/.." || exit 1; rc=0
python3 tests/test_cards.py || rc=1
for PY in /tmp/bpyenv/bin/python /tmp/bpy5env/bin/python; do
  [ -x "$PY" ] || continue
  "$PY" tests/test_render_bpy.py "${TMPDIR:-/tmp}/rs_tests_$(basename "$(dirname "$(dirname "$PY")")")" 2>&1 | grep -E "^(FACE|MASK|OK|FAILED|Ran)|Error:" || rc=1
done
exit $rc
