"""relief: gives a drawn card its form, so light can fall across it. One RGBA picture per card, made from the drawing alone:
    R, G = slope of the surface (0.5 is flat), B = the blurred outline (its shadow on what lies behind), A = how open each point is (creases and edges are darker)
The body swells from its outline; every area closed in by ink lines swells a little more; clothes get hanging folds. Eyes, brows and mouths stay flat."""
import hashlib, io, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
#        swell, folds
FORM = dict(body=(.62, 1.), sec=(.25, .5), hat=(.6, .12), head=(.72, 0), limb=(.95, .1), hand=(.9, 0), foot2=(.8, 0), acc2=(.3, 0))
FLAT = ('eyes', 'brows', 'mouth')


def kind(name): return name.split('_')[1] if name.count('_') > 1 else 'body'


def make(png, k, side=512):
    im = Image.open(io.BytesIO(png)).convert('RGBA'); s = min(1, side / max(im.size)); im = im.resize((max(8, round(im.width * s)), max(8, round(im.height * s))), Image.LANCZOS); p = np.asarray(im).astype(float) / 255; a = p[..., 3]; on = np.pad(a > .5, 1); h, w = a.shape; swell, fold = FORM.get(k, (0, 0)); z = np.zeros((h, w)); ao = np.ones((h, w))
    if swell and on.any():
        d = nd.distance_transform_edt(on)[1:-1, 1:-1]; on = on[1:-1, 1:-1]; R = d.max(); m = on.astype(float); soft = lambda x, q: nd.gaussian_filter(x * m, q) / np.maximum(nd.gaussian_filter(m, q), 1e-3)
        f = np.sqrt(np.clip(1 - (1 - np.clip(d / (.92 * R), 0, 1)) ** 2, 0, 1)); z = soft(f, max(1, .09 * R)) * R * swell; ao = .66 + .34 * np.clip(d / (.22 * R), 0, 1) ** .6
        L = p[..., :3] @ (.2126, .7152, .0722); ink = (L < .15) & on
        if ink.sum() < .45 * on.sum():   # lapels, collars, hair, ears: each closed area is its own cushion
            q = nd.distance_transform_edt(on & ~ink); r = max(3., .055 * R); c = np.clip(q / r, 0, 1); z += soft(np.sqrt(np.clip(1 - (1 - c) ** 2, 0, 1)), 1.2) * r * .42; ao *= .84 + .16 * np.clip(q / (1.6 * r), 0, 1)
        if fold:
            g = np.random.default_rng(int(hashlib.md5(png).hexdigest()[:8], 16)); n = lambda sx, sy: (lambda x: x / x.std())(nd.gaussian_filter(g.normal(size=(h, w)), (sy, sx))); y = np.linspace(0, 1, h)[:, None]
            hang = n(.055 * w, .30 * h) * (.25 + .75 * y ** 1.4); pull = n(.16 * w, .035 * h) * np.exp(-((y - .52) / .16) ** 2)   # cloth hangs in long folds below and creases across at the waist
            v = np.tanh(hang * .8) * 1.1 + pull * .35; z += soft(v, 1.5) * .028 * w * fold; ao *= 1 - .12 * fold * np.clip(-soft(v, 2), 0, 1)
    gy, gx = np.gradient(z); q = np.sqrt(gx ** 2 + gy ** 2 + 1); sh = nd.gaussian_filter(np.pad(a, 0), .035 * max(h, w) / 1.6); o = np.dstack([.5 - gx / q / 2, .5 - gy / q / 2, sh, ao]); b = io.BytesIO(); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype('uint8'), 'RGBA').save(b, 'PNG'); return b.getvalue()


def attach(g, imgs, cache):
    """adds the relief picture to every card material of a glTF, in the normalTexture slot. imgs: bytes of each picture, extended in place"""
    os.makedirs(cache, exist_ok=True); src = open(__file__, 'rb').read(); seen = {}
    for m in g.get('materials', []):
        if not m['name'].startswith('card_') or 'normalTexture' in m: continue
        t = m['pbrMetallicRoughness']['baseColorTexture']['index']; i = g['textures'][t]['source']; k = kind(m['name'])
        if (i, k) not in seen:
            f = os.path.join(cache, hashlib.md5(imgs[i] + k.encode() + src).hexdigest() + '.png')
            if not os.path.exists(f): open(f, 'wb').write(make(imgs[i], k))
            imgs.append(open(f, 'rb').read()); g['images'].append(dict(mimeType='image/png', name='relief_' + m['name'])); g['textures'].append({**g['textures'][t], 'source': len(imgs) - 1}); seen[i, k] = len(g['textures']) - 1
        m['normalTexture'] = dict(index=seen[i, k])


if __name__ == '__main__':   # self-check: a disc must lean away from its centre, stay open inside and flat outside
    im = Image.new('RGBA', (200, 200)); from PIL import ImageDraw; ImageDraw.Draw(im).ellipse((20, 20, 180, 180), fill=(200, 80, 60, 255)); b = io.BytesIO(); im.save(b, 'PNG'); o = np.asarray(Image.open(io.BytesIO(make(b.getvalue(), 'head')))).astype(int)
    assert o[100, 40, 0] < 90 and o[100, 160, 0] > 165 and o[40, 100, 1] < 90 and abs(o[100, 100, 0] - 128) < 6 and o[100, 100, 3] > 250 and o[100, 2, 2] < 90; print('relief ok')
