#!/usr/bin/env python3
"""Decode CAMERA MOVES (not shots) of a reference short and align them to the spoken words.
usage: python3 tools/decode_moves.py refs/videos/rick/Ref-1.mp4 refs/transcripts/Ref-1.words.json refs/analysis/Ref-1.json out.json
Per frame: global motion from tracked features (similarity transform): pan x/y, zoom, roll. Speed = |translation| + |zoom| x half-height,
in % of frame width per second, 5-frame median. Frames within 3 of an edit (cut/dissolve from the shot analysis) are ignored.
A MOVE = speed > 10 %/s for >= 0.2 s (gaps <= 3 frames merged). Per move: start/peak/end time, peak position (0..1), integrated
scale change, pan, tilt, roll, dominant kind, nearest word at start / end, and the hold before it."""
import cv2, numpy as np, sys, json
v, wj, aj, out = sys.argv[1:5]
words = json.load(open(wj)); shots = json.load(open(aj))['shots']
cap = cv2.VideoCapture(v); fps = cap.get(5) or 30; W, H = 180, 320
prev = None; ser = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); z = dx = dy = rot = 0.0
    if prev is not None:
        p0 = cv2.goodFeaturesToTrack(prev, 120, 0.01, 6)
        if p0 is not None and len(p0) > 10:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None); m = st.ravel() == 1
            if m.sum() > 8:
                M, _ = cv2.estimateAffinePartial2D(p0[m], p1[m], method=cv2.RANSAC, ransacReprojThreshold=2)
                if M is not None:
                    z = float(np.hypot(M[0, 0], M[1, 0])) - 1; dx = float(M[0, 2]) / W; dy = float(M[1, 2]) / H; rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    ser.append((z, dx, dy, rot)); prev = g
S = np.array(ser); n = len(S)
edit = np.zeros(n, bool)
for s in shots[1:]:
    edit[max(0, s['a'] - 3):s['a'] + 4] = True
speed = (np.hypot(S[:, 1], S[:, 2] * H / W) + np.abs(S[:, 0]) * (H / W) / 2) * 100 * fps   # % of frame width per second
speed = np.array([np.median(speed[max(0, i - 2):i + 3]) for i in range(n)]); speed[edit] = 0
mv = speed > 10; moves = []; i = 0
while i < n:
    if mv[i]:
        j = i
        while j < n and (mv[j] or (j + 3 < n and mv[j + 1:j + 4].any())): j += 1
        if (j - i) / fps >= 0.2: moves.append((i, j))
        i = j
    i += 1
def word_at(t):
    best = min(words, key=lambda w: abs((w[1] + w[2]) / 2 - t)); return best[0], round((best[1] + best[2]) / 2 - t, 2)
res = []; last_end = 0
for a, b in moves:
    sp = speed[a:b]; pk = a + int(np.argmax(sp)); zz = S[a:b, 0].sum(); px = S[a:b, 1].sum(); py = S[a:b, 2].sum()
    kind = 'push' if zz > 0.03 and abs(zz) > abs(px) else 'pull' if zz < -0.03 and abs(zz) > abs(px) else ('pan' if abs(px) >= abs(py) else 'tilt')
    ws, ds = word_at(a / fps); we, de = word_at(b / fps)
    res.append(dict(start=round(a / fps, 2), end=round(b / fps, 2), dur=round((b - a) / fps, 2), peak_pos=round((pk - a) / max(1, b - a), 2), peak_speed=round(float(sp.max()), 0),
                    mean_speed=round(float(sp.mean()), 0), scale=round(float(np.prod(1 + S[a:b, 0])), 2), pan=round(float(px), 2), tilt=round(float(py), 2), roll=round(float(S[a:b, 3].sum()), 1),
                    kind=kind, word_start=ws, word_start_offset=ds, word_end=we, word_end_offset=de, hold_before=round((a - last_end) / fps, 2))); last_end = b
json.dump(dict(name=v, dur=round(n / fps, 2), moves=res), open(out, 'w'), indent=1)
d = np.array([m['dur'] for m in res]); print(f"{v}: {len(res)} moves in {n / fps:.1f} s (one per {n / fps / max(1, len(res)):.1f} s), median length {np.median(d):.2f} s, median hold {np.median([m['hold_before'] for m in res]):.2f} s, push {sum(m['kind'] == 'push' for m in res)} pull {sum(m['kind'] == 'pull' for m in res)} pan {sum(m['kind'] == 'pan' for m in res)} tilt {sum(m['kind'] == 'tilt' for m in res)}, peak pos median {np.median([m['peak_pos'] for m in res]):.2f}")
