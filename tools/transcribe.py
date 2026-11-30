#!/usr/bin/env python3
"""Word-level transcript. usage: python3 transcribe.py media out_prefix [model]
Writes <out_prefix>.words.json ([[word,start,end],...]) and <out_prefix>.srt (one cue per word)."""
import sys, json
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
model = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else 'base.en', device='cpu', compute_type='int8')
import subprocess, numpy as np
# decode with ffmpeg (faster-whisper's PyAV path breaks on some av versions)
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, _ = model.transcribe(audio, word_timestamps=True, vad_filter=False)
words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
json.dump(words, open(out + '.words.json', 'w'))
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"
with open(out + '.srt', 'w') as f:
    for i, (w, a, b) in enumerate(words, 1):
        f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{w}\n\n")
print(out, len(words), 'words', words[-1][2] if words else 0, 's')
