#!/usr/bin/env bash
# New video: voice + word times + words.gen.ts from a text file, ready for plan files.
#   bash tools/new_video.sh <kitDir> <videoId> <script.txt>
# script.txt: one sentence per line; a line that starts with "|" gets a long beat pause before it. The voice is piper at its natural
# tempo (never sped up). Writes src/videos/<id>/{audio/*,words.gen.ts,plan/}. Next: write plan/{story,world,scenes,acting,shots}.json,
# then `node tools/plan_build.mjs <kitDir> <id> --check`.
set -euo pipefail
KIT=$(cd "$1" && pwd); ID=$2; TXT=$3; T=$(cd "$(dirname "$0")" && pwd)
V=$KIT/src/videos/$ID; mkdir -p "$V/audio" "$V/plan" "$V/review"
python3 - "$TXT" "$V/audio/script.json" <<'PY'
import json, sys
L = [l.rstrip('\n') for l in open(sys.argv[1]) if l.strip()]
json.dump([[0, l] for l in L], open(sys.argv[2], 'w'), indent=0)
PY
python3 "$T/make_voice.py" "$V/audio/script.json" "$V/audio"
python3 "$T/align_words.py" "$V/audio/voice.wav" "$V/audio/words.json" "$V/audio/sentences.json"
python3 - "$V" <<'PY'
import json, sys, re
V = sys.argv[1]; w = json.load(open(V + '/audio/words.json')); S = json.load(open(V + '/audio/sentences.json'))
n = [len([x for x in re.split(r'\s+', s[1].strip()) if x]) for s in S]
assert sum(n) == len(w), f'words {len(w)} != sentence words {sum(n)}: check align_words output'
open(V + '/words.gen.ts', 'w').write('// generated: make_voice.py (natural tempo) + align_words.py (faster-whisper word times)\n'
  'export const GEN_WORDS: [string, number, number][] = ' + json.dumps(w) + ';\nexport const SENT_LEN = ' + json.dumps(n) + ';\n')
print('words.gen.ts:', len(w), 'words,', len(n), 'sentences, ends', w[-1][2])
PY
