#!/usr/bin/env python3
"""Quantify what makes a reference feel like a FILM, per video: how much of the frame moves independently of the camera
(characters, props, water, crowds = scene activity), whether camera moves show 3D PARALLAX (a real dolly) or are a flat zoom/pan,
how much fine detail the frame holds, and how often something new appears.
usage: python3 tools/ref_study.py out.json video1.mp4 [video2.mp4 ...]
Per frame pair (180x320): LK features, similarity fit (RANSAC). outlier = feature whose motion the camera model cannot explain
(|residual| > 0.8 px). While the camera is NEARLY STILL (<2 %/s) outliers = scene activity. While it MOVES, outliers = parallax + activity."""
import cv2, numpy as np, sys, json, os
from multiprocessing import Pool
def study(v):
    cap = cv2.VideoCapture(v); fps = cap.get(5) or 30; W, H = 180, 320; prev = None; rows = []
    while True:
        ok, f = cap.read()
        if not ok: break
        s = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
        r = None
        if prev is not None:
            p0 = cv2.goodFeaturesToTrack(prev, 200, 0.01, 5)
            if p0 is not None and len(p0) > 30:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None); m = st.ravel() == 1
                if m.sum() > 25:
                    a, b = p0[m].reshape(-1, 2), p1[m].reshape(-1, 2)
                    M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=0.8)
                    if M is not None:
                        pred = a @ M[:, :2].T + M[:, 2]; res = np.linalg.norm(b - pred, axis=1)
                        z = abs(np.hypot(M[0, 0], M[1, 0]) - 1); sp = (np.hypot(M[0, 2], M[1, 2]) / W + z * 0.8) * fps * 100   # % frame width per s
                        # mean motion magnitude of the outliers (how far independent things move) and where they are (centre vs edge)
                        out = res > 0.8; r = dict(sp=float(sp), out=float(out.mean()), n=int(m.sum()), mag=float(np.mean(res[out])) if out.any() else 0.0,
                                                  big=float(np.mean(np.linalg.norm(b - a, axis=1) > 6)))
        edges = cv2.Canny(g, 80, 160).mean() / 255
        rows.append((r, float(edges), float(cv2.Laplacian(g, cv2.CV_64F)[100:220, 40:140].var()), float(cv2.Laplacian(g, cv2.CV_64F)[-60:].var())))
        prev = g
    R = [x[0] for x in rows if x[0]]; sp = np.array([x['sp'] for x in R]); out = np.array([x['out'] for x in R]); mag = np.array([x['mag'] for x in R]); big = np.array([x['big'] for x in R])
    still, moving = sp < 2, sp > 10
    # frame-to-frame change excluding cuts: median absolute difference of consecutive greys is not used; see out/mag.
    d = dict(video=os.path.basename(v), dur=round(len(rows) / fps, 1), edge_density=round(float(np.mean([x[1] for x in rows])), 4),
             indep_still=round(float(np.median(out[still])), 3) if still.sum() > 10 else None, indep_moving=round(float(np.median(out[moving])), 3) if moving.sum() > 10 else None,
             indep_all=round(float(np.median(out)), 3), indep_mag_px=round(float(np.median(mag[out > 0.05])), 2) if (out > 0.05).sum() else 0,
             still_frac=round(float(still.mean()), 2), moving_frac=round(float(moving.mean()), 2))
    return d
if __name__ == '__main__':
    outp, vids = sys.argv[1], sys.argv[2:]
    with Pool(3) as p: res = p.map(study, vids)
    json.dump(res, open(outp, 'w'), indent=1)
    for d in res: print(d)
