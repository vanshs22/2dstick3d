"""voice: the narrator speaks before anything is staged, so shots and words on screen follow the real voice and no line is ever squeezed into a guess.
    python3 studio/voice.py <make_story.py | story.py> --model x.onnx        writes film/<id>/voice/<key>.flac and takes.json; studio.py build reads them, final_check.py mixes the same takes
A take is kept until its text or speed changes: speaking a line twice gives two lengths. Words are found in the sound with faster-whisper when it is installed; without it they are spread by their length.
BRIEF['voice'] = dict(speed=1.08, ...): 1 = as the voice speaks, over 1.2 it sounds rushed."""
import difflib, hashlib, json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from story_intel import spoken, clean
TRIM = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
def key(text, speed): return hashlib.sha1(f'{clean(text)}|{speed}'.encode()).hexdigest()[:12]
def norm(w): return re.sub(r'\W', '', w).lower()


def spread(text, sec):
    """word times by length, scaled to the take"""
    W = clean(text).split(); d = [sum(.55 + .09 * len(norm(x)) for x in spoken(w).split()) + (.5 if w[-1] in ',;:.?!' and i < len(W) - 1 else 0) for i, w in enumerate(W)]; t, o = 0, []
    for w, x in zip(W, d): o.append([round(t * sec / sum(d), 3), round((t + x) * sec / sum(d), 3)]); t += x
    return o


def align(text, heard, sec):
    """heard = [(word, t0, t1)] from the recogniser -> times for the script's own words; what it misheard lies between its neighbours"""
    W = clean(text).split(); own, tok = [], []
    for i, w in enumerate(W): [(own.append(i), tok.append(norm(x))) for x in spoken(w).split()]
    H = [(norm(x), a + (b - a) * j / len(p), a + (b - a) * (j + 1) / len(p)) for w, a, b in heard for p in [spoken(w.strip()).split()] for j, x in enumerate(p)]; got = {}
    for a, b, n in difflib.SequenceMatcher(None, tok, [h[0] for h in H], autojunk=False).get_matching_blocks():
        for k in range(n): got.setdefault(own[a + k], []).append(H[b + k][1:])
    if len(got) < .6 * len(W): return spread(text, sec)
    g = spread(text, sec); fix = [(-1e-6, 0.0)] + [(g[i][0], min(t[0] for t in got[i])) for i in sorted(got)] + [(sec, sec)]; out = []
    for a, _ in g: (x0, y0), (x1, y1) = next((p, q) for p, q in zip(fix, fix[1:]) if p[0] <= a <= q[0]); out.append(y0 + (y1 - y0) * (a - x0) / max(1e-6, x1 - x0))
    out[0] = min(out[0], .05); return [[round(a, 3), round(min(b, max(t[1] for t in got[i]) if i in got else b), 3)] for i, (a, b) in enumerate(zip(out, out[1:] + [sec]))]


def load(film):
    f = os.path.join(film, 'voice', 'takes.json'); return json.load(open(f)) if os.path.exists(f) else {}


def find(takes, text, speed): return takes.get(key(text, speed))


def speak(lines, film, model, speed=1.0):
    d = os.path.join(film, 'voice'); os.makedirs(d, exist_ok=True); T = load(film); keep = {}; ear = None
    for l in lines:
        k = key(l, speed); f = os.path.join(d, k + '.flac')
        if k in T and os.path.exists(f): keep[k] = T[k]; continue
        w = f + '.wav'; r = subprocess.run(['piper', '-m', model, '-f', w, '--sentence-silence', '0.12', '--length-scale', str(round(1 / speed, 3))], input=spoken(clean(l)), capture_output=True, text=True); assert r.returncode == 0, r.stderr[-400:]
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-af', TRIM, '-ac', '1', f], check=True); os.remove(w); sec = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout); how, W = 'spread', spread(l, sec)
        try:
            if ear is None: from faster_whisper import WhisperModel; ear = WhisperModel('base.en', device='cpu', compute_type='int8')
            pcm = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, '<i2').astype('f4') / 32768; W = align(l, [(x.word, x.start, x.end) for s in ear.transcribe(pcm, word_timestamps=True, language='en')[0] for x in s.words], sec); how = 'heard'
        except Exception as e: print('words of this line are spread, not heard:', str(e)[:120])
        keep[k] = dict(text=clean(l), sec=round(sec, 3), words=W, how=how)
    for f in os.listdir(d):
        if f.endswith('.flac') and f[:-5] not in keep: os.remove(os.path.join(d, f))
    json.dump(keep, open(os.path.join(d, 'takes.json'), 'w'), indent=1); return keep


if __name__ == '__main__':
    if sys.argv[1] == '--self-test':
        s = 'In 1854, he cut it.'; a = align(s, [('In', .1, .2), ('1854', .2, 1.4), ('he', 1.5, 1.6), ('cut', 1.6, 1.9), ('it.', 1.9, 2.0)], 2.1); assert len(a) == 5 and a[1][0] == .2 and abs(a[2][0] - 1.5) < .01 and a[3][0] == 1.6, a
        b = align('one two three four', [('one', 0, .3), ('too', .3, .6), ('three', 1.0, 1.4), ('four', 1.4, 2)], 2); assert .3 < b[1][0] < 1.0 and b[2][0] == 1.0, b; assert spread('a b', 2)[-1][1] == 2; print('voice ok'); sys.exit()
    from auto_direct import load as module, out_of
    M = module(os.path.abspath(sys.argv[1])); T = speak(M.SCRIPT, out_of(M, sys.argv[1]), sys.argv[sys.argv.index('--model') + 1], M.BRIEF.get('voice', {}).get('speed', 1.0)); [print(f"{t['sec']:5.2f} s  {t['how']:6} {t['text']}") for t in T.values()]; print('voice', round(sum(t['sec'] for t in T.values()), 1), 's of speech')
