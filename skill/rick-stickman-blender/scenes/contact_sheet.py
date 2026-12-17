"""Contact sheets for a storyboard: full_film.jpg (one panel per shot: number, start, duration, action) and scene_<id>.jpg (every frame of the scene,
keyframes included). Usage: python3 contact_sheet.py --film <film dir> --sb <storyboard dir> [--cols 6] [--panel 300]"""
import json, os, argparse, textwrap
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument('--film', required=True); ap.add_argument('--sb', required=True); ap.add_argument('--cols', type=int, default=6); ap.add_argument('--panel', type=int, default=300)
a = ap.parse_args(); SP = json.load(open(os.path.join(a.film, 'shots.json'))); LOG = json.load(open(os.path.join(a.sb, 'metadata', 'render_log.json')))
def font(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
F1, F2 = font(max(12, a.panel // 18)), font(max(10, a.panel // 24))
def panel(img_path, head, body):
    pw = a.panel; ph = pw * 16 // 9; cap = int(pw * 0.42); P = Image.new('RGB', (pw, ph + cap), (22, 22, 26))
    if os.path.exists(img_path): P.paste(Image.open(img_path).convert('RGB').resize((pw, ph)), (0, 0))
    d = ImageDraw.Draw(P); d.text((6, ph + 4), head, fill=(255, 214, 90), font=F1)
    for i, ln in enumerate(textwrap.wrap(body, width=int(pw / (F2.size * 0.55)))[:5]): d.text((6, ph + 8 + F1.size + i * (F2.size + 2)), ln, fill=(230, 230, 230), font=F2)
    return P
def grid(panels, title, path):
    c = min(a.cols, len(panels)); r = (len(panels) + c - 1) // c; pw, ph = panels[0].size; T = 44
    S = Image.new('RGB', (c * pw + (c + 1) * 6, r * ph + (r + 1) * 6 + T), (10, 10, 12)); ImageDraw.Draw(S).text((10, 10), title, fill='white', font=font(22))
    for i, p in enumerate(panels): S.paste(p, (6 + (i % c) * (pw + 6), T + 6 + (i // c) * (ph + 6)))
    S.save(path, quality=88); print('sheet', path)
os.makedirs(os.path.join(a.sb, 'contact_sheets'), exist_ok=True)
full = [panel(os.path.join(a.sb, 'frames', s['id'] + '.png'), f"{s['id'][-3:]}  {s['start']:.1f}s  +{s['duration']:.1f}s  {s['size']}", s['visual_objective']) for s in SP['shots']]
grid(full, f"{SP['film']}  full film  {len(SP['shots'])} shots  {SP['total_s']:.0f}s  9:16", os.path.join(a.sb, 'contact_sheets', 'full_film.jpg'))
for scn in dict.fromkeys(s['scene'] for s in SP['shots']):
    ps = []
    for s in [s for s in SP['shots'] if s['scene'] == scn]:
        for r in [r for r in LOG if r['shot'] == s['id']]:
            ps.append(panel(os.path.join(a.sb, r['file']), f"{s['id'][-3:]} {r['key']}  {s['start']:.1f}s", s['narration']))
    if ps: grid(ps, f'{scn}', os.path.join(a.sb, 'contact_sheets', f'scene_{scn}.jpg'))
