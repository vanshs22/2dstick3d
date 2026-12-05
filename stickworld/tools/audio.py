#!/usr/bin/env python3
"""SFX track from measured scene state. usage: audio.py out/<name>.qcx total_seconds out.wav [ambience.mp3]
Events come from what the characters actually do in the QCX rows (action per sampled frame), not from a script:
step = every STEP s while an actor is in a walking action; thud = when a carry/drag/push ends or lift begins; gasp = startle/doubleTake/gasp onset."""
import sys, json, subprocess, numpy as np
S = 'assets/sfx/'; SR = 44100
def load(f, ss=0, t=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', S + f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).copy()
def onsets(x, n=4, win=int(.35 * SR)):   # n loudest separated transients -> single hits
    e = np.abs(x); out = []
    for _ in range(n):
        i = int(np.argmax(e)); 
        if e[i] < 0.05: break
        a = max(0, i - int(.02 * SR)); out.append(x[a:a + win] * np.hanning(win * 2)[win:][:len(x[a:a + win])] if False else x[a:a + win]); e[max(0, i - win):i + win] = 0
    return out
qcx, total, outp = sys.argv[1], float(sys.argv[2]), sys.argv[3]; amb = sys.argv[4] if len(sys.argv) > 4 else None
rows = [json.loads(l) for l in open(qcx) if l.strip()]; seen = {}; [seen.__setitem__(r['f'], r) for r in rows]; rows = [seen[k] for k in sorted(seen)]
fps = 30; mix = np.zeros(int((total + 1) * SR), np.float32); rng = np.random.default_rng(3)
def put(clip, t, g):
    i = int(t * SR)
    if i < 0 or i >= len(mix): return
    c = clip * g; mix[i:i + len(c)] += c[:len(mix) - i]
steps = onsets(load('step_wood.mp3'), 6); thuds = onsets(load('thud.mp3', 0, 2.4), 1, int(.9 * SR)); gasp = load('gasp.mp3')[:int(.7 * SR)]
WALK = ('walk', 'carryWalk', 'dragWalk', 'pushWalk', 'sneak'); ev = []; last = {}; phase = {}; prev = {}
for r in rows:
    t = r['f'] / fps
    for n, a in r['actors'].items():
        act = a['action']; p = prev.get(n)
        if act in WALK:
            dt = t - last.get(n, t); phase[n] = phase.get(n, rng.random() * .5) + dt
            while phase[n] >= .5 / (1.0 if act != 'carryWalk' else 0.85): phase[n] -= .5; ev.append(('step', t - phase[n], n, act))
        if p in ('carryWalk', 'dragWalk', 'pushWalk') and act not in ('carryWalk', 'dragWalk', 'pushWalk'): ev.append(('thud', t, n, act))
        if act and act.startswith('lift') and (p is None or not p.startswith('lift')): ev.append(('thud', t + 0.4, n, act))
        if act in ('startle', 'doubleTake', 'gasp') and p != act: ev.append(('gasp', t, n, act))
        prev[n] = act; last[n] = t
for k, t, n, act in ev:
    if k == 'step': put(steps[int(rng.integers(len(steps)))], t, 0.35 * (0.6 if act == 'sneak' else 1))
    elif k == 'thud': put(thuds[0], t, 0.6)
    else: put(gasp, t, 0.5)
if amb:
    a = load(amb); a = np.tile(a, int(np.ceil(len(mix) / len(a))))[:len(mix)]; f = int(.6 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); mix += a * 0.18
mix = mix / max(1.0, np.abs(mix).max() / 0.9)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', outp], input=mix.tobytes())
json.dump([[k, round(t, 2), n, a] for k, t, n, a in ev], open(outp + '.events.json', 'w'))
print(len(ev), 'events', {k: sum(1 for e in ev if e[0] == k) for k in ('step', 'thud', 'gasp')})
