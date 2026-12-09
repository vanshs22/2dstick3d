#!/usr/bin/env python3
"""tools/sbs.py <video> <stills_dir> <ref_dir> [--out dir]   REALISM_PLAN 7.3: each shot's middle frame beside the closest reference still.

<stills_dir> holds f<frame>.png (tools/review.sh renders them into build/<video>.review). <ref_dir> holds the reference stills
(.jpg/.png, e.g. the ricks-clips-check measure.py output stills/). "Closest" = smallest colour distance of 24x42 thumbnails.
Writes <out>/<shot>.jpg, each picture at its full 1080 px width (2160 wide side by side, never thumbnails), and <out>/index.md.
Default out: src/videos/<video>/review/sbs."""
import os, subprocess, sys
from PIL import Image
a = [x for x in sys.argv[1:] if x != '--out']; out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
v, stills, refs = a[:3]; here = os.path.dirname(os.path.abspath(__file__))
out = out or os.path.join(here, '..', 'src', 'videos', v, 'review', 'sbs'); os.makedirs(out, exist_ok=True)
thumb = lambda im: im.convert('RGB').resize((24, 42)).tobytes()
dist = lambda p, q: sum(abs(x - y) for x, y in zip(p, q))
R = [(os.path.join(refs, f), thumb(Image.open(os.path.join(refs, f)))) for f in sorted(os.listdir(refs)) if f.lower().endswith(('.jpg', '.png'))]
if not R: sys.exit(f'sbs: no reference stills in {refs}')
lines = subprocess.run([sys.executable, os.path.join(here, 'review.py'), 'frames', v], capture_output=True, text=True, check=True).stdout.splitlines()
md = [f'# {v}: shots beside the closest reference still', '']
for ln in lines:
    f, lab = ln.split(' ', 1)
    if ' noun ' in lab: continue   # shot middle frames only
    p = os.path.join(stills, f'f{f}.png')
    if not os.path.exists(p): print(f'sbs: missing still {p}'); continue
    me = Image.open(p).convert('RGB'); t = thumb(me); rp = min(R, key=lambda r: dist(t, r[1]))[0]
    shot = lab.removeprefix('BODY ').split()[0]; ref = Image.open(rp).convert('RGB')
    me, ref = [im.resize((1080, round(im.height * 1080 / im.width))) for im in (me, ref)]
    sheet = Image.new('RGB', (2160, max(me.height, ref.height)), '#111'); sheet.paste(me, (0, 0)); sheet.paste(ref, (1080, 0))
    sheet.save(os.path.join(out, f'{shot}.jpg'), quality=92)
    md.append(f'- {shot}: f{f} | {os.path.basename(rp)} | {lab}\n  ![{shot}]({shot}.jpg)')
open(os.path.join(out, 'index.md'), 'w').write('\n'.join(md) + '\n'); print(f'sbs: {len(md) - 2} pairs -> {out}/index.md')
