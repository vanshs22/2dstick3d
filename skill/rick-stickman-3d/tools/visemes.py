#!/usr/bin/env python3
# Mouth shapes from the voice: CMUdict phonemes per word -> 8 viseme shapes, one shape per 30 fps frame, 2-frame minimum hold.
#   visemes.py words.json out.json|words.gen.ts [voice.wav] [--report]    (words.json = align_words.py output: [word, start_s, end_s])
# With voice.wav the word times are refined against the audio (whisper word times run 2-4 frames early and spill into pauses): per phrase
# the best shift (+-6..12 frames) of the word times against the loudness envelope, then each word's phonemes are fitted to the envelope
# (monotone dynamic programming: vowels loud, stops quiet), and silent runs of 2+ frames become rest. Without it: phonemes share the word time.
# out.ts: the GEN_VIS line of words.gen.ts is added or replaced (GEN_VIS = [[frame, code], ...], a run of one shape starts at `frame`).
# Codes = index in 'RMAEOFLI' (engine/chars/visemes.ts VIS_ORDER): R rest, M closed lips (M B P), A open, E wide, O round (O W), F teeth on lip (F V),
# L tongue (L TH), I "ee". Words missing from CMUdict (names, odd compounds) get a letter-to-sound guess; the count is printed.
# Needs `pip install cmudict` (the dictionary data is BSD-style CMU licence, see SK/references/ANIMATION.md).
import sys, re, json, math

CODE = 'RMAEOFLI'
FPS = 30
LEAD = 1   # frames: the mouth shows the sound that is heard one frame later (lips move before the sound)
# ARPAbet (stress stripped) -> shape
V = {}
for ph in 'P B M'.split(): V[ph] = 'M'
for ph in 'F V'.split(): V[ph] = 'F'
for ph in 'L TH DH'.split(): V[ph] = 'L'
for ph in 'IY IH Y'.split(): V[ph] = 'I'
for ph in 'AA AH AW AY HH ER'.split(): V[ph] = 'A'
for ph in 'EH AE EY S Z T D N K G NG'.split(): V[ph] = 'E'
for ph in 'OW UW UH W AO OY SH CH JH ZH R'.split(): V[ph] = 'O'
VOWELS = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
STOPS = set('P B T D K G'.split())
# per-frame vote weights: closures (M, F) must not be lost between frames
PRIO = {'M': 1.8, 'F': 1.5}

# ---- letter-to-sound guess for words CMUdict does not know (viseme accuracy, not phonetic accuracy)
DIG = [('tch', ['CH']), ('igh', ['AY']), ('sch', ['S', 'K']), ('th', ['TH']), ('sh', ['SH']), ('ch', ['CH']), ('ph', ['F']), ('wh', ['W']), ('ck', ['K']),
       ('qu', ['K', 'W']), ('ng', ['NG']), ('ee', ['IY']), ('ea', ['IY']), ('oo', ['UW']), ('ou', ['AW']), ('ow', ['OW']), ('oi', ['OY']), ('oy', ['OY']),
       ('ai', ['EY']), ('ay', ['EY']), ('au', ['AO']), ('aw', ['AO']), ('ie', ['IY']), ('ei', ['EY']), ('oa', ['OW']), ('ue', ['UW']), ('gh', [])]
LET = {'a': 'AE', 'b': 'B', 'c': 'K', 'd': 'D', 'e': 'EH', 'f': 'F', 'g': 'G', 'h': 'HH', 'i': 'IH', 'j': 'JH', 'k': 'K', 'l': 'L', 'm': 'M', 'n': 'N',
       'o': 'AA', 'p': 'P', 'q': 'K', 'r': 'R', 's': 'S', 't': 'T', 'u': 'AH', 'v': 'V', 'w': 'W', 'x': 'K', 'y': 'IY', 'z': 'Z'}
def guess(w):
    w = re.sub(r'[^a-z]', '', w.lower()); out = []; i = 0
    if len(w) > 2 and w.endswith('e') and w[-2] not in 'aeiouy': w = w[:-1]   # silent final e
    while i < len(w):
        for d, ph in DIG:
            if w.startswith(d, i): out += ph; i += len(d); break
        else:
            ch = w[i]
            if ch == 'c' and i + 1 < len(w) and w[i + 1] in 'eiy': out.append('S')
            elif ch == 'y' and i == 0: out.append('Y')
            else: out.append(LET[ch])
            i += 1
    return out or ['AH']

def load_dict():
    import cmudict
    return cmudict.dict()

def phones(word, D):
    """-> (phoneme list, how): 'dict' CMUdict knew it, 'split' two CMUdict words glued together, 'guess' letter-to-sound"""
    w = re.sub(r"[^a-z'-]", '', word.lower()).strip("'-")
    if not w: return [], 'dict'
    for cand in (w, w.replace("'", ''), re.sub(r"'s$", '', w), re.sub(r"s'$", 's', w)):
        if cand in D: return [re.sub(r'\d', '', p) for p in D[cand][0]], 'dict'
    parts = [x for x in w.split('-') if x]
    if len(parts) > 1:                                 # hyphen compound: each part
        got = [phones(x, D) for x in parts]
        return [p for ph, _ in got for p in ph], ('dict' if all(h == 'dict' for _, h in got) else 'guess')
    for i in range(3, len(w) - 2):                     # watchmaker = watch + maker
        if w[:i] in D and w[i:] in D: return [re.sub(r'\d', '', p) for q in (w[:i], w[i:]) for p in D[q][0]], 'split'
    return guess(w), 'guess'

def timeline(words, D, env=None):
    """phoneme intervals [(t0, t1, shape)] and the words not in CMUdict. With an envelope the phonemes are fitted to it (fit_word)."""
    out, miss = [], []
    for wd, t0, t1 in words:
        ph, how = phones(wd, D)
        if how != 'dict': miss.append((wd, how))
        if not ph: continue
        a, b = int(round(t0 * FPS)), max(int(round(t1 * FPS)), int(round(t0 * FPS)) + 1)
        seg = fit_word(ph, env, a, b) if env is not None and len(env) >= b else None
        if seg:
            out += [(f0 / FPS, f1 / FPS, V.get(p, 'E')) for p, (f0, f1) in zip(ph, seg)]; continue
        wt = [(2.2 if p in VOWELS else 0.7 if p in STOPS else 1.0) for p in ph]; tot = sum(wt); t = t0
        for p, w in zip(ph, wt):
            d = (t1 - t0) * w / tot; out.append((t, t + d, V.get(p, 'E'))); t += d
    return out, miss

def frames(iv, n_frames):
    """one shape per frame: the shape with the most (weighted) overlap with [f + LEAD, f + LEAD + 1) frames; R where nothing is said"""
    lab = []
    for f in range(n_frames):
        a, b = (f + LEAD) / FPS, (f + LEAD + 1) / FPS; vote = {}
        for t0, t1, s in iv:
            o = min(b, t1) - max(a, t0)
            if o > 0: vote[s] = vote.get(s, 0) + o * PRIO.get(s, 1)
        sil = (b - a) - sum(min(b, t1) - max(a, t0) for t0, t1, _ in iv if min(b, t1) > max(a, t0))
        if vote and max(vote.values()) >= max(sil, 0) * 0.5: lab.append(max(vote, key=vote.get))
        else: lab.append('R')
    return lab

def min_hold(lab, n=2):
    """every run of one shape lasts at least n frames: a closure (M F) takes the frame it needs from its neighbour, other short runs are absorbed"""
    runs = []
    for s in lab:
        if runs and runs[-1][0] == s: runs[-1][1] += 1
        else: runs.append([s, 1])
    for _ in range(10 * len(runs) + 10):
        i = next((k for k, r in enumerate(runs) if r[1] < n), None)
        if i is None: break
        s, c = runs[i]
        if s in 'MF' and i + 1 < len(runs) and runs[i + 1][1] > n: runs[i][1] += 1; runs[i + 1][1] -= 1   # take a frame from the next run
        elif i > 0: runs[i - 1][1] += c; del runs[i]                                                          # absorbed by the run before
        elif i + 1 < len(runs): runs[i + 1][1] += c; del runs[i]
        else: break
        k = 1
        while k < len(runs):                                                                                 # merge equal neighbours
            if runs[k][0] == runs[k - 1][0]: runs[k - 1][1] += runs[k][1]; del runs[k]
            else: k += 1
    out = []; f = 0
    for s, c in runs: out.append([f, CODE.index(s)]); f += c
    return out

# ---- audio refinement (optional): loudness envelope per 30 fps frame
LOUD = {p: 1.0 for p in VOWELS}
LOUD.update({p: 0.55 for p in 'M N NG L R W Y'.split()}); LOUD.update({p: 0.3 for p in 'S Z SH ZH F V TH DH HH CH JH'.split()}); LOUD.update({p: 0.2 for p in STOPS})

def envelope(wav):
    import wave, numpy as np
    w = wave.open(wav); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1)
    n = int(len(x) / sr * FPS)
    return np.array([np.sqrt(np.mean(x[max(0, int((f - .5) / FPS * sr)):int((f + 1.5) / FPS * sr)] ** 2)) for f in range(n)])

def phrases(words, gap=0.3):
    g = [[0]]
    for i in range(1, len(words)): (g.append([i]) if words[i][1] - words[i - 1][2] > gap else g[-1].append(i))
    return g

def lag_shift(words, env):
    """shift every phrase of words by the lag (frames) at which its word-activity best matches the envelope; phrases of < 3 words take the median"""
    import numpy as np
    nF = len(env); out = [list(w) for w in words]; G = phrases(words); lags = []
    for gi in G:
        a = max(int(words[gi[0]][1] * FPS) - 10, 0); b = min(int(words[gi[-1]][2] * FPS) + 12, nF); act = np.zeros(nF)
        for i in gi: act[int(words[i][1] * FPS):int(words[i][2] * FPS)] = 1
        best, bl = -9, 0
        for l in range(-6, 13):
            if a + l < 0 or b + l > nF or b - a < 6 or env[a + l:b + l].std() == 0 or act[a:b].std() == 0: continue
            r = np.corrcoef(env[a + l:b + l], act[a:b])[0, 1]
            if r > best: best, bl = r, l
        lags.append(bl if len(gi) >= 3 else None)
    med = int(np.median([l for l in lags if l is not None] or [0]))
    for gi, l in zip(G, lags):
        for i in gi: out[i][1] += (med if l is None else l) / FPS; out[i][2] += (med if l is None else l) / FPS
    return out

def fit_word(ph, env, a, b):
    """split frames [a, b) among the phonemes (monotone, 1+ frame each) so the envelope best follows their loudness; None if the word is too short"""
    import numpy as np
    M, N = b - a, len(ph)
    if M < N or N == 0: return None
    e = env[a:b] / (env[a:b].max() + 1e-9); cs = [np.concatenate([[0], np.cumsum((e - LOUD.get(p, .5)) ** 2)]) for p in ph]
    dp = np.full((N + 1, M + 1), 1e18); bk = np.zeros((N + 1, M + 1), int); dp[0][0] = 0
    for i in range(1, N + 1):
        for j in range(i, M + 1):
            for k in range(i - 1, j):
                c = dp[i - 1][k] + cs[i - 1][j] - cs[i - 1][k]
                if c < dp[i][j]: dp[i][j] = c; bk[i][j] = k
    seg = []; j = M
    for i in range(N, 0, -1): k = bk[i][j]; seg.append((a + k, a + j)); j = k
    return seg[::-1]

def build(words, D, env=None):
    if env is not None: words = lag_shift(words, env)
    iv, miss = timeline(words, D, env)
    n = int(math.ceil(max(t1 for _, t1, _ in iv) * FPS)) + 3
    lab = frames(iv, n)
    if env is not None:                                # a silent run of 2+ frames is rest, whatever the words say
        import numpy as np
        thr = 0.12 * np.percentile(env, 95); i = 0
        while i < min(n, len(env)):
            j = i
            while env[i] < thr and j < len(env) and env[j] < thr: j += 1
            if j - i >= 2: lab[i:j] = ['R'] * (j - i)
            i = max(j, i + 1)
    keys = min_hold(lab)
    return keys, miss, iv

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) not in (2, 3): sys.exit('usage: visemes.py words.json out.json|words.gen.ts [voice.wav] [--report]')
    words = json.load(open(a[0])); D = load_dict()
    keys, miss, _ = build(words, D, envelope(a[2]) if len(a) == 3 else None)
    if a[1].endswith('.ts'):
        line = 'export const GEN_VIS: [number, number][] = ' + json.dumps(keys, separators=(',', ':')) + ';   // visemes.py: [frame, shape] with shape = index in RMAEOFLI\n'
        src = open(a[1]).read() if re.search(r'\S', open(a[1]).read()) else ''
        src = re.sub(r'^export const GEN_VIS\b.*\n?', '', src, flags=re.M)
        open(a[1], 'w').write(src + ('' if src.endswith('\n') or not src else '\n') + line)
    else: json.dump({'keys': keys, 'fallback': [[w, h] for w, h in miss], 'words': len(words)}, open(a[1], 'w'))
    g = [w for w, h in miss if h == 'guess']
    print(f'visemes: {len(words)} words{" (refined with " + a[2].split("/")[-1] + ")" if len(a) == 3 else ""}, {len(keys)} mouth keys, {len(miss)} word(s) not in CMUdict ({len(miss) - len(g)} compound split, {len(g)} letter-to-sound guess)'
          + (': ' + ', '.join(f'{w} ({h})' for w, h in miss) if '--report' in sys.argv and miss else ''))

if __name__ == '__main__': main()
