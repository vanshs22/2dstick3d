"""photo_finish: lay the drawn people and story things over the photo room, then check the numbers. One line per shot; exit 1 when a check fails.
    <bpy python> scenes/photo_finish.py <work dir with shot_xxx/{full,matte,mask,l5}.png> <film dir> shot_001 [shot_002 ...]"""
import colorsys, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H, os.path.join(H, '..', 'studio')]
import numpy as np
from PIL import Image
import env_builders as eb

D, film, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
shots = {s['id']: s for s in json.load(open(film + '/shots.json'))['shots']}
load = lambda p: np.asarray(Image.open(p).convert('RGB').resize((540, 960), Image.LANCZOS), float) / 255
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
sat = lambda a: (a.max(-1) - a.min(-1)) / np.maximum(a.max(-1), 1e-3)
hsv = lambda c: colorsys.rgb_to_hsv(*c)
Y = np.array([.2126, .7152, .0722])
bad_any = False
for sid in ids:
    d = f'{D}/{sid}'; full, plate, surf, m = load(d + '/full.png'), load(d + '/l5.png'), load(d + '/mask.png'), load(d + '/matte.png')[..., :1]
    out = plate * (1 - m) + full * m; Image.fromarray((out * 255).round().astype(np.uint8)).save(d + '/final.png')
    room = m[..., 0] < .02; fails, notes = [], []
    R = eb.ROOMS.get(json.load(open(f"{film}/scene_specs/{shots[sid]['location']}.json"))['env']['kind'], {})
    for i, part in enumerate(('wall', 'floor')):
        if part not in R: continue
        want = rgb(R[part][1]); mask = (surf[..., i] > .8) & (surf[..., 1 - i] < .2) & room
        if mask.mean() < .03 or hsv(want)[1] < .08: continue   # not enough of it in the picture, or a grey that has no hue to keep
        got = plate[mask].mean(0); turn = abs((hsv(got)[0] * 360 - hsv(want)[0] * 360 + 180) % 360 - 180)
        (fails if turn > 14 else notes).append(f'{part} hue {turn:.0f} off')
    y = plate @ Y; dark, hot = (y < .03).mean(), (y > .98).mean(); s, s0 = sat(plate)[room].mean(), sat(full)[room].mean()
    (fails if dark > .05 else notes).append(f'black {dark:.0%}'); (fails if hot > .02 else notes).append(f'white {hot:.0%}'); (fails if s < s0 - .03 else notes).append(f'colour {s:.2f} (old {s0:.2f})')
    print(sid, shots[sid]['location'], 'FAIL ' + '; '.join(fails) if fails else 'PASS', '|', '; '.join(notes), flush=True); bad_any |= bool(fails)
sys.exit(bad_any)
