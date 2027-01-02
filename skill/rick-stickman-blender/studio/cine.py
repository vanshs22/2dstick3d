"""cine: the beat-to-camera grammar. A shot says what its beat is for (beat_intent) and that alone fixes lens, path and easing.
    keys, lens, fstop = cine.shot('PARADOX_HOOK', aim, distance, side, duration)    keys = [(second, eye, target, lens, focus distance)], one per frame
    distance = cine.fit(1.75, .5, lens)     the distance at which something 1.75 m high fills half the picture
    aim = the thing the line is about; side = azimuth in degrees (0 = from the front, + = from the right)
    hold = fraction of the shot the camera stands still before it pushes (SUSPENSE_PAYOFF); travel = metres along +x (ACTION_TRACK: the walker's own distance)
    to = a second point (PAN_REVEAL ends on it, WHIP_IN starts from it, RACK_FOCUS starts sharp on it); move = how much: share of the distance (DOLLY_*), degrees (ARC_ORBIT), metres (CRANE_*)
The beat is chosen for what the story needs in that shot; the table only says how that move is made. Every path goes one way only (logic.py camera_monotonic_check); only COMEDY_PUNCH may overshoot."""
import math
FPS = 30

out_cubic = lambda k: 1 - (1 - k) ** 3
out_expo = lambda k: 1.0 if k >= 1 else (1 - 2 ** (-10 * k)) / (1 - 2 ** -10)
sine = lambda k: (1 - math.cos(math.pi * k)) / 2
quad = lambda k: 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
out_back = lambda k: 1 + 2.70158 * (k - 1) ** 3 + 1.70158 * (k - 1) ** 2
smoother = lambda k: k * k * k * (k * (6 * k - 15) + 10)
clamp = lambda k: min(1.0, max(0.0, k))
fit = lambda height, share, lens: round(height / share * lens / (2 * 12.45), 3)

# beat_intent: pitch of the camera from the aim (degrees up), lens (mm), f-stop
# Camera grammar: the story situation picks the camera. Numbers follow the ten measured reference films (.claude/skills/ricks-clips-check/research): the camera is never
# locked off, seven shots in ten travel forward, a move is already running at the cut and settles without stopping, and push comes with a little sideways drift.
#   name: (beat, seconds held before the move, seconds the move takes (None = the whole shot), creep a second: the push and drift that never stop)
GRAMMAR = dict(
    hold=('KULESHOV_REACTION', 0, None, .035),  # somebody speaks, acts or reacts, or a thing is shown: the slow push in
    establish=('ESTABLISH', 0, None, .03),      # a new place or time: wide, coming in
    follow=('ACTION_TRACK', 0, None, .02),      # somebody walks: travel with them
    look=('PAN_REVEAL', .2, .9, .025),          # a look or a point leads the eye from one thing to another: swing to it
    discover=('DOLLY_IN', 0, None, .02),        # it dawns on somebody, or one subject leads into the next: one long push
    loss=('DOLLY_OUT', 0, None, .02),           # alone, too late, gone: draw away
    dive=('MICRO_DIVE', 0, None, .02),          # into the small world: rush in
    snap=('COMEDY_PUNCH', .3, .2, .03),
    whip=('PAN_REVEAL', .35, .28, .02))         # from one subject to the next on its word: hold, then a fast swing that smears         # the punch: a short push, then a fast one on the word


BEATS = dict(
    PARADOX_HOOK=(-6, 28, 2.2),          # low, one assertive push-in of 8 % onto the contradiction
    EMOTIONAL_STAKES=(14, 35, 2.8),      # slow crane up 0.25 m and pull back 6 %
    MICRO_DIVE=(19, 30, 2.8),            # 0.45 s crash dive from above the rim, then a 3 % creep
    ACTION_TRACK=(-4, 35, 4),            # pure sideways dolly at the walker's speed
    SUSPENSE_PAYOFF=(-5, 26, 2.8),       # tripod, the renderer's slam punch, then a 4 % dread push-in
    COMEDY_PUNCH=(0, 50, 2.8),           # 4-frame snap of 14 %, then rock steady
    EXPLAINER_DIAGRAM=(65, 24, 8),       # high crane reveal
    CROSS_SECTION_CLIP=(4, 35, 4),       # lateral parallax slide across a cut-open model (shot clip=[...])
    FMB_MEDIUM_STORY=(-3, 35, 2.8),      # the plain story shot, creeping in
    KULESHOV_REACTION=(0, 50, 2.8),      # eye level on a face that does nothing, creeping in
    ESTABLISH=(9, 28, 5.6),              # a new place or time: slow pull-out, everything sharp
    DOLLY_IN=(0, 35, 2.8),               # a real change of shot size: the eye walks in (move .3)
    DOLLY_OUT=(3, 35, 2.8),              # and out: the thing turns out to be small, or alone
    CRANE_DOWN=(10, 30, 2.8),            # comes down onto it (move = metres)
    CRANE_UP=(6, 30, 2.8),               # leaves it behind
    PAN_REVEAL=(0, 35, 2.8),             # stands still and looks from one thing to what it means (to)
    ARC_ORBIT=(2, 40, 2.8),              # walks round it (move = degrees)
    WHIP_IN=(0, 35, 2.8),                # snaps over from `to` in .3 s
    RACK_FOCUS=(-2, 50, 1.4),            # sharp on `to`, then on the aim
    DOLLY_ZOOM=(0, 35, 2.8),             # the room stretches while the thing keeps its size
    TWO_SHOT=(1, 35, 2.2),               # two people, one behind the other
    OVER_SHOULDER=(1, 40, 2.0),          # past one shoulder onto the other face
    AERIAL_DIAGRAM=(72, 28, 8),          # from above: where things are
)
CREEP, PUNCH = .0015, .0035   # share of the distance closed each frame: a hold is never dead still; faster after a slam
STILL = {'EMOTIONAL_STAKES', 'CROSS_SECTION_CLIP', 'EXPLAINER_DIAGRAM', 'SUSPENSE_PAYOFF', 'MICRO_DIVE', 'ESTABLISH', 'DOLLY_IN', 'DOLLY_OUT', 'CRANE_DOWN', 'CRANE_UP', 'ARC_ORBIT', 'DOLLY_ZOOM'}   # these say their own creep
IMPACT = {'COMEDY_PUNCH'}   # the only beat whose path may turn back


def shot(beat, aim, distance, side=0.0, duration=2.0, hold=.7, travel=1.0, to=None, move=None, tilt=None, lens=None):
    pitch, lens_, fstop = BEATS[beat]; lens = lens or lens_; pitch = pitch if tilt is None else tilt; right = (math.cos(math.radians(side)), math.sin(math.radians(side)), 0.0)

    def at(d, deg=pitch, s=(0, 0, 0), az=side):
        a = math.radians(az); p = math.radians(deg); return [aim[0] + d * math.cos(p) * math.sin(a) + s[0], aim[1] - d * math.cos(p) * math.cos(a) + s[1], aim[2] + d * math.sin(p) + s[2]]

    def key(t):
        k = min(1.0, t / duration); eye, tgt, L, rack = at(distance), list(aim), lens, None
        if beat == 'PARADOX_HOOK': eye = at(distance * (1 - .08 / 1.08 * out_cubic(k)))
        elif beat == 'EMOTIONAL_STAKES': eye = at(distance * (1 + .06 * sine(k)), s=(0, 0, .25 * sine(k)))
        elif beat == 'MICRO_DIVE':
            u = out_expo(min(1.0, t / .45)); eye = at(distance * (1.45 - .45 * u) * (1 - CREEP * max(0.0, t - .45) * FPS), pitch + 16 * (1 - u))
        elif beat == 'ACTION_TRACK':
            s = (travel * (k - .5), 0, 0); eye, tgt = at(distance, s=s), [aim[0] + s[0], aim[1], aim[2]]
        elif beat == 'SUSPENSE_PAYOFF': f, h = t * FPS, hold * duration * FPS; eye = at(distance * (1 - CREEP * min(f, h) - PUNCH * max(0.0, f - h)))
        elif beat == 'COMEDY_PUNCH': eye = at(distance * (1 - .14 * out_back(min(1.0, t * FPS / 4))))
        elif beat == 'EXPLAINER_DIAGRAM': eye = at(distance, pitch - 25 * (1 - out_cubic(k)))
        elif beat == 'CROSS_SECTION_CLIP':
            s = [r * .4 * (sine(k) - .5) for r in right]; eye, tgt = at(distance, s=s), [q + r for q, r in zip(aim, s)]
        elif beat == 'ESTABLISH': eye = at(distance * (1 + (move or .12) * sine(k)))
        elif beat == 'DOLLY_IN': eye = at(distance * (1 + (move or .35) * (1 - smoother(clamp(k / .85)))))
        elif beat == 'DOLLY_OUT': eye = at(distance * (1 - (move or .35) * (1 - smoother(clamp(k / .85)))))
        elif beat in ('CRANE_DOWN', 'CRANE_UP'):
            u = smoother(clamp(k / .85)); h = (move or .9) * ((1 - u) if beat == 'CRANE_DOWN' else u); eye, tgt = at(distance, s=(0, 0, h)), [aim[0], aim[1], aim[2] + h * .8]
        elif beat == 'ARC_ORBIT': eye = at(distance, az=side + (move or 28) * (sine(k) - .5))
        elif beat == 'PAN_REVEAL': u = smoother(clamp((k - .2) / .55)); tgt = [p + (q - p) * u for p, q in zip(aim, to)]
        elif beat == 'WHIP_IN': u = out_cubic(clamp(t / .3)); tgt = [q + (p - q) * u for p, q in zip(aim, to)]
        elif beat == 'RACK_FOCUS': rack = smoother(clamp((k - .3) / .3))
        elif beat == 'DOLLY_ZOOM':
            f = 1 + (move or .5) * smoother(k); eye = at(distance * f); L = lens * f
        if beat not in STILL: eye = [g + (e - g) * (1 - CREEP * t * FPS) for e, g in zip(eye, aim if beat in ('PAN_REVEAL', 'WHIP_IN') else tgt)]   # a turning eye creeps toward the fixed subject
        focus = math.dist(eye, tgt)
        if rack is not None: focus = math.dist(eye, to) * (1 - rack) + focus * rack
        return (round(t, 4), [round(v, 4) for v in eye], [round(v, 4) for v in tgt], round(L, 3), round(focus, 3))
    assert to is not None or beat not in ('PAN_REVEAL', 'WHIP_IN', 'RACK_FOCUS'), f'{beat} needs `to`'
    n = round(duration * FPS)
    return [key(i / FPS) for i in range(n + 1)], lens, fstop


def beat_of(size, move='none'):
    """the beat of a shot that names none"""
    if size in ('CU', 'ECU', 'MCU'): return 'KULESHOV_REACTION'
    if size in ('EWS', 'WS') or move == 'pull': return 'EMOTIONAL_STAKES'
    return 'FMB_MEDIUM_STORY'


def path_of(beat, camera, duration, bounds=None, **o):
    """a director's camera (dict loc, tgt, lens) redrawn by its beat: same aim, side and framing size, the beat's lens, height and move -> camera_path rows.
    bounds (x0, x1, y0, y1, z0, z1): where a camera may stand. A longer beat lens backs the camera away; when that leaves the place (through a room's wall), the director's own lens and distance are kept"""
    d = [a - b for a, b in zip(camera['loc'], camera['tgt'])]; d0 = math.sqrt(sum(v * v for v in d)); side = math.degrees(math.atan2(d[0], -d[1]))
    keys, lens, _ = shot(beat, camera['tgt'], d0 * BEATS[beat][1] / camera['lens'], side, duration, **o)
    inside = lambda e: bounds[0] <= e[0] <= bounds[1] and bounds[2] <= e[1] <= bounds[3] and e[2] <= bounds[5]
    if bounds and not all(inside(k[1]) for k in keys): keys, lens, _ = shot(beat, camera['tgt'], d0, side, duration, lens=camera['lens'], **o)
    return [dict(t=t, loc=e, tgt=g, lens=L, focus=f, pull=False) for t, e, g, L, f in keys]


if __name__ == '__main__':
    A = (0, 0, 1.5)
    for b in BEATS:
        k, lens, _ = shot(b, A, 5, 20 if b != 'ARC_ORBIT' else 30, 2.0, to=(1, 0, 1.5))
        assert len(k) == 61 and lens == BEATS[b][1], b
        if b not in IMPACT:   # one way only, on every axis
            for i in range(3):
                d = [y[1][i] - x[1][i] for x, y in zip(k, k[1:])]; assert not (max(d) > 2e-4 and min(d) < -2e-4), (b, i)
    far = lambda q: math.dist(q[1], q[2])
    k = shot('PARADOX_HOOK', A, 5)[0]; assert k[0][1][2] < 1.5 and far(k[0]) / far(k[-1]) > 1.1, 'from below, 8 % in and the creep'
    k = shot('MICRO_DIVE', A, 3)[0]; assert k[0][1][2] > k[14][1][2] + .5 and .1 < far(k[14]) - far(k[-1]) < .3, 'dive over in 0.45 s, then creep'
    k = shot('SUSPENSE_PAYOFF', A, 4, hold=.7)[0]; d = [far(a) - far(b) for a, b in zip(k, k[1:])]; assert min(d) > 0 and d[-1] > 2 * d[0], 'creeps, then pushes faster'
    k = shot('ACTION_TRACK', A, 4, travel=1.1)[0]; assert abs(k[-1][1][0] - k[0][1][0] - 1.1) < .01 and abs(k[-1][2][0] - k[0][2][0] - 1.1) < .01, 'dolly: target goes too'
    p = path_of('PARADOX_HOOK', dict(loc=[0, -5, 1.5], tgt=[0, 0, 1.5], lens=35), 2.0); assert p[0]['lens'] == 28 and abs(math.dist(p[0]['loc'], p[0]['tgt']) - 4) < .01, 'same framing size on the beat\'s lens'
    assert {beat_of(s) for s in ('CU', 'WS', 'MS')} <= set(BEATS)
    k = shot('DOLLY_ZOOM', A, 3)[0]; size = [far(q) / q[3] for q in k]; assert max(size) - min(size) < .002 and k[-1][3] > k[0][3] * 1.3, 'the thing keeps its size while the lens lengthens'
    k = shot('PAN_REVEAL', A, 4, to=(1.5, 0, 2))[0]; assert k[0][2] == [0, 0, 1.5] and k[-1][2] == [1.5, 0, 2]
    k = shot('RACK_FOCUS', A, 4, to=(0, -2, 1.5))[0]; assert k[0][4] < 2.2 and k[-1][4] > 3.5, 'focus moves from the near thing to the far one'
    k = shot('ARC_ORBIT', A, 4, 30)[0]; assert abs(k[0][1][0] - k[-1][1][0]) > 1 and abs(far(k[0]) - far(k[-1])) < .01
    assert abs(fit(1.75, .5, 35) - 4.92) < .01
    print('cine ok')
    W = (-2.35, 2.35, -4.2, 5.1, .25, 2.5); p = path_of('KULESHOV_REACTION', dict(loc=[-1.72, 1.63, .75], tgt=[.02, 2.29, .85], lens=24), 1.4, bounds=W)   # the Ice Pop parlour close-up that a 50 mm lens pushed through the wall
    assert all(W[0] <= q['loc'][0] <= W[1] for q in p) and p[0]['lens'] == 24, p[0]
    assert path_of('KULESHOV_REACTION', dict(loc=[0, -3, 1], tgt=[0, 0, 1], lens=24), 1.4, bounds=(-9, 9, -20, 9, 0, 9))[0]['lens'] == 50   # room to back away: the beat's lens
