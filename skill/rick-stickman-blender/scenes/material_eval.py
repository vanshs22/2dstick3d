"""material_eval: render the 18 materials with cavity shading off and on (and per style), measure what the cavity node changes, print the verdict table.
    python3 scenes/material_eval.py --out /tmp/mat_eval [--samples 24]
Measured per kind: mean luminance change on the sphere+cube swatch, change in luminance std (more structure = more readable edges), render time. Verdict rule: cavity earns its place
where std rises >= 6 % with a mean drop <= 8 % (structure without mud); otherwise it is off for that kind."""
import sys, os, json, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import bpy, numpy as np
from PIL import Image
import materials_lib as ml, sbl
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--samples', type=int, default=24); a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
os.makedirs(a.out, exist_ok=True); res = {}
for cav in (False, True):
    sbl.reset(); ml.reset(); p = os.path.join(a.out, f'swatch_cavity_{int(cav)}.png'); t = time.time(); ml.swatch_sheet(p, samples=a.samples, cavity=cav); res[cav] = (p, time.time() - t)
A = np.asarray(Image.open(res[False][0]).convert('L')).astype(float) / 255; B = np.asarray(Image.open(res[True][0]).convert('L')).astype(float) / 255
H, W = A.shape; kinds = list(ml.KINDS); cols = 6; rows = (len(kinds) + cols - 1) // cols; table = []
for i, k in enumerate(kinds):   # the grid is laid out left-right, top-bottom: crop each cell by thirds of the frame (swatches are centred in equal cells)
    cx, cy = i % cols, i // cols; x0, x1 = int(W * cx / cols), int(W * (cx + 1) / cols); y0, y1 = int(H * cy / rows), int(H * (cy + 1) / rows)
    a, b = A[y0:y1, x0:x1], B[y0:y1, x0:x1]; m = a > 0.04
    dm = (b[m].mean() - a[m].mean()) / max(a[m].mean(), 1e-6); ds = (b[m].std() - a[m].std()) / max(a[m].std(), 1e-6)
    table.append(dict(kind=k, d_mean=round(float(dm), 3), d_std=round(float(ds), 3), use_cavity=bool(ds >= 0.06 and dm >= -0.08)))
json.dump(dict(time_off=res[False][1], time_on=res[True][1], kinds=table), open(os.path.join(a.out, 'material_eval.json'), 'w'), indent=1)
print('render time off/on %.1fs / %.1fs' % (res[False][1], res[True][1]))
for r in table: print(f"{r['kind']:14s} d_mean {r['d_mean']:+.3f} d_std {r['d_std']:+.3f}  cavity {'ON' if r['use_cavity'] else 'off'}")
