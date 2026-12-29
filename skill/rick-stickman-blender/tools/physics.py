"""physics: things of a shot that fall, break or fly, moved by Jolt (film3d/physics.mjs) and played back like every other moving part.
In a film, a thing says it: asset['physics'] = dict(at=share of the shot when it lets go, out=m/s away from the middle, up=m/s, spin=radians/s, floor=height it lands on, skip=part of a name that stays put)"""
import json, os, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.join(HERE, '..', '..', 'rick-stickman-3d', 'film3d', 'physics.mjs')


def simulate(spec):
    p = subprocess.run(['node', SIM], input=json.dumps(spec), capture_output=True, text=True)
    assert p.returncode == 0, f'physics.mjs: {p.stderr[-600:]} (npm ci in experimental/mromi_style/kit installs jolt-physics)'
    return json.loads(p.stdout)


def bodies(centres, halves, quats, cfg, start, seed=1):
    """a body for each part: thrown away from the middle of all of them, a little up, each with its own tumble"""
    rnd = random.Random(seed); mid = [sum(c[i] for c in centres) / len(centres) for i in range(3)]; out = []
    for c, h, q in zip(centres, halves, quats):
        d = [c[0] - mid[0], c[1] - mid[1], 0.0]; n = (d[0] ** 2 + d[1] ** 2) ** .5 or 1.0; v = cfg.get('out', 0.0) * rnd.uniform(.7, 1.3)
        out.append(dict(at=list(c), half=list(h), quat=list(q), start=start, vel=[d[0] / n * v, d[1] / n * v, cfg.get('up', 0.0) * rnd.uniform(.6, 1.4)], spin=[rnd.uniform(-1, 1) * cfg.get('spin', 0.0) for _ in range(3)], bounce=cfg.get('bounce', .25)))
    return out


def drive(objs, frames, cfg, duration, fps=30, seed=1):
    """[(object, [its world matrix on each frame])] for the parts of one thing"""
    from mathutils import Matrix, Quaternion, Vector
    skip = cfg.get('skip'); objs = [o for o in objs if o.type == 'MESH' and not (skip and skip in o.name)]
    if not objs: return []
    M0 = [o.matrix_world.copy() for o in objs]; C = [m @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8) for o, m in zip(objs, M0)]
    Q = [m.to_quaternion() for m in M0]; H = [[d / 2 for d in o.dimensions] for o in objs]
    spec = dict(fps=fps, frames=frames, floor=cfg.get('floor', 0.0), statics=cfg.get('statics', []), bodies=bodies(C, H, [(q.x, q.y, q.z, q.w) for q in Q], cfg, cfg.get('at', 0.0) * duration, seed))
    out = []
    for o, m0, c0, q0, rows in zip(objs, M0, C, Q, simulate(spec)):
        rest = (Matrix.Translation(c0) @ q0.to_matrix().to_4x4()).inverted() @ m0
        out.append((o, [Matrix.Translation(Vector(r[:3])) @ Quaternion((r[6], r[3], r[4], r[5])).to_matrix().to_4x4() @ rest for r in rows]))
    return out
