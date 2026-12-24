"""Speaks the lines of a board (one per line in lines.txt) and says when every word falls. Uses the takes of studio/voice.py.
    python3 voice.py <lines.txt> <out dir> <voice.onnx> [speed]      -> board.wav, words.json = [{t0, sec, text, words: [[word, a, b]]}]"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'rick-stickman-blender', 'studio')); import voice
src, out, model = sys.argv[1:4]; speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.12; pause = float(sys.argv[5]) if len(sys.argv) > 5 else .35; os.makedirs(out, exist_ok=True); L = [l.strip() for l in open(src) if l.strip()]
T = voice.speak(L, out, model, speed); t, R, cmd, f = .1, [], [], []
for i, l in enumerate(L):
    k = voice.key(l, speed); q = T[k]; R.append(dict(t0=round(t, 3), sec=q['sec'], text=l, words=[[w, round(t + a, 3), round(t + b, 3)] for w, (a, b) in zip(q['text'].split(), q['words'])])); cmd += ['-i', os.path.join(out, 'voice', k + '.flac')]; f.append(f'[{i}]adelay={round(t * 1000)}:all=1[a{i}]'); t += q['sec'] + pause
json.dump(R, open(os.path.join(out, 'words.json'), 'w')); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *cmd, '-filter_complex', ';'.join(f) + ';' + ''.join(f'[a{i}]' for i in range(len(L))) + f'amix={len(L)}:normalize=0,apad=pad_dur=0.5', os.path.join(out, 'board.wav')], check=True)
print(round(t + .3, 1), 's,', sum(len(l.split()) for l in L), 'words')
