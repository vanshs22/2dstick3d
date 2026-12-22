"""storyboard_sheet: labelled story contact sheet from shot renders (or placeholder cells) with shot id, size, duration, narration line, visual event. Needs Pillow only.
   storyboard_sheet.make(film_dir, images_dir, out_jpg, cols=6, cell=300)"""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont
def _f(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
MOVE = dict(none='locked', push='slow push', tilt='tilt', pan='pan', track='track', crane='crane')
def approval(film_dir, images_dir, out, cols=6, cell=330, note='word timings are estimated from a speaking rate, not from a recorded voice'):
    """the sheet that is signed before any video render: per shot number, start, duration, the words spoken over it, main action, framing and camera"""
    sh = json.load(open(os.path.join(film_dir, 'shots.json')))['shots']; st = json.load(open(os.path.join(film_dir, 'story.json'))); ch = int(cell * 16 / 9); cap = 172; g = 14; T = 92; rows = (len(sh) + cols - 1) // cols
    S = Image.new('RGB', (cols * (cell + g) + g, rows * (ch + cap + g) + g + T), (18, 19, 24)); d = ImageDraw.Draw(S); d.text((g, 12), st['title'], fill='white', font=_f(34)); d.text((g, 58), f"{len(sh)} shots, {sh[-1]['start'] + sh[-1]['duration']:.1f} s. {note}. Storyboard stills, not final render quality.", fill=(190, 192, 205), font=_f(17)); miss = []
    for i, s in enumerate(sh):
        x, y = g + (i % cols) * (cell + g), T + g + (i // cols) * (ch + cap + g); p = next((q for q in (*(os.path.join(images_dir, a, f"shot_{s['id']}.png") for a in ('', s['location'])), os.path.join(images_dir, s['id'] + '.png')) if os.path.exists(q)), None); im = Image.open(p).convert('RGB').resize((cell, ch), Image.LANCZOS) if p else Image.new('RGB', (cell, ch), (60, 30, 30)); p or miss.append(s['id'])
        S.paste(im, (x, y)); yy = y + ch + 6; d.text((x, yy), f"{int(s['id'][5:]):02d}", fill=(255, 208, 84), font=_f(24)); d.text((x + 40, yy + 5), f"{s['start']:05.2f} s   +{s['duration']:.2f} s", fill=(235, 235, 240), font=_f(16)); yy += 30
        d.text((x, yy), f"{s['shot']}, {s['camera']['lens']:.0f} mm, {MOVE.get(s['movement'], s['movement'])}", fill=(140, 190, 255), font=_f(15)); yy += 21
        for ln in textwrap.wrap('"' + s.get('spoken', s['narration']) + '"', int(cell / 8.3))[:2]: d.text((x, yy), ln, fill='white', font=_f(16)); yy += 19
        yy += 3
        for ln in textwrap.wrap(s['visual_event'], int(cell / 7.6))[:4]: d.text((x, yy), ln, fill=(166, 214, 160), font=_f(14)); yy += 17
    S.save(out, quality=92); return out, miss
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
