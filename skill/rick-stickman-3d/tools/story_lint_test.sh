#!/usr/bin/env bash
# Asserts: ok/ passes; each bad_<rule>[.variant]/ (ok/ overlaid with its files) fails naming only <rule>.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; fx="$here/story_lint_fixtures"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
bad=0
out="$(node "$here/story_lint.mjs" "$fx/ok")"; rc=$?
if [ $rc -ne 0 ]; then echo "FAIL ok: exit $rc"; echo "$out"; bad=1; else echo "ok: PASS"; fi
for d in "$fx"/bad_*/; do
  n="$(basename "$d")"; rule="${n#bad_}"; rule="${rule%%.*}"
  rm -rf "$tmp/p"; mkdir "$tmp/p"; cp "$fx"/ok/* "$tmp/p/"; cp "$d"* "$tmp/p/"
  out="$(node "$here/story_lint.mjs" "$tmp/p")"; rc=$?
  other="$(echo "$out" | grep '^LINT FAIL' | grep -v "^LINT FAIL $rule ")"
  if [ $rc -ne 1 ] || ! echo "$out" | grep -q "^LINT FAIL $rule " || [ -n "$other" ]; then
    echo "FAIL $n: exit $rc"; echo "$out"; bad=1
  else echo "$n: $(echo "$out" | grep -m1 '^LINT FAIL')"; fi
done
[ $bad -eq 0 ] && echo "STORY LINT TEST PASS" || { echo "STORY LINT TEST FAIL"; exit 1; }
