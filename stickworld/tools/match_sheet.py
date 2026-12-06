#!/usr/bin/env python3
"""Match sheet: one block per skill pack, THEIRS row (rendered frames, or the pack's shot spec text when it ships no render) above OURS row. python3 tools/match_sheet.py out.jpg"""
import sys, textwrap
from PIL import Image, ImageDraw, ImageFont
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
w, h = 200, 356
O = 'out/'; M = O + 'm/'
rows = [
 ('A  Stick3D pack: heist preview (rendered video)', [M+f'heist_ref_{t}.png' for t in ('1.0','4.5','6.5','11.5','20.0')], [O+f'matchA_heist_{n:04d}.png' for n in (0,10,20,30,40)],
  'Framing and shot order match. Theirs has 3D lit sets, glow, depth blur; ours is flatter and the hall has a grey ceiling gap.'),
 ('B  competitor-reference.mp4 (rendered video, the target look)', [M+f'offB_{t}.png' for t in (12,22,41,53)], [O+f'matchB_office_{n:04d}.png' for n in (0,10,20,30)],
  'Closest match: green brick wall, blue carpet, white desks with red fronts, ink outline, caption. Missing: hanging lamp glow, light shafts, posters, thick brush ink.'),
 ('C  gigabyte-blender "No Running" (ships a shot spec only, no render)', None, [O+f'matchC_norunning_{n:04d}.png' for n in (0,10,20,30)],
  'No reference render exists to compare. Shots follow the spec (drone establish, walk, mom low push). Ice-cream truck not built.'),
 ('D  history-bean-shorts "Ice King" (ships a shot list only, no render)', None, [O+f'matchD_ice_{n:04d}.png' for n in (0,10,20)],
  'No reference render exists. Shots 01, 02, 04 of the list. Ship, ice blocks, snow and the crowd laugh are rough.'),
]
spec = {2: ['SPEC (story.json)', 'shot1: drone establishing, pos [-38,-72,24] look [0,-6,2]', 'shot2: leo walk to far_walk, cam full, front-right, track-left', 'shot3: mom crossed arms, medium, low angle, push', 'shot4: truck drives in, wide low push'],
        3: ['SPEC (SHOTS.md)', '01 harbor: crane down through snow onto ship stacked with ice; Tudor points south', '02 harbor: orbit around crowd laughing and pointing', '04 harbor: hero low angle, Tudor taps top hat']}
S = Image.new('RGB', (5 * (w + 10) + 20, 70 + len(rows) * (2 * (h + 26) + 90)), (24, 24, 28)); g = ImageDraw.Draw(S)
g.text((14, 16), 'MATCH: skill-pack results vs ours (same shots, our engine)', fill='white', font=F(26, True))
y = 70
for k, (title, th, ou, note) in enumerate(rows):
    g.text((14, y), title, fill=(255, 220, 120), font=F(18, True)); y += 28
    g.text((14, y), 'THEIRS', fill=(180, 180, 180), font=F(14, True))
    if th:
        for i, f in enumerate(th): S.paste(Image.open(f).convert('RGB').resize((w, h)), (14 + i * (w + 10), y + 20))
    else:
        g.rectangle([14, y + 20, 14 + 5 * (w + 10) - 10, y + 20 + h], fill=(244, 240, 230)); yy = y + 30
        for j, line in enumerate(spec[k]):
            for ln in textwrap.wrap(line, 90): g.text((26, yy), ln, fill=(30, 30, 30), font=F(16, j == 0)); yy += 24
    y += h + 26
    g.text((14, y), 'OURS', fill=(180, 180, 180), font=F(14, True))
    for i, f in enumerate(ou): S.paste(Image.open(f).convert('RGB').resize((w, h)), (14 + i * (w + 10), y + 20))
    y += h + 26
    for j, ln in enumerate(textwrap.wrap('Verdict: ' + note, 120)): g.text((14, y + j * 22), ln, fill=(230, 230, 230), font=F(16))
    y += 64
S.crop((0, 0, S.width, y)).save(sys.argv[1], quality=92); print(sys.argv[1])
