#!/usr/bin/env python3
"""Camera logic of a video, measured: per shot, how does the camera (or the whole picture) move, and does it move with logic?
  python3 tools/reference/camera_logic.py <video> [--json]
Per frame: global motion between frames (phase correlation of the whole frame: pan x, pan y; log-polar-free zoom via scale search) -> per shot (cuts found from histogram jumps):
  reversals  : sign changes of the dominant axis velocity (a camera that goes left then right then left reverses 2 times); small velocities (< 0.15 percent of width per frame) are ignored
  mono       : share of moving frames that move in the dominant direction
  peak_at    : where in the shot the speed peaks (reference moves peak at 0.3-0.5)
  speed      : mean |motion| in percent of frame width per second
  moving     : share of frames with |motion| above the creep level
Prints a table; --json prints the numbers."""
import json, sys
import cv2, numpy as np

def read(path, step=1, w=160):
    c = cv2.VideoCapture(path); fps = c.get(5) or 30; frames = []
    while True:
        ok, f = c.read()
        if not ok: break
        frames.append(cv2.resize(f, (w, int(w * f.shape[0] / f.shape[1]))))
    return frames, fps

def cuts(frames, thr=0.55):
    h = [cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 8], [0, 180, 0, 256]) for f in frames]
    h = [cv2.normalize(x, x).flatten() for x in h]; c = [0]
    for i in range(1, len(h)):
        if cv2.compareHist(h[i - 1], h[i], cv2.HISTCMP_CORREL) < thr: c.append(i)
    return c + [len(frames)]

def motion(frames):
    g = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32), (3, 3), 0) for f in frames]
    win = cv2.createHanningWindow((g[0].shape[1], g[0].shape[0]), cv2.CV_32F); W = g[0].shape[1]; out = [(0.0, 0.0, 1.0)]
    for i in range(1, len(g)):
        (dx, dy), r = cv2.phaseCorrelate(g[i - 1], g[i], win)
        out.append((100 * dx / W, 100 * dy / W, r))
    return np.array(out)

def analyse(path):
    frames, fps = read(path); cs = cuts(frames); m = motion(frames); shots = []
    for a, b in zip(cs[:-1], cs[1:]):
        if b - a < int(fps * 0.5): continue
        seg = m[a + 1:b]; sp = np.hypot(seg[:, 0], seg[:, 1]); ax = 0 if np.abs(seg[:, 0]).sum() >= np.abs(seg[:, 1]).sum() else 1; v = seg[:, ax]
        mv = np.abs(v) > 0.15; sg = np.sign(v[mv]); rev = int(np.sum(sg[1:] != sg[:-1])) if len(sg) > 1 else 0
        # smooth reversals: ignore flips shorter than 4 frames
        run = np.sign(np.convolve(v, np.ones(5) / 5, 'same')); run = run[np.abs(np.convolve(v, np.ones(5) / 5, 'same')) > 0.12]; rev = int(np.sum(run[1:] != run[:-1])) if len(run) > 1 else 0
        dom = np.sign(v.sum()) or 1; mono = float(np.mean(np.sign(v[mv]) == dom)) if mv.any() else 1.0
        sm = np.convolve(sp, np.ones(5) / 5, 'same'); pk = float(np.argmax(sm) / max(1, len(sm) - 1)) if len(sm) else 0.5
        shots.append({'start_s': round(a / fps, 2), 'len_s': round((b - a) / fps, 2), 'axis': 'x' if ax == 0 else 'y', 'reversals': rev, 'mono': round(mono, 2), 'peak_at': round(pk, 2), 'speed_pct_w_per_s': round(float(sp.mean() * fps), 1), 'moving': round(float(np.mean(sp > 0.15)), 2)})
    return {'file': path, 'fps': fps, 'seconds': round(len(frames) / fps, 1), 'shots': shots}
def summary(r):
    s = r['shots']; n = max(1, len(s)); return {'shots': len(s), 'per10s': round(len(s) / max(r['seconds'], 1) * 10, 1), 'reversals_per_shot': round(sum(x['reversals'] for x in s) / n, 2), 'mono': round(float(np.mean([x['mono'] for x in s])), 2) if s else 1, 'speed': round(float(np.mean([x['speed_pct_w_per_s'] for x in s])), 1) if s else 0, 'moving': round(float(np.mean([x['moving'] for x in s])), 2) if s else 0, 'peak_at': round(float(np.median([x['peak_at'] for x in s])), 2) if s else 0.5}
if __name__ == '__main__':
    r = analyse(sys.argv[1]); sm = summary(r)
    if '--json' in sys.argv: print(json.dumps({**r, 'summary': sm}))
    else:
        print(f"{r['file']}: {r['seconds']} s, {sm}")
        for x in r['shots']: print('  ', x)
