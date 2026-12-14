# Voice for a story: piper per sentence at its NATURAL tempo, laid end to end with pauses. The picture is timed to this voice,
# never the other way round: no atempo, no stretch, no trimming inside a sentence.
# usage: PIPER_MODEL=<voice.onnx> make_voice.py script.json outdir [lead=0.35] [gap=0.32]   (new_video.sh calls it)
#   story.json: [[t0_ignored, "sentence"], ...]; a sentence that starts with "|" gets a beat pause (0.45 s) before it.
#   writes outdir/voice.wav (48 kHz mono) and outdir/sentences.json [[start_s, text], ...] for align_words.py.
#   start_s is where the sentence's speech really starts in voice.wav (silence trimmed to 5 ms before it), the truth word times are held to.
import json, subprocess, wave, sys, numpy as np, os
story, OUT = sys.argv[1], sys.argv[2]; LEAD = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35; GAP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
LS = os.environ.get('PIPER_LENGTH', '0.86')   # piper's own speaking rate (not a time stretch): ryan-high at 0.86 speaks ~3.5 words/s, the references' 3.5-3.9
BEAT = 0.45   # references: no pause reaches 0.5 s (research P003)
SR = 48000; MODEL = os.environ.get('PIPER_MODEL', '')
if not os.path.exists(MODEL): sys.exit('make_voice: set PIPER_MODEL to the piper voice .onnx (e.g. en_US-ryan-high.onnx); got "' + MODEL + '"')
S = json.load(open(story)); os.makedirs(OUT, exist_ok=True)
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; return x, w.getframerate()
parts, t, sent = [], LEAD, []
for i, (_, txt) in enumerate(S):
    beat = txt.startswith('|'); txt = txt.lstrip('|').strip()
    if i: t += BEAT if beat else GAP
    raw = f'{OUT}/s{i}.wav'; r48 = f'{OUT}/s{i}_48.wav'
    subprocess.run(['piper', '-m', MODEL, '-f', raw, '--length-scale', LS], input=txt.encode(), check=True, capture_output=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-ar', str(SR), '-ac', '1', r48], check=True)   # resample only
    y, _ = rd(r48); nz = np.where(np.abs(y) > 0.01)[0]; y = y[max(0, nz[0] - 240): nz[-1] + 480]   # trim silence at the ends only
    parts.append((t, y)); sent.append([round(t, 3), txt]); t += len(y) / SR
    print(i, f'{t - len(y) / SR:6.2f}-{t:6.2f}s', txt)
buf = np.zeros(int((t + 0.6) * SR))
for t0, y in parts: n0 = int(t0 * SR); buf[n0:n0 + len(y)] += y
buf = buf / max(1e-9, np.abs(buf).max()) * 0.9
with wave.open(f'{OUT}/voice.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())
json.dump(sent, open(f'{OUT}/sentences.json', 'w'))
print(f'voice end {t:.2f}s (file {len(buf) / SR:.2f}s)')
