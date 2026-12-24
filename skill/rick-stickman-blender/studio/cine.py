"""cine: the beat-to-camera grammar. A shot says what its beat is for (beat_intent) and that alone fixes lens, path and easing.
    keys, lens, fstop = cine.shot('PARADOX_HOOK', aim, distance, side, duration)    keys = [(second, eye, target)], one per frame
    aim = the thing the line is about; side = azimuth in degrees (0 = from the front, + = from the right)
    hold = fraction of the shot the camera stands still before it pushes (SUSPENSE_PAYOFF); travel = metres along +x (ACTION_TRACK: the walker's own distance)
Every path goes one way only (logic.py camera_monotonic_check); only COMEDY_PUNCH may overshoot."""
import math
FPS = 30

out_cubic = lambda k: 1 - (1 - k) ** 3
out_expo = lambda k: 1.0 if k >= 1 else (1 - 2 ** (-10 * k)) / (1 - 2 ** -10)
sine = lambda k: (1 - math.cos(math.pi * k)) / 2
quad = lambda k: 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
out_back = lambda k: 1 + 2.70158 * (k - 1) ** 3 + 1.70158 * (k - 1) ** 2

# beat_intent: pitch of the camera from the aim (degrees up), lens (mm), f-stop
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
)
CREEP, PUNCH = .0015, .0035   # share of the distance closed each frame: a hold is never dead still; faster after a slam
STILL = {'EMOTIONAL_STAKES', 'CROSS_SECTION_CLIP', 'EXPLAINER_DIAGRAM', 'SUSPENSE_PAYOFF', 'MICRO_DIVE'}   # these say their own creep
IMPACT = {'COMEDY_PUNCH'}   # the only beat whose path may turn back


def shot(beat, aim, distance, side=0.0, duration=2.0, hold=.7, travel=1.0):
    pitch, lens, fstop = BEATS[beat]; a = math.radians(side); right = (math.cos(a), math.sin(a), 0.0)

    def at(d, deg=pitch, s=(0, 0, 0)):
        p = math.radians(deg); return [aim[0] + d * math.cos(p) * math.sin(a) + s[0], aim[1] - d * math.cos(p) * math.cos(a) + s[1], aim[2] + d * math.sin(p) + s[2]]

    def key(t):
        k = min(1.0, t / duration); eye, tgt = at(distance), list(aim)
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
        if beat not in STILL: eye = [g + (e - g) * (1 - CREEP * t * FPS) for e, g in zip(eye, tgt)]
        return (round(t, 4), [round(v, 4) for v in eye], [round(v, 4) for v in tgt])
    n = round(duration * FPS)
    return [key(i / FPS) for i in range(n + 1)], lens, fstop


def beat_of(size, move='none'):
    """the beat of a shot that names none"""
    if size in ('CU', 'ECU', 'MCU'): return 'KULESHOV_REACTION'
    if size in ('EWS', 'WS') or move == 'pull': return 'EMOTIONAL_STAKES'
    return 'FMB_MEDIUM_STORY'


def path_of(beat, camera, duration, **o):
    """a director's camera (dict loc, tgt, lens) redrawn by its beat: same aim, side and framing size, the beat's lens, height and move -> camera_path rows"""
    d = [a - b for a, b in zip(camera['loc'], camera['tgt'])]; dist = math.sqrt(sum(v * v for v in d)) * BEATS[beat][1] / camera['lens']
    keys, lens, _ = shot(beat, camera['tgt'], dist, math.degrees(math.atan2(d[0], -d[1])), duration, **o)
    return [dict(t=t, loc=e, tgt=g, lens=lens, focus=round(math.dist(e, g), 3), pull=False) for t, e, g in keys]


if __name__ == '__main__':
    A = (0, 0, 1.5)
    for b in BEATS:
        k, lens, _ = shot(b, A, 5, 20, 2.0)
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
    print('cine ok')
