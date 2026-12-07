# Measure a glTF model the way kit.tsx <Mdl> places it (scaled to height h, x/z centred, bottom at y=0):
# footprint (half sizes), and the SEAT TOP = highest surface hit by downward rays within r of a point (default: the centre) -> sit.y.
# usage: model_probe.py models_dir name h [r=0.08] [ox=0 oz=0]     prints JSON {hx, hz, top, seat}
import json, sys, struct, os, numpy as np
d, name, h = sys.argv[1], sys.argv[2], float(sys.argv[3]); r = float(sys.argv[4]) if len(sys.argv) > 4 else 0.08
ox = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0; oz = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
g = json.load(open(f'{d}/{name}/{name}.gltf')); bufs = [open(f'{d}/{name}/{b["uri"]}', 'rb').read() for b in g['buffers']]
def acc(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = a['count']; off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    raw = bufs[v['buffer']]
    if a['type'] == 'SCALAR':
        f = {5121: 'B', 5123: 'H', 5125: 'I'}[a['componentType']]; return np.frombuffer(raw, dtype='<' + f.lower().replace('b', 'u1').replace('h', 'u2').replace('i', 'u4') if False else {'B': '<u1', 'H': '<u2', 'I': '<u4'}[f], count=n, offset=off)
    st = v.get('byteStride', 12)
    return np.array([struct.unpack_from('<3f', raw, off + k * st) for k in range(n)])
def qm(q):
    x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    M = np.eye(4); R = qm(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1])); M[:3, :3] = R; M[:3, 3] = n.get('translation', [0, 0, 0]); return M
P, T = [], []
def walk(i, M):
    n = g['nodes'][i]; M = M @ mat(n)
    if 'mesh' in n:
        for pr in g['meshes'][n['mesh']]['primitives']:
            v = acc(pr['attributes']['POSITION']); w = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]
            ix = acc(pr['indices']).astype(int) if 'indices' in pr else np.arange(len(v)); T.append(ix.reshape(-1, 3) + sum(len(q) for q in P)); P.append(w)
    for c in n.get('children', []): walk(c, M)
for i in g['scenes'][g.get('scene', 0)]['nodes']: walk(i, np.eye(4))
V = np.vstack(P); lo, hi = V.min(0), V.max(0); k = h / (hi[1] - lo[1]); c = (lo + hi) / 2
V = (V - [c[0], lo[1], c[2]]) * k
T = np.vstack(T); A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
def ray(x, z):   # highest triangle under a vertical ray at (x, z)
    d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); ok = np.abs(d) > 1e-12; d = np.where(ok, d, 1)
    l1 = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / d; l2 = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / d; l3 = 1 - l1 - l2
    m = ok & (l1 >= 0) & (l2 >= 0) & (l3 >= 0); y = l1 * A[:, 1] + l2 * B[:, 1] + l3 * C[:, 1]
    return float(y[m].max()) if m.any() else None
hits = [ray(ox + r * np.cos(a) * q, oz + r * np.sin(a) * q) for q in (0, 0.5, 1) for a in np.linspace(0, 6.283, 8, endpoint=False)]
hits = [y for y in hits if y is not None]
near = np.array([[0, np.median(hits), 0]]) if hits else []
print(json.dumps({'hx': round((hi[0] - lo[0]) * k / 2, 3), 'hz': round((hi[2] - lo[2]) * k / 2, 3), 'top': round(float(V[:, 1].max()), 3),
                  'seat': round(float(near[:, 1].max()), 3) if len(near) else None}))
