"""craft: the film-craft library. Each entry is a term a director would say, what it does to the viewer, when it earns its place, and the numbers that make it happen in our shot spec. Nothing here is prose only: `apply` changes the shot.
    in a story file:   dict(shot='MS', cam=..., craft=['low_angle', 'dolly_in'], ...)       film_spec applies them in order before the shot is compiled
    python3 studio/craft.py list [group]       python3 studio/craft.py find "make him look small"       python3 studio/craft.py coverage <names.txt>   (which terms of an outside word list we have, map, or leave out)
Term names are common film vocabulary; the list was cross-checked against promptingatlas.com (no licence stated there, so no text was copied). Definitions and numbers are ours."""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools')]
D = math.radians


# ---- camera arithmetic on dict(loc, target, lens, fstop, focus_on, roll)
def _v(c): return [c['target'][i] - c['loc'][i] for i in range(3)]
def _dist(c): return math.dist(c['loc'], c['target'])
def _right(c): x, y, _ = _v(c); n = math.hypot(x, y) or 1; return (y / n, -x / n)
def dolly(k):   # k < 1 nearer
    return lambda c: dict(c, loc=tuple(c['target'][i] - _v(c)[i] * k for i in range(3)))
def truck(m): return lambda c: dict(c, loc=(c['loc'][0] + _right(c)[0] * m, c['loc'][1] + _right(c)[1] * m, c['loc'][2]), target=(c['target'][0] + _right(c)[0] * m, c['target'][1] + _right(c)[1] * m, c['target'][2]))
def lift(m): return lambda c: dict(c, loc=(c['loc'][0], c['loc'][1], c['loc'][2] + m), target=(c['target'][0], c['target'][1], c['target'][2] + m))
def tilt(deg): return lambda c: dict(c, target=(c['target'][0], c['target'][1], c['target'][2] + _dist(c) * math.tan(D(deg))))
def pan(deg):
    def f(c): x, y, z = _v(c); a = D(-deg); return dict(c, target=(c['loc'][0] + x * math.cos(a) - y * math.sin(a), c['loc'][1] + x * math.sin(a) + y * math.cos(a), c['target'][2]))
    return f
def orbit(deg):
    def f(c): x, y, z = [-q for q in _v(c)]; a = D(deg); return dict(c, loc=(c['target'][0] + x * math.cos(a) - y * math.sin(a), c['target'][1] + x * math.sin(a) + y * math.cos(a), c['loc'][2]))
    return f
def elev(deg):   # put the camera at this elevation about the target, same distance
    def f(c): x, y, z = [-q for q in _v(c)]; r = _dist(c); h = math.hypot(x, y) or 1e-6; e = D(deg); return dict(c, loc=(c['target'][0] + x / h * r * math.cos(e), c['target'][1] + y / h * r * math.cos(e), max(.15, c['target'][2] + r * math.sin(e))))
    return f
def zoom(k): return lambda c: dict(c, lens=round(c['lens'] * k, 1))
def dolly_zoom(k): return lambda c: dict(dolly(k)(c), lens=round(c['lens'] * k, 1))   # subject keeps its size: lens follows distance
def roll(deg): return lambda c: dict(c, roll=deg)
def stop(f): return lambda c: dict(c, fstop=f)
def crane_up(m, back=1.0): return lambda c: dict(dolly(back)(c), loc=(dolly(back)(c)['loc'][0], dolly(back)(c)['loc'][1], c['loc'][2] + m))
def shift(dx=0, dy=0):   # move the subject on screen by a share of the frame
    def f(c): h = 24.9 / c['lens'] * _dist(c); r = _right(c); return dict(c, target=(c['target'][0] - r[0] * dx * h * 9 / 16, c['target'][1] - r[1] * dx * h * 9 / 16, c['target'][2] - dy * h))
    return f


def E(group, what, when, start=None, end=None, **set_): return dict(group=group, what=what, when=when, start=start, end=end, set=set_)
C = {
 # angle: where the camera stands says who has the power
 'low_angle': E('angle', 'camera below the eyes looking up; the subject gains weight', 'a hero, a threat, a machine that should loom', elev(-14)),
 'high_angle': E('angle', 'camera above looking down; the subject looks small or exposed', 'doubt, danger, a loss, or to lay out a floor plan', elev(28)),
 'eye_level': E('angle', 'camera at the eyes; no comment from the camera', 'talk and honest reactions', elev(0)),
 'overhead': E('angle', 'almost straight down; people become shapes in a pattern', 'layouts, routes, one person against a crowd', elev(74)),
 'ground_level': E('angle', 'lens near the floor; ground texture fills the near frame', 'feet, wheels, something falling', lambda c: dict(c, loc=(c['loc'][0], c['loc'][1], .18))),
 'dutch_angle': E('angle', 'horizon tipped; the world feels wrong', 'one shot at the moment things go wrong, never two in a row', roll(11)),
 'reverse_angle': E('angle', 'the same place from the other side', 'to show what the first shot was looking at', orbit(180)),
 'profile': E('angle', 'side on; a clean silhouette and a clear direction', 'travel, pushing and pulling, two people facing off', orbit(90)),
 'three_quarter_rear': E('angle', 'over the shoulder from behind; we share the view', 'to point at what the person looks at', orbit(150)),
 # move: every move ends on something new
 'locked_off': E('move', 'camera does not move; the action does', 'acting, comparison, an entrance, an impact', move='none'),
 'dolly_in': E('move', 'camera travels closer; attention narrows', 'a thought, a decision, a growing fear', end=dolly(.84), move='push'),
 'dolly_out': E('move', 'camera backs away; the person is left in the space', 'loneliness, consequence, the end of a scene', end=dolly(1.22), move='pull'),
 'pullback_reveal': E('move', 'starts tight, ends wide on something the tight frame hid', 'a surprise that was there all along', dolly(.55), dolly(2.1), move='pull'),
 'truck': E('move', 'camera slides sideways; near things pass far things', 'to give depth to a row or a crowd', truck(-.35), truck(.7), move='truck'),
 'pan': E('move', 'camera turns on the spot', 'to link two things in one place', pan(-9), pan(18), move='pan'),
 'whip_pan': E('move', 'a turn so fast the picture smears', 'a jump of attention inside one place, or a hidden cut', pan(-38), pan(38), move='whip'),
 'tilt_up': E('move', 'camera looks up along something tall', 'height, scale, arrival', tilt(-9), tilt(17), move='tilt'),
 'pedestal_up': E('move', 'camera rises without tilting', 'to look over an edge at the right moment', end=lift(.9), move='pedestal'),
 'crane_up': E('move', 'camera rises and backs off; one person becomes part of a place', 'endings, results, scale', end=crane_up(3.0, 1.15), move='crane'),
 'arc': E('move', 'camera circles; the background turns behind a still subject', 'a hero object or a turning point', orbit(-14), orbit(28), move='orbit'),
 'dolly_zoom': E('move', 'subject keeps its size while the background swells', 'the second someone understands; once per film', end=dolly_zoom(.62), move='dolly_zoom'),
 'crash_zoom': E('move', 'lens jumps in; loud and comic', 'a joke or a jolt', end=zoom(1.9), move='zoom'),
 'handheld': E('move', 'small irregular drift', 'panic, running, an eyewitness', move='handheld'),
 # lens
 'deep_focus': E('lens', 'near and far are both sharp', 'when the background carries information', stop(14)),
 'shallow_focus': E('lens', 'only one distance is sharp', 'to pull a face or object out of a busy place', stop(1.8)),
 'rack_focus': E('lens', 'sharpness moves from one thing to another', 'to hand over attention without a cut; set `to` focus_on', stop(2.0), move='rack'),
 'wide_lens': E('lens', 'space stretches, near things grow', 'rooms, speed toward camera, big gestures', dolly_zoom(.6)),
 'long_lens': E('lens', 'space flattens, layers stack up', 'crowds, distance, pressure', dolly_zoom(1.8)),
 # composition
 'thirds_left': E('composition', 'subject on the left third, space to the right', 'when something is about to enter or he looks right', shift(dx=-.16)),
 'thirds_right': E('composition', 'subject on the right third, space to the left', 'the mirror case', shift(dx=.16)),
 'short_siding': E('composition', 'little space in front of the face; feels trapped', 'pressure', shift(dx=.2)),
 'centred': E('composition', 'dead centre, symmetrical', 'ceremony, machines, a direct statement'),
 'lower_third': E('composition', 'subject low, air above', 'scale, waiting for something above', shift(dy=-.18)),
 # light: a rig change or a scale on the rig, see lighting_rigs.RIGS
 'high_key': E('light', 'few shadows, bright all over', 'comedy, relief, the present day', light_mod=dict(key_scale=1.25)),
 'low_key': E('light', 'most of the frame dark, one lit area', 'danger, secrets, night', light_mod=dict(key_scale=.45)),
 'magic_hour': E('light', 'low warm sun, long shadows', 'endings, memory', light_mod=dict(theme='warm_afternoon')),
 'practical_haze': E('light', 'air catches the light, depth reads', 'halls, workshops, mornings', light_mod=dict(grade=dict(haze_scale=1.8))),
 'muted_memory': E('light', 'colour drained', 'a memory or an old photograph', light_mod=dict(grade=dict(sat_mul=.55))),
 # edit
 'hard_cut': E('edit', 'straight cut', 'the default', transition='cut'),
 'match_cut': E('edit', 'two shots share a shape, place or movement', 'to say "this became that"; reuse the same camera or the same screen position', transition='match'),
 'smash_cut': E('edit', 'loud to silent or the reverse on one frame', 'an impact, a joke', transition='smash'),
 'dissolve': E('edit', 'one picture melts into the next', 'time passes; not for energy', transition='dissolve'),
 'dip_to_black': E('edit', 'a breath of black', 'an ending or a loss', transition='dip_black'),
 'j_cut': E('edit', 'next sound starts before its picture', 'to pull the viewer into the next place', audio_lead=.35),
 'l_cut': E('edit', 'old sound runs on under the new picture', 'reactions, memory', audio_lead=-.35),
 'flash_frame': E('edit', 'one or two white frames', 'a blade, a camera flash, an impact', transition='flash'),
 # sound
 'sudden_silence': E('sound', 'everything stops', 'the half second after a disaster', sfx=['silence']),
 'sub_rumble': E('sound', 'felt more than heard', 'weight, dread before a fall', sfx=['low rumble']),
 'heartbeat': E('sound', 'slow pulse under held breath', 'waiting for a result', sfx=['heartbeat']),
 'room_tone': E('sound', 'the quiet sound of the place itself', 'every scene, below all else', sfx=['room tone']),
 # ---- second pass over the outside word list: only terms this studio can really carry out
 'hip_level': E('angle', 'lens at belt height; hands and tools get the frame', 'work, a grip, something passed from hand to hand', lambda c: dict(c, loc=(c['loc'][0], c['loc'][1], c['target'][2] - .55))),
 'knee_level': E('angle', 'lens at the knees; steps and small things turn large', 'an approach, a child, something dropped', lambda c: dict(c, loc=(c['loc'][0], c['loc'][1], .5))),
 'security_high': E('angle', 'high corner, wide lens, nobody notices the camera', 'a theft, an empty room before something happens', lambda c: dolly_zoom(.6)(elev(38)(c))),
 'rear_view': E('angle', 'we see what the person sees and not what they feel', 'walking into a new place; the last shot of a leaving', orbit(180)),
 'converging_verticals': E('angle', 'close, low and wide, so upright lines lean together', 'towers, trees, a court', lambda c: tilt(14)(dolly_zoom(.6)(elev(-8)(c)))),
 'pedestal_down': E('move', 'camera sinks without tilting', 'from a face to what the hands hide', end=lift(-.7), move='pedestal'),
 'crane_down': E('move', 'camera comes down out of the place and lands on one person', 'openings: first where, then who', crane_up(3.0, 1.3), lambda c: crane_up(-3.0, 1 / 1.3)(c), move='crane'),
 'push_through': E('move', 'camera passes between near things on its way to the subject', 'entering a place; put a post, a crowd or a doorway at the start', dolly(1.5), dolly(.55), move='push'),
 'lead': E('move', 'camera backs off in front of a walking person at their speed', 'talk on the move, pride, a march', end=dolly(1.12), move='track'),
 'slow_zoom': E('move', 'the lens alone creeps in; the space does not shift', 'an old photograph, cold watching', end=zoom(1.18), move='zoom'),
 'roll_shot': E('move', 'the horizon turns during the shot', 'losing control; once', end=roll(16), move='roll'),
 'drift': E('move', 'a slide of a hand width that nobody notices', 'any shot that must hold but may not look frozen', truck(-.06), truck(.12), move='truck'),
 'macro': E('lens', 'a small thing fills the frame and everything else melts', 'a mechanism, a clue, texture; then 5 mm of real detail must exist', lambda c: stop(4)(dolly(.45)(c))),
 'compressed_background': E('lens', 'far things stand large right behind the person', 'a mountain, a tower, a coming train', dolly_zoom(2.4)),
 'foreground_blur': E('lens', 'a soft shape close to the lens at one edge', 'spying, depth in a flat place; keep it under a quarter of the frame', lambda c: stop(2.0)(shift(dx=.1)(c))),
 'fill_the_frame': E('composition', 'nothing but the subject', 'texture, faces, dread', dolly(.55)),
 'negative_space': E('composition', 'one small subject, three quarters of nothing', 'loneliness, scale, a pause before a joke', lambda c: shift(dx=-.12, dy=-.14)(dolly(1.7)(c))),
 'high_horizon': E('composition', 'ground fills the frame, a strip of sky', 'a long way to go, weight', tilt(-10)),
 'low_horizon': E('composition', 'sky fills the frame', 'freedom, danger from above', tilt(11)),
 'headroom_tight': E('composition', 'eyes on the upper third line, hair may touch the edge', 'every face shot in a tall frame', shift(dy=-.06)),
 'leading_lines': E('composition', 'floor boards, rails or walls run to the subject; stand on their axis, camera low', 'halls, streets, tracks', lambda c: dict(c, loc=(c['loc'][0], c['loc'][1], max(.5, c['loc'][2] * .55)))),
 'moonlight': E('light', 'blue key, black shade, one warm lamp for contrast', 'night outdoors that must stay readable', light_mod=dict(theme='night')),
 'day_for_night': E('light', 'a day set turned dark and drained', 'when no night rig fits the place', light_mod=dict(key_scale=.3, grade=dict(sat_mul=.6))),
 'fog': E('light', 'each distance is a paler step', 'forests, harbours, a machine coming into view', light_mod=dict(grade=dict(haze_scale=6))),
 'light_shafts': E('light', 'sun beams stand in dusty air', 'halls, barns, churches; needs openings between sun and floor', light_mod=dict(grade=dict(haze_scale=3.2))),
 'bleach_bypass': E('light', 'hard, grey, metallic', 'war, factories, a disaster', light_mod=dict(key_scale=1.1, grade=dict(sat_mul=.42))),
 'jump_cut': E('edit', 'same frame, a piece of time gone', 'trying again and again, boredom; keep the camera equal', transition='jump'),
 'match_on_colour': E('edit', 'the next picture opens on the same colour in the same spot', 'between places that have nothing else in common', transition='match'),
 'contrast_cut': E('edit', 'still to fast, dark to bright, wide to tight', 'to wake the viewer; the default between scenes', transition='cut'),
 'object_wipe': E('edit', 'something passes the lens and the cut hides in it', 'crowds, trains, doors', transition='wipe'),
 'whip_cut': E('edit', 'one smear out, one smear in', 'same second, other place', transition='whip'),
 'dip_to_white': E('edit', 'a breath of white', 'a blast, a memory, waking', transition='dip_white'),
 'freeze_frame': E('edit', 'the picture stops, the voice goes on', 'to introduce someone at the worst moment', move='none', transition='cut'),
 'speed_ramp': E('edit', 'slow into the hit, then normal', 'the half second before contact; once', time_curve='ramp'),
 'loop_end': E('edit', 'last picture leads into the first', 'short vertical films that repeat; give both the same camera', transition='match'),
 'muffled': E('sound', 'highs cut away, as through a wall or water', 'shock, being inside a cabin, a memory', sfx_fx=dict(lowpass=700)),
 'telephone': E('sound', 'only the middle left', 'radio, telephone, loudspeaker', sfx_fx=dict(highpass=400, lowpass=3000)),
 'big_room': E('sound', 'every hit leaves a tail', 'halls and stations; the tail tells the size of the place', sfx_fx=dict(room=1.8)),
 'small_room': E('sound', 'short, near, dry', 'cabins, cellars, secrets', sfx_fx=dict(room=.25)),
 'riser': E('sound', 'a tone that climbs and never arrives', 'the two seconds before the turn; cut it dead', sfx=['riser']),
 'offscreen_sound': E('sound', 'we hear it before we see it', 'arrivals, threats', sfx=['footsteps, distant']),
 'reverse_swell': E('sound', 'a sound pulled backwards into the cut', 'jumps into memory', sfx=['reversed swell']),
}
# ---- acting and motion: rules for the animator. what = how it looks, how = the numbers to key at 30 fps
MOTION = {
 'overshoot': ('goes past the pose and settles back', '6 to 10 % past, back in 4 to 6 frames'), 'moving_hold': ('a held pose that still breathes', '1 to 2 % drift over the hold; never two equal frames for more than 8 frames'),
 'overlap': ('hat, hair, coat and arms arrive after the body', 'arms 2 to 3 frames late, hat 3 to 4, cloth 4 to 6'), 'squash_stretch': ('weight shows in the shape', 'squash 8 % for 2 frames on landing, stretch 5 % at top speed; area stays equal'),
 'eye_dart': ('eyes move before the head', 'eyes 3 frames, head follows 4 to 6 frames later'), 'blink': ('a thought ends with a blink', '2 frames shut, one per 2 to 4 s, always on a head turn'), 'delayed_blink': ('stares too long, then blinks', '12 to 18 frames of nothing first; for a joke'),
 'secondary_action': ('hands do something while the face talks', 'one small loop, never bigger than the main action'), 'arcs': ('hands and heads travel on curves', 'bow the middle key 10 % off the straight line'), 'smear': ('one stretched drawing in the fastest frame', '1 frame, only where the thing moves more than its own width'),
 'staggered': ('a crowd reacts in a wave', 'nearest first, 2 to 4 frames apart, no two alike'), 'pendulum': ('hanging things swing and die out', 'each swing 75 % of the last; period 2 s per metre of rope'), 'sneak': ('high knees, long holds', '20 to 24 frames per step, body low'), 'strut': ('chest leads', '14 frames per step, 6 % body rise'),
 'limp': ('one step short, one long', '10 and 18 frames'), 'impact_shake': ('the camera takes the hit', '1.5 % of frame, 5 frames, halved each frame'), 'breath': ('shoulders rise and fall', '1.5 % over 75 frames; 30 frames when afraid'),
}
# performance words live in tools/actions.py (four phases each); this maps the outside vocabulary to it
ALIAS = {'dolly in': 'dolly_in', 'push in': 'dolly_in', 'dolly out': 'dolly_out', 'low angle shot': 'low_angle', 'high angle shot': 'high_angle', 'eye level shot': 'eye_level', 'overhead shot': 'overhead', "bird's eye view": 'overhead', "god's eye shot": 'overhead', 'ground level shot': 'ground_level', 'profile shot': 'profile',
         'three quarter rear view': 'three_quarter_rear', 'locked off shot': 'locked_off', 'truck shot': 'truck', 'parallel tracking': 'truck', 'parallax move': 'truck', 'pan shot': 'pan', 'camera tilt': 'tilt_up', 'pedestal up': 'pedestal_up', 'boom down': 'pedestal_up', 'crane shot': 'crane_up', 'rise and reveal': 'crane_up', 'arc shot': 'arc', 'orbit motion': 'arc', 'camera shake': 'handheld', 'focus pull': 'rack_focus', 'reveal shot': 'pullback_reveal',
         'symmetrical framing': 'centred', 'lower third framing': 'lower_third', 'high key lighting': 'high_key', 'low key lighting': 'low_key', 'cross dissolve': 'dissolve', 'fade to black': 'dip_to_black', 'match on action': 'match_cut', 'match on shape': 'match_cut', 'sound bridge': 'j_cut', 'sub bass rumble': 'sub_rumble', 'heartbeat effect': 'heartbeat', 'soft background separation': 'shallow_focus', 'smash cut': 'smash_cut'}
ALIAS.update({'hip-level shot': 'hip_level', 'hip level shot': 'hip_level', 'knee level shot': 'knee_level', 'shoulder level shot': 'eye_level', 'overhead security angle': 'security_high', 'rear view shot': 'rear_view', 'push through': 'push_through', 'leading shot': 'lead', 'optical zoom': 'slow_zoom', 'reframing': 'drift', 'macro photography': 'macro', 'probe lens': 'macro', 'lens compression': 'compressed_background',
         'moonlight effect': 'moonlight', 'light leak overlay': 'dip_to_white', 'atmospheric haze': 'practical_haze', 'god rays': 'light_shafts', 'crepuscular rays': 'light_shafts', 'fog photography': 'fog', 'golden hour': 'magic_hour', 'rule of thirds': 'thirds_left', 'center composition': 'centred', 'match on color': 'match_on_colour', 'graphic contrast cut': 'contrast_cut', 'whip pan transition': 'whip_cut', 'seamless loop edit': 'loop_end',
         'low pass filter': 'muffled', 'band pass filter': 'telephone', 'high pass filter': 'telephone', 'reverb': 'big_room', 'early reflections': 'small_room', 'shepard tone': 'riser', 'filter sweep': 'riser', 'distant footsteps': 'offscreen_sound', 'reverse playback': 'reverse_swell', 'reverse reverb': 'reverse_swell', 'offscreen space': 'offscreen_sound', 'bokeh': 'shallow_focus', 'forced perspective': 'compressed_background', 'desaturation': 'muted_memory',
         'frame edge tension': 'short_siding', 'look off': 'short_siding', 'planar composition': 'centred', 'tableau shot': 'centred', 'flat staging': 'centred', 'digital punch in': 'crash_zoom', 'zoom transition': 'crash_zoom', 'cutaway edit': 'hard_cut', 'insert shot edit': 'hard_cut', 'roll shot': 'roll_shot', 'dutch angle edit': 'dutch_angle', 'pool of light': 'low_key', 'film noir lighting': 'low_key'})
MOTION_ALIAS = {'overlapping action': 'overlap', 'squash and stretch': 'squash_stretch', 'smear frame': 'smear', 'staggered timing': 'staggered', 'pendulum motion': 'pendulum', 'sneak cycle': 'sneak', 'tiptoe walk': 'sneak', 'strut cycle': 'strut', 'limp cycle': 'limp', 'breathing cycle': 'breath'}
ELSEWHERE = {   # term -> the module that already does it
 'camera_grammar.SHOTS': 'extreme wide shot;wide shot;full shot;medium wide shot;cowboy shot;medium shot;medium close-up;close-up;choker shot;extreme close-up;insert shot;establishing shot;over-the-shoulder shot;two-shot;three-shot;group shot;crowd shot;point-of-view shot;master shot;reaction shot;clean single;dirty single;cutaway shot;tracking shot;follow shot',
 'actions.ACTIONS': 'anticipation;follow through;pose to pose;walk cycle;head turn;jaw drop;shoulder shrug;weight shift;foot plant;double take;hold;staging;blocking', 'camera_grammar.ease': 'ease in;ease out;ease in and out;easing;linear interpolation',
 'lighting_rigs.RIGS': 'three-point lighting;motivated lighting;naturalistic lighting;rim lighting;practical light;color grading;day interior;window pattern;skylight fill;lighting ratio;daylight balance', 'director shot list (at=<word>)': 'hard cut;b-roll;montage;insert edit;reaction cut;axial cut;rhythmic editing;keyframe;time compression', 'storyboard / subtitles': 'karaoke captions;title card;burned-in subtitles;safe titles', 'audio_plan': 'audio ducking;fade in;audio fade-out',
 'env_builders': 'mise-en-scène;foreground occlusion;extreme foreground;deep staging;doorway framing;shooting through'}


def norm(s): return re.sub(r'[^a-z\' ]+', ' ', s.lower()).strip()
def get(name):
    k = name if name in C else ALIAS.get(norm(name), norm(name).replace(' ', '_'))
    if k not in C: raise KeyError(f'craft term {name!r} is not in the library: python3 studio/craft.py find "{name}"')
    return C[k]


def apply(shot):
    """shot-list entry with craft=[...] -> the same entry with cam / to / move / transition / light_mod / audio_lead filled. The author's own values win over a term's. A move needs an explicit cam."""
    s = dict(shot); cam = s.get('cam')
    if cam and cam.get('crane'): raise ValueError('craft terms need cam loc / target, not crane') if any(get(n)['start'] or get(n)['end'] for n in s.get('craft', [])) else None
    moves = [n for n in s.get('craft', []) if get(n)['end']]
    if len(moves) > 1: raise ValueError(f'one camera move per shot, got {moves}')
    for n in s.get('craft', []):
        e = get(n)
        if (e['start'] or e['end']) and not cam: raise ValueError(f'{n} needs an explicit cam')
        if e['start']: cam = e['start'](cam)
        if e['end'] and not s.get('to'): s['to'] = {k: v for k, v in e['end'](cam).items() if v != cam.get(k)}
        for k, v in e['set'].items():
            if k == 'sfx': s['sfx'] = list(s.get('sfx') or []) + v
            elif k not in shot: s[k] = v
    if cam: s['cam'] = cam
    return s


def lint(shots):
    """overuse is the usual way craft goes wrong"""
    P = []; use = [set(s.get('craft') or []) for s in shots]
    for n, m in (('dolly_zoom', 1), ('crash_zoom', 1), ('roll_shot', 1), ('speed_ramp', 1), ('freeze_frame', 1), ('riser', 2), ('dutch_angle', 2), ('whip_pan', 2), ('flash_frame', 1)): k = sum(n in u for u in use); k > m and P.append(f'{n} used {k} times (at most {m} in a short film)')
    for a, b in zip(shots, shots[1:]):
        if a.get('movement') == b.get('movement') == 'push' and a['location'] == b['location'] and a.get('subject') == b.get('subject'): P.append(f"{b['id']}: two pushes in a row on the same subject")
    return P


def coverage(names):
    els = {norm(t): m for m, L in ELSEWHERE.items() for t in L.split(';')}; out = []
    for n in names: k = norm(n); a = ALIAS.get(k, k.replace(' ', '_')); mo = MOTION_ALIAS.get(k, k.replace(' ', '_')); out.append((n, 'craft.' + a if a in C else 'craft.MOTION.' + mo if mo in MOTION else els.get(k, 'not supported')))
    return out


if __name__ == '__main__':
    a = sys.argv[1:] or ['list']
    if a[0] == 'coverage': r = coverage([l.strip() for l in open(a[1]) if l.strip()]); print(sum(m != 'not supported' for _, m in r), 'of', len(r)); [print(f'{n:32} {m}') for n, m in r]
    else:
        q = set(norm(' '.join(a[1:])).split()) - set('a the to of in make it him her them look and is'.split()) if a[0] == 'find' else None
        L = [(len(q & set(norm(k.replace('_', ' ') + ' ' + e['what'] + ' ' + e['when']).split())) if q is not None else 1, k, e) for k, e in C.items() if a[0] == 'find' or len(a) < 2 or e['group'] == a[1]]
        if a[0] == 'list' and (len(a) < 2 or a[1] == 'motion'): [print(f'motion       {k:20} {w}. How: {h}') for k, (w, h) in MOTION.items()]
        [print(f"{e['group']:12} {k:20} {e['what']}. Use: {e['when']}") for n, k, e in (sorted(L, key=lambda t: -t[0])[:6] if q is not None else L) if n]
