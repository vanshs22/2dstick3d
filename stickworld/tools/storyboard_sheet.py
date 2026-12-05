#!/usr/bin/env python3
"""Storyboard contact sheet: storyboard_sheet.py out.jpg frames_dir prefix scenes/storyX.js [cols]. Captions are read from the PANELS array (cap: '...')."""
import sys, re, glob, textwrap
from PIL import Image, ImageDraw, ImageFont
out, d, pre, js = sys.argv[1:5]; cols = int(sys.argv[5]) if len(sys.argv) > 5 else 4
caps = re.findall(r"cap: '([^']*)'", open(js).read())
fs = sorted(glob.glob(f'{d}/{pre}_*.png')); W, H, CAP = 400, 711, 110
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15); big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except Exception: font = big = ImageFont.load_default()
rows = (len(fs) + cols - 1) // cols; S = Image.new('RGB', (cols * (W + 12) + 12, 70 + rows * (H + CAP + 12) + 12), (24, 24, 28)); g = ImageDraw.Draw(S)
g.text((14, 18), 'STORYBOARD: ' + (re.search(r'STORYBOARD \w: "([^"]*)"', open(js).read()) or [0, ''])[1], fill=(255, 255, 255), font=big)
for k, f in enumerate(fs):
    x, y = 12 + (k % cols) * (W + 12), 70 + (k // cols) * (H + CAP + 12); S.paste(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS), (x, y))
    g.rectangle([x, y + H, x + W, y + H + CAP], fill=(244, 240, 230)); g.text((x + 8, y + H + 6), '\n'.join(textwrap.wrap(caps[k] if k < len(caps) else '', 46)), fill=(30, 30, 30), font=font)
S.save(out, quality=92); print(out, S.size)
