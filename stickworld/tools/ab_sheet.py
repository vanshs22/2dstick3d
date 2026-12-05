#!/usr/bin/env python3
"""usage: ab_sheet.py out.jpg labelA dirA prefixA labelB dirB prefixB [cols] -> rows: A frames, B frames (same camera index = same column)"""
import sys, glob, cv2, numpy as np
o, la, da, pa, lb, db, pb = sys.argv[1:8]; W, H = 300, 533
def row(d, p, lab):
    fs = sorted(glob.glob(f'{d}/{p}_*.png')); r = []
    for f in fs:
        x = cv2.resize(cv2.imread(f), (W, H)); cv2.putText(x, f[-8:-4], (4, 18), 0, 0.55, (0, 255, 255), 1); r.append(x)
    r[0] = r[0].copy(); cv2.putText(r[0], lab, (4, H - 8), 0, 0.7, (255, 255, 255), 2); return np.hstack(r)
cv2.imwrite(o, np.vstack([row(da, pa, la), row(db, pb, lb)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
