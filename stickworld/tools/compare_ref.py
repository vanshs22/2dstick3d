#!/usr/bin/env python3
"""Objective look metrics, ref videos vs ours: python3 tools/compare_ref.py out/storyI_lunch.mp4 refs/videos/rick/Ref-*.mp4
Per video (1 frame / 2 s, caption band masked): saturation, luma contrast, detail (mean gradient), highlight share, cut count (frame-diff spikes), motion (mean abs frame diff @5 fps)."""
import sys, subprocess, numpy as np
from PIL import Image
def frames(path, fps):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale=288:512', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 512, 288, 3).astype(np.float32) / 255
def stats(path):
    F = frames(path, 5); m = np.ones((512, 288), bool); m[330:420] = False   # mask the caption band
    sat, con, det, hi = [], [], [], []
    for im in F[::10]:
        mx, mn = im.max(2), im.min(2); sat.append(((mx - mn) / (mx + 1e-4))[m].mean()); y = im @ [0.299, 0.587, 0.114]; con.append(y[m].std())
        g = np.abs(np.diff(y, axis=1))[:-1, :] + np.abs(np.diff(y, axis=0))[:, :-1]; det.append(g[m[:-1, :-1]].mean()); hi.append((y[m] > 0.9).mean())
    d = np.abs(np.diff(F, axis=0)).mean((1, 2, 3)); cuts = int((d > 0.12).sum())
    return dict(sat=np.mean(sat), contrast=np.mean(con), detail=np.mean(det), highlights=np.mean(hi), cuts=cuts, secs=len(F) / 5, motion=d.mean())
print(f"{'video':26} sat   contr detail hilite cuts/min motion")
for p in sys.argv[1:]:
    s = stats(p); print(f"{p.split('/')[-1][:26]:26} {s['sat']:.2f}  {s['contrast']:.2f}  {s['detail']:.3f}  {s['highlights']:.3f}  {s['cuts'] / s['secs'] * 60:5.1f}  {s['motion']:.3f}")
