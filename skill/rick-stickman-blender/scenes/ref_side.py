#!/usr/bin/env python3
"""REF | OURS side-by-side sheets: each of our storyboard frames next to the reference frame it must match, plus a few numbers.
usage: ref_side.py <ours_dir> <refs_dir> <out.jpg> [pairs.json]
  ours_dir : our frames (shot_###.png)
  refs_dir : rea-video output root (<clip>/shots/shot_###_first.jpg), e.g. /tmp/refs3/out
  pairs    : {"shot_001": "car/031", ...}; default = PAIRS below
Numbers per frame: mean saturation, mean value, warm share (hue in red..yellow), detail (mean gradient), sky share (top-third bright and blue).
The aim is REF and OURS within ~15 % on each number and a match by eye on density, palette and depth."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw

PAIRS = {   # our shot -> reference shot that sets its look (picked by size, subject and set)
    'shot_001': 'car/001',   # aerial over a crossing, fields
    'shot_003': 'train/013', # train in an autumn landscape, hills
    'shot_005': 'car/002',   # people beside a car on grass
    'shot_008': 'train/031', # train on a viaduct, dense autumn forest
    'shot_009': 'train/007', # MCU at a window, warm interior light
    'shot_014': 'train/024', # crew through the cab window
    'shot_016': 'train/022', # people by the track, trees, depth
    'shot_024': 'train/004', # wide warm establishing
}

def stats(im):
    a = np.asarray(im.convert('RGB').resize((180, 320))).astype(np.float32) / 255
    hsv = np.asarray(im.convert('RGB').resize((180, 320)).convert('HSV')).astype(np.float32) / 255
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    warm = ((h < 0.17) | (h > 0.95)) & (s > 0.25)
    g = np.abs(np.diff(a.mean(2), axis=0)).mean() + np.abs(np.diff(a.mean(2), axis=1)).mean()
    top = hsv[:107]; sky = ((top[..., 0] > 0.5) & (top[..., 0] < 0.7) & (top[..., 2] > 0.55)).mean() / 3
    return dict(sat=float(s.mean()), val=float(v.mean()), warm=float(warm.mean()), detail=float(g * 10), sky=float(sky))

def main():
    ours, refs, out = sys.argv[1:4]
    pairs = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else PAIRS
    W, H = 360, 640; rows = []; report = {}
    for shot, ref in pairs.items():
        po = os.path.join(ours, shot + '.png'); clip, n = ref.split('/'); pr = os.path.join(refs, clip, 'shots', f'shot_{n}_first.jpg')
        if not (os.path.exists(po) and os.path.exists(pr)): print('skip', shot, ref); continue
        a, b = Image.open(pr).convert('RGB'), Image.open(po).convert('RGB'); sa, sb = stats(a), stats(b)
        report[shot] = dict(ref=ref, REF=sa, OURS=sb)
        tile = Image.new('RGB', (2 * W + 10, H + 60), 'white'); tile.paste(a.resize((W, H)), (0, 0)); tile.paste(b.resize((W, H)), (W + 10, 0))
        d = ImageDraw.Draw(tile); d.text((4, H + 4), f'REF {ref}', fill='black'); d.text((W + 14, H + 4), f'OURS {shot}', fill='black')
        for i, k in enumerate(sa):
            bad = abs(sb[k] - sa[k]) > 0.15 * max(sa[k], 0.05)
            d.text((4 + i * 144, H + 22), f'{k} {sa[k]:.2f}/{sb[k]:.2f}', fill='red' if bad else 'green')
        rows.append(tile)
    if not rows: sys.exit('no pairs found')
    cols = 2; tw, th = rows[0].size; S = Image.new('RGB', (cols * tw, ((len(rows) + cols - 1) // cols) * th), 'white')
    for i, t in enumerate(rows): S.paste(t, ((i % cols) * tw, (i // cols) * th))
    S.save(out, quality=88); json.dump(report, open(os.path.splitext(out)[0] + '.json', 'w'), indent=1)
    print(out, len(rows), 'pairs')

if __name__ == '__main__': main()
