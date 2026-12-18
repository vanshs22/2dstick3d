"""sheet: labelled contact sheet from images. python scenes/sheet.py out.jpg --cols 4 --cell 360 img1.png:label1 img2.png:label2 ... [--title T]"""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont
def font(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
def make(items, out, cols=4, cell=360, title=''):
    ims = [(Image.open(p).convert('RGB'), l) for p, l in items if os.path.exists(p)]
    if not ims: return
    ar = ims[0][0].height / ims[0][0].width; ch = int(cell * ar); rows = (len(ims) + cols - 1) // cols; T = 40 if title else 0; L = 22
    S = Image.new('RGB', (cols * cell + (cols + 1) * 6, rows * (ch + L) + (rows + 1) * 6 + T), (16, 16, 20)); d = ImageDraw.Draw(S)
    if title: d.text((10, 8), title, fill='white', font=font(22))
    for i, (im, l) in enumerate(ims):
        x, y = 6 + (i % cols) * (cell + 6), T + 6 + (i // cols) * (ch + L + 6); S.paste(im.resize((cell, ch)), (x, y + L)); d.text((x + 3, y + 3), l, fill=(255, 214, 90), font=font(14))
    S.save(out, quality=90); print('sheet', out)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('items', nargs='+'); ap.add_argument('--cols', type=int, default=4); ap.add_argument('--cell', type=int, default=360); ap.add_argument('--title', default='')
    a = ap.parse_args(); make([(i.split(':')[0], i.split(':', 1)[1] if ':' in i else os.path.basename(i)) for i in a.items], a.out, a.cols, a.cell, a.title)
