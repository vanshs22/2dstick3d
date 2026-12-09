#!/usr/bin/env python3
"""Pixel QA of the review stills: what the numeric gates cannot see. Run at the end of tools/review.sh.

  tools/still_qa.py <video> <stills_dir>   writes src/videos/<v>/review/QA.md, prints WARN lines, and records the flags in review.json
                                           (qa_flags = what was found; qa = one reply per non-BLACK flag, to be filled with 'read: ...')
  tools/still_qa.py --table <stills_dir>   metrics for every f*.png (calibration; no files written)

Flags (thresholds in T below; calibrated on the stills of 19_dishwasher, 20_millends, 21_microwave, 22_noon_cannon):
  BLACK      mean luma < 0.04, or > 90 % of the pixels below 8/255 (a black frame passed every gate in 21_microwave s16, 20_millends s10)
  BLOWN      > 40 % of the pixels above 245/255
  FLAT       one colour region (chromaticity quantised to 6 levels per channel, 4-connected) covers > 34 % of the frame: a bare floor, wall or blob
  BLUR_BLOB  tiles with almost no detail (laplacian variance) AND high saturation cover > 35 %: an out-of-focus coloured wedge in the foreground
review.py ok refuses while any BLACK exists and wants a 'read: ...' reply in review.json qa for every other flag.
"""
import glob, json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage

T = dict(black_mean=0.04, black_frac=0.90, blown=0.40, flat=0.34, blob_area=0.20, blob_lapvar=6.0, blob_sat=0.45, tile=12)
W = 180   # analysis width (the stills are 360 px wide or more)

def metrics(path):
    im = Image.open(path).convert('RGB'); im = im.resize((W, round(W * im.height / im.width)), Image.BOX)
    a = np.asarray(im).astype(np.float32); luma = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
    m = {'mean': float(luma.mean() / 255), 'dark': float((luma < 8).mean()), 'blown': float((luma > 245).mean())}
    # FLAT: colours quantised to 6 levels per channel of the CHROMATICITY (rgb / max), so a lit-to-shaded floor stays one colour; near-black is its own class.
    # Plain 8-level RGB split the salmon floor and the orange blob into 3-5 bins (largest region 19-25 % against 46-83 % here).
    mxc = a.max(2, keepdims=True); q = np.minimum((a / np.maximum(mxc, 1) * 6).astype(np.int32), 5); q[mxc[..., 0] < 24] = -1
    key = (q[..., 0] + 1) * 100 + (q[..., 1] + 1) * 10 + (q[..., 2] + 1); best = 0
    for k, c in zip(*np.unique(key, return_counts=True)):
        if c <= best: continue   # a region cannot be bigger than its colour's pixel count
        lab, n = ndimage.label(key == k)
        if n: best = max(best, int(np.bincount(lab.ravel())[1:].max()))
    m['flat'] = best / key.size
    # BLUR_BLOB: tiles with no detail and strong colour
    g = luma; lap = np.abs(g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]); mx, mn = a.max(2), a.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)[1:-1, 1:-1]; t = T['tile']; H, Wd = lap.shape; hit = tot = 0
    for y in range(0, H - t + 1, t):
        for x in range(0, Wd - t + 1, t):
            tot += 1; hit += (lap[y:y + t, x:x + t].var() < T['blob_lapvar'] and sat[y:y + t, x:x + t].mean() > T['blob_sat'] and luma[y:y + t, x:x + t].mean() > 8)
    m['blob'] = hit / max(tot, 1)
    return m

def flags(m):
    f = []
    if m['mean'] < T['black_mean'] or m['dark'] > T['black_frac']: return ['BLACK']   # a black frame is also 'flat'; one flag says it
    if m['blown'] > T['blown']: f.append('BLOWN')
    if m['flat'] > T['flat']: f.append('FLAT')
    if m['blob'] > T['blob_area']: f.append('BLUR_BLOB')
    return f

def detail(fl, m):
    return {'BLACK': f"mean luma {m['mean']:.3f}, {m['dark'] * 100:.0f} % of pixels below 8/255", 'BLOWN': f"{m['blown'] * 100:.0f} % of pixels above 245",
            'FLAT': f"one colour region covers {m['flat'] * 100:.0f} % of the frame", 'BLUR_BLOB': f"{m['blob'] * 100:.0f} % of the frame is soft and saturated"}[fl]

def frame_labels(d):
    """frame -> shot name from <d>/frames.txt (review.sh writes it: 'frame label' lines from review.py frames)"""
    p = os.path.join(d, 'frames.txt'); out = {}
    if os.path.exists(p):
        for l in open(p).read().splitlines():
            t = l.split()
            if len(t) > 1:
                s = t[2] if t[1] == 'BODY' else t[1]; out[int(t[0])] = s
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--table':
        for p in sorted(glob.glob(os.path.join(sys.argv[2], 'f*.png')), key=lambda x: int(re.findall(r'\d+', os.path.basename(x))[0])):
            m = metrics(p); print(f"{os.path.basename(p):12s} mean {m['mean']:.3f} dark {m['dark']:.2f} blown {m['blown']:.2f} flat {m['flat']:.2f} blob {m['blob']:.2f}  {' '.join(flags(m))}")
        sys.exit(0)
    v, d = sys.argv[1], sys.argv[2]; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); rdir = os.path.join(root, 'src', 'videos', v, 'review')
    lab = frame_labels(d); found = {}; lines = []
    for p in sorted(glob.glob(os.path.join(d, 'f*.png')), key=lambda x: int(re.findall(r'\d+', os.path.basename(x))[0])):
        fr = int(re.findall(r'\d+', os.path.basename(p))[0]); m = metrics(p)
        for fl in flags(m):
            shot = lab.get(fr, f'f{fr}'); found.setdefault(f'{shot}:{fl}', []).append(f'f{fr}: {detail(fl, m)}')
            lines.append(f"WARN {shot} f{fr} {fl} {detail(fl, m)}")
    os.makedirs(rdir, exist_ok=True)
    open(os.path.join(rdir, 'QA.md'), 'w').write('# Pixel QA of the review stills (tools/still_qa.py)\n\n' + ('\n'.join('- ' + l for l in lines) if lines else 'No flags.') +
        '\n\nBLACK blocks `review.py ok` until the shot is fixed and review.sh is run again. Every other flag needs a reply in review.json `qa` ("read: what you saw and why it stays").\n')
    print('\n'.join(lines) if lines else 'still_qa: no flags'); print(f'still_qa: {len(lines)} flag(s) -> src/videos/{v}/review/QA.md')
    jp = os.path.join(rdir, 'review.json')
    if os.path.exists(jp):
        rv = json.load(open(jp)); rv['qa_flags'] = found; rv['qa'] = {k: '' for k in found if not k.endswith(':BLACK')}
        json.dump(rv, open(jp, 'w'), indent=1)
