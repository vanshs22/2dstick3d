#!/usr/bin/env bash
# New video: voice + word times + words.gen.ts from a text file, ready for plan files.
#   bash SK/tools/new_video.sh <kitDir> <videoId> <script.txt>        (SK = skill/rick-stickman-3d)
#   e.g. bash skill/rick-stickman-3d/tools/new_video.sh experimental/mromi_style/kit 23_name script.txt
# Needs on PATH/env: piper, ffmpeg, python3 with faster-whisper; PIPER_MODEL=<voice.onnx>; HF_HOME for the whisper model.
# script.txt: one sentence per line, numbers spelled out ("nineteen forty five", never 1945: a digit token cannot be timed);
# a line that starts with "|" gets a long beat pause before it. The voice is piper at its natural tempo (never sped up),
# about 3.5 words/s: 28-30 s of story is about 100 words. Writes src/videos/<id>/{audio/*,words.gen.ts,plan/,script.txt};
# audio/words.txt lists every word with its time and the `word#n` ref that picks it (use it to write start / land / cut_word).
# Also adds GEN_VIS (mouth shapes per frame from CMUdict phonemes, visemes.py; needs `pip install cmudict`) to words.gen.ts: plan_build registers it.
#   VOICE_FILE=<mp3|wav> bash new_video.sh ...   uses a recorded voice instead of piper (tools/voice_from_file.py matches the script to it; the script must be what is said).
# Next: write plan/{story,world,scenes,acting,shots}.json, then `node SK/tools/plan_lint.mjs <kitDir>/src/videos/<id>` and
# `node SK/tools/plan_build.mjs <kitDir> <id> --check`.
set -euo pipefail
[ $# -eq 3 ] || { echo "usage: bash new_video.sh <kitDir> <videoId> <script.txt>   e.g. bash skill/rick-stickman-3d/tools/new_video.sh experimental/mromi_style/kit 23_name script.txt" >&2; exit 2; }
[ -f "$3" ] || { echo "new_video: no script file $3" >&2; exit 2; }
if grep -n '[0-9]' "$3" >&2; then echo "new_video: the script has digits (lines above). Spell every number out (\"nineteen forty five\"): a numeral is not matched to the voice and its times are wrong." >&2; exit 2; fi
KIT=$(cd "$1" && pwd); ID=$2; TXT=$(cd "$(dirname "$3")" && pwd)/$(basename "$3"); T=$(cd "$(dirname "$0")" && pwd)
V=$KIT/src/videos/$ID; mkdir -p "$V/audio" "$V/plan" "$V/review"
[ -f "$V/script.txt" ] || cp "$TXT" "$V/script.txt"   # the deliverable script lives with the video
python3 - "$TXT" "$V/audio/script.json" <<'PY'
import json, sys
L = [l.rstrip('\n') for l in open(sys.argv[1]) if l.strip()]
json.dump([[0, l] for l in L], open(sys.argv[2], 'w'), indent=0)
PY
if [ -n "${VOICE_FILE:-}" ]; then   # a recorded voice (your own, ElevenLabs, any TTS): the picture is timed to it, it is never stretched
  [ -f "$VOICE_FILE" ] || { echo "new_video: no VOICE_FILE $VOICE_FILE" >&2; exit 2; }
  python3 "$T/voice_from_file.py" "$VOICE_FILE" "$V/audio/script.json" "$V/audio"
else
  python3 "$T/make_voice.py" "$V/audio/script.json" "$V/audio"
fi
python3 "$T/align_words.py" "$V/audio/voice.wav" "$V/audio/words.json" "$V/audio/sentences.json"
python3 - "$V" <<'PY'
import json, sys, re
V = sys.argv[1]; w = json.load(open(V + '/audio/words.json')); S = json.load(open(V + '/audio/sentences.json'))
n = [len([x for x in re.split(r'\s+', s[1].strip()) if x]) for s in S]
assert sum(n) == len(w), f'words {len(w)} != sentence words {sum(n)}: check align_words output'
k = 0
for (t0, _), c in zip(S, n):   # word times must agree with the sentence times they were cut from
    assert abs(w[k][1] - t0) <= 0.15, f'first word "{w[k][0]}" at {w[k][1]} s but its sentence starts at {t0} s'; k += c
open(V + '/words.gen.ts', 'w').write('// generated: make_voice.py (natural tempo) + align_words.py (faster-whisper word times)\n'
  'export const GEN_WORDS: [string, number, number][] = ' + json.dumps(w) + ';\nexport const SENT_LEN = ' + json.dumps(n) + ';\n')
seen = {}   # audio/words.txt: second, index, and the word ref that picks THAT use of the word in the plan files (word#n counts every use)
with open(V + '/audio/words.txt', 'w') as f:
    for i, (wd, st, en) in enumerate(w):
        k = re.sub(r"[^a-z0-9']", '', wd.lower()); seen[k] = seen.get(k, 0) + 1
        f.write(f'{st:7.2f}  {i:3d}  {k}#{seen[k]}\n')
end = w[-1][2]
print(f'words.gen.ts: {len(w)} words, {len(n)} sentences, ends {end:.2f} s ({len(w) / end:.2f} words/s)')
if not 27.0 <= end <= 31.0: print(f'WARNING: voice ends at {end:.1f} s; a 30 s story wants 28-30 s (about 100 words at 3.5 words/s): edit the script and run again')
PY
# mouth shapes for the talking character: CMUdict phonemes -> 8 shapes per frame (references/ANIMATION.md). Optional: without it the mouth flaps at random.
python3 "$T/visemes.py" "$V/audio/words.json" "$V/words.gen.ts" "$V/audio/voice.wav" --report || echo "new_video: WARNING no visemes (pip install cmudict): the talking mouth will flap at random" >&2
