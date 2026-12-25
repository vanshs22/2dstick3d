"""Dirty Dish, the whole film (about 62 s), shot by shot: writes a film folder that the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/dirty_dish/shoot.py <film dir> <words.json of the spoken lines.txt>
Every cut lands .06 s before the word it shows. Each shot's camera move (studio/cine.py) and distance are chosen for what that line needs."""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../studio')); import cine

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
SAID = json.load(open(sys.argv[2])); END = round(SAID[-1]['words'][-1][2] + 1.2, 3)
def when(line, word, end=False): return next(b if end else a for w, a, b in SAID[line - 1]['words'] if w.strip('.,!?\'"').lower() == word)
# (line, first word of the shot)
AT = [(1, 'a'), (1, 'rotting'), (2, 'not'), (3, 'but'), (3, 'germs'), (4, 'but'), (4, 'one'), (5, 'a'), (5, 'and'), (6, 'the'), (6, "that's"), (7, 'fleming'), (8, 'so'), (9, 'but'), (9, 'and'), (10, 'he'), (10, 'and'), (11, 'but'),
      (11, 'so'), (12, 'then'), (12, 'and'), (13, 'in'), (13, 'and'), (14, 'but'), (15, 'so'), (16, 'you'), (16, 'penicillin'), (17, 'and'), (17, 'use'), (18, 'so'), (18, 'something')]
CUTS = [0.0] + [round(when(l, w) - .06, 3) for l, w in AT[1:]] + [END]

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

# (side turn in degrees, distance factor) that keep a shot apart from the ones round it and the camera inside its room: found by search, checked by film3d/logic.py
TURN = dict(shot_004=(0, 1.36), shot_005=(0, 1.22), shot_006=(-18, 1.48), shot_011=(0, 1.2), shot_013=(34, 1), shot_014=(26, 1), shot_018=(0, 1.22), shot_019=(0, .56), shot_023=(14, .82), shot_024=(0, .68), shot_027=(0, .82), shot_029=(-16, 1.0), shot_031=(0, .82))
SHOTS = []
def shot(place, beat, aim, dist, side, assets=(), subject='doctor', fx=(), sfx=(), lens=None, hold=.7, travel=1.0, to=None, move=None, tilt=None, tone='neutral', mood=None, **extra):
    i = len(SHOTS); t0, dur = CUTS[i], round(CUTS[i + 1] - CUTS[i], 3); chars = {k: extra.pop(k) for k in list(extra) if k in CAST}
    d_, f_ = TURN.get(f'shot_{i + 1:03d}', (0, 1)); side += d_; dist *= f_
    if any(a['id'] == 'near' for a in assets): extra.setdefault('changed', ['near_glass'])   # the foreground stand is set for each picture
    keys, L, fstop = cine.shot(beat, aim, dist, side, dur, hold, travel, to, move, tilt)
    path = [dict(t=t, loc=e, tgt=g, lens=round(l * (lens or L) / L, 3), focus=f, pull=False) for t, e, g, l, f in keys]; c = dict(loc=path[0]['loc'], tgt=path[0]['tgt'], lens=path[0]['lens'], fstop=fstop, focus=path[0]['focus'])
    extra.setdefault('still', .5); extra.setdefault('closeup', False)
    SHOTS.append(dict(dict(id=f'shot_{i + 1:03d}', start=t0, duration=dur, scene=place, location=place, subject=subject, size='MS', shot='MS', movement='none', template=beat, beat_intent=beat, camera=c, camera_path=path, characters=chars, assets=list(assets), state={}, energy=3, settle=False, char_scale=1.2, light_mod=None, twos=True, dark=None, fx=list(fx), sfx=list(sfx), time_curve=None, camera_end=None, speaker=None, talk=[], tone=tone, mood=mood, line=AT[i][0]), **extra))


def quote(who, line, first, last):
    """the mouth moves for the quoted words only"""
    s = SHOTS[-1]; s.update(speaker=who, talk=[[round(when(line, first) - s['start'], 3), round(when(line, last, True) - s['start'], 3)]], twos=False)


FIT = cine.fit   # FIT(metres that should fill, share of the picture, lens) -> camera distance


def front(aim, dist, side, lens, left=True, out=.8, near=2.95):
    """a stand of glass near the lens at one edge of the picture, never closer than 2.2 m"""
    d = max(near, .55 * dist); a = math.radians(side); eye = (aim[0] + dist * math.sin(a), aim[1] - dist * math.cos(a)); fwd = (-math.sin(a), math.cos(a)); right = (math.cos(a), math.sin(a)); off = out * d * 12.45 / lens * 9 / 16 * (-1 if left else 1)
    return thing('near', 'near_glass', (round(eye[0] + fwd[0] * d + right[0] * off, 3), round(eye[1] + fwd[1] * d + right[1] * off, 3)))
ADULT = 1.9      # a grown figure at scale 1.2, floor to crown

# ---- 1  the odd thing first: a leaning tower of filthy dishes with something alive on top. The last shot comes back to it
shot('lab_1928', 'DOLLY_IN', (-.52, 4.66, 1.16), FIT(.5, .66, 35), 8, LAB(), subject='tower', mood='hook_mystery', move=.3, still=.8, closeup=True,
     sfx=[['glass clink', .5, -12]], fx=[dict(hero((-.5, 4.56, TOP[2] + .0), .13), t=0), germ('germs2', (-.66, 4.46, .93), .09, 3), germ('stink', (-.53, 4.66, 1.3), .09, 5)])
# ---- 2  what is in them: already crawling
shot('petri_world', 'MICRO_DIVE', (-.05, 3.6, .98), 2.27, 6, subject='agar', mood='hook_mystery', sfx=[['wet lick', 0, -14], ['wet lick', .35, -12], ['low rumble', .5, -22]],
     fx=[germ('germs', (-.1, 2.72, .93), .46, 2), germ('germs2', (.14, 2.9, .93), .42, 1), germ('germs', (-.05, 3.55, .93), .34, 6), germ('germs2', (-.45, 3.9, .93), .3, 3), germ('germs', (.45, 4.55, .93), .2, 7), germ('stink', (-.1, 3.7, .93), .42, 5)])
# ---- 3  none washed, off on holiday: he strolls out past them with his case
shot('lab_1928', 'ACTION_TRACK', (.42, 4.2, 1.05), FIT(ADULT, .56, 35), -16, LAB(front((.42, 4.2), FIT(ADULT, .56, 35), -16, 35, out=1.0), d=1.5), travel=.75, still=.5, mood='hook_mystery', sfx=[['footsteps on wood', .1, -16], ['footsteps on wood', .55, -18]],
     doctor=man(.05, 4.2, act='walk', expr='happy', look=(3, 3.9), head3q=True, held=held('suitcase', 'R', 1.1), hands=HANDS(R=(.3, .72)), grip='fist',
                moves=[BEAT(0, pos=[.05, 4.2, 0.0], hands=HANDS(R=(.3, .72))), EASE(0, 1.0, 'line', pos=[.8, 4.2, 0.0])]))
# ---- 4  London, 1928: the room, the open leaf, roofs beyond
shot('lab_1928', 'ESTABLISH', (-.45, 5.0, 1.72), FIT(3.0, .66, 28), 14, LAB(thing('near', 'near_glass', (-1.5, 2.8))), subject='tower', move=.14, mood='micro_creepy', closeup=True,
     sfx=[['low rumble', .1, -26]], fx=[air((-.9, 5.0, 2.2), 'beam', power=.45), air((-.6, 4.4, 1.9), n=60)])
# ---- 5  the deadly kind: one of them, close
shot('petri_world', 'DOLLY_IN', (-.12, 3.0, 1.12), FIT(.9, .42, 35), -12, subject='agar', move=.45, tilt=27, mood='micro_creepy', closeup=True, sfx=[['low rumble', .05, -18], ['wet lick', .5, -14]],
     fx=[hero((-.12, 3.0, .93), .5), germ('germs2', (.42, 3.7, .93), .3, 3), germ('germs', (-.55, 3.9, .93), .26, 4), germ('stink', (-.12, 3.1, .93), .4, 4)])
# ---- 6  back again: the door, then the man in it
shot('lab_1928', 'PAN_REVEAL', (.35, 4.6, 1.2), FIT(ADULT, .6, 30), -6, LAB(front((.35, 4.6), 1.48 * FIT(ADULT, .6, 30), -24, 30, out=1.0), d=1.5), to=(1.12, 5.0, 1.15), lens=30, still=.85, mood='reveal_wonder', sfx=[['door shuts', 0, -18], ['footsteps on wood', .2, -16]],
     doctor=man(1.3, 5.9, act='walk', expr='happy', look=(1.0, 1.0), held=held('suitcase', 'L', 1.0), hands=HANDS(L=(-.3, .68)), grip='fist',
                moves=[BEAT(0, pos=[1.32, 5.95, 0.0], hands=HANDS(L=(-.3, .68))), EASE(.1, .75, 'line', pos=[1.08, 4.75, 0.0])]))
# ---- 7  one dish: the tower is sharp, then his face as he lifts it
shot('lab_1928', 'RACK_FOCUS', (-.1, 4.1, 1.22), FIT(1.3, .66, 50), 9, LAB(), to=(-.53, 4.68, 1.3), still=.75, mood='reveal_wonder', closeup=True,
     doctor=man(.02, 4.1, expr='worried', look=(-.4, 2.0), held=held('mould_dish', 'L', 1.8, tip=62), hands=HANDS(L=(-.37, .72)), grip='fist',
                moves=[BEAT(0, hands=HANDS(L=(-.37, .62)), lean=0.0, hd=-.05), EASE(.1, .4, 'toon', hands=HANDS(L=(-.37, .74))), EASE(.35, .35, lean=.1), EASE(.4, .3, 'toon', hd=.14), BEAT(.55, expr='surprised')]))
# ---- 8  the mould: down onto it
shot('petri_world', 'CRANE_DOWN', (.55, 4.75, .96), 1.75, 10, subject='agar', move=.75, closeup=True, mood='reveal_wonder', sfx=[['reversed swell', 0, -16]],
     fx=[germ('germs', (-.25, 4.25, .93), .2, 4), germ('germs2', (1.05, 4.1, .93), .18, 2), air((.55, 4.7, 1.25), 'rise', power=.18, col=[.7, 1.0, .6])])
# ---- 9  from above: a clear ring, germs only outside it
RING = [(.55 + .86 * math.cos(a), 4.75 + .86 * math.sin(a)) for a in (math.radians(d) for d in (195, 220, 245, 270, 295, 320, 345, 165, 135, 105, 45))]
shot('petri_world', 'AERIAL_DIAGRAM', (.55, 4.68, .93), 2.9, 0, subject='agar', mood='reveal_wonder', closeup=True, sfx=[['bright sting', .25, -18]],
     fx=[germ('germs' if i % 3 else 'germs2', (x, y, .93), .3, 3) for i, (x, y) in enumerate(RING)] + [dict(kind='clear', t=.3, pos=r((.55, 4.75, .99)), power=1.5)])
# ---- 10  an old colleague: two of them, one behind the other
shot('lab_1928', 'TWO_SHOT', (-.12, 3.95, 1.08), FIT(ADULT, .52, 35), -6, LAB(front((-.12, 3.95), FIT(ADULT, .52, 35), -6, 35, False)), subject='pryce', mood='chaos_comedy', sfx=[['footsteps on wood', .05, -20]],
     doctor=man(.4, 4.35, expr='neutral', look=(-.6, 3.3), held=held('mould_dish', 'L', 1.6, tip=55), hands=HANDS(L=(-.36, .88)), grip='fist', moves=[BEAT(0, hands=HANDS(L=(-.36, .88)), hd=0.0), EASE(.4, .25, hd=-.14)]),
     pryce=man(-.5, 3.55, expr='smirk', look=(.6, 3.0), head3q=True, moves=[BEAT(0, pos=[-.66, 3.55, 0.0], lean=0.0), EASE(0, .35, 'toon', pos=[-.5, 3.55, 0.0]), EASE(.45, .3, 'toon', lean=.13)]))
# ---- 11  what he said, over Fleming's shoulder
shot('lab_1928', 'OVER_SHOULDER', (.16, 4.2, 1.2), FIT(1.5, .62, 40), -10, LAB(), subject='pryce', mood='silence_drop', closeup=True, ots='doctor',
     pryce=man(.22, 4.25, expr='smug', look=(-.5, 2.6), hands=HANDS(R=(.36, .86)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.2, .66)), hd=0.0), EASE(.12, .22, 'both', hands=HANDS(R=(.36, .9))), EASE(.3, .3, hd=.12)]),
     doctor=man(-.46, 3.25, look=(.2, 5.0), view='back', alive=False))
quote('pryce', 6, "that's", 'lysozyme')
# ---- 12  what he said back: eye level, nothing moves but the mouth
shot('lab_1928', 'KULESHOV_REACTION', (.1, 4.2, 1.22), FIT(1.2, .64, 50), -3, LAB(), mood='silence_drop', closeup=True,
     doctor=man(.1, 4.2, expr='neutral', look=(-.5, 2.4), alive=False, held=held('mould_dish', 'L', 1.35, tip=55), hands=HANDS(L=(-.32, .76)), grip='fist', moves=[BEAT(0, hd=0.0), EASE(.6, .2, hd=.13)]))
quote('doctor', 7, "that's", 'funny')
# ---- 13  where from? from the plate up to the open leaf
shot('lab_1928', 'PAN_REVEAL', (.0, 4.75, 1.05), 2.9, 12, LAB(mould()), to=(-.75, 5.5, 2.15), subject='tower', mood='micro_creepy', closeup=True, lens=32, still=.85,
     sfx=[['sleeve whoosh', .3, -22]], fx=[dict(kind='rise', t=0, pos=r((-.5, 5.35, 2.0)), power=.16, col=[.8, 1.1, .6]), air((-.45, 5.0, 1.8), n=50)])
# ---- 14  usually shut: the leaf closed, the room stretches behind him
shot('lab_1928', 'DOLLY_ZOOM', (-.6, 4.2, 1.3), FIT(1.6, .7, 32), -4, LAB(w=0), changed=['casement'], move=.6, lens=32, mood='micro_creepy', still=.7, closeup=True, sfx=[['low swell', .1, -18]],
     doctor=man(-.62, 4.2, expr='worried', look=(-1.45, 3.2), head3q=True, hands=HANDS(L=(.48, .9)), grip='point', moves=[BEAT(0, hands=HANDS(L=(.24, .72)), lean=0.0), EASE(.15, .3, 'toon', hands=HANDS(L=(.48, .94))), EASE(.3, .4, lean=-.08), BEAT(.45, expr='surprised')]))
# ---- 15  one floor below: the house cut open
shot('cutaway_1928', 'CRANE_DOWN', (-.1, 4.9, 1.14), FIT(2.3, .74, 28), 5, [], subject='house', lens=28, move=.8, mood='reveal_wonder', closeup=True, still=.8,
     sfx=[['sleeve whoosh', .05, -18]], fx=[dict(kind='rise', t=0, pos=r((-.55, 4.7, .85)), power=1.0, col=[1.0, 2.4, .5]), dict(kind='rise', t=0, pos=r((.1, 4.6, 1.5)), power=.7, col=[1.0, 2.4, .5]), dict(kind='motes', t=0, pos=r((0, 4.6, 1.7)), n=50)],
     doctor=man(-.62, 5.0, act='idle', expr='happy', z=1.7, look=(.6, 3.0), scale=.62))
# ---- 16  he names it: round the man and his golden flask
shot('lab_1928', 'ARC_ORBIT', (.06, 4.2, 1.08), FIT(1.7, .66, 40), -6, LAB(), move=30, mood='reveal_wonder', closeup=True, sfx=[['bright sting', .2, -18]],
     doctor=man(.06, 4.2, expr='proud', look=(-.2, 1.0), held=held('juice', 'R', 1.0), hands=HANDS(R=(.34, .9)), grip='fist', moves=[BEAT(0, hands=HANDS(R=(.3, .72)), sq=1.0), EASE(.08, .35, 'toon', hands=HANDS(R=(.34, .98))), EASE(.1, .3, 'toon', sq=1.06), EASE(.45, .2, sq=1.0)]),
     fx=[air((.35, 4.1, 1.35), 'rise', power=.12)])
# ---- 17  and writes it up
shot('lab_1928', 'DOLLY_IN', (.0, 4.2, 1.05), FIT(1.05, .7, 45), -24, LAB(), lens=45, move=.25, mood='reveal_wonder', closeup=True, sfx=[['pop', .35, -20]],
     doctor=man(.06, 4.2, expr='proud', look=(-.6, 2.0), held=held('paper', 'L', 1.25), hands=HANDS(L=(-.2, .64), R=(.2, .64)), grip='fist', moves=[BEAT(0, hands=HANDS(L=(-.2, .64), R=(.2, .64)), hd=0.0), EASE(.2, .3, hd=-.13), EASE(.6, .2, 'toon', hd=.08)]))
# ---- 18  nobody can make enough: a shrug, and he is small in a big room
shot('lab_1928', 'DOLLY_OUT', (.0, 4.3, 1.15), FIT(ADULT, .42, 32), -11, LAB(), lens=32, move=.4, still=.8, mood='silence_drop', closeup=True,
     doctor=man(.0, 4.3, act='classic_shrug', expr='sad', look=(-.6, 1.0), moves=[BEAT(0, lean=0.0), EASE(.1, .3, 'toon', sq=1.07), EASE(.5, .3, lean=.12), EASE(.55, .25, hd=-.18)]))
# ---- 19  ten years on a shelf
shot('lab_1928', 'DOLLY_IN', (-.05, 4.78, 1.12), FIT(.55, .6, 50), 20, LAB(thing('dusty', 'lab_flask', (-.05, 4.78), .922)), subject='tower', move=.3, mood='silence_drop', closeup=True, dark=0.0, dim=.8, sfx=[['room tone', 0, -20]],
     fx=[dict(kind='web', t=0, pos=r((.08, 4.7, 1.2)), power=.3), air((-.05, 4.6, 1.35), n=120), air((-.3, 4.9, 1.75), 'beam', power=.35, col=[.6, .75, 1.3])])
# ---- 20  war: snap over from the taped window to two people in a crowded lab
shot('oxford_1940', 'WHIP_IN', (.1, 4.25, 1.12), FIT(ADULT, .5, 30), 6, [], to=(-1.65, 5.55, 2.1), lens=30, subject='heatley', mood='chaos_comedy', still=.7, closeup=True, sfx=[['sleeve whoosh', 0, -12], ['low rumble', .2, -16]],
     heatley=man(-.42, 4.35, expr='worried', look=(-1.65, 3.6), head3q=True, moves=[BEAT(0, lean=0.0), EASE(.35, .3, 'toon', lean=.12)]),
     chain=man(.48, 3.9, expr='worried', look=(-.6, 4.3), head3q=True, hands=HANDS(L=(.42, .98)), grip='point', moves=[BEAT(0, pos=[.6, 3.9, 0.0], hands=HANDS(L=(.42, .98)), lean=0.0), EASE(.2, .4, 'toon', pos=[.42, 3.9, 0.0]), EASE(.55, .3, lean=.1)]))
# ---- 21  bedpans: walking the racks
shot('oxford_1940', 'ACTION_TRACK', (-.15, 4.3, 1.12), FIT(ADULT, .58, 35), 12, [front((-.15, 4.3), FIT(ADULT, .58, 35), 12, 35, True, 1.15)], travel=.9, subject='heatley', mood='chaos_comedy', sfx=[['footsteps on wood', .05, -16], ['metal tick', .5, -18], ['metal tick', .75, -20]],
     heatley=man(-.65, 4.3, act='walk', expr='proud', look=(3, 3.9), head3q=True, held=held('bedpan', 'R', 1.3), hands=HANDS(R=(.36, .82)), grip='fist',
                 moves=[BEAT(0, pos=[-.65, 4.3, 0.0], hands=HANDS(R=(.36, .82))), EASE(0, 1.0, 'line', pos=[.3, 4.3, 0.0])]))
# ---- 22  1941: a policeman in a bed, a man with a bottle beside him
BEDS = ((-.1, 4.45, 0), (.15, 6.3, 180))   # tools/sets_1928.py WARD_BEDS
BEDBOX = [dict(tag='bed', box=[x - .9, x + .9, y - .5, y + .5]) for x, y, _ in BEDS]
lying = lambda expr, **o: dict(dict(act='idle', expr=expr, t=.3, pose_mode='lying_in_bed', pos=[-.62, 4.45, .68], face=[-.62, 1.45], view='front', dir=1, scale=1.05, alive=False), **o)
shot('ward_1928', 'TWO_SHOT', (-.3, 4.5, 1.08), FIT(2.4, .55, 40), 4, [front((-.3, 4.5), FIT(2.4, .55, 40), 4, 40, False, 1.1)], subject='heatley', abed=['police'], furniture=BEDBOX, mood='reveal_wonder', tone='neutral',
     sfx=[['soft thud', .1, -22]], fx=[air((.36, 3.1, 1.3), 'beam', power=.3), air((.36, 3.0, 1.45), n=40)],
     police=lying('tired'), heatley=man(.15, 3.72, expr='worried', look=(-.9, 3.4), head3q=True, held=held('juice', 'L', 1.2), hands=HANDS(L=(.46, .84)), grip='fist', moves=[BEAT(0, hands=HANDS(L=(.3, .76)), lean=0.0, hd=0.0), EASE(.2, .35, 'toon', hands=HANDS(L=(.46, .86))), EASE(.3, .3, lean=.2), EASE(.35, .3, hd=.14)]))
# ---- 23  he begins to recover
shot('ward_1928', 'DOLLY_IN', (-.45, 4.45, .84), FIT(.8, .36, 50), 8, [], subject='police', abed=['police'], furniture=BEDBOX, move=.3, mood='reveal_wonder', closeup=True,
     sfx=[['bright sting', .2, -20]], fx=[air((-.45, 4.2, 1.2), 'rise', power=.3)], police=lying('happy'))
# ---- 24  the supply runs out: rise away, the light goes
shot('ward_1928', 'CRANE_UP', (-.34, 4.5, .52), FIT(1.45, .5, 35), 8, [thing('sheet', 'shroud', (-.6, 4.4), .66, [BEAT(0, pull=0.0), EASE(.5, .1, pull=.35), EASE(.6, .1, pull=.7), EASE(.7, .1, pull=1.0)], pull=0.0)], subject='police', abed=['police'], furniture=BEDBOX, move=.3, mood='silence_drop', closeup=True, covered=True, dark=.45, dim=.6, still=.85,
     sfx=[['soft thud', .45, -16]], police=lying('tired', moves=[BEAT(0, pos=[-.62, 4.45, .68]), BEAT(.3, expr='dead'), EASE(.45, .25, pos=[-.62, 4.45, .3])]))
# ---- 25  brewed by the tank
shot('works_1943', 'DOLLY_OUT', (-.12, 5.0, 1.35), FIT(3.7, .66, 28), -8, [], subject='tank', lens=28, move=.35, mood='reveal_wonder', closeup=True, still=.8, sfx=[['low rumble', 0, -18], ['metal ring', .3, -18]],
     fx=[air((-1.6, 4.6, 2.6), 'steam', power=.8), air((1.6, 4.6, 2.6), 'steam', power=.8), air((0, 4.0, 2.0), n=60)],
     brewer=man(-.7, 4.5, expr='neutral', look=(.4, 4.9), head3q=True, hands=HANDS(R=(.42, 1.0)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.24, .7)), lean=0.0, hd=0.0), EASE(.15, .3, 'toon', hands=HANDS(R=(.42, 1.02))), EASE(.25, .3, lean=.08), EASE(.35, .3, hd=-.1)]))
# ---- 26  a germ wears a wall
shot('petri_world', 'DOLLY_IN', (.0, 3.1, 1.18), FIT(.72, .55, 40), 0, subject='agar', lens=40, move=.3, tilt=26, mood='micro_creepy', closeup=True, sfx=[['pop', .45, -18]],
     fx=[hero((.0, 3.1, .93), .46), dict(kind='wall', t=.4, pos=r((0, 3.08, 1.17)), power=.54, col=[.5, .85, 1.5])])
# ---- 27  no wall, so it bursts
BT = round(.55 * (CUTS[len(SHOTS) + 1] - CUTS[len(SHOTS)]), 3)   # the second it goes
shot('petri_world', 'ARC_ORBIT', (.0, 3.1, 1.18), FIT(.8, .55, 40), 14, subject='agar', lens=40, move=34, tilt=26, mood='micro_creepy', closeup=True, still=.66, sfx=[['pop', .55, -6], ['wet lick', .58, -10]],
     fx=[hero((.0, 3.1, .93), .46, until=BT), dict(kind='wall', t=0, pos=r((0, 3.08, 1.17)), power=.54, col=[.5, .85, 1.5], until=round(BT - .12, 3)),
         dict(kind='shards', t=BT - .12, pos=r((0, 3.08, 1.17)), power=.9), dict(kind='shards', t=BT, pos=r((0, 3.08, 1.14)), power=.6, col=[.45, .85, .3], n=10),
         dict(kind='burst', t=BT, pos=r((0, 3.08, 1.17)), power=1.1), dict(kind='splash', t=BT, pos=r((0, 3.08, 1.17)), power=1.3, col=[.6, 1.1, .4]), dict(kind='shock', t=BT, pos=r((0, 3.05, 1.24)), power=1.1)])
# ---- 28  one warning
shot('lab_1928', 'DOLLY_IN', (.1, 4.2, 1.24), FIT(1.3, .64, 50), -16, LAB(w=0), lens=50, move=.22, mood='micro_creepy', closeup=True, dark=0.0, dim=.8,
     doctor=man(.1, 4.2, expr='worried', look=(.3, 1.0), hands=HANDS(R=(.3, .98)), grip='point', moves=[BEAT(0, hands=HANDS(R=(.2, .72)), lean=0.0), EASE(.1, .3, 'toon', hands=HANDS(R=(.32, 1.02))), EASE(.2, .4, lean=.09)]),
     fx=[air((-.6, 4.6, 2.0), 'beam', power=.5, col=[.6, .75, 1.6])])
# ---- 29  too little, and they learn
shot('petri_world', 'PARADOX_HOOK', (-.05, 3.3, 1.05), FIT(1.5, .7, 28), -18, subject='agar', tilt=24, mood='micro_creepy', closeup=True, sfx=[['rise', 0, -16], ['wet lick', .4, -14]],
     fx=[germ('germs', (-.05, 2.95, .93), .44, 1), germ('germs', (.1, 3.5, .93), .34, 6), germ('germs2', (-.5, 3.8, .93), .3, 5), germ('germs', (.5, 4.0, .93), .24, 8), germ('germs2', (.0, 4.3, .93), .22, 8), air((0, 3.0, 1.5), 'rise', power=.5, col=[.5, 1.2, .5])])
# ---- 30  tonight, a dish nobody washed
shot('lab_1928', 'PAN_REVEAL', (-.85, 5.45, 2.0), 2.9, 10, LAB(), to=(-.53, 4.68, 1.2), subject='tower', lens=32, mood='hook_mystery', closeup=True, dark=0.0, dim=.8, still=.85,
     fx=[air((-.45, 5.2, 2.0), 'beam', power=.5, col=[.55, .75, 1.6]), air((-.5, 4.7, 1.5), n=80, col=[.8, .9, 1.4])])
# ---- 31  something is learning: onto the tower, as the film began
shot('lab_1928', 'DOLLY_IN', (-.5, 4.66, 1.28), FIT(.75, .55, 35), -10, LAB(), subject='tower', move=.5, mood='hook_mystery', closeup=True, dark=0.0, dim=.8, still=.9, sfx=[['low swell', 0, -16], ['wet lick', .55, -10]],
     fx=[dict(hero((-.53, 4.6, TOP[2] + .02), .24), t=.45), germ('stink', (-.53, 4.66, 1.32), .09, 3), air((-.5, 4.4, 1.7), 'beam', power=.45, col=[.55, .75, 1.6])])
assert len(SHOTS) == len(AT), (len(SHOTS), len(AT))

sys.path.insert(0, HERE)
places = dict(lab_1928=dict(theme='warm_afternoon_int', subjects=dict(tower=[[-.75, 4.6, .92], [-.45, 4.8, 1.4]], doctor=[[-.5, 4.0, 0.0], [.5, 4.5, 1.86]], pryce=[[-.8, 3.4, 0.0], [.4, 4.4, 1.86]])),
              petri_world=dict(theme='warm_afternoon_int', subjects=dict(agar=[[-1.0, 2.6, .9], [1.1, 5.0, 1.3]])),
              cutaway_1928=dict(theme='warm_interior', subjects=dict(house=[[-1.4, 4.5, 0.0], [1.4, 5.5, 3.2]], doctor=[[-1.0, 4.9, 1.7], [-.2, 5.1, 2.9]])),
              oxford_1940=dict(theme='warm_interior', subjects=dict(heatley=[[-.8, 4.0, 0.0], [.3, 4.5, 1.86]])),
              ward_1928=dict(theme='ward_night', subjects=dict(police=[[-.9, 4.3, .65], [-.4, 4.6, 1.0]], heatley=[[-.5, 4.8, 0.0], [.3, 5.2, 1.86]])),
              works_1943=dict(theme='factory_daylight', subjects=dict(tank=[[-2.3, 4.6, 0.0], [2.3, 5.8, 2.6]])))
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
SLAM = next(s for s in SHOTS if s['id'] == 'shot_024'); STOP = round(SLAM['start'] + .45 * SLAM['duration'], 3)
json.dump(dict(total_s=END, events=EV, ambience={p: 'quiet room' for p in places}, music=dict(mood='playful', answer=None, rows=[[round(a, 3), round(b, 3), m] for a, b, m in ROWS])), open(W + '/audio.json', 'w'), indent=1)
json.dump([dict(id=s['id'], beat=s['beat_intent'], start=s['start'], dur=s['duration'], still=s['still'], line=s['line']) for s in SHOTS], open(W + '/board.json', 'w'), indent=1)
print(len(SHOTS), 'shots', END, 's')
