"""layer_check: the numbers each layer of scenes/photoreal.py has to meet. Colour is judged on the pixels layer 1 shows in that palette colour.
    python3 scenes/layer_check.py <dir with l1.png .. l5.png> <film three.js still> <people matte>     exit 1 when a layer fails"""
import colorsys, sys
import numpy as np
from PIL import Image

PALETTE = dict(wall='#b3c8ae', wood='#a8703f')   # env_builders lab_1928 wall; lab_1928 bench wood
d, old, matte = sys.argv[1:4]
rgb = lambda p, size=None: np.asarray((lambda i: i.resize(size, Image.LANCZOS) if size else i)(Image.open(p).convert('RGB')), float) / 255
L = {n: rgb(f'{d}/l{n}.png') for n in (1, 2, 3, 4, 5)}; size = (L[1].shape[1], L[1].shape[0])
room = rgb(matte, size)[..., 0] < .02; before = rgb(old, size)
sat = lambda a: (a.max(-1) - a.min(-1)) / np.maximum(a.max(-1), 1e-3)
hue = lambda c: colorsys.rgb_to_hsv(*c)[0] * 360
bad = []


def say(ok, text): print('PASS' if ok else 'FAIL', text); ok or bad.append(text)


masks = {}
for name, hx in PALETTE.items():
    want = np.array([int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]); m = np.abs(L[1] - want).max(-1) < .09; masks[name] = m
    say(m.mean() > .02, f'layer 1: {name} {hx} covers {m.mean():.1%} of the picture')
for n in (2, 3, 4, 5):
    for name, m in masks.items():
        a, b = L[1][m].mean(0), L[n][m].mean(0); turn = abs((hue(b) - hue(a) + 180) % 360 - 180)
        say(turn < 14, f'layer {n}: {name} hue {turn:.0f} degrees from its palette colour')
        if n == 2: say(np.abs(a - b).mean() < .08, f'layer 2: {name} brightness and colour {np.abs(a - b).mean():.3f} from layer 1 (limit 0.08)')
for n in (3, 4, 5):
    y = L[n] @ np.array([.2126, .7152, .0722]); dark, hot = (y < .03).mean(), (y > .98).mean(); s, s0 = sat(L[n])[room].mean(), sat(before)[room].mean()
    say(dark < .05, f'layer {n}: crushed black {dark:.1%} (limit 5%)'); say(hot < .02, f'layer {n}: blown white {hot:.1%} (limit 2%)')
    say(s >= s0 - .03, f'layer {n}: room colour strength {s:.2f}, old renderer {s0:.2f}')
sys.exit(bool(bad))
