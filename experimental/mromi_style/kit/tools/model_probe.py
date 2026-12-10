# Measure a glTF model the way kit.tsx <Mdl> places it (scaled to height h, x/z centred, bottom at y=0):
# footprint (half sizes), and the SEAT TOP = highest surface hit by downward rays within r of a point (default: the centre) -> sit.y.
# usage: model_probe.py models_dir name h [r=0.08] [ox=0 oz=0]     prints JSON {hx, hz, top, seat}
#        model_probe.py --fill [id ...]   (run in the kit dir) writes assets/catalog.json `probe: {top_y, seat_y?, grip?}` in metres in the
#            model's local space (Mdl's: x/z centred, bottom y=0, scaled to the entry's h_m) for the seats in SEATS (seat_y) and the holdable
#            props in GRIPS (grip = the two hand points [[x,y,z],[x,y,z]]: the two ends of the object's long horizontal axis at hand height).
#            The engine scales a probe by (placed height / h_m): engine/plan/plan.ts probeOf.
import json, sys, struct, os, numpy as np
SEATS = ['GreenChair_01', 'Rockingchair_01', 'SchoolChair_01', 'WoodenChair_01', 'painted_wooden_chair_01', 'metal_stool_01', 'wooden_stool_01',
         'painted_wooden_bench', 'modular_street_seating', 'sofa_02']
# holdable props -> where the hands go, as a fraction of the height (flat things: the rim; tall things: mid-body)
# (tea_set_01 and brass_goblets are sets of several cups: no single grip)
GRIPS = {'vintage_electric_kettle': 0.55, 'brass_pan_01': 0.8, 'Camera_01': 0.5, 'vintage_video_camera': 0.5,
         'vintage_radio_transceiver': 0.5, 'boombox': 0.5, 'wooden_bowl_01': 0.8, 'carved_wooden_plate': 0.6, 'binder_notebook': 0.5,
         'book_encyclopedia_set_01': 0.5, 'wooden_crate_01': 0.6, 'wooden_crate_02': 0.6, 'wicker_basket_01': 0.8}
def qm(q):
    x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    M = np.eye(4); R = qm(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1])); M[:3, :3] = R; M[:3, 3] = n.get('translation', [0, 0, 0]); return M
def load(d, name, h):
    """vertices V (Nx3) and triangles A, B, C (Mx3 corners) of the model placed like <Mdl>: scaled to height h, x/z centred, bottom at y=0"""
    g = json.load(open(f'{d}/{name}/{name}.gltf')); bufs = [open(f'{d}/{name}/{b["uri"]}', 'rb').read() for b in g['buffers']]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = a['count']; off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        raw = bufs[v['buffer']]
        if a['type'] == 'SCALAR': return np.frombuffer(raw, dtype={5121: '<u1', 5123: '<u2', 5125: '<u4'}[a['componentType']], count=n, offset=off)
        st = v.get('byteStride', 12)
        return np.array([struct.unpack_from('<3f', raw, off + k * st) for k in range(n)])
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
    V = (V - [c[0], lo[1], c[2]]) * k; T = np.vstack(T)
    return V, V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
def ray(A, B, C, x, z):   # highest triangle under a vertical ray at (x, z)
    d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); ok = np.abs(d) > 1e-12; d = np.where(ok, d, 1)
    l1 = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / d; l2 = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / d; l3 = 1 - l1 - l2
    m = ok & (l1 >= 0) & (l2 >= 0) & (l3 >= 0); y = l1 * A[:, 1] + l2 * B[:, 1] + l3 * C[:, 1]
    return float(y[m].max()) if m.any() else None
def seat_y(A, B, C, r=0.08, ox=0.0, oz=0.0):
    hits = [ray(A, B, C, ox + r * np.cos(a) * q, oz + r * np.sin(a) * q) for q in (0, 0.5, 1) for a in np.linspace(0, 6.283, 8, endpoint=False)]
    hits = [y for y in hits if y is not None]
    return float(np.median(hits)) if hits else None
def grips(V, top, frac):
    """two hand points: the ends of the long horizontal axis of the surface in a band around frac*top (hands on the sides / handles)"""
    y = frac * top; S = V[np.abs(V[:, 1] - y) <= 0.12 * top]
    if len(S) < 4: S = V
    ax = 0 if np.ptp(S[:, 0]) >= np.ptp(S[:, 2]) else 2; o = 2 - ax; w = np.ptp(S[:, ax]) * 0.1
    ends = [S[S[:, ax] <= S[:, ax].min() + w], S[S[:, ax] >= S[:, ax].max() - w]]
    out = []
    for e in ends:
        p = [0.0, y, 0.0]; p[ax] = float(e[:, ax].mean()); p[o] = float(e[:, o].mean()); out.append([round(v, 3) for v in p])
    return sorted(out)   # [lower x (or z), higher]
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--fill':
        CAT = 'assets/catalog.json'; cat = json.load(open(CAT)); want = sys.argv[2:] or SEATS + list(GRIPS)
        for e in cat:
            if e['id'] not in want: continue
            V, A, B, C = load('public/models', e['id'], e['h_m']); top = float(V[:, 1].max()); pr = {'top_y': round(top, 3)}
            if e['id'] in SEATS: pr['seat_y'] = round(seat_y(A, B, C), 3)
            if e['id'] in GRIPS: pr['grip'] = grips(V, top, GRIPS[e['id']])
            e['probe'] = pr; print(e['id'], json.dumps(pr))
        open(CAT, 'w').write('[\n' + ',\n'.join(json.dumps(e) for e in cat) + '\n]\n')   # the format fetch_assets.py --lock writes
        sys.exit()
    d, name, h = sys.argv[1], sys.argv[2], float(sys.argv[3]); r = float(sys.argv[4]) if len(sys.argv) > 4 else 0.08
    ox = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0; oz = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
    V, A, B, C = load(d, name, h); lo, hi = V.min(0), V.max(0); s = seat_y(A, B, C, r, ox, oz)
    print(json.dumps({'hx': round((hi[0] - lo[0]) / 2, 3), 'hz': round((hi[2] - lo[2]) / 2, 3), 'top': round(float(hi[1]), 3), 'seat': round(s, 3) if s is not None else None}))
