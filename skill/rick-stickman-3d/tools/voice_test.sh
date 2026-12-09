#!/usr/bin/env bash
# Asserts new_video.sh on a 3-sentence script (needs piper, ffmpeg, faster-whisper: PIPER_MODEL, HF_HOME; ~15 s):
#  - every sentence's first word starts within 0.15 s of the sentence start (whisper on the whole file put it at 0.0 s or 0.6 s early),
#  - no word ends after the next sentence starts, words.txt has one line per word, a script with a digit is refused.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/kit/src/videos"
printf '%s\n' 'A cannon in a quiet garden fires every day at noon.' '| Nobody lights it, and nobody pulls a trigger.' 'The sun does the work, and the city sets its watch by a spark.' > "$tmp/s.txt"
bash "$here/new_video.sh" "$tmp/kit" t1 "$tmp/s.txt" > "$tmp/log" 2>&1 || { cat "$tmp/log"; echo "VOICE TEST FAIL: new_video.sh"; exit 1; }
python3 - "$tmp/kit/src/videos/t1" <<'PY'
import json, sys
V = sys.argv[1]; w = json.load(open(V + '/audio/words.json')); S = json.load(open(V + '/audio/sentences.json'))
k = 0
for i, (t0, txt) in enumerate(S):
    n = len(txt.lstrip('|').split()); assert abs(w[k][1] - t0) <= 0.15, f'sentence {i} starts {t0}, first word {w[k][0]} at {w[k][1]}'
    nxt = S[i + 1][0] if i + 1 < len(S) else 1e9; assert w[k + n - 1][2] <= nxt + 0.05, f'sentence {i} ends after the next one starts'; k += n
assert len(open(V + '/audio/words.txt').read().splitlines()) == len(w) == k and (open(V + '/script.txt').read())
PY
echo 'In 1945 a man left.' > "$tmp/d.txt"
if bash "$here/new_video.sh" "$tmp/kit" t2 "$tmp/d.txt" > /dev/null 2>&1; then echo "VOICE TEST FAIL: a digit was accepted"; exit 1; fi
echo "VOICE TEST PASS"
