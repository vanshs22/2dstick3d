"""camera_path: one camera that travels through several framings, written out frame by frame. Everything that needs to know where the camera is (checks, light baking, the renderer) reads this one table.
    rows = table(keys, duration, settle=False, energy=3)        keys = [dict(t, loc, tgt, lens, focus)], t = second at which that framing has arrived, the first at 0; row = [eye x y z, aim x y z, lens, focus distance, how much the camera walks along with the walker: 1, or 0 for a framing with go=False, which looks at something that stays]
Between two framings the camera makes one eased move of about a second (a widening move is quicker, as in the reference films). It never stops in between: it keeps coming closer and round the subject, so near things pass far things. The framing asked for is the middle of its stretch: a little wider before, a little closer after. settle: it comes to rest at the end."""
import math
FPS = 30
S = lambda k: (lambda k: k * k * (3 - 2 * k))(min(1.0, max(0.0, k)))
size = lambda k: math.dist(k['loc'], k['tgt']) / k['lens']   # how much of the place the frame takes in


def moves(keys, energy=3):
    """(start, end) second of the move into each framing after the first. A framing's `hold` seconds are not moved away from"""
    out = []
    for a, b in zip(keys, keys[1:]):
        m = min((b['t'] - a['t']) * .9, b.get('move') or (1.1 if size(b) > size(a) else 1.5) * (1.25 - .08 * energy), max(.1, b['t'] - a['t'] - a.get('hold', 0)))
        out.append((b['t'] - m, b['t']))
    return out


def legs(keys, duration, energy=3, fps=FPS):
    """frame ranges over each of which the camera must go one way: every stay on a framing, and the middle half of every move (at its two ends the creep hands over to the move)"""
    T, last = [], 0.0
    for a, b in moves(keys, energy): q = (b - a) / 4; T += [(last, a), (a + q, b - q)]; last = b
    f = [(max(0, round(a * fps)), min(round(duration * fps), round(b * fps))) for a, b in T + [(last, duration)]]
    return [[a, b] for a, b in f if b - a > 1]


def table(keys, duration, settle=False, energy=3, side=1, creep=None, fps=FPS):
    c = (.08 + .008 * energy) if creep is None else creep; n = round(duration * fps) + 1; out = []; end = 1.3
    def clock(t):   # creeping time: runs out before the end when the shot must settle
        a = duration - end; return t if not settle or t < a else a + (lambda u: u - u * u / (2 * end))(min(end, t - a))
    ends = [k['t'] for k in keys[1:]] + [duration]; mid = {id(k): min((k['t'] + e) / 2, k['t'] + 1.6) for k, e in zip(keys, ends)}
    def at(k, t):
        d = clock(t) - mid[id(k)]; z = c * (-1 if k.get('pull') else 1) * d; v = [b - a for a, b in zip(k['loc'], k['tgt'])]; w = side * c * .9 * d; loc = [k['loc'][0] + v[0] * z + v[1] * w, k['loc'][1] + v[1] * z - v[0] * w, k['loc'][2] + v[2] * z]
        return loc + list(k['tgt']) + [math.log(k['lens']), k['focus'] * (1 - z), float(k.get('go', True))]
    for i in range(n):
        t = i / fps; r = at(keys[0], t)
        for (t0, t1), b in zip(moves(keys, energy), keys[1:]): w = S((t - t0) / max(.01, t1 - t0)); r = [x + (y - x) * w for x, y in zip(r, at(b, t))]
        r[6] = math.exp(r[6]); out.append([round(x, 4) for x in r])
    return out


def turned(a, b, about):
    """degrees the camera goes round a point between two places"""
    f = lambda p: math.atan2(p[0] - about[0], p[1] - about[1]); return abs((math.degrees(f(b) - f(a)) + 180) % 360 - 180)


if __name__ == '__main__':
    K = [dict(t=0, loc=[0, -4, 1.5], tgt=[0, 0, 1.2], lens=28, focus=4), dict(t=2.5, loc=[.5, -1.5, 1.4], tgt=[.3, 0, 1.0], lens=35, focus=1.5), dict(t=5, loc=[-.5, -6, 2], tgt=[0, 0, 1.2], lens=24, focus=6)]; R = table(K, 7, settle=True)
    v = [math.dist(a[:3], b[:3]) * FPS for a, b in zip(R, R[1:])]; acc = max(abs(a - b) for a, b in zip(v, v[1:])); assert len(R) == 211 and acc < 1.6, acc; assert min(v[:-40]) > .02 and v[-1] < .02, (min(v[:-40]), v[-1]); assert min(math.dist(r[:3], K[1]['loc']) for r in R[75:115]) < .02 and abs(R[75][6] - 35) < .1; assert turned([0, -1], [1, 0], [0, 0]) == 90; H = [dict(K[0], hold=1.0), dict(K[1], t=1.6), K[2]]; assert moves(H)[0] == (1.0, 1.6) and math.dist(table(H, 7)[29][:3], K[1]['loc']) > 2.0 and legs(H, 7)[0] == [0, 30]; print('camera path ok')
