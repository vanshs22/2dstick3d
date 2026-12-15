# Voice from a RECORDED file (your own voice, ElevenLabs, any TTS) instead of piper. new_video.sh calls it when VOICE_FILE=<audio> is set.
# usage: voice_from_file.py in_audio script.json outdir [lead=0.35]
#   script.json = [[0, "sentence"], ...] as new_video.sh writes it. Writes outdir/voice.wav (48 kHz mono) and outdir/sentences.json
#   [[start_s, text], ...] exactly like make_voice.py, so align_words.py and everything after it run unchanged.
# The recording is never stretched or edited inside: only the silence before the first word is cut to `lead` seconds (the video starts on word 1).
# Sentence starts: whisper runs once over the whole file; the script words are matched to its words in order; a sentence starts at the speech onset
# (first sample above the noise floor) at or just after its first matched word (whisper stretches a word start back into the silence before it).
# Fails (exit 1) when fewer than 85 % of the script words are heard: the file is not this script.
import sys, os, json, re, wave, difflib, subprocess, tempfile, numpy as np
if len(sys.argv) < 4: sys.exit('usage: voice_from_file.py in_audio script.json outdir [lead=0.35]')
SRC, STORY, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; LEAD = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
SR = 48000
os.makedirs(OUT, exist_ok=True)
tmp = os.path.join(OUT, '_ext48.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SRC, '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', tmp], check=True)
w = wave.open(tmp); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close(); os.remove(tmp)
peak = float(np.abs(x).max()) or 1.0
floor = max(0.01, 0.03 * peak)                       # onset threshold: 3 % of the peak, never under 0.01
nz = np.where(np.abs(x) > floor)[0]
if not len(nz): sys.exit('voice_from_file: the file is silent')
x = x[max(0, nz[0] - int(LEAD * SR)):]               # silence before the first word is cut to LEAD seconds (no lead is added if there was less)
if nz[0] < int(LEAD * SR): x = np.concatenate([np.zeros(int((LEAD - nz[0] / SR) * SR), np.float32), x])
x = x[:np.where(np.abs(x) > floor)[0][-1] + int(0.6 * SR)] if len(x) else x   # 0.6 s tail after the last speech, like make_voice.py
x = x / max(1e-9, np.abs(x).max()) * 0.9
S = [s.lstrip('|').strip() for _, s in json.load(open(STORY))]
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
x16 = np.interp(np.arange(0, len(x), SR / 16000), np.arange(len(x)), x).astype(np.float32)
from faster_whisper import WhisperModel
segs, _ = WhisperModel('base.en', device='cpu', compute_type='int8').transcribe(x16, word_timestamps=True, language='en', vad_filter=False)
hyp = [(norm(q.word), q.start, q.end) for s in segs for q in s.words if norm(q.word)]
script = [(i, norm(t)) for i, s in enumerate(S) for t in s.split() if norm(t)]
hit = {}
for blk in difflib.SequenceMatcher(None, [t for _, t in script], [h[0] for h in hyp], autojunk=False).get_matching_blocks():
    for d in range(blk.size): hit[blk.a + d] = hyp[blk.b + d]
if len(hit) < 0.85 * len(script): sys.exit(f'voice_from_file: only {len(hit)} of {len(script)} script words were heard in {SRC}: it is not this script (edit the script to what is said, or re-record)')
PER_CHAR = float(np.median([(h[2] - h[1]) / max(1, len(script[j][1])) for j, h in hit.items()]))   # seconds per letter in this recording
first, last, k = {}, {}, 0
for i, s in enumerate(S):
    n = len([t for t in s.split() if norm(t)])
    for j in range(k, k + n):
        if j in hit: first[i] = (hit[j][1], j - k); break
    for j in range(k + n - 1, k - 1, -1):
        if j in hit:                                             # when this sentence ends: the last heard word's end plus the letters of the unheard words after it
            last[i] = hit[j][2] + sum(len(script[q][1]) + 1 for q in range(j + 1, k + n)) * PER_CHAR; break
    k += n
def onset(t, lo=0.0):                                # speech onset near t: whisper starts a word early (into the silence before it), so look from t - 0.05 (never before `lo`, the end of the sentence before) for the first loud sample
    a = max(0, int(max(t - 0.05, lo) * SR)); seg = np.abs(x[a:a + int(1.0 * SR)]) > floor
    fr = seg[:len(seg) // 480 * 480].reshape(-1, 480).any(1)        # 10 ms frames: True = sound
    q = 0
    if len(fr) and fr[0] and lo > t - 0.05:                         # the window was pushed forward by `lo` and starts inside the tail of the previous word: skip it to the first 60 ms of quiet
        quiet = 0
        for q in range(len(fr)):
            quiet = 0 if fr[q] else quiet + 1
            if quiet >= 6: break
        else: return t
    idx = np.where(seg[q * 480:])[0]
    return (a + q * 480 + idx[0]) / SR if len(idx) else t
sent, prev = [], -1.0
for i, s in enumerate(S):
    if i in first and first[i][1] == 0: t = onset(first[i][0], last.get(i - 1, 0.0))
    elif i in first:                                                                  # the first word was missed: back off by the letters in front of the matched word, at the file's own speed
        miss = ''.join(w for w in [norm(t) for t in S[i].split()][:first[i][1]])
        t = onset(max(prev + 0.05, first[i][0] - (len(miss) + first[i][1]) * PER_CHAR) - 0.1, last.get(i - 1, 0.0))
    else: t = prev + 0.5                                                              # nothing of this sentence was heard: a guess, align_words.py reports it
    t = max(t, prev + 0.05); sent.append([round(t, 3), s]); prev = t
with wave.open(os.path.join(OUT, 'voice.wav'), 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((x * 32767).astype(np.int16).tobytes())
json.dump(sent, open(os.path.join(OUT, 'sentences.json'), 'w'))
print(f'voice_from_file: {len(hit)}/{len(script)} script words heard; {len(sent)} sentences; voice ends {len(x) / SR:.2f} s')
for t, s in sent: print(f'{t:6.2f}  {s}')
