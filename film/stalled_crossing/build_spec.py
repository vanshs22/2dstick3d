"""Builds the shared film spec for 'The Wrong Way' (stalled car on a level crossing) - the one source both renderers read.
Run: python3 build_spec.py  -> writes story/narration/characters/locations/props/scenes/shots/camera/lighting/render_config .json here.
World layout (metres, z up): track along X at y=0, train travels +X (arrives from -X). Road along Y, 7 m wide, surface z=0.395 (flush with rail heads).
Stalled car centred (0, 0.2), nose +Y, US left-hand drive (driver on the -X side = the side the train comes from).
Blue emergency (ENS) sign on the verge at (-5.1, -5.6) facing the road. Barrier arms pivot at (4.4, -4.2) and (-4.4, 4.2).
Actors: `face` is a world point the body turns to (yaw is derived, never typed); `seat` puts an actor in the car."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
WPS = 2.8   # narration pace measured on the reference transcripts (REFERENCE_FILM_BIBLE section 1: 2.6-3.2 words/s)
TRAIN_DIR = (-60.0, 0.0)   # a point down the line where the train comes from

def A(pos=None, face=None, act='stand', expr='neutral', **k):
    d = dict(act=act, expr=expr, **k)
    if pos is not None: d['pos'] = pos
    if face is not None: d['face'] = face
    return d
SEATED = {'dad': A(seat='driver', act='sit_drive', expr='neutral'), 'maya': A(seat='passenger', act='sit_drive', expr='happy')}
def seated(dad_expr, maya_expr): return {'dad': A(seat='driver', act='sit_drive', expr=dad_expr), 'maya': A(seat='passenger', act='sit_drive', expr=maya_expr)}

S = []
def sh(scene, nar, chars, size, angle, move, cam, objective, state, must=(), keys=(), comp='', transition='cut', min_dur=1.4, cutaway=(), light='key'):
    S.append(dict(id=f'shot_{len(S) + 1:03d}', scene=scene, narration=nar, characters=chars, size=size, angle=angle, movement=move, camera=cam,
                  visual_objective=objective, state=state, must_see=list(must), keys=list(keys), composition=comp, transition=transition,
                  min_dur=min_dur, cutaway=list(cutaway), lighting=light))
C = lambda loc, tgt, lens, fstop=8.0: dict(loc=loc, tgt=tgt, lens=lens, fstop=fstop)
ST = lambda train_x=-400, car='stalled', barrier='up', lamps=False, **k: dict(train_x=train_x, car=car, barrier=barrier, lamps=lamps, **k)
RUN_TO = (-40.0, -22.0)   # toward the train AND away from the rails

# --- SC01 hook (flash-forward): the image the whole film explains ---
sh('sc01_hook', "When their car died on a level crossing,",
   {'dad': A([-3.2, -3.4], RUN_TO, 'run', 'fearful', t=0.25), 'maya': A([-2.6, -3.9], RUN_TO, 'run', 'fearful', t=0.75)},
   'EWS', 'high aerial', 'slow drift down', C([14, 1.5, 9], [-40, -1, 0], 24, 16), 'geography: car on the rails, train coming, two figures running toward it',
   ST(-120, barrier='down', lamps=True, steam=True), must=['car', 'train'], comp='car lower third, track leads to the train smoke upper left')
sh('sc01_hook', "Maya's dad grabbed her hand",
   {'dad': A([-1.4, -2.5], [-0.2, -4.5], 'reach', 'fearful', target=[-0.8, -2.75, 0.95]), 'maya': A([-0.2, -2.6], [-1.4, -4.5], 'hold_hand', 'surprised', target=[-0.8, -2.75, 0.95])},
   'MS', 'eye level', 'handheld push-in', C([-0.8, -7.6, 1.75], [-0.8, -2.6, 1.45], 30, 4.0), 'action: he takes her hand behind the stalled car',
   ST(-100, barrier='down', lamps=True, steam=True), must=['dad', 'maya'],
   keys=[dict(name='start', characters={'dad': A(act='stand', expr='fearful')}), dict(name='action'), dict(name='end', characters={'dad': A([-1.6, -2.7], RUN_TO, 'run', 'fearful', t=0.2, target=None)})],
   comp='dad left third, Maya right third, car behind them')
sh('sc01_hook', "and ran straight toward the oncoming train.",
   {'dad': A([-5.0, -4.5], [-60, -14], 'run', 'fearful', t=0.25), 'maya': A([-4.4, -4.9], [-60, -14], 'run', 'fearful', t=0.75)},
   'WS', 'low, behind them', 'tracking follow', C([1.5, -2.8, 1.2], [-38.5, -9.2, 2.0], 22, 5.6), 'hook image: two small figures running at a train',
   ST(-75, barrier='down', lamps=True, steam=True), must=['dad', 'maya', 'train'], comp='runners lower centre, the train head-on between them')
# --- SC02 the stall ---
sh('sc02_stall', "Seconds earlier, the engine had coughed", {},
   'CU', 'ground level', 'slow push-in', C([-3.4, 2.4, 0.75], [-0.76, 0.95, 0.5], 28, 4.0), 'insert: front wheel stopped on the crossing, rail under the car, smoke from the bonnet',
   ST(barrier='up', bonnet_smoke=True), must=[], comp='rail runs across the frame, wheel fills the right half', min_dur=1.8)
sh('sc02_stall', "and stopped, right between the rails.", seated('worried', 'neutral'),
   'WS', 'eye level, front', 'static', C([0.0, 10.5, 1.3], [0.0, 0.2, 0.95], 45, 8.0), 'car head-on in the middle of the crossing, both inside',
   ST(barrier='up'), must=['car', 'dad', 'maya'], comp='car centred, rails across under it')
sh('sc02_stall', "The bells started.", {},
   'CU', 'low', 'static, lamps flash', C([-1.6, 1.2, 1.9], [-4.0, 2.8, 2.55], 50, 2.8), 'insert: twin red lamps lit on the crossbuck post',
   ST(barrier='up', lamps=True), must=['signal'], comp='lamps upper third, sky behind', min_dur=1.2)
sh('sc02_stall', "The barriers came down.", seated('worried', 'fearful'),
   'MS', 'low', 'tilt down with the arm', C([3.6, -9.6, 1.1], [1.2, -2.6, 1.3], 32, 5.6), 'action: the arm lowers across the road behind the car',
   ST(barrier='down', lamps=True), must=['car', 'barrier'],
   keys=[dict(name='start', state={'barrier': 0.35}), dict(name='action', state={'barrier': 0.6}), dict(name='end', state={'barrier': 'down'})],
   comp='arm sweeps the diagonal, car mid-frame', min_dur=1.4)
# --- SC03 the train ---
sh('sc03_train', "Down the line, a steam train whistled.", {},
   'EWS', 'low, telephoto', 'slow push', C([-42, -8, 1.7], [-130, 0, 3.0], 85, 8.0), 'reveal: the train coming, steam, autumn hills',
   ST(-130, barrier='down', lamps=True, steam=True), must=['train'], comp='loco centre, rails converge to it')
# --- SC04 inside the car ---
sh('sc04_inside', "He tried the key once.", seated('worried', 'fearful'),
   'MCU', 'inside, from the centre console', 'push-in', C([0.15, 1.05, 1.78], [-0.44, 0.22, 1.62], 22, 3.5), 'tension: dad at the wheel, roof and dome light over him (ref car 015)',
   ST(-90, barrier='down', lamps=True, steam=True), must=['dad'], comp='dad under the roof lining, A-pillar and steering wheel framing him')
sh('sc04_inside', "Then he stopped trying.", seated('angry', 'fearful'),
   'CU', 'inside, from the dashboard', 'static', C([-0.1, 1.0, 1.7], [-0.44, 0.22, 1.62], 32, 2.8), 'decision on his face (ref car 017)',
   ST(-80, barrier='down', lamps=True), must=['dad'], comp='face fills the upper half')
sh('sc04_inside', "Get out. Now.", seated('angry', 'fearful'),
   'MCU', 'inside, over Maya\'s shoulder', 'quick push', C([0.45, 1.05, 1.72], [-0.44, 0.22, 1.62], 22, 3.5), 'dialogue line: his order, her shoulder and hat in the foreground',
   ST(-75, barrier='down', lamps=True), must=['dad'], comp='dad on the left two thirds, Maya\'s hat edge frames the right', min_dur=1.4)
# --- SC05 the wrong instinct ---
sh('sc05_wrongway', "Maya pulled the other way, down the line. Dad, it's coming!",
   {'maya': A([2.7, -2.2], [30, -3], 'run', 'fearful', t=0.25, target=[2.0, -2.25, 0.95]), 'dad': A([1.3, -2.3], [2.7, -2.2], 'hold_hand', 'angry', target=[2.0, -2.25, 0.95])},
   'MS', 'eye level', 'static, slight handheld', C([2.6, 4.4, 1.5], [2.0, -2.2, 1.0], 32, 4.5), 'the wrong instinct: she pulls away from the train, he pulls toward it',
   ST(-60, barrier='down', lamps=True, steam=True), must=['dad', 'maya'], comp='tug of war across the frame')
sh('sc05_wrongway', "But he kept running toward it, off to the side, away from the rails.",
   {'dad': A([-6.6, -6.4], RUN_TO, 'run', 'angry', t=0.3), 'maya': A([-6.0, -6.9], RUN_TO, 'run', 'fearful', t=0.8)},
   'WS', 'high angle', 'crane up', C([14, -22, 18], [-1.1, -8.9, 0], 18, 11), 'geography of the escape: toward the train AND away from the rails',
   ST(-40, barrier='down', lamps=True, steam=True), must=['dad', 'maya', 'car'],
   keys=[dict(name='start', characters={'dad': A([-2.2, -2.6]), 'maya': A([-1.6, -3.1])}), dict(name='action'), dict(name='end', characters={'dad': A([-10.5, -9.6]), 'maya': A([-9.9, -10.1])}, state={'train_x': -30})],
   comp='diagonal escape line, car and train both in frame')
# --- SC06 impact ---
sh('sc06_impact', "The train hit the car", {'driver': A(cab=True, act='recoil', expr='fearful')},
   'MCU', 'eye level, cab side', 'shake', C([-14.5, -4.0, 3.4], [-18.6, -0.62, 3.4], 40, 4.0), 'the driver sees it too late through the open cab side',
   ST(-16, barrier='down', lamps=True, steam=True), must=['driver'], comp='driver in the cab cut-out, boiler leading to the car')
sh('sc06_impact', "and threw every piece forward, down the line,", {},
   'WS', 'low, side', 'static, debris passes', C([-40, -9, 10], [6, 0, 0.5], 24, 11), 'mechanism: debris flies the way the train goes',
   ST(-7.6, barrier='down', lamps=True, steam=True), must=['train'],
   keys=[dict(name='start', state={'train_x': -14}), dict(name='contact', state={'train_x': -7.6}), dict(name='debris', state={'train_x': 4.0, 'car': 'debris'})],
   comp='train left, debris spray right')
sh('sc06_impact', "exactly where Maya wanted to run.",
   {'dad': A([-12.0, -12.0], [20, 2], 'stand', 'worried'), 'maya': A([-11.3, -12.5], [20, 2], 'stand', 'surprised')},
   'MS', 'eye level, reverse on their faces', 'slow push', C([-6.2, -9.0, 1.6], [-11.6, -12.3, 1.55], 35, 4.0), 'realisation: their faces as they look down the line at the wreck',
   ST(45, car='debris', barrier='down', lamps=True, steam=True), must=['dad', 'maya'], comp='two faces looking past camera toward the wreck')
# --- SC07 explanation ---
sh('sc07_explain', "You see, a train can't swerve,", {},
   'EWS', 'high oblique', 'static', dict(loc=[-28, -40, 46], tgt=[-4, -2, 0], lens=24, fstop=16), 'explanation: the danger zone ahead of the train, the safe zone toward it and away from the rails',
   ST(-30, zones=True, steam=True), must=['car', 'train'], comp='track diagonal, red zone ahead of the train, green zone beside and behind, hills on the horizon')
sh('sc07_explain', "and it can't stop quickly.", {},
   'WS', 'low, side', 'tracking with the train', C([42, -15, 1.3], [52, 0, 2.2], 32, 8.0), 'the braking train sliding past',
   ST(50, car='debris', steam=True, barrier='down'), must=['train'], comp='loco crossing the frame left to right')
sh('sc07_explain', "Whatever it hits flies the way it's going.", {},
   'WS', 'ground level, along the rails', 'static', C([6.0, -4.2, 1.4], [22, 0, 0.3], 35, 8.0), 'debris strewn ahead along the line',
   ST(75, car='debris', barrier='down'), must=['debris'], comp='rails lead the eye to the debris and the stopped train')
# --- SC08 the rule ---
sh('sc08_rule', "So you run toward the train and away from the tracks.",
   {'dad': A([-11.6, -11.8], [-30, -9], 'point', 'neutral', target=[-30, -9, 1.4]), 'maya': A([-10.6, -12.4], [-11.6, -11.8], 'stand', 'thinking')},
   'MS', 'eye level, two-shot', 'slow arc', C([-9.8, -17.2, 1.45], [-11.2, -12.0, 1.2], 35, 4.0), 'the rule, shown with a gesture',
   ST(75, car='debris', barrier='down'), must=['dad', 'maya'], comp='dad points out of frame left, Maya watches')
# --- SC09 the call ---
sh('sc09_call', "Then he called the number on the blue sign by the crossing,",
   {'dad': A([-4.6, -4.7], [-5.1, -5.6], 'point', 'neutral', target=[-5.1, -5.6, 1.9]), 'maya': A([-3.4, -4.4], [-5.1, -5.6], 'stand', 'neutral')},
   'MS', 'eye level, three-quarter front', 'pan with the walk', C([-2.2, -8.8, 1.55], [-4.7, -5.4, 1.5], 30, 5.6), 'second rule: call the number on the sign',
   ST(75, car='debris', barrier='down'), must=['dad', 'ens'],
   keys=[dict(name='walk', characters={'dad': A([-2.9, -6.9], [-5.1, -5.6], 'walk', 'neutral', t=0.3)}), dict(name='phone')],
   comp='sign and dad on the right third')
sh('sc09_call', "so the railway could stop the next train.", {},
   'CU', 'eye level', 'static', C([-2.4, -5.6, 2.0], [-5.1, -5.6, 2.0], 32, 4.0), 'insert: the sign with the number and crossing ID, readable',
   ST(75, car='debris', barrier='down'), must=['ens'], comp='sign fills the frame centre')
# --- SC10 payoff ---
sh('sc10_end', "Maya still thinks his rules are embarrassing.",
   {'maya': A([-3.6, -6.6], [-1.8, -8.6], 'stand', 'smug'), 'dad': A([-4.0, -4.5], [-5.1, -5.6], 'phone', 'neutral')},
   'MCU', 'slightly low', 'push-in', C([-1.9, -8.7, 1.05], [-3.6, -6.6, 1.1], 50, 2.8), 'character beat: her eye-roll',
   ST(75, car='debris', barrier='down'), must=['maya'], comp='Maya large, dad soft behind')
sh('sc10_end', "She also knows every one of them.",
   {'dad': A([-1.2, -14.0], [-1.2, -40], 'walk', 'happy', t=0.2), 'maya': A([-0.4, -14.3], [-0.4, -40], 'walk', 'happy', t=0.7)},
   'WS', 'eye level, in front', 'pull back', C([-0.8, -22.0, 0.85], [-0.8, -8.0, 1.75], 42, 10.0), 'payoff: walking home together, the crossing behind them',
   ST(400, car='debris', barrier='up'), must=['dad', 'maya'], comp='two figures on the road centre, crossing behind', transition='fade out', min_dur=2.2)

# --- storyboard schema fields (skill/rick-stickman-blender/film_spec/SCHEMA.md): what the viewer SEES at each narration line, the feeling, the sound
EVENTS = [   # (visual_event, emotion, sfx, narration_relation)
 ('the stalled car sits on the rails while two small figures run toward the oncoming train', 'dread', ['wind', 'distant horn'], 'illustrates'),
 ('his hand closes around her hand behind the car', 'urgency', ['cloth', 'bells far'], 'illustrates'),
 ('the two figures run straight at the train on the track', 'shock', ['footsteps', 'rumble'], 'illustrates'),
 ('the engine coughs: smoke from the bonnet, the front wheel stops on the rail', 'unease', ['engine cough', 'stall'], 'precedes'),
 ('the car stands motionless between the rails, both inside', 'trapped', ['tick of cooling metal'], 'illustrates'),
 ('the twin red lamps on the signal post begin to flash while the bell rings', 'alarm', ['crossing bell'], 'illustrates'),
 ('the barrier arm lowers across the road behind the car', 'inevitability', ['barrier motor', 'bell'], 'illustrates'),
 ('a steam train comes round the line with steam and a whistle, far away', 'rising threat', ['steam whistle'], 'illustrates'),
 ('his hand turns the key once; the dome light shows his tense face', 'tension', ['starter click'], 'illustrates'),
 ('his hand drops from the key and his face goes still', 'resignation', ['silence'], 'illustrates'),
 ('he turns to her and mouths the order; both faces readable', 'command', ['bell'], 'illustrates'),
 ('she pulls away down the line while he pulls her toward the train', 'conflict', ['bell', 'her cry'], 'illustrates'),
 ('he runs toward the train and off to the side, away from the rails', 'purpose', ['footsteps'], 'contrasts'),
 ('the train strikes the car; the driver sees it too late through the cab side', 'impact', ['crash', 'brakes'], 'illustrates'),
 ('wreckage flies forward along the line, the way the train was going', 'violence', ['debris'], 'illustrates'),
 ('their faces as they look down the line at the wreck where she wanted to run', 'realisation', ['ringing silence'], 'illustrates'),
 ('a diagram-like view: danger zone ahead of the train, safe zone beside the track', 'clarity', ['low drone'], 'illustrates'),
 ('the braking train slides past, unable to stop', 'weight', ['brake screech'], 'illustrates'),
 ('debris strewn ahead along the line', 'consequence', ['settling metal'], 'illustrates'),
 ('he gestures: toward the train, away from the tracks', 'instruction', ['wind'], 'illustrates'),
 ('he reads the number off the blue sign and phones it', 'responsibility', ['phone tones'], 'illustrates'),
 ('close on the blue sign: the number and crossing ID, readable', 'focus', ['click'], 'follows'),
 ('Maya rolls her eyes at him', 'wry', ['sigh'], 'contrasts'),
 ('father and daughter walk home on the road, the crossing behind them', 'relief', ['birdsong'], 'illustrates'),
]
assert len(EVENTS) == len(S), (len(EVENTS), len(S))
for s_, (ve, em, sf, rel) in zip(S, EVENTS): s_.update(purpose=s_['visual_objective'], subject=', '.join(s_['must_see']) or s_['visual_objective'].split(':')[0], environment=s_['location'] if 'location' in s_ else s_['scene'], emotion=em, sfx=sf, narration_relation=rel, visual_event=ve)

REF = ['car/001', 'car/004', 'train/013', 'car/014', 'car/002', 'car/003', 'car/011', 'train/031', 'car/015', 'car/017', 'car/020', 'car/012',
       'car/010', 'train/024', 'train/003', 'train/022', 'car/022', 'train/015', 'car/013', 'car/011', 'car/004', 'car/021', 'car/017', 'train/004']   # look/framing reference per shot (docs/reference_analysis/reference_db.json)
t = 0.0
for s, r in zip(S, REF): s['ref'] = r
for s in S:
    s['start'] = round(t, 2); s['duration'] = round(max(s.pop('min_dur'), len(s['narration'].split()) / WPS + 0.2), 2); t += s['duration']
    s['location'] = 'loc_crossing_4417'
TOTAL = round(t, 2)

FILES = {
 'story.json': dict(id='wrong_way', title='The Wrong Way', logline="A dad drags his daughter toward an oncoming train, and it saves both their lives.",
   theme='Safety rules feel embarrassing until the moment they are the only thing that works.', audience='general, all ages', duration_s=TOTAL, aspect='9:16',
   facts=[dict(claim='If a vehicle stalls on the tracks, get everyone out immediately and away from the tracks, even if no train is visible.', source='https://oli.org/education-resources/driving-safety-tips'),
          dict(claim='Move toward the oncoming train and away from the tracks, so you are not hit by debris thrown forward on impact.', source='https://www.startribune.com/stuck-or-stalled-on-a-train-track-get-out-and-away-from-your-vehicle-fast/600351893'),
          dict(claim='Call the number on the blue and white Emergency Notification System sign and give the crossing ID.', source='https://oli.org/education-resources/driving-safety-tips'),
          dict(claim="Trains can't stop quickly or swerve.", source='https://oli.org/education-resources/driving-safety-tips')],
   not_claimed=['a specific escape angle (the 45-degree figure could not be verified)', 'a stopping distance in metres for this train'],
   structure=['hook: flash-forward of the wrong-looking act', 'rewind: how the car stalled', 'escalation: bells, barriers, train', 'turn: he gives up on the car',
              'conflict: her instinct vs his rule', 'impact: debris goes forward', 'You see: the mechanism', 'rule restated', 'second rule: the call', 'payoff closes the opening image']),
 'narration.json': dict(voice='warm narrator, light irony, 2.8 words/s', lines=[dict(shot=s['id'], start=s['start'], text=s['narration']) for s in S]),
 'characters.json': {
   'dad': dict(name='Dad', role='protagonist', source='kit cast card dump (skill/rick-stickman-3d -> skill/rick-stickman-blender/film_spec/wrong_way_cast)', scale_outside=1.25, scale_in_car=0.85,
               look='brown hat, round glasses, navy body, cream apron, red tie, white face', personality='rule-follower, calm under pressure', poses='kit_cast index: run/talk/point/phone/sit_chair x front/back/side'),
   'maya': dict(name='Maya', role='daughter, POV of the wrong instinct', source='kit cast card dump', scale_outside=1.25, scale_in_car=0.85, look='dark brown hair + ponytail, yellow body, white face', personality='sharp, eye-rolls at rules, learns fast'),
   'driver': dict(name='Engine driver', role='witness', source='kit cast card dump', scale_outside=1.25, look='navy cap and overalls')},
 'locations.json': {'loc_crossing_4417': dict(desc='rural single-line heritage railway crossing a two-lane country road, autumn', axes='track along +X (train travels +X), road along Y',
   anchors=dict(car=[0, 0.2, 0.395], ens_sign=[-5.1, -5.6, 0], barrier_a=[4.4, -4.2, 1.15], barrier_b=[-4.4, 4.2, 1.15], signal_a=[4.1, -2.8, 0], signal_b=[-4.1, 2.8, 0], safe_zone=[-12, -12, 0]),
   world='world_v2.build(preset=autumn, theme=warm_autumn): terrain + rail corridor, GN forest/bush/grass/flowers with per-shot masks (shot_mask), far ridges, clouds, sun, haze, grade')},
 'props.json': {'car': dict(builder='hero_assets.car3', dims_m=[4.47, 2.25, 1.86], states=['stalled', 'debris'], seats='hero_assets.CAR3_SEATS, cast at CAR_CAST_SCALE 0.85', glb='assets/catalogue.json storycar'), 'loco': dict(builder='rail_assets.locomotive + loco_details', dims_m=[13.6, 3.0, 4.9]),
   'carriage': dict(builder='hero_assets.carriage2', dims_m=[12.96, 2.88, 3.81]), 'steam': dict(builder='hero_assets.steam_plume', note='volume puffs, deterministic in t'), 'crossing': dict(builder='rail_assets.crossing(ens_side=-1)', states=dict(barrier=['up', 'down', '0..1'], lamps=[True, False])),
   'track': dict(builder='rail_assets.track(300)')},
 'scenes.json': [dict(id=k, shots=[s['id'] for s in S if s['scene'] == k]) for k in dict.fromkeys(s['scene'] for s in S)],
 'shots.json': dict(film='wrong_way', fps=30, aspect='9:16', total_s=TOTAL, shots=S),
 'camera.json': dict(grammar='docs/CAMERA_GRAMMAR.md', lens_guide=dict(establishing='18-30mm', story='32-50mm', portrait='50-85mm', telephoto_reveal='85mm'), sensor_fit='VERTICAL 36mm (9:16)',
   rules=['every shot has a visual objective', 'size changes by at least one step between cuts', 'escape direction always screen-left to keep the train side consistent', 'must_see subjects pass the camera_frame gate']),
 'lighting.json': dict(preset='autumn late afternoon', theme='warm_autumn (world_v2.THEMES)', look='AgX Punchy, mist haze on geometry, warm key / cool sky fill, cards graded apart (white faces stay white)', continuity='one sun and one theme for the whole film'),
 'animation.json': dict(note='per-shot motion plan; storyboard renders the key poses, an animation render is not approved yet',
   shots=[dict(shot=s['id'], camera_move=s['movement'], keys=[k['name'] for k in s['keys']] or ['main'], actors={c: d.get('act', 'stand') for c, d in s['characters'].items()},
               train=dict(x=s['state'].get('train_x'), wheels_and_rods='hero_assets.loco_motion(L, dist=train_x + 400)', steam='hero_assets.steam_plume(t=shot start)') if s['state'].get('train_x', -400) > -400 else None,
               crossing=dict(barrier=s['state'].get('barrier'), lamps=s['state'].get('lamps'), driver='hero_assets.crossing_anim')) for s in S]),
 'audio.json': dict(voice=dict(style='warm narrator, light irony', pace_wps=WPS, lines=[dict(shot=s['id'], start=s['start'], text=s['narration']) for s in S]),
   sfx=[dict(at='shot_004', cue='engine cough, splutter, silence'), dict(at='shot_006', cue='crossing bells, loop to shot_013'), dict(at='shot_007', cue='barrier motor whirr'),
        dict(at='shot_008', cue='steam whistle, distant chuff'), dict(at='shot_009', cue='starter motor click x1'), dict(at='shot_014', cue='brakes screech, horn'),
        dict(at='shot_015', cue='impact crunch, debris rain'), dict(at='shot_021', cue='phone dial tone'), dict(at='shot_024', cue='birdsong, wind in leaves')],
   ambience='autumn countryside wind, birds; inside the car muffled', music='none in the hook; soft piano from shot_020 to the end', mix='narration -14 LUFS, sfx under voice'),
 'subtitles.json': dict(style='ref captions: 1-2 words per beat, bold white, centre at 62 % height, black outline', cues=[
   dict(shot=s['id'], start=round(s['start'] + i * s['duration'] / max(1, (len(s['narration'].split()) + 1) // 2), 2),
        end=round(s['start'] + (i + 1) * s['duration'] / max(1, (len(s['narration'].split()) + 1) // 2), 2), text=' '.join(s['narration'].split()[2 * i:2 * i + 2]))
   for s in S for i in range((len(s['narration'].split()) + 1) // 2)]),
 'render_config.json': dict(storyboard=dict(engine='CYCLES', device='CPU', res=[720, 1280], samples=24, denoise=True, theme='warm_autumn', blender='4.2 (5.0 compatible via tools/bcompat.py)'), final=dict(res=[1080, 1920], fps=30, note='not approved yet - no animation render'))}
for nm, d in FILES.items(): json.dump(d, open(os.path.join(HERE, nm), 'w'), indent=1)
print(len(S), 'shots', TOTAL, 's', sum(max(1, len(s['keys'])) for s in S), 'frames')
