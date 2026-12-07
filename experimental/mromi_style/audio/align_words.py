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
segs, _ = WhisperModel('base.en', device='cpu', compute_type='int8').transcribe(x, word_timestamps=True, language='en', initial_prompt=' '.join(t for _, t in S), vad_filter=False)
hyp = [(norm(q.word), q.start, q.end) for s in segs for q in s.words]
out, j = [], 0
for i, wd in enumerate(script):                      # greedy in-order match; unmatched words keep the old estimate
    k = next((k for k in range(j, min(j + 4, len(hyp))) if hyp[k][0] == norm(wd)), None)
    if k is None: out.append([wd, None, None]); continue
    out.append([wd, round(hyp[k][1], 3), round(hyp[k][2], 3)]); j = k + 1
miss = sum(1 for o in out if o[1] is None)
for i, o in enumerate(out):
    if o[1] is None:
        a = next((out[k] for k in range(i - 1, -1, -1) if out[k][1] is not None), None); b = next((out[k] for k in range(i + 1, len(out)) if out[k][1] is not None), None)
        t0 = a[2] if a else 0.0; t1 = b[1] if b else t0 + 0.4; o[1], o[2] = round(t0 + 0.02, 3), round(max(t0 + 0.1, t1 - 0.02), 3)
json.dump(out, open(sys.argv[2], 'w')); print('matched', len(out) - miss, '/', len(out))
