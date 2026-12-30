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

# ---------------------------------------------------------------- shots: the story situation picks the camera (cine.GRAMMAR); every new subject is a hard cut
import camera_path
AT = [(1, 'a'), (1, 'bench'), (2, 'gone'), (3, 'but'), (4, 'alexander'), (4, 'a'), (5, 'an'), (6, 'you'), (7, 'but'), (7, 'others'), (8, 'fleming'), (8, 'but'), (9, 'then'), (9, 'even'), (10, 'they'), (10, 'but'), (11, 'so'), (12, 'but'), (12, 'tonight')]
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


def closer(v, k):
    """the same framing from k times the distance (under 1: nearer)"""
    return dict(v, loc=r([t + (a - t) * k for a, t in zip(v['loc'], v['tgt'])]), focus=round(v['focus'] * k, 3))


TAIL = .3   # seconds of camera path past the cut: the picture that blends into the next one keeps moving


def shot(situation, place, views, assets=(), subject='doctor', fx=(), sfx=(), mood=None, fstop=2.0, on=None, **extra):
    """views: one framing (the camera only creeps), or two (where it starts and where its one move ends). on=(line, word): the move arrives as that word is said"""
    i = len(SHOTS); t0, dur = CUTS[i], round(CUTS[i + 1] - CUTS[i], 3); chars = {k: extra.pop(k) for k in list(extra) if k in CAST}
    beat, hold, move, creep = cine.GRAMMAR[situation]
    keys = [dict(views[0], t=0, hold=round(min(hold, dur * .3), 3))]
    if len(views) > 1:
        end = min(dur, when(*on) - t0 + .15) if on else dur if move is None else min(dur, keys[0]['hold'] + move)
        end = round(max(end, keys[0]['hold'] + .2), 3); keys.append(dict(views[1], t=end, move=round(min(move or end, end - keys[0]['hold']), 3)))
    path = [dict(t=round(n / 30, 4), loc=q[:3], tgt=q[3:6], lens=q[6], focus=q[7], pull=False) for n, q in enumerate(camera_path.table(keys, dur + TAIL, energy=3, creep=creep))]
    c = dict({k: path[0][k] for k in ('loc', 'tgt', 'lens', 'focus')}, fstop=fstop); extra.setdefault('still', .6); extra.setdefault('closeup', False)
    SHOTS.append(dict(dict(id=f'shot_{i + 1:03d}', start=t0, duration=dur, scene=place, location=place, subject=subject, size='MS', shot='MS', movement=situation, template=beat, beat_intent=beat, camera=c, camera_path=path, legs=camera_path.legs(keys, dur, energy=3), keys=keys, characters=chars, assets=list(assets), state={}, energy=3, settle=False, char_scale=1.2, light_mod=None, twos=True, dark=None, fx=list(fx), sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[], tone='neutral', mood=mood, line=AT[i][0], join='cut'), **extra))


def F(line, word, early=0.0):
    """the share of the current shot at which a word is said (for the shot being written)"""
    i = len(SHOTS); return round(min(.99, max(0, (when(line, word) - early - CUTS[i]) / (CUTS[i + 1] - CUTS[i]))), 3)


TOWER = view((-.56, 4.66, 1.2), .66, .7, 40, 8, .05)   # the tower: the first and the last picture of the film
TOPV = view((TOP[0] - .02, TOP[1] - .06, TOP[2] + .02), .34, .6, 50, 6, .1)
TOWER_FX = [germ('germs2', (-.66, 4.46, .93), .09, 3), germ('stink', (-.53, 4.66, 1.3), .09, 5)]

# 1  the odd thing first
shot('discover', 'lab_1928', [TOWER, closer(TOWER, .88)], LAB(d=1.5), subject='tower', mood='hook_mystery', closeup=True, fx=TOWER_FX, sfx=[['glass clink', .03, -10]])
# 2  who did it, walking out with his case: the camera goes with him
shot('follow', 'lab_1928', [view((-.05, 4.3, 1.05), 2.2, .66, 35, -8, .2), view((.62, 4.5, 1.05), 2.2, .66, 35, -8, .2)], LAB(front((-.05, 4.3), FIT(2.2, .66, 35), -8, 35, out=.95, near=2.65), d=1.5), mood='hook_mystery', sfx=[['footsteps on wood', .05, -16], ['door shuts', .9, -16]],
     doctor=man(-.25, 4.15, act='walk', expr='happy', look=(3, 3.9), head3q=True, held=held('suitcase', 'R', 1.1), hands=HANDS(R=(.3, .72)), grip='fist', moves=[BEAT(0, pos=[-.25, 4.15, 0.0], hands=HANDS(R=(.3, .72))), EASE(0, .9, 'line', pos=[.9, 4.55, 0.0])]))
# 3  and what he left: dive into the top dish
shot('dive', 'lab_1928', [TOPV, closer(TOPV, .45)], LAB(d=1.5), subject='tower', mood='hook_mystery', closeup=True, fx=TOWER_FX)
# 4  the small world: from above, down onto one of them as it is called deadly
DEADLY = view((-.1, 2.82, 1.1), .66, .62, 42, -12, .42)
shot('discover', 'petri_world', [view((.0, 3.3, 1.02), 1.55, .7, 32, 8, .65), DEADLY], subject='agar', mood='hook_mystery', on=(3, 'deadly'), tilt=26, sfx=[['wet lick', .02, -14], ['low rumble', .3, -20], ['wet lick', .75, -12]],
     fx=[germ('germs', (-.1, 2.72, .93), .46, 2), germ('germs2', (.14, 2.9, .93), .42, 1), germ('germs', (-.05, 3.55, .93), .34, 6), germ('germs2', (-.45, 3.9, .93), .3, 3), germ('germs', (.45, 4.55, .93), .2, 7), germ('stink', (-.1, 3.7, .93), .42, 5)])
# 5  he is back, lifts one and stops: one take, closing on his face
DISH = (-.46, 4.1, 1.5)
FLEM = lambda **k: man(.02, 4.1, look=(-.4, 2.0), head3q=True, **k)
shot('discover', 'lab_1928', [view((-.2, 4.1, 1.22), 1.75, .66, 40, 8), view((-.1, 4.1, 1.48), 1.46, .66, 50, -6)], LAB(), mood='reveal_wonder', on=(4, 'stopped'), closeup=True, sfx=[['footsteps on wood', .02, -20], ['glass clink', .35, -16], ['reversed swell', .7, -18]],
     doctor=FLEM(expr='happy', held=held('mould_dish', 'L', 1.8, tip=86), hands=HANDS(L=(-.37, .62), R=(.28, .7)), grip='fist',
                 moves=[BEAT(0, expr='happy', hands=HANDS(L=(-.37, .62), R=(.28, .7)), lean=0.0, hd=0.0), EASE(F(4, 'picked', .2), .3, 'both', hands=HANDS(L=(-.5, 1.16), R=(.3, .76)), hd=.1), BEAT(F(4, 'stopped', .15), expr='surprised'), EASE(F(4, 'stopped', .15), .12, 'toon', hd=.16, lean=.08)]))
# 6  what he sees: the mould and the bare ring round it
MOULD = view((DISH[0] - .06, DISH[1], DISH[2] - .1), .56, .7, 55, 4)
shot('discover', 'lab_1928', [MOULD, closer(MOULD, .68)], LAB(), mood='reveal_wonder', closeup=True, push_into='mould', fstop=1.8, sfx=[['bright sting', .25, -18]],
     doctor=FLEM(expr='surprised', held=held('mould_dish', 'L', 1.8, tip=86), hands=HANDS(L=(-.5, 1.16)), grip='fist'))
# 7  a colleague leans in, and two words: one take, from the two of them to the one who says it
PRYCE = lambda *mv, **k: man(-.62, 3.6, look=(.6, 3.3), head3q=True, moves=list(mv), **k)
NEAR3 = front((-.1, 4.1), FIT(2.2, .62, 35), 24, 35, out=.8, near=3.15)
shot('discover', 'lab_1928', [view((-.12, 4.1, 1.2), 2.3, .62, 35, 24, .1), view((-.08, 4.15, 1.45), 1.95, .66, 52, -4)], LAB(NEAR3), mood='silence_drop', on=(5, "that's"), fstop=1.8, closeup=True, sfx=[['footsteps on wood', .03, -20], ['low swell', .6, -20]],
     doctor=man(.3, 4.3, expr='neutral', look=(-.6, 3.0), head3q=True, held=held('mould_dish', 'L', 1.5, tip=86), hands=HANDS(L=(-.3, .9), R=(.24, .72)), grip='fist',
                moves=[BEAT(0, expr='neutral', hands=HANDS(L=(-.3, .9), R=(.24, .72)), hd=0.0), BEAT(F(5, "that's", .25), expr='surprised'), EASE(F(5, "that's", .2), .08, hd=.16), BEAT(F(5, 'funny', .0), expr='smirk')]),
     pryce=PRYCE(BEAT(0, pos=[-.74, 3.75, 0.0], lean=0.0, expr='neutral'), EASE(0, .16, 'toon', pos=[-.48, 3.95, 0.0]), EASE(F(5, 'leaned'), .12, lean=.14), BEAT(F(5, 'muttered'), expr='surprised'), expr='neutral'))
quote('doctor', 5, "that's", 'funny')
# 8  the wall, the juice, and the burst: one take that snaps in when it goes
BT = round(max(0.05, when(6, 'burst') - CUTS[len(SHOTS)]), 3)
WALL = view((.0, 3.1, 1.16), .78, .58, 42, -10, .32)
shot('snap', 'petri_world', [WALL, view((.0, 3.1, 1.17), .92, .55, 38, 2, .28)], [thing('cell', 'germ_wall', (.0, 3.1), .9, r=.24, physics=dict(at=round(BT / (CUTS[len(SHOTS) + 1] - CUTS[len(SHOTS)]), 3), out=1.3, up=1.5, spin=14, floor=.9, bounce=.35))],
     subject='agar', mood='micro_creepy', on=(6, 'burst'), tilt=26, sfx=[['pop', .15, -18], ['wet lick', .5, -12], ['pop', .82, -6]], fx=[dict(kind='shock', t=BT, pos=r((0, 3.05, 1.24)), power=1.1)])
# 13  where from: he points, the camera swings to the window
shot('whip', 'lab_1928', [view((.05, 4.5, 1.35), 2.4, .66, 35, -22, .05), view((-.78, 5.45, 2.08), 1.15, .66, 40, 4, -.1)], LAB(mould(), front((.05, 4.5), FIT(2.4, .66, 35), -22, 35, left=False, out=.9, near=2.65)), mood='micro_creepy', on=(7, 'window'), sfx=[['sleeve whoosh', .45, -22]],
     fx=[dict(kind='rise', t=0, pos=r((-.5, 5.35, 2.0)), power=.16, col=[.8, 1.1, .6]), air((-.45, 5.0, 1.8), n=50)],
     doctor=man(.22, 4.45, expr='worried', look=(-1.6, 3.0), head3q=True, hands=HANDS(L=(-.36, .72), R=(.24, .72)), grip='point', moves=[BEAT(0, hands=HANDS(L=(-.36, .72), R=(.24, .72)), hd=0.0), EASE(F(7, 'some', .1), .2, 'toon', hands=HANDS(L=(-.5, 1.42), R=(.24, .72)), hd=-.1)]))
# 14  or the floor below
shot('look', 'cutaway_1928', [view((.0, 4.9, 2.4), 2.0, .7, 30, 4, .1), view((-.55, 5.0, 1.0), 1.15, .7, 38, -4, .24)], [], subject='house', mood='reveal_wonder', closeup=True, sfx=[['sleeve whoosh', .2, -18]],
     fx=[dict(kind='rise', t=0, pos=r((-.55, 4.7, .85)), power=1.0, col=[1.0, 2.4, .5]), dict(kind='motes', t=0, pos=r((0, 4.6, 1.3)), n=50)],
     doctor=man(-.62, 5.0, act='idle', expr='worried', z=1.7, look=(.6, 3.0), scale=.62))
# 15  he writes it down
shot('hold', 'study_1930', [view((-.72, 4.75, 1.08), 1.95, .66, 40, -2, .3)], [front((-.72, 4.75), FIT(1.95, .66, 40), -2, 40, left=False, out=1.0, near=2.65)], subject='house', mood='silence_drop', dark=None, abed=['doctor'], sfx=[['paper page', .2, -14]],
     doctor=man(-.72, 4.76, act='sit_desk', expr='proud', look=(2.0, 4.6), head3q=True, held=held('pen', 'R', 1.4), grip='fist'))
# 16  nobody could make enough: the one bottle, and the camera leaves it
FLASK = view((.08, 5.36, 1.66), .62, .7, 55, -4)
shot('loss', 'study_1930', [FLASK, view((.08, 5.32, 1.62), 1.5, .7, 45, 4, .1)], [], subject='house', mood='silence_drop', dark=None, closeup=True, sfx=[['room tone', .1, -22]], fx=[dict(kind='motes', t=0, pos=r((.0, 5.0, 1.75)), n=90)])
# 17  war, and the team
HEAT = lambda *mv, **k: man(-.2, 4.3, look=(-3, 3.9), head3q=True, moves=list(mv), **k)
shot('establish', 'oxford_1940', [view((.08, 4.4, 1.2), 3.2, .64, 32, -6, .14), view((.03, 4.4, 1.18), 2.95, .66, 35, 2, .14)], [front((.08, 4.4), FIT(3.2, .64, 32), -6, 32, out=1.0, near=2.65)], subject='heatley', mood='chaos_comedy', sfx=[['low rumble', .02, -20], ['footsteps on wood', .15, -18], ['metal tick', .6, -16]],
     heatley=man(-.2, 4.3, act='walk', expr='proud', look=(-3, 3.9), head3q=True, held=held('bedpan', 'R', 1.3), hands=HANDS(R=(.36, .82), L=(-.24, .76)), grip='fist', moves=[BEAT(0, pos=[-.2, 4.3, 0.0], hands=HANDS(R=(.36, .82), L=(-.24, .76))), EASE(0, .6, 'line', pos=[-.56, 4.3, 0.0])]),
     chain=man(.68, 3.98, expr='worried', look=(-.6, 4.3), head3q=True, hands=HANDS(R=(.34, .9)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.2, .72)), lean=0.0), EASE(F(9, 'oxford'), .15, 'toon', hands=HANDS(R=(.38, 1.05)), lean=.1), BEAT(F(9, 'oxford'), expr='happy')]))
# 18  even bedpans
shot('hold', 'oxford_1940', [view((.1, 4.8, 1.0), 1.1, .7, 50, -6, .4)], [], subject='heatley', mood='chaos_comedy', closeup=True, sfx=[['metal tick', .15, -16], ['metal tick', .55, -18]])
# 15 a dying man, and he gets better: one take, coming in to him as he does
BEDS = ((-.1, 4.45, 0), (1.45, 5.15, 0))
BEDBOX = [dict(tag='bed', box=[x - .9, x + .9, y - .5, y + .5]) for x, y, _ in BEDS]
lying = lambda expr, z=.68, **o: dict(dict(act='idle', expr=expr, t=.3, pose_mode='lying_in_bed', pos=[-.62, 4.45, z], face=[-.62, 1.45], view='front', dir=1, scale=1.05, alive=False), **o)
NURSE = lambda *mv, **k: man(.1, 3.72, look=(-.6, 2.2), head3q=True, held=held('juice', 'R', 1.2), grip='fist', moves=list(mv), **k)
SHEET = lambda *mv, **o: thing('sheet', 'shroud', (-.6, 4.4), .66, list(mv) or None, **o)
W1 = view((-.15, 4.45, 1.15), 3.0, .62, 35, 6, .25)
shot('discover', 'ward_1928', [W1, view((-.21, 4.45, 1.05), 2.25, .62, 44, -6, .22)], [front((-.15, 4.45), FIT(3.0, .62, 35), 4, 35, out=1.1, near=4.8), SHEET(pull=0.0)], subject='police', abed=['police'], furniture=BEDBOX, mood='reveal_wonder', on=(10, 'better'), covered=True, closeup=True,
     sfx=[['soft thud', .05, -22], ['bright sting', .8, -20]], fx=[air((.36, 3.1, 1.3), 'beam', power=.3), air((.36, 3.0, 1.45), n=40)],
     police=lying('tired', moves=[BEAT(0, pos=[-.62, 4.45, .68], expr='tired'), BEAT(F(10, 'was', .1), expr='happy'), EASE(F(10, 'was', .1), .08, pos=[-.62, 4.45, .76])]),
     heatley=NURSE(BEAT(0, hands=HANDS(R=(-.3, .8), L=(.22, .72)), lean=0.0), EASE(F(10, 'gave', .1), .1, 'toon', hands=HANDS(R=(-.46, .95), L=(.22, .72)), lean=.14), expr='worried'))
# it runs out and he dies: draw away from them
END_BED = view((-.16, 4.45, .95), 2.35, .62, 40, -6, .7)
shot('loss', 'ward_1928', [END_BED, view((-.1, 4.45, 1.05), 3.2, .62, 35, -14, .7)], [SHEET(BEAT(0, pull=0.0), EASE(F(10, 'died', .25), .2, 'line', pull=1.0), pull=0.0)], subject='police', abed=['police'], furniture=BEDBOX, mood='silence_drop', covered=True, closeup=True,
     sfx=[['soft thud', .3, -16]], fx=[air((.36, 3.0, 1.45), n=40)],
     police=lying('tired', moves=[BEAT(0, pos=[-.62, 4.45, .68], expr='tired'), BEAT(F(10, 'died', .4), expr='dead'), BEAT(F(10, 'died', .05), pos=[-.62, 4.45, -1.2])]),
     heatley=NURSE(BEAT(0, hands=HANDS(R=(-.34, .9), L=(.22, .72)), expr='worried', hd=0.0), EASE(F(10, 'ran'), .25, hands=HANDS(R=(-.16, .62), L=(.22, .72)), hd=.18), BEAT(F(10, 'out', .0), expr='sad'), expr='worried'))
# 17 bedpans became tanks, and then the bottles by the million: one take down the line
shot('look', 'works_1943', [view((-.05, 5.2, 1.6), 3.3, .66, 28, -6, .5), view((1.2, 3.95, .74), .72, .7, 48, 2, .5)], [], subject='tank', mood='reveal_wonder', on=(11, 'millions'), closeup=True, ots='brewer', sfx=[['low rumble', 0, -18], ['metal ring', .2, -18], ['glass clink', .8, -16]],
     fx=[air((-1.6, 4.6, 2.6), 'steam', power=.8), air((1.6, 4.6, 2.6), 'steam', power=.8), air((0, 4.0, 2.0), n=60)],
     brewer=man(-.85, 4.35, expr='happy', look=(-.3, 2.5), head3q=True, hands=HANDS(R=(.42, 1.0), L=(-.24, .76)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.24, .7), L=(-.24, .76))), EASE(.08, .12, 'toon', hands=HANDS(R=(.42, 1.1), L=(-.24, .76))), BEAT(.3, expr='proud')]))
# 25  the warning, to us
shot('discover', 'lab_1928', [view((.18, 4.2, 1.42), 1.2, .66, 50, -10), view((.18, 4.2, 1.45), 1.2, .66, 55, -8)], LAB(), subject='doctor', mood='hook_mystery', closeup=True, dark=0.0, dim=.8, sfx=[['low swell', .2, -16]],
     doctor=man(.3, 4.2, expr='worried', look=(.3, 1.0), head3q=True, hands=HANDS(L=(-.26, 1.2)), grip='point', moves=[BEAT(0, hands=HANDS(L=(-.22, .72)), lean=0.0, expr='neutral'), EASE(.04, .12, 'toon', hands=HANDS(L=(-.4, 1.3))), BEAT(F(12, 'use', .1), expr='worried'), EASE(F(12, 'learn', .1), .15, lean=.09, hd=.08)]),
     fx=[air((-.5, 4.4, 1.7), 'beam', power=.45, col=[.55, .75, 1.6])])
# 26  tonight: back on the tower, where it began
shot('discover', 'lab_1928', [TOWER, TOPV], LAB(), subject='tower', mood='hook_mystery', closeup=True, dark=0.0, dim=.8, sfx=[['wet lick', .7, -10]],
     fx=[dict(hero((-.53, 4.6, TOP[2] + .02), .17), t=round(max(0, when(12, 'learning') - CUTS[len(SHOTS)] - .1), 3)), germ('stink', (-.53, 4.66, 1.32), .09, 3), air((-.5, 4.4, 1.7), 'beam', power=.45, col=[.55, .75, 1.6])])
assert len(SHOTS) == len(AT), (len(SHOTS), len(AT))
for a, b in zip(SHOTS, SHOTS[1:]): a['join'] = 'dissolve' if a['location'] != b['location'] else 'cut'   # a quick blend from one place to another, a hard cut inside one
assert min(s['duration'] for s in SHOTS) >= .9, [(s['id'], s['duration']) for s in SHOTS if s['duration'] < .9]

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
SLAM = next(s for s in SHOTS if s['id'] == 'shot_008'); STOP = round(SLAM['start'] + BT, 3)
json.dump(dict(total_s=END, events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, rows=[[round(a, 3), round(b, 3), m] for a, b, m in ROWS])), open(W + '/audio.json', 'w'), indent=1)
json.dump([dict(id=s['id'], beat=s['beat_intent'], start=s['start'], dur=s['duration'], still=s['still'], line=s['line']) for s in SHOTS], open(W + '/board.json', 'w'), indent=1)
print(len(SHOTS), 'shots', END, 's')
