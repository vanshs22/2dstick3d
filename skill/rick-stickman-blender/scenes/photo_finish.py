"""photo_finish: lay the drawn people and story things over the photo room, grade the whole picture, check the numbers. One line per shot; exit 1 when a check fails.
    <bpy python> scenes/photo_finish.py <work dir with shot_xxx/{full,matte,l5,mask}.png [front.png]> <film dir> shot_001 [shot_002 ...]
With DIRECTION=<json> a shot's card tints and wraps the people into the room's light and grades the result; the wall colour check is then only reported."""
import colorsys, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools'), H, os.path.join(H, '..', 'studio')]
import numpy as np
from PIL import Image, ImageFilter
import env_builders as eb

D, film, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
shots = {s['id']: s for s in json.load(open(film + '/shots.json'))['shots']}
CARDS = json.load(open(os.environ['DIRECTION'])) if os.environ.get('DIRECTION') else {}
load = lambda p: np.asarray(Image.open(p).convert('RGB').resize((540, 960), Image.LANCZOS), float) / 255
blur = lambda a, r: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float) / 255
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
sat = lambda a: (a.max(-1) - a.min(-1)) / np.maximum(a.max(-1), 1e-3)
hsv = lambda c: colorsys.rgb_to_hsv(*c)
Y = np.array([.2126, .7152, .0722])


def graded(a, g):
    a = np.clip((a - .4) * g.get('contrast', 1) + .4, 0, 1) * np.array(g.get('gain', (1, 1, 1))) + np.array(g.get('lift', (0, 0, 0))) * (1 - a)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; r = np.hypot((xx / a.shape[1] - .5) * 1.25, yy / a.shape[0] - .45)
    return np.clip(a * (1 - g.get('vignette', 0) * np.clip((r - .22) / .45, 0, 1) ** 1.5)[..., None], 0, 1)


bad_any = False
for sid in ids:
    d = f'{D}/{sid}'; full, plate, surf, m = load(d + '/full.png'), load(d + '/l5.png'), load(d + '/mask.png'), load(d + '/matte.png')[..., :1]
    card = CARDS.get(sid, {})
    if os.path.exists(d + '/front.png'): m = m * (1 - load(d + '/front.png')[..., :1])
    people = full
    if card:
        people = full * np.array(card.get('people', (1, 1, 1)))
        wrap = np.clip((1 - blur(np.repeat(m, 3, 2), 7)[..., 0]) * m[..., 0] * 2.2, 0, 1)
        people = people * (1 - wrap[..., None] * .6) + blur(plate, 9) * (wrap[..., None] * .6)   # the room's light bleeds round their edges
    out = plate * (1 - m) + people * m
    if card: out = graded(out, card.get('grade', {}))
    Image.fromarray((out * 255).round().astype(np.uint8)).save(d + '/final.png')
    room = m[..., 0] < .02; fails, notes = [], []
    R = eb.ROOMS.get(json.load(open(f"{film}/scene_specs/{shots[sid]['location']}.json"))['env']['kind'], {})
    for i, part in enumerate(('wall', 'floor')):
        if part not in R: continue
        want = rgb(R[part][1]); mask = (surf[..., i] > .8) & (surf[..., 1 - i] < .2) & room
        if mask.mean() < .03 or hsv(want)[1] < .08: continue   # not enough of it in the picture, or a grey that has no hue to keep
        got = plate[mask].mean(0); turn = abs((hsv(got)[0] * 360 - hsv(want)[0] * 360 + 180) % 360 - 180)
        (fails if turn > 14 and not card else notes).append(f'{part} hue {turn:.0f} off')
    y = out @ Y; dark, hot = (y < .03).mean(), (y > .98).mean(); s, s0 = sat(out)[room].mean(), sat(full)[room].mean()
    (fails if dark > (.12 if card else .05) else notes).append(f'black {dark:.0%}'); (fails if hot > .02 else notes).append(f'white {hot:.0%}'); (fails if s < s0 - .03 else notes).append(f'colour {s:.2f} (old {s0:.2f})')
    print(sid, shots[sid]['location'], 'FAIL ' + '; '.join(fails) if fails else 'PASS', '|', '; '.join(notes), flush=True); bad_any |= bool(fails)
sys.exit(bad_any)
