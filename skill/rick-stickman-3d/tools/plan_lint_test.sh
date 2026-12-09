#!/usr/bin/env bash
# Asserts: ok/ passes; each bad_<rule>/ (ok/ overlaid with the files in bad_<rule>/) fails naming only <rule>.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; fx="$here/plan_lint_fixtures"
KIT="${KIT:-$here/../../../experimental/mromi_style/kit}"  # the real catalog; a bad_ fixture may carry its own catalog.json
kit=(--kit "$KIT" --no-story)
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
bad=0
out="$(node "$here/plan_lint.mjs" "$fx/ok" "${kit[@]}")"; rc=$?
if [ $rc -ne 0 ]; then echo "FAIL ok: exit $rc"; echo "$out"; bad=1; else echo "ok: PASS"; fi
for d in "$fx"/bad_*/; do
  rule="$(basename "$d")"; rule="${rule#bad_}"; rule="${rule%%.*}"  # bad_<rule>.<variant>
  rm -rf "$tmp/p"; mkdir "$tmp/p"; cp "$fx"/ok/* "$tmp/p/"; cp "$d"* "$tmp/p/"
  k=("${kit[@]}")
  if [ -f "$tmp/p/catalog.json" ]; then  # a kit of symlinks with this fixture's catalog
    rm -rf "$tmp/k"; mkdir -p "$tmp/k/assets"; for x in src tools public; do ln -s "$(cd "$KIT" && pwd)/$x" "$tmp/k/$x"; done
    mv "$tmp/p/catalog.json" "$tmp/k/assets/"; k=(--kit "$tmp/k" --no-story)
  fi
  out="$(node "$here/plan_lint.mjs" "$tmp/p" "${k[@]}")"; rc=$?
  other="$(echo "$out" | grep '^LINT FAIL' | grep -v "^LINT FAIL $rule ")"
  if [ $rc -ne 1 ] || ! echo "$out" | grep -q "^LINT FAIL $rule " || [ -n "$other" ]; then
    echo "FAIL bad_$rule: exit $rc"; echo "$out"; bad=1
  else echo "bad_$rule: $(echo "$out" | grep -m1 '^LINT FAIL')"; fi
done
[ $bad -eq 0 ] && echo "PLAN LINT TEST PASS" || { echo "PLAN LINT TEST FAIL"; exit 1; }
