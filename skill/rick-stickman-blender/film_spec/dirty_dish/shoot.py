"""Dirty Dish, the whole film (about 62 s), shot by shot: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir> <words.json of the spoken lines.txt>
Every cut lands .06 s before the word it shows. Each shot's camera move (studio/cine.py) and distance are chosen for what that line needs."""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../studio')); import cine

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
SAID = json.load(open(sys.argv[2])); END = round(SAID[-1]['words'][-1][2] + 1.2, 3)
def when(line, word, end=False): return next(b if end else a for w, a, b in SAID[line - 1]['words'] if w.strip('.,!?\'"').lower() == word)
CAST = dict(doctor=dict(who='man', tall=True, cast=dict(era='1920s', outfit='scientist', body=dict(hairCol='#6e5f50', seed='fleming', hair='slick', skin=.25, nose=.3, glasses=True, bowtie='#7a2a2a'))),
            pryce=dict(who='man', tall=True, cast=dict(era='1920s', outfit='clerk', body=dict(seed='pryce', hair='part', hairCol='#2a1a12', skin=.3, height=1.0, torso=1.0))),
            heatley=dict(who='man', tall=True, cast=dict(era='1920s', outfit='scientist', body=dict(seed='heatley', hair='curly', hairCol='#8a5a2a', skin=.2, glasses=True, bowtie='#2a4a3a', height=.98))),
            police=dict(who='man', tall=True, cast=dict(era='1920s', outfit='worker', body=dict(seed='albert', hair='buzz', hairCol='#4a3020', skin=.35, mustache=True))),
            chain=dict(who='man', tall=True, cast=dict(era='1940s', outfit='scientist', body=dict(seed='chain', hair='slick', hairCol='#17100c', skin=.4, mustache=True, bowtie='#1f2a5a'))),
            brewer=dict(who='man', tall=True, cast=dict(era='1940s', outfit='worker', body=dict(seed='brewer', skin=.55, torso=1.2))))
r = lambda v: [round(float(x), 3) for x in v]


def man(x, y, act='idle', expr='happy', look=None, z=0.0, **o):
    return dict(dict(act=act, expr=expr, t=.3, pos=[x, y, z], face=r(look or (x, y - 3))), **o)


def held(kind, hand='R', size=1 / 1.2, **o): return dict(dict(kind=kind, hand=hand, deg=0, size=size), **o)


def thing(i, kind, at=(0, 0), z=0.0, moves=None, yaw=0, **opts):
    a = dict(id=i, kind=kind, at=list(at), z=z, yaw=yaw, opts=opts)
    if 'physics' in opts: a['physics'] = opts.pop('physics')   # for the export, not for the builder
    if moves: a['moves'] = moves
    return a


TXY, TN = (-.62, 4.68), 12   # the tower of dishes on the bench
TOP = [TXY[0] + .09, TXY[1], round(.92 + TN * .029, 3)]
tower = lambda top=True, moves=None: thing('tower', 'dish_tower', TXY, .92, moves, n=TN, top=top, lean=.09)
door = lambda open_=0.0, moves=None: thing('door', 'lab_door', (1.3, 5.58), 0.0, moves, open=open_, hollow=True)
win = lambda deg=38: thing('window', 'casement', open=deg)
mould = lambda x=.05, y=4.72: thing('mouldplate', 'mould_dish', (x, y), .922)
LAB = lambda *more, top=True, d=1.5, w=38: [tower(top), door(d), win(w), *more]
air = lambda p, k='motes', **o: dict(kind=k, t=0, pos=r(p), **o)
germ = lambda kind, p, size, n: dict(kind=kind, t=0, pos=r(p), power=size, n=n)
hero = lambda p, size, **o: dict(kind='hero', t=0, pos=r(p), power=size, **o)   # one germ exactly there; its middle is half its size up
HANDS = lambda **k: {h: dict(local=list(v)) for h, v in k.items()}
BEAT = lambda at, **k: [at, k]                                   # something that changes on its moment
EASE = lambda at, lasts, how='both', **k: [at, k, lasts, how]    # something that travels

# ---------------------------------------------------------------- takes: one long move each, the camera arrives at a framing on the word
import camera_path
# a take starts on a word (line, word); join says how it leaves: 'glide' same room, 'dive' into a thing, 'through' through floor/glass/light, 'cut' hard cut
AT = [(1, 'a'), (3, 'but'), (4, 'alexander'), (5, 'an'), (6, 'you'), (7, 'but'), (7, 'others'), (8, 'fleming'), (9, 'then'), (10, 'they'), (11, 'so'), (12, 'but')]
CUTS = [0.0] + [round(when(l, w) - .12, 3) for l, w in AT[1:]] + [END]
SHOTS = []
FIT = cine.fit   # FIT(metres that should fill, share of the picture, lens) -> camera distance


def quote(who, line, first, last):
    """the mouth moves for the quoted words only"""
    s = SHOTS[-1]; s.update(speaker=who, talk=[[round(when(line, first) - s['start'], 3), round(when(line, last, True) - s['start'], 3)]], twos=False)


def front(aim, dist, side, lens, left=True, out=.8, near=2.95):
    """a stand of glass near the lens at one edge of the picture, never closer than 2.2 m"""
    d = max(near, .55 * dist); a = math.radians(side); eye = (aim[0] + dist * math.sin(a), aim[1] - dist * math.cos(a)); fwd = (-math.sin(a), math.cos(a)); right = (math.cos(a), math.sin(a)); off = out * d * 12.45 / lens * 9 / 16 * (-1 if left else 1)
    return thing('near', 'near_glass', (round(eye[0] + fwd[0] * d + right[0] * off, 3), round(eye[1] + fwd[1] * d + right[1] * off, 3)))


def view(aim, fill, share=.66, lens=35, side=0, rise=0.0):
    """a framing: what it looks at, how many metres should fill that share of the picture, how far round (degrees) and above"""
    d = FIT(fill, share, lens); a = math.radians(side)
    return dict(loc=r((aim[0] + d * math.sin(a), aim[1] - d * math.cos(a), aim[2] + rise)), tgt=r(aim), lens=lens, focus=round(math.hypot(d, rise), 3))


# small moves of single framings (metres sideways, distance factor), found by trying them against logic.py: they keep a person from being cut at the picture edge while the camera travels
NUDGE = {4: [(0, 1.0), (-.08, 1.16), (.08, 1.0)], 7: [(-.08, 1.0)], 8: [(-.26, 1.18), (-.08, 1.18)],
         9: [(-.08, .92), (.16, 1.18), (-.08, 1.16), (.08, .92)], 10: [(0, 1.0), (.26, 1.0), (.08, 1.08)], 11: [(0, 1.0), (-.08, 1.0)], 12: [(0, 1.0), (.08, 1.0), (.26, 1.16)]}


def nudged(k, dx, far):
    tgt = [k['tgt'][0] + dx, k['tgt'][1], k['tgt'][2]]
    return dict(k, tgt=r(tgt), loc=r([t + (a - b) * far for t, a, b in zip(tgt, k['loc'], k['tgt'])]), focus=round(k['focus'] * far, 3))


def take(place, views, assets=(), subject='doctor', fx=(), sfx=(), mood=None, join='glide', fstop=2.0, **extra):
    """views: [(None | (line, word), framing)] in order; the camera has arrived at each one when its word is said"""
    i = len(SHOTS); t0, dur = CUTS[i], round(CUTS[i + 1] - CUTS[i], 3); chars = {k: extra.pop(k) for k in list(extra) if k in CAST}
    keys = [dict(v, t=0 if at is None else round(max(0, when(*at) - t0), 3)) for at, v in views]
    keys = [nudged(k, *n) for k, n in zip(keys, NUDGE.get(i + 1, []))] + keys[len(NUDGE.get(i + 1, [])):]
    keys[0]['hold'] = round(min(1.0, dur * .35), 3)   # the first picture is seen before the camera leaves it
    for n in range(1, len(keys)): keys[n]['t'] = round(max(keys[n]['t'], keys[n - 1]['t'] + (keys[0]['hold'] + .6 if n == 1 else .5)), 3)
    path = [dict(t=round(n / 30, 4), loc=q[:3], tgt=q[3:6], lens=q[6], focus=q[7], pull=False) for n, q in enumerate(camera_path.table(keys, dur, energy=3))]
    c = dict({k: path[0][k] for k in ('loc', 'tgt', 'lens', 'focus')}, fstop=fstop); extra.setdefault('still', .5); extra.setdefault('closeup', False)
    SHOTS.append(dict(dict(id=f'shot_{i + 1:03d}', start=t0, duration=dur, scene=place, location=place, subject=subject, size='MS', shot='MS', movement='none', template='TAKE', beat_intent='TAKE', camera=c, camera_path=path, legs=camera_path.legs(keys, dur, energy=3), keys=keys, characters=chars, assets=list(assets), state={}, energy=3, settle=False, char_scale=1.2, light_mod=None, twos=True, dark=None, fx=list(fx), sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[], tone='neutral', mood=mood, line=AT[i][0], join=join), **extra))


def F(line, word, early=0.0):
    """the share of the current take at which a word is said (for the take being written)"""
    i = len(SHOTS); return round(min(.99, max(0, (when(line, word) - early - CUTS[i]) / (CUTS[i + 1] - CUTS[i]))), 3)


ADULT = 1.9
TOPV = view((TOP[0] - .02, TOP[1] - .06, TOP[2] + .02), .34, .6, 50, 6, .1)   # the top dish of the tower: the first and the last picture

# 1  the filthy tower, the man walking off with his case, back to the dish and into it
take('lab_1928', [(None, view((-.52, 4.66, 1.18), .62, .7, 40, 8, .05)), ((1, 'bench'), view((.05, 4.45, 1.15), 2.3, .66, 32, -10, .25)), ((2, 'simply'), view((.25, 4.5, 1.15), 2.3, .66, 32, -14, .2)), ((2, 'holiday'), TOPV)],
     LAB(d=1.5), subject='tower', mood='hook_mystery', join='dive', still=.45, closeup=True,
     sfx=[['glass clink', .03, -10], ['footsteps on wood', .45, -16], ['door shuts', .8, -16]],
     fx=[germ('germs2', (-.66, 4.46, .93), .09, 3), germ('stink', (-.53, 4.66, 1.3), .09, 5)],
     doctor=man(.0, 4.15, act='walk', expr='happy', look=(3, 3.9), head3q=True, held=held('suitcase', 'R', 1.1), hands=HANDS(R=(.3, .72)), grip='fist',
                moves=[BEAT(0, pos=[-.1, 4.15, 0.0], hands=HANDS(R=(.3, .72))), EASE(F(2, 'not'), .35, 'line', pos=[.86, 4.55, 0.0])]))
# 2  over the jelly: what lives in those dishes
take('petri_world', [(None, view((.0, 3.4, 1.02), 1.7, .7, 32, 6, .75)), ((3, 'crawling'), view((-.06, 3.0, 1.06), .78, .62, 38, -10, .36)), ((3, 'scratch'), view((-.1, 2.82, 1.08), .46, .62, 45, -16, .2)), ((3, 'deadly'), view((.0, 3.2, 1.08), 1.6, .68, 32, 4, .75))],
     subject='agar', mood='hook_mystery', join='through', tilt=26, sfx=[['wet lick', .02, -14], ['low rumble', .45, -20], ['wet lick', .6, -14]],
     fx=[germ('germs', (-.1, 2.72, .93), .46, 2), germ('germs2', (.14, 2.9, .93), .42, 1), germ('germs', (-.05, 3.55, .93), .34, 6), germ('germs2', (-.45, 3.9, .93), .3, 3), germ('germs', (.45, 4.55, .93), .2, 7), germ('stink', (-.1, 3.7, .93), .42, 5)])
# 3  he lifts one: his face, then what he sees: the mould and the empty ring round it
NEAR3 = front((-.2, 4.1), FIT(1.6, .66, 40), 6, 40, out=.7, near=2.65)
DISH = (-.46, 4.1, 1.5)
take('lab_1928', [(None, view((-.2, 4.1, 1.3), 1.6, .66, 40, 6)), ((4, 'picked'), view((-.22, 4.1, 1.35), 1.45, .66, 40, 8, .08)), ((4, 'stopped'), view((.0, 4.1, 1.55), .75, .66, 50, -6)), ((4, 'fuzzy'), view(DISH, .42, .68, 55, 4)), ((4, 'nothing'), view(DISH, .34, .74, 60, 10)), ((4, 'grow'), view(DISH, .5, .7, 55, -6))],
     LAB(NEAR3), mood='reveal_wonder', join='glide', push_into='mould', fstop=1.8, sfx=[['glass clink', .08, -16], ['reversed swell', .42, -18], ['bright sting', .62, -18]],
     doctor=man(.02, 4.1, expr='neutral', look=(-.4, 2.0), head3q=True, held=held('mould_dish', 'L', 1.8, tip=86), hands=HANDS(L=(-.37, .62)), grip='fist',
                moves=[BEAT(0, hands=HANDS(L=(-.37, .62)), lean=0.0, hd=0.0), EASE(F(4, 'picked', .35), .16, 'both', hands=HANDS(L=(-.5, 1.12))), BEAT(F(4, 'stopped'), expr='surprised'), EASE(F(4, 'fuzzy'), .1, 'toon', hd=.12, lean=.08)]))
# 4  an old colleague, and two words
take('lab_1928', [(None, view((-.16, 4.1, 1.2), 2.0, .62, 35, 4, .1)), ((5, 'leaned'), view((-.1, 3.8, 1.3), 1.55, .64, 40, 6)), ((5, 'muttered'), view((.2, 4.3, 1.48), 1.15, .64, 50, -12)), ((5, "that's"), view((.18, 4.3, 1.5), 1.05, .66, 55, -10))],
     LAB(NEAR3), mood='silence_drop', join='dive', fstop=1.8, sfx=[['footsteps on wood', .03, -20], ['low swell', .55, -20]],
     doctor=man(.3, 4.3, expr='neutral', look=(-.6, 3.0), head3q=True, held=held('mould_dish', 'L', 1.5, tip=86), hands=HANDS(L=(-.4, .9)), grip='fist', moves=[BEAT(0, hands=HANDS(L=(-.4, .9)), hd=0.0), BEAT(F(5, "that's", .25), expr='surprised'), EASE(F(5, "that's", .2), .12, hd=.14)]),
     pryce=man(-.62, 3.6, expr='smirk', look=(.6, 3.3), head3q=True, moves=[BEAT(0, pos=[-.82, 3.55, 0.0], lean=0.0), EASE(.02, .16, 'toon', pos=[-.56, 3.65, 0.0]), EASE(F(5, 'leaned'), .2, lean=.16), BEAT(F(5, 'muttered'), expr='smug'), EASE(F(5, 'muttered'), .12, pos=[-.9, 3.65, 0.0])]))
quote('doctor', 5, "that's", 'funny')
# 5  the wall, and what happens without it
BT = round(when(6, 'burst') - CUTS[len(SHOTS)], 3)
take('petri_world', assets=[thing('cell', 'germ_wall', (.0, 3.1), .9, r=.24, physics=dict(at=round(BT / (CUTS[len(SHOTS) + 1] - CUTS[len(SHOTS)]), 3), out=1.3, up=1.5, spin=14, floor=.9, bounce=.35))],
     views=[(None, view((.0, 3.1, 1.16), 1.0, .62, 35, -12, .38)), ((6, 'wear'), view((.0, 3.1, 1.16), .55, .58, 42, 0, .22)), ((6, 'stops'), view((.0, 3.1, 1.15), .48, .62, 48, 14, .16)), ((6, 'burst'), view((.0, 3.1, 1.17), .72, .58, 38, 8, .24))],
     subject='agar', mood='micro_creepy', join='through', tilt=26, sfx=[['pop', .2, -18], ['pop', .8, -6], ['wet lick', .83, -10]],
     fx=[dict(kind='shock', t=BT, pos=r((0, 3.05, 1.24)), power=1.1)])
# 6  where from: the open window
take('lab_1928', [(None, view((-.2, 4.7, 1.45), 2.8, .66, 32, -16, .1)), ((7, 'come'), view((0.0, 5.1, 1.62), 2.45, .66, 35, -8)), ((7, 'window'), view((-.12, 5.4, 2.05), 1.7, .66, 40, 4, -.1))],
     LAB(mould()), subject='tower', mood='micro_creepy', join='through', sfx=[['sleeve whoosh', .25, -22]],
     fx=[dict(kind='rise', t=0, pos=r((-.5, 5.35, 2.0)), power=.16, col=[.8, 1.1, .6]), air((-.45, 5.0, 1.8), n=50)],
     doctor=man(.22, 4.45, expr='worried', look=(-1.6, 3.0), head3q=True, hands=HANDS(L=(-.4, .8)), grip='point', moves=[BEAT(0, hands=HANDS(L=(-.36, .72)), hd=0.0), EASE(F(7, 'window', .45), .2, 'toon', hands=HANDS(L=(-.5, 1.42)), hd=-.1)]))
# 7  or the floor below: down through the boards
take('cutaway_1928', [(None, view((.0, 4.9, 2.55), 2.0, .7, 30, 4, .1)), ((7, 'mould'), view((-.5, 5.05, .86), 1.25, .7, 35, -8, .25)), ((7, 'below'), view((-.66, 5.02, .83), .7, .7, 45, 6, .25))],
     [], subject='house', mood='micro_creepy', join='through', closeup=True, sfx=[['sleeve whoosh', .05, -18]],
     fx=[dict(kind='rise', t=0, pos=r((-.55, 4.7, .85)), power=1.0, col=[1.0, 2.4, .5]), dict(kind='motes', t=0, pos=r((0, 4.6, 1.3)), n=50)],
     doctor=man(-.62, 5.0, act='idle', expr='worried', z=1.7, look=(.6, 3.0), scale=.62))
# 8  he writes it down; the bottle waits
take('study_1930', [(None, view((-.76, 4.75, 1.08), 1.9, .66, 35, -4, .3)), ((8, 'penicillin'), view((-.9, 4.78, 1.02), 1.5, .68, 40, 8, .35)), ((8, 'nobody'), view((.05, 5.3, 1.66), 1.1, .68, 45, 6)), ((8, 'years'), view((.04, 5.33, 1.74), .62, .7, 55, 12)), ((8, 'dust'), view((.14, 5.34, 1.62), .9, .7, 50, -4))],
     [front((-.76, 4.75), FIT(1.9, .66, 35), -4, 35, left=False, out=1.0, near=2.65)], subject='house', mood='silence_drop', join='through', dark=None, abed=['doctor'],   # he sits on his chair sfx=[['paper page', .03, -14], ['room tone', .5, -22]],
     fx=[dict(kind='motes', t=0, pos=r((.0, 5.0, 1.75)), n=90)],
     doctor=man(-.72, 4.76, act='sit_desk', expr='proud', look=(2.0, 4.6), head3q=True, held=held('pen', 'R', 1.4), grip='fist'))
# 9  war: Oxford, bedpans
take('oxford_1940', [(None, view((-1.4, 5.4, 2.3), 1.6, .66, 32, -14)), ((9, 'team'), view((.06, 4.45, 1.2), 2.75, .64, 32, -6, .12)), ((9, 'anything'), view((.1, 4.5, 1.2), 2.65, .66, 40, 8, .2)), ((9, 'bedpans'), view((.1, 4.8, 1.0), 1.15, .7, 50, -6, .4))],
     [], subject='heatley', mood='chaos_comedy', join='dive', sfx=[['low rumble', .02, -20], ['footsteps on wood', .15, -18], ['metal tick', .55, -16], ['metal tick', .8, -18]],
     heatley=man(-.2, 4.3, act='walk', expr='proud', look=(-3, 3.9), head3q=True, held=held('bedpan', 'R', 1.3), hands=HANDS(R=(.36, .82)), grip='fist', moves=[BEAT(0, pos=[-.2, 4.3, 0.0], hands=HANDS(R=(.36, .82))), EASE(0, .4, 'line', pos=[-.66, 4.3, 0.0])]),
     chain=man(.86, 3.98, expr='worried', look=(-.6, 4.3), head3q=True, hands=HANDS(R=(.34, .9)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.2, .72)), lean=0.0), EASE(.4, .2, 'toon', hands=HANDS(R=(.38, 1.0)), lean=.1)]))
# 10  the policeman
BEDS = ((-.1, 4.45, 0), (1.45, 5.15, 0))
BEDBOX = [dict(tag='bed', box=[x - .9, x + .9, y - .5, y + .5]) for x, y, _ in BEDS]
lying = lambda expr, **o: dict(dict(act='idle', expr=expr, t=.3, pose_mode='lying_in_bed', pos=[-.62, 4.45, .68], face=[-.62, 1.45], view='front', dir=1, scale=1.05, alive=False), **o)
take('ward_1928', [(None, view((-.2, 4.4, 1.2), 3.4, .62, 35, 4, .25)), ((10, 'dying'), view((-.3, 4.45, .95), 1.75, .6, 45, 8, .25)), ((10, 'better'), view((-.4, 4.45, .92), 1.5, .6, 50, -6, .2)), ((10, 'ran'), view((-.1, 4.45, .9), 1.5, .62, 35, 6, .25)), ((10, 'died'), view((-.3, 4.45, .85), 1.9, .6, 35, -6, .75))],
     [front((-.2, 4.4), FIT(3.4, .62, 35), 4, 35, out=1.1, near=5.4), thing('sheet', 'shroud', (-.6, 4.4), .66, [BEAT(0, pull=0.0), EASE(.8, .03, pull=.35), EASE(.84, .03, pull=.7), EASE(.87, .05, pull=1.0)], pull=0.0)], subject='police', abed=['police'], furniture=BEDBOX, mood='reveal_wonder', join='cut', covered=True, still=.3,
     sfx=[['soft thud', .05, -22], ['bright sting', .4, -20], ['soft thud', .9, -16]], fx=[air((.36, 3.1, 1.3), 'beam', power=.3), air((.36, 3.0, 1.45), n=40)],
     police=lying('tired', moves=[BEAT(0, pos=[-.62, 4.45, .68]), BEAT(F(10, 'within'), expr='happy'), EASE(F(10, 'within'), .08, pos=[-.62, 4.45, .76]), BEAT(F(10, 'ran'), expr='tired'), BEAT(F(10, 'died'), expr='dead'), EASE(.8, .06, pos=[-.62, 4.45, .3])]),
     heatley=man(.15, 3.72, expr='worried', look=(-.9, 3.4), head3q=True, held=held('juice', 'L', 1.2), hands=HANDS(L=(.46, .84)), grip='fist', moves=[BEAT(0, hands=HANDS(L=(.3, .76)), lean=0.0, hd=0.0), EASE(F(10, 'gave'), .12, 'toon', hands=HANDS(L=(.46, .86))), EASE(F(10, 'within'), .1, lean=.2), EASE(F(10, 'ran'), .1, hd=.16, hands=HANDS(L=(.14, .6))), BEAT(F(10, 'ran'), expr='sad')]))
# 11  brewed by the tank
take('works_1943', [(None, view((-.1, 5.0, 1.45), 2.7, .66, 32, 6, .2)), ((11, 'giant'), view((-.05, 5.2, 1.6), 3.4, .66, 28, -8, .5)), ((11, 'saved'), view((1.2, 4.0, .9), 1.5, .66, 35, 4, .55)), ((11, 'millions'), view((1.15, 3.95, .7), .45, .72, 55, 0, .6))],
     [front((-.1, 5.0), FIT(2.7, .66, 32), 6, 32, left=False, out=.8, near=3.0)], subject='tank', mood='reveal_wonder', join='through', sfx=[['low rumble', 0, -18], ['metal ring', .25, -18], ['glass clink', .85, -16]],
     fx=[air((-1.6, 4.6, 2.6), 'steam', power=.8), air((1.6, 4.6, 2.6), 'steam', power=.8), air((0, 4.0, 2.0), n=60)],
     brewer=man(-.62, 4.35, expr='proud', look=(.4, 4.9), head3q=True, hands=HANDS(R=(.42, 1.0)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.24, .7))), EASE(.25, .2, 'toon', hands=HANDS(R=(.42, 1.02)))]))
# 12  one warning, and tonight: onto the tower, as the film began
take('lab_1928', [(None, view((.3, 4.2, 1.42), 1.0, .64, 50, -14)), ((12, 'little'), view((.34, 4.2, 1.42), 1.15, .66, 55, -8)), ((12, 'tonight'), view((-.2, 4.8, 1.5), 2.5, .66, 32, 12, .3)), ((12, 'learning'), TOPV)],
     LAB(), subject='tower', mood='hook_mystery', join='cut', closeup=True, dark=0.0, dim=.8, still=.3, sfx=[['low swell', .35, -16], ['wet lick', .9, -10]],
     doctor=man(.3, 4.2, expr='worried', look=(.3, 1.0), head3q=True, hands=HANDS(L=(-.26, 1.2)), grip='point', moves=[BEAT(0, hands=HANDS(L=(-.22, .72)), lean=0.0), EASE(.03, .1, 'toon', hands=HANDS(L=(-.28, 1.5))), EASE(F(12, 'little'), .12, lean=.09)]),
     fx=[dict(hero((-.53, 4.6, TOP[2] + .02), .17), t=round(max(0, when(12, 'learning') - CUTS[len(SHOTS)] - .1), 3)), germ('stink', (-.53, 4.66, 1.32), .09, 3), air((-.5, 4.4, 1.7), 'beam', power=.45, col=[.55, .75, 1.6])])
assert len(SHOTS) == len(AT), (len(SHOTS), len(AT))

sys.path.insert(0, HERE)
places = dict(lab_1928=dict(theme='warm_afternoon_int', subjects=dict(tower=[[-.75, 4.6, .92], [-.45, 4.8, 1.4]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]], pryce=[[-.8, 3.4, 0.0], [.4, 4.4, 1.86]])),
              petri_world=dict(theme='warm_afternoon_int', subjects=dict(agar=[[-1.0, 2.6, .9], [1.1, 5.0, 1.3]])),
              cutaway_1928=dict(theme='warm_interior', subjects=dict(house=[[-1.4, 4.5, 0.0], [1.4, 5.5, 3.2]], doctor=[[-1.0, 4.9, 1.7], [-.2, 5.1, 2.9]])),
              oxford_1940=dict(theme='warm_interior', subjects=dict(heatley=[[-.8, 4.0, 0.0], [.3, 4.5, 1.86]])),
              ward_1928=dict(theme='ward_night', subjects=dict(police=[[-.9, 4.3, .65], [-.4, 4.6, 1.0]], heatley=[[-.5, 4.8, 0.0], [.3, 5.2, 1.86]])),
              works_1943=dict(theme='factory_daylight', subjects=dict(tank=[[-2.3, 4.6, 0.0], [2.3, 5.8, 2.6]])),
              study_1930=dict(theme='warm_interior', subjects=dict(house=[[-1.0, 4.4, 0.8], [1.0, 5.5, 2.2]], doctor=[[-1.0, 4.2, 0.0], [-.3, 4.8, 1.6]])))
for name, p in places.items():
    mine = [s for s in SHOTS if s['location'] == name]
    spec = dict(id=name, template='env', seed=7, res=[540, 960], samples=24, assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind=name, opts={}), clear_view=False, **p,
                shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=s['camera']['fstop'], focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in mine])
    json.dump(spec, open(f'{W}/scene_specs/{name}.json', 'w'), indent=1)
json.dump(dict(shots=SHOTS, total_s=END, storyboard=True), open(W + '/shots.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1); json.dump(SAID, open(W + '/words.json', 'w'))
# ---- sound: studio/sound_mix.py places every event and the tunes and lowers them under the voice. A tune changes .22 s before its picture (a J-cut)
EV = [dict(shot=s['id'], sound=n, t=round(max(0, s['start'] + f * s['duration']), 3), level_db=db) for s in SHOTS for n, f, db in s['sfx']]
J, ROWS = .22, []
for s in SHOTS:
    if ROWS and ROWS[-1][2] == s['mood']: ROWS[-1][1] = s['start'] + s['duration']
    else: ROWS.append([max(0, s['start'] - J), s['start'] + s['duration'], s['mood']])
for a, b in zip(ROWS, ROWS[1:]): a[1] = b[0]
SLAM = next(s for s in SHOTS if s['id'] == 'shot_005'); STOP = round(SLAM['start'] + BT, 3)
json.dump(dict(total_s=END, events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, rows=[[round(a, 3), round(b, 3), m] for a, b, m in ROWS])), open(W + '/audio.json', 'w'), indent=1)
json.dump([dict(id=s['id'], beat=s['beat_intent'], start=s['start'], dur=s['duration'], still=s['still'], line=s['line']) for s in SHOTS], open(W + '/board.json', 'w'), indent=1)
print(len(SHOTS), 'shots', END, 's')
