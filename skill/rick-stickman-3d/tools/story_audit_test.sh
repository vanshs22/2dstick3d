#!/bin/bash
# story_audit self-test: the proof story passes (exit 0), and a copy whose shots no longer show the named objects fails coverage (exit 1).
set -e; T=$(dirname "$0"); V=${1:-experimental/mromi_style/kit/src/videos/25_toaster}; D=$(mktemp -d)
node "$T/story_audit.mjs" "$V" >/dev/null && echo "ok   proof story passes"
cp -r "$V/plan" "$D/plan"; mkdir -p "$D/audio"; cp "$V/audio/words.json" "$D/audio/"
python3 - "$D/plan/shots.json" <<'P'
import json,sys; p=sys.argv[1]; s=json.load(open(p))
for x in s: x['sub']='goldman'
json.dump(s,open(p,'w'))
P
if node "$T/story_audit.mjs" "$D" >"$D/o.txt"; then echo "FAIL a story with no objects shown passed"; exit 1; fi
grep -q "Visual coverage | FAIL" "$D/o.txt" && echo "ok   missing objects fail coverage"
rm -r "$D/plan" "$D/audio" "$D/o.txt"; rmdir "$D"; echo "STORY AUDIT TEST: PASS"
