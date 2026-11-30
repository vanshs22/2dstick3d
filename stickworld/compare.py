#!/usr/bin/env python3
"""Side-by-side + numbers: reference frame vs our frame.
usage: python3 compare.py ref.png ours.png out.jpg"""
import cv2, numpy as np, sys

def stats(f):
    s = cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
    lap = cv2.Laplacian(g, cv2.CV_64F)
    edges = cv2.Canny(g, 80, 160)
    dark = (g < 40).mean()
    return dict(lum=g.mean(), contrast=g.std(), sat=hsv[..., 1].mean(),
                warm=(s[..., 2].astype(float) - s[..., 0]).mean(),
                dof=np.r_[lap[:120].ravel(), lap[-120:].ravel()].var() / (lap[200:440, 80:280].var() + 1e-6),
                edges=edges.mean() / 255, dark=dark)

def hist_corr(a, b):
    h = [cv2.normalize(cv2.calcHist([cv2.cvtColor(cv2.resize(x, (180, 320)), cv2.COLOR_BGR2HSV)], [0, 1], None, [18, 8], [0, 180, 0, 256]), None) for x in (a, b)]
    return cv2.compareHist(h[0], h[1], cv2.HISTCMP_CORREL)

ref, ours, out = cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2]), sys.argv[3]
ours = cv2.resize(ours, (ref.shape[1], ref.shape[0]))
a, b = stats(ref), stats(ours)
lines = [f"{k:9s} ref {a[k]:7.2f}  ours {b[k]:7.2f}" for k in a] + [f"hue/sat hist corr {hist_corr(ref, ours):.2f}"]
pad = np.full((ref.shape[0], 330, 3), 245, np.uint8)
for i, l in enumerate(lines): cv2.putText(pad, l, (8, 30 + i * 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 1)
sbs = np.hstack([ref, ours, pad]); sbs = cv2.resize(sbs, (int(sbs.shape[1] * 0.6), int(sbs.shape[0] * 0.6)))
cv2.imwrite(out, sbs, [cv2.IMWRITE_JPEG_QUALITY, 85]); print('\n'.join(lines))
