# Real word times from the finished voice track (faster-whisper word timestamps), matched in order to the known script words.
# usage: align_words.py voice.wav out_words.json sentences.json   (words.json format: [word, start, end])
#   sentences.json = make_voice.py's [[start_s, text], ...]: the true start of every sentence.
# Whisper is run on ONE SENTENCE AT A TIME (its slice of the voice, up to the next sentence). Run on the whole file it puts the first word
# after a pause at 0.0 s or up to 0.6 s early (it stretches the word start back into the silence), so word times drifted against
# the sentence times. Per sentence the first word starts at the sentence's own start and nothing runs past its speech end.
# Words the recogniser misses get times interpolated between their matched neighbours (listed on stdout).
# After aligning, asserts that every sentence's first word starts within 0.15 s of the sentence start.
import sys, json, re, wave, difflib, numpy as np
from faster_whisper import WhisperModel
if len(sys.argv) < 4: sys.exit('usage: align_words.py voice.wav out_words.json sentences.json')
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1)
S = [[float(t), s.lstrip('|').strip()] for t, s in json.load(open(sys.argv[3]))]
assert all(S[i][0] < S[i + 1][0] for i in range(len(S) - 1)), 'sentences.json starts must increase (use the file make_voice.py wrote)'
x16 = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)   # 16 kHz mono, no av/ffmpeg needed
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
model = WhisperModel('base.en', device='cpu', compute_type='int8')
out, raw_off = [], []
for k, (t0, txt) in enumerate(S):
    t1 = S[k + 1][0] if k + 1 < len(S) else len(x) / sr
    seg = x[int(t0 * sr):int(t1 * sr)]; nz = np.where(np.abs(seg) > 0.01)[0]
    on, off = t0 + (nz[0] / sr if len(nz) else 0), t0 + ((nz[-1] + 1) / sr if len(nz) else (t1 - t0))   # speech onset / offset in the file
    segs, _ = model.transcribe(x16[int(t0 * 16000):int(t1 * 16000)], word_timestamps=True, language='en', vad_filter=False)
    hyp = [(norm(q.word), t0 + q.start, t0 + q.end) for s in segs for q in s.words]
    script = txt.split(); nw = [norm(s) for s in script]
    rows = [[s, None, None] for s in script]
    for blk in difflib.SequenceMatcher(None, nw, [h[0] for h in hyp], autojunk=False).get_matching_blocks():   # in-order, robust to a missed or extra word
        for d in range(blk.size): rows[blk.a + d][1:] = [hyp[blk.b + d][1], hyp[blk.b + d][2]]
    if rows and rows[0][1] is not None: raw_off.append(rows[0][1] - on)
    for r in rows:                                   # speech is only between its onset and offset
        if r[1] is not None: r[1] = min(max(r[1], on), off); r[2] = min(max(r[2], r[1]), off)
    if rows[0][1] is not None: rows[0][1] = on        # the first word starts when the sentence is heard (whisper often says 0.0 or early)
    i = 0
    while i < len(rows):                              # a run of unmatched words: spread them between the matched neighbours by length
        if rows[i][1] is not None: i += 1; continue
        j = i
        while j < len(rows) and rows[j][1] is None: j += 1
        a = rows[i - 1][2] if i else on; b = rows[j][1] if j < len(rows) else off
        b = max(b, a + 0.08 * (j - i)); L = sum(len(rows[q][0]) + 1 for q in range(i, j)); c = a
        for q in range(i, j): d = (b - a) * (len(rows[q][0]) + 1) / L; rows[q][1], rows[q][2] = c, c + d; c += d; rows[q].append('interp')
        i = j
    for q in range(len(rows)):                        # in order, no zero-length word ("A" at 7.34-7.34): at least 40 ms, never before the previous start
        if q and rows[q][1] < rows[q - 1][1]: rows[q][1] = rows[q - 1][1]
        rows[q][2] = max(rows[q][2], rows[q][1] + 0.04)
    out += rows
miss = [r for r in out if len(r) > 3]
bad = 0; k = 0
for t0, txt in S:                                     # the check: sentence start vs first-word start
    n = len(txt.split())
    if abs(out[k][1] - t0) > 0.15: bad += 1; print(f'FAIL first word "{out[k][0]}" at {out[k][1]:.2f} s, sentence starts {t0:.2f} s')
    k += n
final = [[r[0], round(r[1], 3), round(r[2], 3)] for r in out]
json.dump(final, open(sys.argv[2], 'w'))
print('matched', len(out) - len(miss), '/', len(out), '; whisper first word vs onset: worst', f'{max(map(abs, raw_off), default=0):.2f} s (snapped to the onset)')
if miss: print('interpolated (check these times):', ', '.join(f'{r[0]} {r[1]:.2f}-{r[2]:.2f}' for r in miss))
assert not bad, f'{bad} sentence(s) whose first word is more than 0.15 s from the sentence start'
