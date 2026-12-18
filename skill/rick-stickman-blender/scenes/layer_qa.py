#!/usr/bin/env python3
"""Layer-ladder QA sheet + report from several ladders rendered by `storyboard.py --ladder`.
usage: layer_qa.py <ladder dir (the layers/ folder)> <out.jpg> <report.json> name=Label [name=Label ...]
One row per shot, one column per layer (Blockout .. Grade). The report holds per-shot per-layer change (mean and share of changed pixels), the layers that did little
(< 1.0 mean change and < 5 % of pixels), and the verdict. Expected-low layers (Sun and Air inside the car) are named, not hidden."""
import sys, os, json
from PIL import Image, ImageDraw
d, out, rep = sys.argv[1:4]; items = [a.split('=', 1) for a in sys.argv[4:]]
LAY = ['Blockout', 'Model', 'Color', 'Texture', 'Sky', 'Sun', 'Air', 'Grade']; T = 150; rows = []; R = {}
for nm, label in items:
    js = json.load(open(os.path.join(d, f'{nm}_layers.json'))); R[nm] = dict(label=label, layers={l['name']: dict(change=l['change_vs_prev'], changed_px=l.get('changed_px'), mean=l['mean']) for l in js['layers']})
    low = [l['name'] for l in js['layers'] if l['change_vs_prev'] is not None and l['change_vs_prev'] < 1.0 and (l.get('changed_px') or 0) < 0.05]
    R[nm]['low_layers'] = low; inside = 'interior' in label; near = not any(k in label for k in ('wide', 'environment'))
    unexp = [n for n in low if not ((inside and n in ('Sun', 'Air')) or (near and n == 'Air'))]
    R[nm]['unexpected_low'] = unexp
    R[nm]['verdict'] = 'all layers contribute' if not low else ('low: ' + ', '.join(low) + (' (expected: ' + ('roof blocks the sun and there is no haze depth inside the car' if inside else 'haze grows with distance, the subject is near') + ')' if not unexp else ' (investigate: ' + ', '.join(unexp) + ')'))
    ims = [Image.open(os.path.join(d, f'{nm}_L{i + 1}_{n}.png')).convert('RGB') for i, n in enumerate(LAY)]
    w, h = ims[0].size; th = int(T * h / w); row = Image.new('RGB', (len(LAY) * T, th + 30), 'white'); dr = ImageDraw.Draw(row)
    for i, im in enumerate(ims):
        row.paste(im.resize((T, th)), (i * T, 0)); c = R[nm]['layers'][LAY[i]]['change']; dr.text((i * T + 3, th + 2), f"{LAY[i]} {'' if c is None else f'd={c:.0f}'}", fill='black')
    dr.text((3, th + 15), label, fill='#444'); rows.append(row)
S = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), 'white'); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); S.save(out, quality=88); json.dump(R, open(rep, 'w'), indent=1); print(out, len(rows), 'shots')
