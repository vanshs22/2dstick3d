#!/usr/bin/env python3
"""Dense viewing sheet: python3 sheet_video.py video out.jpg fps [t0 t1] [cols]  -> frames every 1/fps s with timestamps"""
import cv2, sys, numpy as np
v, out, fps = sys.argv[1], sys.argv[2], float(sys.argv[3]); t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0; cap = cv2.VideoCapture(v); vf = cap.get(5) or 30; dur = cap.get(7) / vf
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else dur; cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8; TW, TH = 135, 240
ts = np.arange(t0, t1, 1 / fps); tiles = []
for t in ts:
    cap.set(1, int(t * vf)); ok, f = cap.read()
    if not ok: break
    x = cv2.resize(f, (TW, TH), interpolation=cv2.INTER_AREA); cv2.putText(x, '%.1f' % t, (3, 13), 0, 0.42, (0, 0, 0), 3); cv2.putText(x, '%.1f' % t, (3, 13), 0, 0.42, (0, 255, 255), 1); tiles.append(x)
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
