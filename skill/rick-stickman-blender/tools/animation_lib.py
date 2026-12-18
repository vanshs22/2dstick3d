"""animation_lib: deterministic frame-based animation shared by Blender and the kit. Pure python (no bpy): same inputs -> same value at every frame, no randomness, no wall clock.

    t = Track([(0, 0.0), (12, 1.0), (30, 1.0)], ease='smooth')      # keys (frame, value or tuple)
    t.at(6)                                                          # value at a frame (the kit evaluates the same JSON: kit/src/engine/core/tracks.ts)
    anticipate(keys, back=0.12, frames=6)                            # pulls the first move back before it goes (anticipation)
    follow_through(keys, over=0.08, settle=8)                        # overshoot then settle (follow-through, weight)
    walk(path, speed, fps, stride)                                   # root positions per frame + foot plant frames (contact)
    reach(hand0, target, f0, f1)                                     # hand path to an object: arc + anticipation + settle on contact
    contact_report(...)                                              # feet on the ground, hands at the object, seat height: findings for qa_gates
Principles encoded: anticipation (pull back), follow-through (overshoot/settle), weight (slow-in/out, heavier = longer settle), contact (feet planted, hands at the grip),
grounding (z of a planted foot = ground), interaction (a reach ends AT the object), secondary motion (`secondary()` a lagged copy for hair, hats, cloth)."""
import math, json

EASE = {
    'linear': lambda t: t, 'smooth': lambda t: t * t * (3 - 2 * t), 'in': lambda t: t * t, 'out': lambda t: 1 - (1 - t) ** 2,
    'inout': lambda t: 0.5 - 0.5 * math.cos(math.pi * t),
}


def _lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * k


class Track:
    def __init__(self, keys, ease='smooth'):
        self.keys = sorted(keys, key=lambda k: k[0]); self.ease = ease

    def at(self, f):
        K = self.keys
        if f <= K[0][0]: return K[0][1]
        if f >= K[-1][0]: return K[-1][1]
        for (f0, v0), (f1, v1) in zip(K, K[1:]):
            if f0 <= f <= f1: return _lerp(v0, v1, EASE[self.ease]((f - f0) / max(f1 - f0, 1e-9)))

    def to_json(self): return dict(keys=[[f, list(v) if isinstance(v, (tuple, list)) else v] for f, v in self.keys], ease=self.ease)


def anticipate(keys, back=0.12, frames=6):
    """insert a pull-back key before the first change: value moves AWAY from the target by `back` of the move, then goes"""
    (f0, v0), (f1, v1) = keys[0], keys[1]
    if isinstance(v0, (tuple, list)): vb = tuple(a - (b - a) * back for a, b in zip(v0, v1))
    else: vb = v0 - (v1 - v0) * back
    return [(f0, v0), (f0 + frames, vb)] + [(f + frames, v) for f, v in keys[1:]]


def follow_through(keys, over=0.08, settle=8):
    """after the last move: overshoot by `over` of the move, then settle back (weight)"""
    (fa, va), (fb, vb) = keys[-2], keys[-1]
    vo = tuple(b + (b - a) * over for a, b in zip(va, vb)) if isinstance(vb, (tuple, list)) else vb + (vb - va) * over
    return keys[:-1] + [(fb, vo), (fb + settle, vb)]


def secondary(track, lag=5, gain=0.6):
    """lagged, damped copy of a track (hair, hat, cloth): value(f) = track(f - lag) pulled toward the main by gain"""
    return lambda f: _lerp(track.at(f - lag), track.at(f), 1 - gain)


def walk(path, speed, fps=30, stride=0.7):
    """path = [(x,y), ...]; speed m/s. Returns list of dict(frame, pos, yaw, plant) with plant in {'L','R',None}: foot-plant frames every half stride."""
    seg = [(a, b, math.dist(a, b)) for a, b in zip(path, path[1:])]; total = sum(s[2] for s in seg); n = int(total / speed * fps) + 1; out = []
    for fr in range(n):
        d = min(total, fr * speed / fps); acc = 0.0
        for a, b, L in seg:
            if d <= acc + L + 1e-9:
                k = (d - acc) / max(L, 1e-9); pos = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); yaw = math.atan2(b[0] - a[0], -(b[1] - a[1])); break
            acc += L
        ph = d / stride; plant = ('L' if int(ph * 2) % 2 == 0 else 'R') if (ph * 2) % 1.0 < 0.5 else None
        out.append(dict(frame=fr, pos=pos, yaw=yaw, plant=plant, z=0.0))
    return out


def reach(hand0, target, f0, f1, arc=0.08, anticip=0.1):
    """hand path from hand0 to target (x,y,z): pull back, arc up, arrive exactly at target at f1, settle. Returns Track of (x,y,z)."""
    mid = tuple((a + b) / 2 for a, b in zip(hand0, target)); mid = (mid[0], mid[1], mid[2] + arc)
    keys = [(f0, hand0), (f0 + (f1 - f0) * 0.5, mid), (f1, target)]
    return Track(follow_through(anticipate(keys, back=anticip, frames=max(2, (f1 - f0) // 6)), over=0.03, settle=4), ease='smooth')


def contact_report(frames=None, ground_z=0.0, feet=None, hands=None, seat=None, tol=0.02, hand_tol=0.06):
    """findings (code, message). feet: [(frame, name, z)] for plant frames; hands: [(frame, name, pos, object_pos)] at the reach frame; seat: [(name, z_hips, seat_z)]"""
    out = []
    for fr, nm, z in (feet or []):
        if abs(z - ground_z) > tol: out.append(('foot_floating' if z > ground_z else 'foot_sinking', f'{nm} frame {fr}: foot z {z:.3f} vs ground {ground_z:.3f}'))
    for fr, nm, p, o in (hands or []):
        d = math.dist(p, o)
        if d > hand_tol: out.append(('hand_misses_object', f'{nm} frame {fr}: hand {d:.2f} m from the object'))
    for nm, zh, sz in (seat or []):
        if abs(zh - (sz + 0.08)) > 0.1: out.append(('seat_wrong', f'{nm}: hips at {zh:.2f}, seat top {sz:.2f}'))
    return out


if __name__ == '__main__':
    t = Track(follow_through(anticipate([(0, 0.0), (20, 1.0)])), 'smooth'); print([round(t.at(f), 3) for f in (0, 3, 6, 12, 26, 30, 34)])
    w = walk([(0, 0), (4, 0)], 1.4); print(len(w), w[10]['plant'], round(w[-1]['pos'][0], 2))
    print(json.dumps(t.to_json())[:120])
