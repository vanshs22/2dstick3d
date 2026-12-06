# Voice for the 30 s story: piper per sentence, fitted into its window (tempo only), words.json by character share. No speech-to-text.
import json, subprocess, wave, sys, numpy as np, os
OUT = sys.argv[1]; SR = 48000; MODEL = '/tmp/claude-0/voices/en_US-ryan-high.onnx'
S = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'story.json')))
buf = np.zeros(int(30.2 * SR)); words = []
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; return x, w.getframerate()
for i, (t0, txt) in enumerate(S):
    win = (S[i + 1][0] if i + 1 < len(S) else 29.8) - t0 - 0.12
    raw = f'{OUT}/s{i}.wav'; fit = f'{OUT}/s{i}_48.wav'
    subprocess.run(['piper', '-m', MODEL, '-f', raw, '--length-scale', '1.05'], input=txt.encode(), check=True, capture_output=True)
    x, sr = rd(raw); nz = np.where(np.abs(x) > 0.01)[0]; dur = (nz[-1] - nz[0]) / sr
    tempo = min(1.5, max(1.0, dur / win))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', f'atempo={tempo:.4f}', '-ar', str(SR), '-ac', '1', fit], check=True)
    y, _ = rd(fit); nz = np.where(np.abs(y) > 0.01)[0]; a, b = nz[0], nz[-1]; y = y[a:b]
    n0 = int(t0 * SR); buf[n0:n0 + len(y)] += y[:len(buf) - n0]
    d = len(y) / SR; ws = txt.split(' '); tot = sum(len(w) + 1 for w in ws); c = 0
    for w in ws:
        s0 = t0 + d * c / tot; c += len(w) + 1; words.append([w, round(s0, 3), round(t0 + d * c / tot - 0.04, 3)])
    print(i, f'{dur:.2f}s win {win:.2f} tempo {tempo:.2f}', 'OVER' if len(y) / SR > win else '')
buf = buf / max(1e-9, np.abs(buf).max()) * 0.9
with wave.open(f'{OUT}/voice.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())
json.dump(words, open(f'{OUT}/words.json', 'w'))
