# Real word times from the finished voice track (faster-whisper word timestamps), matched in order to the known script words.
# usage: align_words.py voice.wav out_words.json [story_or_sentences.json]   (words.json format: [word, start, end])
# Words the recogniser misses get times interpolated between their matched neighbours.
import sys, json, re, os, wave, numpy as np
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1)
x = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)   # 16 kHz mono, no av/ffmpeg needed
S = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(__file__), '..', 'story.json')))
S = [[t, x.lstrip('|').strip()] for t, x in S]
script = [w for _, t in S for w in t.split(' ')]; norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
segs, _ = WhisperModel('base.en', device='cpu', compute_type='int8').transcribe(x, word_timestamps=True, language='en', vad_filter=False)
hyp = [(norm(q.word), q.start, q.end) for s in segs for q in s.words]
import difflib
nw = [norm(w) for w in script]; nh = [h[0] for h in hyp]
out = [[wd, None, None] for wd in script]
for blk in difflib.SequenceMatcher(None, nw, nh, autojunk=False).get_matching_blocks():   # in-order alignment, robust to a missed or extra word
    for d in range(blk.size): out[blk.a + d][1:] = [round(hyp[blk.b + d][1], 3), round(hyp[blk.b + d][2], 3)]
miss = sum(1 for o in out if o[1] is None)
i = 0
while i < len(out):                                   # a run of unmatched words: spread them between the matched neighbours by length
    if out[i][1] is not None: i += 1; continue
    j = i
    while j < len(out) and out[j][1] is None: j += 1
    t0 = out[i - 1][2] if i else 0.0; t1 = out[j][1] if j < len(out) else t0 + 0.4 * (j - i)
    t1 = max(t1, t0 + 0.12 * (j - i)); L = sum(len(out[k][0]) + 1 for k in range(i, j)); c = t0
    for k in range(i, j): d = (t1 - t0) * (len(out[k][0]) + 1) / L; out[k][1], out[k][2] = round(c, 3), round(c + d, 3); c += d
    i = j
json.dump(out, open(sys.argv[2], 'w')); print('matched', len(out) - miss, '/', len(out))
