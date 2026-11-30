#!/usr/bin/env python3
"""Measure one reference short: shots, camera motion, colour, depth of field.
Writes <out>/<name>.json and <out>/<name>_sheet_<n>.jpg (start/mid/end frame per shot).
usage: python3 analyze_ref.py video.mp4 out_dir [subs.srt]
"""
import cv2, numpy as np, sys, json, os, re

v, out = sys.argv[1], sys.argv[2]
srt = sys.argv[3] if len(sys.argv) > 3 else None
name = os.path.splitext(os.path.basename(v))[0]
os.makedirs(out, exist_ok=True)

cap = cv2.VideoCapture(v); fps = cap.get(5) or 30
W, H = 180, 320
small, thumbs = [], []
while True:
    ok, f = cap.read()
    if not ok: break
    s = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    small.append(s)
n = len(small)
gray = [cv2.cvtColor(s, cv2.COLOR_BGR2GRAY) for s in small]
hsv = [cv2.cvtColor(s, cv2.COLOR_BGR2HSV) for s in small]

# --- per-frame metrics
hist = [cv2.normalize(cv2.calcHist([h], [0, 1], None, [16, 8], [0, 180, 0, 256]), None).flatten() for h in hsv]
rows = []
for i in range(n):
    g = gray[i]
    lap = cv2.Laplacian(g, cv2.CV_64F)
    r = dict(lum=float(g.mean()), sat=float(hsv[i][..., 1].mean()),
             warm=float((small[i][..., 2].astype(float) - small[i][..., 0]).mean()),
             sh_c=float(lap[100:220, 40:140].var()), sh_e=float(np.r_[lap[:60].ravel(), lap[-60:].ravel()].var()))
    if i:
        r['hc'] = float(cv2.compareHist(hist[i - 1], hist[i], cv2.HISTCMP_CORREL))
        r['pd'] = float(cv2.absdiff(g, gray[i - 1]).mean())
        # camera: similarity transform from tracked features -> zoom + pan
        p0 = cv2.goodFeaturesToTrack(gray[i - 1], 120, 0.01, 6)
        z = dx = dy = rot = 0.0
        if p0 is not None and len(p0) > 10:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(gray[i - 1], g, p0, None)
            m = st.ravel() == 1
            if m.sum() > 8:
                M, _ = cv2.estimateAffinePartial2D(p0[m], p1[m], method=cv2.RANSAC, ransacReprojThreshold=2)
                if M is not None:
                    sc = float(np.hypot(M[0, 0], M[1, 0]))
                    z, dx, dy, rot = sc - 1, float(M[0, 2]) / W, float(M[1, 2]) / H, float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
        r.update(z=z, dx=dx, dy=dy, rot=rot)
    rows.append(r)

# --- cuts (hist correlation drop or big pixel jump); dissolves = slow hist drift over 6-20 f
cuts, kind = [0], {0: 'start'}
pd = np.array([0.0] + [rows[i]['pd'] for i in range(1, n)])
for i in range(1, n):
    # hard cut = single-frame spike; fast camera moves make a plateau of difference instead
    nb = np.r_[pd[max(1, i - 3):i], pd[i + 1:i + 4]]
    spike = pd[i] > 2.0 * (np.median(nb) if len(nb) else 0) + 2
    if spike and (rows[i]['hc'] < 0.75 or pd[i] > 30) and i - cuts[-1] >= 5:
        cuts.append(i); kind[i] = 'cut'
# dissolves: frames K apart differ a lot while neighbours stay similar; mark the midpoint of each dip
K = 10
far = np.array([1.0] * n)
for i in range(K, n):
    far[i] = cv2.compareHist(hist[i - K], hist[i], cv2.HISTCMP_CORREL)
i = K
while i < n:
    if far[i] < 0.55 and all(abs(i - c) > K + 4 for c in cuts):
        j = i
        while j < n and far[j] < 0.55: j += 1
        m = (i + j) // 2 - K // 2
        if all(abs(m - c) > K for c in cuts): cuts.append(m); kind[m] = 'dissolve'
        i = j
    i += 1
cuts = sorted(cuts) + [n]

subs = []
if srt and os.path.exists(srt):
    txt = open(srt, encoding='utf8', errors='ignore').read()
    for a, b, t in re.findall(r'(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)\n(.*?)(?:\n\n|\Z)', txt, re.S):
        ts = lambda x: sum(float(p) * k for p, k in zip(x.replace(',', '.').split(':'), (3600, 60, 1)))
        subs.append((ts(a), ts(b), ' '.join(t.split())))

def words_at(t0, t1):
    w = [s[2] for s in subs if s[0] < t1 and s[1] > t0]
    return ' / '.join(dict.fromkeys(w))[:160]

def klass(zs, dxs, dys):
    zr = float(np.sum(zs)); px = float(np.sum(dxs)); py = float(np.sum(dys))
    if abs(zr) < 0.03 and abs(px) < 0.05 and abs(py) < 0.05:
        return 'still' if np.mean(np.abs(zs)) < 0.0008 and np.mean(np.abs(dxs)) < 0.001 else 'creep'
    parts = []
    if abs(zr) >= 0.03: parts.append('push' if zr > 0 else 'pull')
    if abs(px) >= 0.05: parts.append('pan' + ('L' if px > 0 else 'R'))  # image moves right = camera pans left
    if abs(py) >= 0.05: parts.append('tilt' + ('U' if py > 0 else 'D'))
    return '+'.join(parts)

shots = []
for a, b in zip(cuts[:-1], cuts[1:]):
    seg = rows[a + 1:b] or [dict(z=0, dx=0, dy=0, rot=0)]
    zs = np.array([r.get('z', 0) for r in seg]); dxs = np.array([r.get('dx', 0) for r in seg]); dys = np.array([r.get('dy', 0) for r in seg])
    rots = np.array([r.get('rot', 0) for r in seg])
    shot = dict(a=a, b=b, t=round(a / fps, 2), dur=round((b - a) / fps, 2), into=kind.get(a, 'cut'), move=klass(zs, dxs, dys),
                zoom_total=round(float(np.sum(zs)), 3), zoom_per_s=round(float(np.mean(zs)) * fps, 3),
                pan_x=round(float(np.sum(dxs)), 3), pan_y=round(float(np.sum(dys)), 3), roll_deg=round(float(np.sum(rots)), 2),
                still_frac=round(float(np.mean((np.abs(zs) < 0.0005) & (np.abs(dxs) < 0.0007) & (np.abs(dys) < 0.0007))), 2),
                lum=round(float(np.mean([r['lum'] for r in rows[a:b]])), 1), sat=round(float(np.mean([r['sat'] for r in rows[a:b]])), 1),
                warm=round(float(np.mean([r['warm'] for r in rows[a:b]])), 1),
                dof=round(float(np.median([r['sh_e'] / (r['sh_c'] + 1e-6) for r in rows[a:b]])), 2),
                words=words_at(a / fps, b / fps))
    # first/second half speed -> does the move decelerate?
    if len(zs) > 6:
        h = len(zs) // 2; shot['zoom_decel'] = round(float(np.mean(np.abs(zs[:h])) / (np.mean(np.abs(zs[h:])) + 1e-6)), 2)
    shots.append(shot)

durs = np.array([s['dur'] for s in shots])
allz = np.array([r.get('z', 0) for r in rows[1:]]); alldx = np.array([r.get('dx', 0) for r in rows[1:]])
moving = (np.abs(allz) > 0.0005) | (np.abs(alldx) > 0.0007)
summary = dict(name=name, frames=n, fps=fps, dur=round(n / fps, 2), shots=len(shots),
               shot_median=round(float(np.median(durs)), 2), shot_max=round(float(durs.max()), 2),
               cuts_per_10s=round(len(shots) / (n / fps) * 10, 2), moving_frac=round(float(moving.mean()), 2),
               push_frac=round(float(np.mean(allz > 0.0005)), 2), pull_frac=round(float(np.mean(allz < -0.0005)), 2),
               dissolves=sum(1 for s in shots if s['into'] == 'dissolve'),
               moves={k: sum(1 for s in shots if s['move'] == k) for k in sorted({s['move'] for s in shots})},
               lum=round(float(np.mean([r['lum'] for r in rows])), 1), sat=round(float(np.mean([r['sat'] for r in rows])), 1))
json.dump(dict(summary=summary, shots=shots), open(f'{out}/{name}.json', 'w'), indent=1)

# --- contact sheets: one row per shot (start/mid/end) + label, 8 shots per page
TW, TH = 135, 240
def lab(img, t):
    cv2.putText(img, t, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 3); cv2.putText(img, t, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
cap = cv2.VideoCapture(v); need = {}
for k, s in enumerate(shots):
    for j, fi in enumerate((s['a'], (s['a'] + s['b']) // 2, max(s['a'], s['b'] - 1))): need.setdefault(fi, []).append((k, j))
fr = {}; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i in need: fr[i] = cv2.resize(f, (TW, TH), interpolation=cv2.INTER_AREA)
    i += 1
PER = 8; pages = []
for p in range(0, len(shots), PER):
    rowsimg = []
    for k in range(p, min(p + PER, len(shots))):
        s = shots[k]; ims = []
        for fi in (s['a'], (s['a'] + s['b']) // 2, max(s['a'], s['b'] - 1)):
            im = fr.get(fi, np.zeros((TH, TW, 3), np.uint8)).copy(); ims.append(im)
        lab(ims[0], f"#{k} {s['t']}s {s['dur']}s {s['into'][:3]}"); lab(ims[1], s['move']); lab(ims[2], f"z{s['zoom_total']:+.2f} dof{s['dof']}")
        info = np.full((TH, 260, 3), 245, np.uint8)
        y = 16
        for line in re.findall('.{1,34}(?:\\s|$)', s['words'] or '-'):
            cv2.putText(info, line.strip(), (4, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (20, 20, 20), 1); y += 15
        rowsimg.append(np.hstack(ims + [info]))
    page = np.vstack(rowsimg); path = f'{out}/{name}_sheet_{p // PER}.jpg'
    cv2.imwrite(path, page, [cv2.IMWRITE_JPEG_QUALITY, 80]); pages.append(path)
print(json.dumps(summary))
