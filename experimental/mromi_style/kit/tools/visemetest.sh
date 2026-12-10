#!/bin/bash
# Test of visemes (CMUdict -> 8 mouth shapes), the closed-form spring and the secondary motion (REALISM_PLAN 5.3, 5.4, 5.6).
#   tools/visemetest.sh        needs `pip install cmudict`, node + tsx. Reads (never writes) src/videos/19..22 audio/words.json and 22's voice.wav.
cd "$(dirname "$0")/.."; SK=${SKILL_DIR:-$(cd ../../.. && pwd)/skill/rick-stickman-3d}; T=$(mktemp -d); bad=0
# 1. phonemes per word for the four test stories: how many words fall back from CMUdict
tot=0; split=0; guess=0
for v in 19_dishwasher 20_millends 21_microwave 22_noon_cannon; do
  python3 $SK/tools/visemes.py src/videos/$v/audio/words.json $T/$v.json src/videos/$v/audio/voice.wav --report || exit 1
  read n s g < <(python3 -c "import json;j=json.load(open('$T/$v.json'));f=j['fallback'];print(j['words'],sum(h=='split' for _,h in f),sum(h=='guess' for _,h in f))")
  tot=$((tot+n)); split=$((split+s)); guess=$((guess+g)); done
echo "FALLBACK stories 19..22: $tot words, $split compound-split (both halves in CMUdict), $guess letter-to-sound guess"
# 2. the letter-to-sound guess itself (names CMUdict does not know) and the 2-frame hold, on a made-up sentence
python3 - $SK/tools <<'PY' || bad=1
import sys; sys.path.insert(0, sys.argv[1]); import visemes as V
D = V.load_dict(); ph, how = V.phones('Zorblax', D); assert how == 'guess' and ph and all(p in V.V for p in ph), (ph, how)
ph, how = V.phones('Whitby-Smythe', D); assert ph, ph
ph, how = V.phones("Paris's", D); assert how == 'dict', how
keys, miss, _ = V.build([['Zorblax', 0.0, 0.5], ['bumped', 0.5, 0.9], ['the', 0.9, 1.0], ['cannon.', 1.0, 1.6]], D)
runs = [b[0] - a[0] for a, b in zip(keys, keys[1:])]; assert min(runs) >= 2, runs
print('ok   letter-to-sound guess: Zorblax ->', ' '.join(V.phones('Zorblax', D)[0]), '; min run', min(runs), 'frames')
PY
# 3. TypeScript side + waveform correlation on a real voice
python3 $SK/tools/visemes.py src/videos/22_noon_cannon/audio/words.json $T/raw.json >/dev/null || exit 1
npx tsx --tsconfig src/videos/_plantest/tsconfig.json tools/visemetest.ts $T/22_noon_cannon.json src/videos/22_noon_cannon/audio/voice.wav $T/raw.json || bad=1
rm -rf $T; [ $bad = 0 ] && echo "VISEMETEST PASS" || { echo "VISEMETEST FAIL"; exit 1; }
