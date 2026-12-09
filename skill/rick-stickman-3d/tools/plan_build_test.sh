#!/usr/bin/env bash
# Asserts plan_build.mjs: the usage line shows a working example; a missing plan dir says what to run; --check stops at a plan_lint
# failure (start_cut) before the type check and the gates, naming the shot. Runs in a scratch kit of symlinks; fast (no gates).
set -u
here="$(cd "$(dirname "$0")" && pwd)"; fx="$here/plan_lint_fixtures"
KIT="${KIT:-$here/../../../experimental/mromi_style/kit}"; KIT="$(cd "$KIT" && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; bad=0
chk() { if ! echo "$2" | grep -q -- "$3"; then echo "FAIL $1: no '$3' in:"; echo "$2"; bad=1; else echo "$1: ok"; fi; }
out="$(node "$here/plan_build.mjs" 2>&1)"; chk usage "$out" "e.g. node .*plan_build.mjs .* 23_name --check"
out="$(node "$here/plan_build.mjs" "$KIT" nope 2>&1)"; chk no_plan "$out" "run new_video.sh"
mkdir -p "$tmp/k/src/videos/t/plan"
for f in "$KIT"/*; do [ "$(basename "$f")" = src ] || ln -s "$f" "$tmp/k/$(basename "$f")"; done
for f in "$KIT"/src/*; do [ "$(basename "$f")" = videos ] || ln -s "$f" "$tmp/k/src/$(basename "$f")"; done
cp "$fx"/ok/* "$tmp/k/src/videos/t/plan/"; cp "$fx"/bad_start_cut/* "$tmp/k/src/videos/t/plan/"
echo 'export const GEN_WORDS: [string, number, number][] = []; export const SENT_LEN: number[] = [];' > "$tmp/k/src/videos/t/words.gen.ts"
out="$(node "$here/plan_build.mjs" "$tmp/k" t --check 2>&1)"; rc=$?
chk lint_stop "$out" "LINT FAIL start_cut shots.json: shot s4"; chk fail_line "$out" "PLAN BUILD: FAIL (plan_lint first"
echo "$out" | grep -q "type check" && { echo "FAIL: the type check ran after a lint failure"; bad=1; }
[ $rc -eq 1 ] || { echo "FAIL: exit $rc, want 1"; bad=1; }
[ $bad -eq 0 ] && echo "PLAN BUILD TEST PASS" || { echo "PLAN BUILD TEST FAIL"; exit 1; }
