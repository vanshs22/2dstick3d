"""overlay: informational graphics that make a numeric claim checkable at a glance (Pillow, no bpy). The Blender storyboard bakes them into frames; the Remotion kit draws the same spec (shots[].overlay) as a motion graphic.
   draw(im, overlay) -> PIL image.   types: time_compare {a:(value, label, sub), b:(value, label, sub)|None, unit}: two horizontal bars on one scale, so 750 minutes vs 93 minutes is seen, not just heard."""
import os
from PIL import Image, ImageDraw, ImageFont
def _f(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
def draw(im, ov):
    if not ov: return im
    im = im.convert('RGBA'); W, H = im.size; L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if ov['type'] == 'time_compare':
        a, b = ov['a'], ov.get('b'); top = max(a[0], (b or a)[0]); x0, x1 = int(W * 0.07), int(W * 0.93); y0 = int(H * 0.70); bh = max(16, int(H * 0.035)); gap = int(H * 0.012)
        d.rounded_rectangle([x0 - 10, y0 - 12, x1 + 10, y0 + 2 * bh + gap + 34 + (bh if not b else 0) * 0], radius=14, fill=(0, 0, 0, 150))
        for k, (v, label, sub, col) in enumerate([(a[0], a[1], a[2], (214, 120, 60, 255))] + ([(b[0], b[1], b[2], (90, 190, 130, 255))] if b else [])):
            y = y0 + k * (bh + gap + 14); wbar = max(6, int((x1 - x0) * v / top)); d.rounded_rectangle([x0, y + 14, x0 + wbar, y + 14 + bh], radius=6, fill=col)
            d.text((x0, y - 4), f"{label}  {sub}", fill=(255, 255, 255, 255), font=_f(max(11, int(H * 0.022))))
    return Image.alpha_composite(im, L).convert('RGB')
