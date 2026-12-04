#!/usr/bin/env python3
"""Finish a film: takes -> dissolves -> picture; synth music + SFX -> mix under the voice -> MP4 + QA.
usage: python3 tools/film.py films/<name>      (reads films/<name>/film.json, frames in out/<name>/)

film.json:
{ "fps": 30, "frames": 300, "voice": "voice.wav", "offset": 0.6,
  "takes": [{"scene": "soup_kitchen", "from": 0, "to": 198}, {"scene": "soup_beach", "from": 192, "to": 299}],
  "music": {"key": "minor", "stop_at_word": "until"},          # the bed cuts dead before the twist line
  "sfx": [{"kind": "whoosh", "word": "soup", "lead": 0.35}, {"kind": "hit", "word": "boats"}, {"kind": "waves", "from": 6.4}] }
Takes overlap: the overlap frames become the cross-dissolve (reference: 3-6 frames at place/time changes).
Levels (measured on reference story shorts): music bed 10-15 dB under the voice (we use -12 dB gated RMS),
SFX peaks <= 0.7x voice peak, master -14 LUFS integrated, true peak <= -1 dBFS. The voice is never edited.
"""
import json, os, subprocess, sys, numpy as np
SR = 48000
D = sys.argv[1].rstrip('/'); NAME = os.path.basename(D); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(D)))   # films/<name> -> stickworld
F = json.load(open(f'{D}/film.json')); FPS = F['fps']; N = F['frames']; DUR = N / FPS
OUT = os.path.join(ROOT, 'out', NAME); os.makedirs(OUT, exist_ok=True)
run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True)

# ---------- picture: each take -> clip, then chained xfades over the overlaps
clips = []
for ti, k in enumerate(F['takes']):   # one clip per TAKE (a scene module can appear in several takes)
    missing = [f for f in range(k['from'], k['to'] + 1) if not os.path.exists(f"{OUT}/{k['scene']}_{f:04d}.png")]
    if missing: sys.exit(f"FAIL take {k['scene']}: {len(missing)} frames missing (first {missing[0]}); render with RESUME=1")
    lst = f"{OUT}/take{ti}_{k['scene']}.txt"
    with open(lst, 'w') as fh: fh.writelines(f"file '{OUT}/{k['scene']}_{f:04d}.png'\nduration {1 / FPS}\n" for f in range(k['from'], k['to'] + 1))
    clip = f"{OUT}/take{ti}_{k['scene']}.mp4"
    run('ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-r', str(FPS), '-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', clip)
    clips.append(clip)
args, fc, prev = [], [], '0:v'
for c in clips: args += ['-i', c]
for i in range(1, len(clips)):
    a, b = F['takes'][i - 1], F['takes'][i]; ov = a['to'] - b['from'] + 1
    tr0 = b.get('transition', 'fade'); assert ov >= (1 if tr0 == 'cut' else 2), f"takes {a['scene']} and {b['scene']} must overlap by >= 2 frames for a dissolve (1 for a cut)"
    tr = 'fade' if b.get('transition') == 'cut' else b.get('transition', 'fade')   # fade (place change) | zoomin (push THROUGH into the next place) | fadewhite (time jump) | smoothleft/smoothright (screen direction)
    assert tr in ('fade', 'cut', 'zoomin', 'fadewhite', 'fadeblack', 'smoothleft', 'smoothright', 'circleopen'), f'unknown transition {tr}'
    fc.append(f"[{prev}][{i}:v]xfade=transition={tr}:duration={ov / FPS:.4f}:offset={b['from'] / FPS:.4f}[v{i}]"); prev = f'v{i}'
pic = f'{OUT}/picture.mp4'
run('ffmpeg', '-y', '-v', 'error', *args, *(['-filter_complex', ';'.join(fc), '-map', f'[{prev}]'] if fc else []), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', pic)

# ---------- captions (the references burn word captions in: 1-3 words at a time, bold white, dark outline, lower third)
if F.get('captions', True):
    W = json.load(open(f"{D}/{os.path.splitext(F['voice'])[0]}.words.json")); groups = []; cur = []
    for w, a0, b0 in W:
        cur.append((w, a0 + F['offset'], b0 + F['offset']))
        if len(cur) >= 3 or w.endswith(('.', ',', '?', '!')) or (cur and len(cur) >= 2 and len(w) > 6): groups.append(cur); cur = []
    if cur: groups.append(cur)
    esc = lambda x: ''.join(ch for ch in x if ch.isalnum() or ch in " '-").replace("'", '\\\\\\\'')
    flt = []
    for i, g in enumerate(groups):
        t0 = g[0][1]; t1 = (groups[i + 1][0][1] if i + 1 < len(groups) else g[-1][2] + 0.4); txt = esc(' '.join(x[0] for x in g)).upper()
        flt.append(f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='{txt}':enable='between(t,{t0:.2f},{t1:.2f})':x=(w-text_w)/2:y=h*0.72:fontsize=h*0.036:fontcolor=white:borderw=7:bordercolor=black@0.9")
    capped = f'{OUT}/picture_cap.mp4'; run('ffmpeg', '-y', '-v', 'error', '-i', pic, '-vf', ','.join(flt), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', capped); pic = capped

# ---------- sound
def load(p):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).copy()
voice = np.zeros(int(DUR * SR), np.float32); v = load(f"{D}/{F['voice']}"); o = int(F['offset'] * SR); voice[o:o + len(v)] = v[:len(voice) - o]
words = [(w.lower().strip('.,!?'), s + F['offset'], e + F['offset']) for w, s, e in json.load(open(f"{D}/{os.path.splitext(F['voice'])[0]}.words.json"))]
at = lambda word: word if isinstance(word, (int, float)) else next(s for w, s, e in words if w == word)   # a word, or seconds
t = np.arange(len(voice)) / SR; rng = np.random.default_rng(7)
def put(buf, i, seg):   # add seg into buf at sample i, clipped to the buffer
    if 0 <= i < len(buf): n = min(len(seg), len(buf) - i); buf[i:i + n] += seg[:n]
def env(a, d, n): e = np.ones(n); a, d = int(a * SR), int(d * SR); e[:a] = np.linspace(0, 1, a); e[-d:] *= np.linspace(1, 0, d); return e
def tone(f, dur, kind='pluck'):
    n = int(dur * SR); x = np.arange(n) / SR
    if kind == 'pluck': return (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 5)
    return (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 1.501 * x) + 0.25 * np.sin(2 * np.pi * f * 2.003 * x)) * env(0.4, 0.6, n)   # pad
# music: light pizzicato + pad, 100 bpm, i-VI-III-VII (minor) or I-V-vi-IV (major); dead stop before the twist line
m = np.zeros_like(voice); bpm = 100; beat = 60 / bpm
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]] if F['music'].get('key') == 'minor' else [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
stop = at(F['music'].get('stop_at') or F['music']['stop_at_word']) - 0.12 if (F['music'].get('stop_at') or F['music'].get('stop_at_word')) else DUR
for bar in range(int(DUR / (4 * beat)) + 1):
    ch = prog[bar % 4]; b0 = bar * 4 * beat
    seg = tone(hz(ch[0] - 12), 4 * beat, 'pad') * 0.5; put(m, int(b0 * SR), seg)
    for k in range(8):   # eighth-note pluck arpeggio
        s0 = b0 + k * beat / 2; put(m, int(s0 * SR), 0.6 * tone(hz(ch[k % 3] + 12 * (k // 4)), 0.4))
for g0, g1 in F['music'].get('gaps', []):   # silence before a reveal: fade out over 0.15 s, back in over 0.4 s
    k = (t >= g0 - 0.15) & (t < g1 + 0.4); env_ = np.clip(np.minimum((t - (g0 - 0.15)) / 0.15, 1), 0, 1) if False else None
    gate = np.where(t < g0, np.clip(1 - (t - (g0 - 0.15)) / 0.15, 0, 1), np.where(t < g1, 0, np.clip((t - g1) / 0.4, 0, 1))); m *= np.where(k, gate, 1)
m[t >= stop] = 0; m[(t > stop - 0.08) & (t < stop)] *= np.linspace(1, 0, ((t > stop - 0.08) & (t < stop)).sum())
fx = np.zeros_like(voice)
for k in F['takes'][1:]:   # every transition gets a soft whoosh that peaks on the blend (sound carries the cut)
    n = int(0.5 * SR); x = rng.standard_normal(n); x = np.convolve(x, np.ones(30) / 30, 'same') - np.convolve(x, np.ones(300) / 300, 'same'); x *= np.sin(np.linspace(0, np.pi, n)) ** 2
    put(fx, int((k['from'] / FPS - 0.25) * SR), 0.35 * x)
for c in F.get('sfx', []):
    if c['kind'] == 'whoosh':   # band-passed noise swell, ends on the word (camera move lands on it)
        e0 = at(c.get('at', c.get('word'))); n = int(0.45 * SR); x = rng.standard_normal(n); x = np.convolve(x, np.ones(24) / 24, 'same') - np.convolve(x, np.ones(240) / 240, 'same')
        x *= np.sin(np.linspace(0, np.pi, n)) ** 2; put(fx, int((e0 - c.get('lead', 0.35)) * SR), 0.5 * x)
    if c['kind'] == 'hit':      # low boom + tick: the payoff sting
        i = int(at(c.get('at', c.get('word'))) * SR); n = int(1.2 * SR); x = np.arange(n) / SR
        s = np.sin(2 * np.pi * (55 + 40 * np.exp(-x * 12)) * x) * np.exp(-x * 3) + 0.3 * rng.standard_normal(n) * np.exp(-x * 60); put(fx, i, s)
    if c['kind'] in ('crack', 'scrape', 'gasp', 'laugh', 'murmur', 'wind', 'tick', 'coin', 'drip', 'boom', 'glitter', 'splash'):
        i0 = int(at(c.get('at', c.get('word'))) * SR); d = c.get('dur', 0.5); n = int(d * SR); x = rng.standard_normal(n); tt = np.arange(n) / SR; k = c['kind']
        hp = lambda y, w: y - np.convolve(y, np.ones(w) / w, 'same'); lp = lambda y, w: np.convolve(y, np.ones(w) / w, 'same')
        if k == 'crack': y = hp(x, 40) * np.exp(-tt * 30) + np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 60) * 0.3
        elif k == 'scrape': y = lp(x, 6) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt)) * np.sin(np.pi * tt / d)
        elif k == 'gasp': y = hp(lp(x, 5), 80) * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2 * 1.5
        elif k == 'laugh': y = sum(lp(rng.standard_normal(n), 8) * (np.sin(2 * np.pi * (4.5 + 0.7 * j) * tt) > 0.3) * 0.5 for j in range(3)) * np.sin(np.pi * tt / d)
        elif k == 'murmur': y = lp(x, 40) * 1.6 * np.minimum(1, tt / 0.5) * np.minimum(1, (d - tt) / 0.5)
        elif k == 'wind': y = lp(x, 80) * 1.4 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt)) * np.minimum(1, tt / 0.8)
        elif k == 'tick': y = np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 140)
        elif k == 'coin': y = (np.sin(2 * np.pi * 2400 * tt) + np.sin(2 * np.pi * 3200 * np.clip(tt - 0.06, 0, None))) * np.exp(-tt * 14)
        elif k == 'drip': y = np.sin(2 * np.pi * (900 - 500 * tt) * tt) * np.exp(-tt * 25)
        elif k == 'boom': y = np.sin(2 * np.pi * (70 + 40 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6) + hp(x, 30) * np.exp(-tt * 40) * 0.3
        elif k == 'glitter': y = sum(np.sin(2 * np.pi * f * np.clip(tt - o, 0, None)) * np.exp(-np.clip(tt - o, 0, None) * 18) * (tt > o) for f, o in [(3500, 0), (4200, 0.07), (5200, 0.13), (3900, 0.22), (4800, 0.3)])
        else: y = hp(x, 20) * np.exp(-tt * 9) * 1.2   # splash
        put(fx, i0, c.get('gain', 0.6) * y)
    if c['kind'] == 'waves':    # slow surf: filtered noise with a 6 s swell
        i = int(c['from'] * SR); n = len(fx) - i; x = rng.standard_normal(n); x = np.convolve(x, np.ones(60) / 60, 'same')
        fx[i:] += 0.35 * x * (0.55 + 0.45 * np.sin(2 * np.pi * np.arange(n) / SR / 6)) * np.minimum(1, np.arange(n) / (0.4 * SR))
gated = lambda x: np.sqrt(np.mean(x[np.abs(x) > 0.02 * np.abs(x).max()] ** 2) + 1e-12)
db = lambda r: 20 * np.log10(r)
m *= 10 ** (-12 / 20) * gated(voice) / gated(m[m != 0])
if fx.any(): fx *= min(1, 0.7 * np.abs(voice).max() / np.abs(fx).max())
mix = voice + m + fx
wav = f'{OUT}/mix.wav'; (mix.astype(np.float32)).tofile(f'{OUT}/mix.f32')
run('ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', f'{OUT}/mix.f32', wav)
# one measured linear gain to -14 LUFS, then a -1 dBFS limiter
lufs = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
mp4 = os.path.join(D, f'{NAME}.mp4')
run('ffmpeg', '-y', '-v', 'error', '-i', pic, '-i', wav, '-map', '0:v', '-map', '1:a', '-af', f'volume={-14 - lufs:.2f}dB,alimiter=limit=0.8:level=false', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', mp4)
# second loudness pass: the limiter and AAC move the level a little; correct once with a measured gain
I0 = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', mp4, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
if abs(I0 + 14) > 0.4:
    tmp = mp4.replace('.mp4', '_tmp.mp4'); run('ffmpeg', '-y', '-v', 'error', '-i', mp4, '-c:v', 'copy', '-af', f'volume={-14 - I0:.2f}dB,alimiter=limit=0.8:level=false', '-c:a', 'aac', '-b:a', '192k', tmp); os.replace(tmp, mp4)
# ---------- QA
d = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4).stdout)
L = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(L.rsplit('I:', 1)[1].split('LUFS')[0]); TP = float(L.rsplit('Peak:', 1)[1].split('dBFS')[0])
fr = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp4, '-vf', 'freezedetect=n=0.001:d=0.4', '-map', '0:v', '-f', 'null', '-'], capture_output=True, text=True).stderr.count('freeze_start')
rep = [f"duration {d:.2f} s (target {DUR:.2f})  {'OK' if abs(d - DUR) < 0.1 else 'FAIL'}",
       f"loudness {I:.1f} LUFS (target -14)  {'OK' if abs(I + 14) < 1 else 'FAIL'};  true peak {TP:.1f} dBFS  {'OK' if TP <= -0.5 else 'FAIL'}",
       f"music vs voice {db(gated(m[m != 0]) / gated(voice)):.1f} dB (target -12);  sfx peak / voice peak {np.abs(fx).max() / np.abs(voice).max():.2f} (<= 0.7)",
       f"frozen spans >= 0.4 s: {fr}  {'OK' if fr == 0 else 'FAIL'}"]
open(f'{OUT}/qa.txt', 'w').write('\n'.join(rep) + '\n'); print('\n'.join(rep)); print(mp4)
