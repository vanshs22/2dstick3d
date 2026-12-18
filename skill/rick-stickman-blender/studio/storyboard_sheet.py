"""storyboard_sheet: labelled story contact sheet from shot renders (or placeholder cells) with shot id, size, duration, narration line, visual event. Needs Pillow only.
   storyboard_sheet.make(film_dir, images_dir, out_jpg, cols=6, cell=300)"""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont
def _f(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
def make(film_dir, images_dir, out, cols=6, cell=300, title=None, prefix='shot_'):
    sh = json.load(open(os.path.join(film_dir, 'shots.json')))['shots']; st = json.load(open(os.path.join(film_dir, 'story.json')))
    ch = int(cell * 16 / 9); cap = 120; rows = (len(sh) + cols - 1) // cols; T = 64
    S = Image.new('RGB', (cols * (cell + 8) + 8, rows * (ch + cap + 8) + 8 + T), (16, 16, 20)); d = ImageDraw.Draw(S)
    d.text((10, 8), title or st['title'], fill='white', font=_f(24)); d.text((10, 38), f"{len(sh)} shots, {st['duration_s']:.0f}s narration, hook: {st['hook']['type']}, structure: {st['structure']['name']}", fill=(200, 200, 210), font=_f(14))
    for i, s in enumerate(sh):
        x, y = 8 + (i % cols) * (cell + 8), T + 8 + (i // cols) * (ch + cap + 8); p = os.path.join(images_dir, f"{prefix}{s['id']}.png")
        if not os.path.exists(p): p = p.replace('.png', '.jpg')
        im = Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (cell, ch), (40, 40, 48))
        if s.get('overlay'): import overlay as _ov; im = _ov.draw(im, s['overlay'])
        im = im.resize((cell, ch)); S.paste(im, (x, y))
        d.rectangle([x, y, x + 118, y + 18], fill=(0, 0, 0)); d.text((x + 3, y + 2), f"{s['id'][5:]} {s['shot']} {s['duration']:.1f}s", fill=(255, 214, 90), font=_f(13))
        yy = y + ch + 3
        for ln in textwrap.wrap('"' + s['narration'] + '"', 44)[:3]: d.text((x + 2, yy), ln, fill=(235, 235, 240), font=_f(12)); yy += 15
        for ln in textwrap.wrap('> ' + s['visual_event'], 46)[:3]: d.text((x + 2, yy), ln, fill=(150, 210, 150), font=_f(11)); yy += 14
    S.save(out, quality=88); return out
