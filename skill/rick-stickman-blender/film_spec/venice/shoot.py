"""Venice stands on a buried forest: the whole film (about 60 s), shot by shot. Writes a film folder the normal pipeline draws (cast, export, bake, render).
    python3 film_spec/venice/shoot.py <film dir> <words.json of lines.txt>        (words.json: skill/rick-stickman-3d/board/voice.py)
Built against refs/deep/REFERENCE_STUDY.md: 20 shots for 60 s, a new angle every shot (cutaway, aerial, top-down, low, close), places and light
that change every 8-15 s, tiny people under big skies and faces that fill the frame, one long build-up take, a calm hold before the last turn,
and the last picture answers the first. Facts: FACTS.md (only VERIFIED claims are said)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../studio')); import cine, camera_path

W = os.path.abspath(sys.argv[1]); os.makedirs(W + '/scene_specs', exist_ok=True)
SAID = json.load(open(sys.argv[2])); END = round(SAID[-1]['words'][-1][2] + 1.2, 3)
def when(line, word, end=False): return next(b if end else a for w, a, b in SAID[line - 1]['words'] if w.strip('.,!?\'"').lower() == word)
WHITE = 0.0   # the references' cream-white ball head (kit skin dial 0)
CAST = dict(maestro=dict(who='man', tall=True, cast=dict(era='1700s', outfit='merchant', body=dict(seed='maestro', hair='wave', hairCol='#5a4030', skin=WHITE, mustache=True, torso=1.15))),
            piero=dict(who='man', tall=True, cast=dict(era='1700s', outfit='worker', body=dict(seed='piero', hair='buzz', hairCol='#2a1a12', skin=WHITE))),
            toni=dict(who='man', tall=True, cast=dict(era='1700s', outfit='worker', body=dict(seed='toni', hair='curly', hairCol='#8a5a2a', skin=WHITE, height=.96))),
            bepi=dict(who='man', tall=True, cast=dict(era='1700s', outfit='worker', body=dict(seed='bepi', hair='part', hairCol='#4a3020', skin=WHITE, torso=1.25, mustache=True))),
            nane=dict(who='man', tall=True, cast=dict(era='1700s', outfit='worker', body=dict(seed='nane', hair='slick', hairCol='#1a120c', skin=WHITE, height=1.04))),
            conte=dict(who='man', tall=True, cast=dict(era='1700s', outfit='gentleman', body=dict(seed='conte', hair='ponytail', hairCol='#e8e2d6', skin=WHITE))),
            tourist=dict(who='youngwoman', tall=True, cast=dict(era='today', outfit='tee_jeans', body=dict(seed='tourist', hair='ponytail', hairCol='#6a3a1e', skin=WHITE))))
r = lambda v: [round(float(x), 3) for x in v]


def man(x, y, act='idle', expr='happy', look=None, z=0.0, **o): return dict(dict(act=act, expr=expr, t=.3, pos=[x, y, z], face=r(look or (x, y - 3))), **o)
def held(kind, hand='R', size=1 / 1.2, **o): return dict(dict(kind=kind, hand=hand, deg=0, size=size), **o)
def thing(i, kind, at=(0, 0), z=0.0, moves=None, yaw=0, **opts):
    a = dict(id=i, kind=kind, at=list(at), z=z, yaw=yaw, opts=opts)
    if moves: a['moves'] = moves
    return a
HANDS = lambda **k: {h: dict(local=list(v)) for h, v in k.items()}
BEAT = lambda at, **k: [at, k]
EASE = lambda at, lasts, how='both', **k: [at, k, lasts, how]
fx = lambda kind, p, power=1.0, t=0, **o: dict(kind=kind, t=t, pos=r(p), power=power, **o)


def cam(loc, tgt, lens=35):
    """a camera as it is seen: where it stands, what it looks at, the lens"""
    return dict(loc=r(loc), tgt=r(tgt), lens=lens, focus=round(math.dist(loc, tgt), 3))


AT = [(1, 'a'), (2, 'venice'), (2, 'where'), (3, 'so'), (4, 'you'), (5, 'alder'), (6, 'every'), (7, 'teams'), (8, 'until'), (9, 'they'), (9, 'like'), (10, 'then'), (11, 'the'), (12, 'but'), (12, 'so'), (13, 'you'), (15, 'only'), (16, 'and'), (17, 'so'), (18, 'under')]
CUTS = [0.0] + [round(when(l, w) - .12, 3) for l, w in AT[1:]] + [END]
SHOTS = []
TAIL = .3   # camera path past the cut: the picture that blends into the next one keeps moving


def quote(who, line, first, last):
    s = SHOTS[-1]; s.update(speaker=who, talk=[[round(when(line, first) - s['start'], 3), round(when(line, last, True) - s['start'], 3)]], twos=False)


def F(line, word, early=0.0):
    """the share of the shot being written at which a word is said"""
    i = len(SHOTS); return round(min(.99, max(0, (when(line, word) - early - CUTS[i]) / (CUTS[i + 1] - CUTS[i]))), 3)


def shot(situation, place, views, assets=(), subject='section', size='MS', fxs=(), sfx=(), mood=None, fstop=5.6, on=None, **extra):
    """views: one framing (the camera only creeps) or two (start, and where its one move ends). on=(line, word): the move lands as the word is said"""
    i = len(SHOTS); t0, dur = CUTS[i], round(CUTS[i + 1] - CUTS[i], 3); chars = {k: extra.pop(k) for k in list(extra) if k in CAST}
    beat, hold, move, creep = cine.GRAMMAR[situation]
    keys = [dict(views[0], t=0, hold=round(min(hold, dur * .3), 3))]
    if len(views) > 1:
        end = min(dur, when(*on) - t0 + .15) if on else dur if move is None else min(dur, keys[0]['hold'] + move)
        end = round(max(end, keys[0]['hold'] + .2), 3); keys.append(dict(views[1], t=end, move=round(min(move or end, end - keys[0]['hold']), 3)))
    path = [dict(t=round(n / 30, 4), loc=q[:3], tgt=q[3:6], lens=q[6], focus=q[7], pull=False) for n, q in enumerate(camera_path.table(keys, dur + TAIL, energy=3, creep=creep))]
    c = dict({k: path[0][k] for k in ('loc', 'tgt', 'lens', 'focus')}, fstop=fstop); extra.setdefault('still', .6); extra.setdefault('closeup', False)
    SHOTS.append(dict(dict(id=f'shot_{i + 1:03d}', start=t0, duration=dur, scene=place, location=place, subject=subject, size=size, shot=size, movement=situation, template=beat, beat_intent=beat, camera=c, camera_path=path,
                           legs=camera_path.legs(keys, dur, energy=3), keys=keys, characters=chars, assets=list(assets), state={}, energy=3, settle=False, char_scale=1.2, light_mod=None, twos=True, dark=None, fx=list(fxs), sfx=list(sfx),
                           time_curve=None, camera_end=None, speaker=None, talk=[], tone='neutral', mood=mood, line=AT[i][0], join='cut'), **extra))


SEC = lambda *mv, **o: thing('section', 'pile_section', (0, 0), 0.0, list(mv) or None, **o)   # the city cut open: house, stone, planks, piles, mud, clay
ISLAND_Z = .35   # the lagoon island's ground near its middle (venice.lagoon fn)
WORKERS = ('piero', 'toni', 'bepi', 'nane')
def ring(i, n=4, rad=2.75):
    """where the i-th rope puller stands round the rig at (0, 6): just behind the end of his rope (venice.pile_rig: ends at 2.4 m, same angles)"""
    a = math.pi * (.15 + .7 * i / (n - 1)); return (round(rad * math.cos(a), 3), round(6 - .35 - rad * math.sin(a), 3))

# 1  the odd thing, in motion from the first frame: down from a house, through the canal's edge, into the forest it stands on
shot('look', 'section_day', [cam((-.6, -17.0, 8.5), (-.6, 0, 6.0), 28), cam((-.4, -12.5, -2.2), (-.4, 0, -2.6), 28)], [SEC(stage=5, lit=.1)], size='EWS', on=(1, 'upside'), mood='hook_mystery', closeup=True,
     sfx=[['water lap', .02, -18], ['reversed swell', .45, -16]], fxs=[fx('rise', (3.6, .4, -1.6), .5, col=[.8, 1.0, 1.2])])
# 2  islands of soft mud, from the air at dawn: a handful of people, the whole lagoon
shot('establish', 'lagoon_dawn', [cam((7.5, -9.5, 4.2), (-.5, 6, 1.3), 24), cam((6.6, -8.0, 3.6), (-.8, 6, 1.3), 24)], [thing('rig', 'pile_rig', (0, 6), ISLAND_Z, ram=.3), thing('hut', 'stone_hut', (-5.2, 2.8), ISLAND_Z - .05, sink=0.0)], subject='island', size='EWS', mood='hook_mystery',
     sfx=[['gulls', .05, -20], ['water lap', .1, -20]], piero=man(3.2, 3.0, act='idle', expr='neutral', look=(0, 6), z=ISLAND_Z), toni=man(-2.8, 3.2, act='idle', expr='neutral', look=(0, 6), z=ISLAND_Z))
# 3  a stone house on bare mud simply sinks: low, beside it, as it goes
shot('discover', 'lagoon_dawn', [cam((-.6, -5.6, 1.1), (-4.2, 2.6, 1.4), 24), cam((-.9, -4.6, 1.0), (-4.4, 2.6, 1.2), 24)], [thing('hut', 'stone_hut', (-5.2, 2.8), ISLAND_Z - .05, [BEAT(0, sink=0.0), EASE(F(2, 'stone'), .9, sink=1.0)], sink=0.0)],
     subject='hut', size='WS', on=(2, 'sink'), mood='chaos_comedy', sfx=[['low rumble', .2, -14], ['mud squelch', .6, -12]], fxs=[fx('dust', (-5.2, 2.8, ISLAND_Z + .1), .8, t=.9)],
     toni=man(-2.6, 1.4, act='shocked_jump', expr='shock', look=(-5.2, 2.8), z=ISLAND_Z, head3q=True))
# 4  the question, on the master builder's face
shot('hold', 'lagoon_dawn', [cam((1.75, 1.55, 2.05), (1.1, 4.0, 1.95), 40)], [], subject='maestro', size='MCU', mood='silence_drop', closeup=True, fstop=2.8, sfx=[['paper page', .3, -16]],
     maestro=man(1.1, 4.0, act='think', expr='worried', look=(1.5, 1.0), z=ISLAND_Z, head3q=True, held=held('paper', 'L', 1.2), grip='fist'))
# 5  a mountain of trees: the valley, a man with an axe, chips flying
shot('discover', 'valley', [cam((-1.2, -3.0, 1.5), (-4.0, 6.0, 2.2), 26), cam((-1.8, -1.6, 1.45), (-4.0, 6.0, 1.9), 26)], [], subject='piero', size='WS', mood='reveal_wonder', sfx=[['axe chop', .25, -12], ['axe chop', .65, -12], ['birdsong', .0, -22]],
     fxs=[fx('debris', (-3.6, 5.6, .9), .5, t=.25), fx('debris', (-3.6, 5.6, .9), .5, t=.65)], piero=man(-4.2, 5.2, act='push', expr='determined', look=(-3.6, 5.7), head3q=True, held=held('axe', 'R', 1.2), grip='fist'))
# 6  down the rivers: straight down over the logs, travelling with the water
shot('follow', 'valley', [cam((.6, -1.0, 13.0), (0, 6.0, 0), 24), cam((.6, 14.0, 13.0), (0, 21.0, 0), 24)], [], subject='river', size='EWS', mood='reveal_wonder', sfx=[['river', .0, -16]])
# 7  sharpened to a point and driven in: low, at the mud
shot('discover', 'lagoon_dawn', [cam((4.2, -2.2, 1.25), (2.6, 1.1, 1.2), 30), cam((3.9, -1.5, 1.05), (2.6, 1.1, 1.0), 30)], [thing('pile1', 'pile', (2.5, 1.0), ISLAND_Z, [BEAT(0, driven=0.0), EASE(F(6, 'driven'), .5, driven=.3)], driven=0.0)],
     subject='pile', size='CU', on=(6, 'mud'), mood='chaos_comedy', closeup=True, sfx=[['mud squelch', .6, -10]], fxs=[fx('splash', (2.5, 1.0, ISLAND_Z + .05), .35, t=.6, col=[.45, .35, .25])],
     bepi=man(2.9, 1.6, act='push', expr='gritted', look=(2.5, 1.0), z=ISLAND_Z, head3q=True, hands=HANDS(R=(-.2, 1.3), L=(-.3, 1.25)), grip='fist'))
# 8  the pile drivers haul the ram up and let it fall: the camera walks round them, "Again!", thump
RIG = [BEAT(0, ram=0.0), EASE(F(7, 'hauled', .05), 1.5, ram=1.0), EASE(F(8, 'thump', .06), .1, 'line', ram=0.0)]
PULL = lambda i, **k: man(*ring(i), act='pull', expr=('gritted', 'determined', 'gritted', 'happy')[i], look=(0, 5.65), z=ISLAND_Z, head3q=True, held=held('rope_end', 'R', 1.0), grip='fist', **k)
shot('look', 'lagoon_dawn', [cam((-5.2, -1.2, 2.2), (0, 5.2, 1.9), 28), cam((3.8, -1.6, 1.8), (0, 5.6, 2.4), 28)], [thing('rig', 'pile_rig', (0, 6), ISLAND_Z, RIG, ram=0.0, ropes=4)], subject='rig', size='WS', on=(8, 'thump'), mood='chaos_comedy',
     sfx=[['rope creak', .15, -14], ['work song', .2, -18], ['heavy thud', .93, -6]], fxs=[fx('dust', (0, 6, ISLAND_Z + 1.0), 1.0, t=round(when(8, 'thump') - CUTS[7], 3))],
     **{w: PULL(i) for i, w in enumerate(WORKERS)}, maestro=man(-3.4, 3.2, act='point', expr='angry', look=(0, 6), z=ISLAND_Z, head3q=True, grip='point'))
quote('maestro', 8, 'again', 'again')
# 9  until the point hits hard clay: inside the cut, down a pile to its tip
shot('look', 'section_day', [cam((-2.6, -6.5, -2.6), (-2.6, 0, -3.2), 28), cam((-2.6, -5.2, -3.9), (-2.6, 0, -4.5), 28)], [SEC(stage=1)], size='MS', on=(8, 'clay'), mood='micro_creepy', sfx=[['heavy thud', .1, -10], ['low rumble', .5, -18]])
# 10  side by side, nine in a square metre: straight down on the heads, a man among them for size
shot('discover', 'lagoon_dawn', [cam((-6.4, 8.4, 6.2), (-6.4, 9.5, 0), 35), cam((-6.4, 8.8, 4.8), (-6.4, 9.5, 0), 35)], [], subject='grid', size='HIGH', mood='reveal_wonder', sfx=[['wood knock', .3, -16], ['wood knock', .6, -16]],
     nane=man(-5.9, 10.6, act='proud', expr='proud', look=(-6.2, 7.0), z=ISLAND_Z + .25, head3q=True))
# 11  a pincushion the size of a city: high over the canal and its roofs, golden evening
shot('establish', 'canal_gold', [cam((1.2, -9, 10.5), (0, 30, 2), 24), cam((1.0, -6.5, 9.5), (0, 30, 2), 24)], [], subject='canal', size='EWS', mood='reveal_wonder', sfx=[['bell toll', .3, -20], ['water lap', .0, -22]])
# 12  the long take: tops cut level, planks, stone, walls, each on its word, the camera rising with them
BUILD = [BEAT(0, stage=1), BEAT(F(10, 'level', .1), stage=2), BEAT(F(10, 'planks', .1), stage=3), BEAT(F(10, 'stone', .1), stage=4), BEAT(F(10, 'walls', .1), stage=5)]
shot('look', 'section_day', [cam((-1.6, -10.5, -2.4), (-1.6, 0, -2.0), 28), cam((-1.2, -14.5, 3.4), (-1.2, 0, 3.0), 28)], [SEC(*BUILD, stage=1)], size='WS', on=(10, 'walls'), mood='reveal_wonder',
     sfx=[['saw', .05, -16], ['wood knock', .4, -12], ['stone thud', .58, -10], ['stone thud', .82, -12]])
# 13  the Rialto: low on the water, gliding toward the arch
shot('discover', 'canal_gold', [cam((-.8, 17.0, .25), (-.3, 30, 2.6), 28), cam((-.7, 21.5, .35), (-.3, 30, 2.8), 28)], [], subject='bridge', size='WS', mood='reveal_wonder', sfx=[['water lap', .0, -16], ['bell toll', .5, -22]],
     conte=man(-.5, 30, act='walk', expr='smug', look=(-.5, 27), z=2.36, head3q=True, moves=[BEAT(0, pos=[-.9, 30.2, 2.36]), EASE(0, 1.0, 'line', pos=[.2, 29.9, 2.36])]))
# 14  everybody knows that: a gentleman, very sure, on the water's edge
shot('hold', 'canal_gold', [cam((4.9, 5.6, 1.68), (5.5, 8.0, 1.62), 40)], [], subject='conte', size='MCU', mood='chaos_comedy', closeup=True, fstop=2.8, sfx=[['sniff', .5, -16]],
     conte=man(5.5, 8.0, act='idle_smug', expr='smug', look=(4.8, 5.0), head3q=True))
# 15  so why is it still standing: back and up until the whole canal and its tower are in
shot('loss', 'canal_gold', [cam((3.6, 5.0, 1.8), (1.0, 22, 3.2), 28), cam((3.0, -1.5, 3.8), (.6, 26, 9.0), 28)], [], subject='canal', size='WS', mood='silence_drop', sfx=[['low swell', .2, -18]])
# 16  no air down there; the fungi live above the water, where there is
shot('look', 'section_day', [cam((-1.4, -7.0, -2.4), (-.8, 0, -2.4), 28), cam((2.0, -5.6, .4), (2.9, .35, .1), 28)], [SEC(stage=5, fungi=True)], size='MS', on=(14, 'air'), mood='micro_creepy',
     sfx=[['bubbles', .1, -16], ['low rumble', .3, -22]], fxs=[fx('rise', (3.4, .3, -1.8), .6, col=[.8, 1.0, 1.2]), fx('rise', (4.6, .3, -2.0), .5, col=[.8, 1.0, 1.2])])
# 17  the calm hold before the turn: close on one pile, a few bacteria, very slowly
shot('hold', 'section_day', [cam((-2.0, -2.6, -2.35), (-2.0, 0, -2.45), 40)], [SEC(stage=5, bugs=True)], size='CU', mood='silence_drop', closeup=True, fstop=4.0, sfx=[['room tone', .0, -24], ['wet lick', .5, -20]],
     fxs=[fx('germs', (-2.0, -.12, -2.3), .16, n=3), fx('germs2', (-1.7, -.12, -2.7), .14, n=2)])
# 18  the water drops, air gets in, the rot runs
ROT = [BEAT(0, water=1.0, rot=0.0), EASE(F(16, 'drops', .1), .7, water=.1), EASE(F(16, 'rot', .1), .5, rot=1.0)]
shot('discover', 'section_dusk', [cam((1.0, -14.0, .2), (1.0, 0, -1.0), 28), cam((.8, -12.0, 0.0), (.8, 0, -1.0), 28)], [SEC(*ROT, stage=5, water=1.0)], size='WS', on=(16, 'rot'), mood='micro_creepy', sfx=[['drain', .2, -14], ['creak', .75, -12]])
# 19  next time you walk across Venice: tonight, a visitor on the fondamenta
shot('follow', 'canal_night', [cam((4.2, 2.6, 1.5), (5.6, 8.0, 1.35), 32), cam((4.3, 1.1, 1.5), (5.6, 6.6, 1.35), 32)], [], subject='tourist', size='MS', mood='silence_drop', sfx=[['footsteps on stone', .05, -16], ['water lap', .0, -20]],
     tourist=man(5.6, 8.6, act='walk', expr='happy', look=(5.6, 3.0), head3q=True, held=held('phone', 'R', 1.0), grip='fist', moves=[BEAT(0, pos=[5.6, 8.6, 0.0]), EASE(0, 1.0, 'line', pos=[5.6, 6.9, 0.0])]))
# 20  under your feet: the first picture again, at night, down into the forest standing on its head
shot('look', 'section_night', [cam((-.6, -17.0, 8.5), (-.6, 0, 6.0), 28), cam((-.4, -12.5, -2.2), (-.4, 0, -2.6), 28)], [SEC(stage=5, lit=.6)], size='EWS', on=(18, 'head'), mood='hook_mystery', closeup=True,
     sfx=[['water lap', .02, -18], ['low swell', .5, -16]], fxs=[fx('rise', (3.6, .4, -1.6), .5, col=[.8, 1.0, 1.2])])
assert len(SHOTS) == len(AT), (len(SHOTS), len(AT))
for a, b in zip(SHOTS, SHOTS[1:]): a['join'] = 'dissolve' if a['location'] != b['location'] else 'cut'
assert min(s['duration'] for s in SHOTS) >= .9, [(s['id'], s['duration']) for s in SHOTS if s['duration'] < .9]

# places: the same built kind under different light is a different place
WORK = {w: [[-3, 0, ISLAND_Z], [3, 7, ISLAND_Z + 1.9]] for w in WORKERS}
places = dict(section_day=('section_yard', 'golden_hour', dict(section=[[-6, 0, -5], [6, 4, 10]])), section_dusk=('section_yard', 'sunset', dict(section=[[-6, 0, -5], [6, 4, 10]])),
              section_night=('section_yard', 'night', dict(section=[[-6, 0, -5], [6, 4, 10]])),
              lagoon_dawn=('lagoon', 'dawn', dict(island=[[-8, 0, 0], [8, 12, 5]], hut=[[-6.9, 1.5, 0], [-3.5, 4.1, 3.2]], maestro=[[.6, 3.6, ISLAND_Z], [1.6, 4.4, 2.3]], pile=[[2.3, .8, 0], [2.7, 1.2, 3.6]], rig=[[-2.5, 3, 0], [2.5, 7, 5.4]], grid=[[-8.8, 7.6, 0], [-4.0, 11.2, .6]], **WORK)),
              valley=('timber_valley', 'bright_day', dict(piero=[[-4.7, 4.8, 0], [-3.7, 5.6, 1.9]], river=[[-2.5, 0, 0], [2.5, 40, 1]])),
              canal_gold=('venice_canal', 'golden_hour', dict(canal=[[-4, 0, -.5], [7, 60, 14]], bridge=[[-5, 27.8, -.5], [4.5, 32.2, 3.6]], conte=[[4.9, 7.6, 0], [6.1, 8.4, 1.9]])),
              canal_night=('venice_canal', 'night', dict(tourist=[[5.1, 6.4, 0], [6.1, 9.0, 1.8]])))
LIT = dict(canal_night=.5, section_night=.6)
for name, (kind, theme, subjects) in places.items():
    mine = [s for s in SHOTS if s['location'] == name]
    spec = dict(id=name, template='env', seed=7, res=[540, 960], samples=24, assets=[], cast_dir=W + '/cast', zfight_fix=False, zfight=False, scene_gate=False, bounds=None, env=dict(kind=kind, opts=dict(lit=LIT.get(name, 0.0)) if kind != 'timber_valley' else {}),
                clear_view=False, theme=theme, subjects=subjects,
                shots=[dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose='', camera=dict(loc=s['camera']['loc'], target=s['camera']['tgt'], lens=s['camera']['lens'], fstop=s['camera']['fstop'], focus=s['camera']['focus']), faces=[], also=[], assets=s['assets'], narration='', chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for s in mine])
    json.dump(spec, open(f'{W}/scene_specs/{name}.json', 'w'), indent=1)
json.dump(dict(shots=SHOTS, total_s=END, storyboard=True), open(W + '/shots.json', 'w'), indent=1); json.dump(CAST, open(W + '/cast.json', 'w'), indent=1); json.dump(SAID, open(W + '/words.json', 'w'))
EV = [dict(shot=s['id'], sound=n, t=round(max(0, s['start'] + f * s['duration']), 3), level_db=db) for s in SHOTS for n, f, db in s['sfx']]
J, ROWS = .22, []
for s in SHOTS:
    if ROWS and ROWS[-1][2] == s['mood']: ROWS[-1][1] = s['start'] + s['duration']
    else: ROWS.append([max(0, s['start'] - J), s['start'] + s['duration'], s['mood']])
for a, b in zip(ROWS, ROWS[1:]): a[1] = b[0]
json.dump(dict(total_s=END, events=EV, ambience={p: ('lagoon wind' if 'lagoon' in p else 'forest' if p == 'valley' else 'canal') for p in places}, music=dict(mood='playful', answer=None, rows=[[round(a, 3), round(b, 3), m] for a, b, m in ROWS])), open(W + '/audio.json', 'w'), indent=1)
json.dump([dict(id=s['id'], beat=s['beat_intent'], start=s['start'], dur=s['duration'], still=s['still'], line=s['line']) for s in SHOTS], open(W + '/board.json', 'w'), indent=1)
print(len(SHOTS), 'shots', END, 's')
