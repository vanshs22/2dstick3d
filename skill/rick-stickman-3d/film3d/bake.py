"""bake: the light that bounces, traced once per set and stored on the geometry, so three.js only has to draw. CPU, Embree (pip install embreex).
    python bake.py <export dir> [place ...] [--rays 48] [--shots a,b]
set_<place>.glb -> set_<place>.lit.glb: meshes merged per material, large faces cut to about MAX_EDGE near the cameras so light can vary across them, attribute _BAKE = irradiance (W/m2, linear RGB) from sky, soft lamps and two bounces of everything,
the key light itself excluded (sun, or the strongest panel indoors): the renderer draws it with a real shadow map. <shot>.glb gets the same, lit inside its set; drawn people get one light value per person (_BAKE on their cards)."""
import difflib, io, json, math, os, re, struct, sys, time
import numpy as np
from PIL import Image
import relief
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
MAX_EDGE, FAR, CELL, EPS = .38, .055, .03, .004   # an edge may be MAX_EDGE long, or FAR x its distance to the nearest shot camera
CT = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4', 5120: 'i1', 5122: 'i2'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)


# ---- GLB in / out
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); [g.setdefault(k, []) for k in ('nodes', 'meshes', 'materials', 'accessors', 'bufferViews')]; return g, memoryview(b)[28 + n:]   # a shot of the bare place holds nothing of its own
def acc(g, B, i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride')
    if st and st != t.itemsize * k: return np.ndarray((a['count'], k), t, B, o, (st, t.itemsize)).copy()
    return np.frombuffer(B, t, a['count'] * k, o).reshape(a['count'], k)
def image(g, B, i): v = g['bufferViews'][g['images'][i]['bufferView']]; return bytes(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
def save(p, g, B, groups, cache=None):
    """same materials and pictures, geometry replaced by one mesh per group"""
    out = io.BytesIO(); views, ac = [], []
    def put(b, target=None):
        while out.tell() % 4: out.write(b'\0')
        views.append(dict(buffer=0, byteOffset=out.tell(), byteLength=len(b), **(dict(target=target) if target else {}))); out.write(b); return len(views) - 1
    raw = [image(g, B, i) for i in range(len(g.get('images', [])))]
    if cache: relief.attach(g, raw, cache)
    ims = [dict(im, bufferView=put(b)) for b, im in zip(raw, g.get('images', []))]; meshes, nodes = [], []
    def a(x, t, target=34962, mm=False): x = np.ascontiguousarray(x); ac.append(dict(bufferView=put(x.tobytes(), target), componentType={'f': 5126, 'u': 5125}[x.dtype.kind], count=len(x), type=t, **(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if mm else {}))); return len(ac) - 1
    for q in (c for q in groups for c in chunks(q)):
        at = dict(POSITION=a(q['P'].astype('f4'), 'VEC3', mm=True), NORMAL=a(q['N'].astype('f4'), 'VEC3'), _BAKE=a(q['E'].astype('f4'), 'VEC3'))
        if q['U'] is not None: at['TEXCOORD_0'] = a(q['U'][:, :2].astype('f4'), 'VEC2')
        first = 4 if q.get('lm') else 2
        if q.get('lm'): at['TEXCOORD_1'] = a(q['U'][:, 2:4].astype('f4'), 'VEC2')
        T = [dict(POSITION=a(q['U'][:, i:i + 3].astype('f4'), 'VEC3', mm=True)) for i in range(first, q['U'].shape[1], 3)] if q['U'] is not None else []   # where a moving part goes in the other states of the shot
        meshes.append(dict(primitives=[dict(**(dict(targets=T) if T else {}), attributes=at, indices=a(q['F'].astype('u4').reshape(-1, 1), 'SCALAR', 34963), **(dict(material=q['m']) if q['m'] is not None else {}))])); nodes.append(dict(mesh=len(meshes) - 1, name=q['name'], extras=q.get('x', {})))
    h = {k: g[k] for k in ('asset', 'materials', 'textures', 'samplers', 'extensionsUsed') if k in g}; bin_ = out.getvalue(); bin_ += b'\0' * (-len(bin_) % 4)
    h.update(images=ims, bufferViews=views, accessors=ac, meshes=meshes, nodes=nodes, scenes=[dict(nodes=list(range(len(nodes))))], scene=0, buffers=[dict(byteLength=len(bin_))]); j = json.dumps(h).encode(); j += b' ' * (-len(j) % 4)
    open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bin_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x004E4942) + bin_)


def chunks(q):
    if q['card'] or len(q['F']) < 3000: return [q]
    c = np.floor(q['P'][q['F']].mean(1)[:, [0, 2]] / CHUNK).astype(int); _, k = np.unique(c, axis=0, return_inverse=True); out = []
    for i in range(k.max() + 1): u, f = np.unique(q['F'][k.ravel() == i], return_inverse=True); out.append({**q, 'F': f.reshape(-1, 3), **{x: q[x][u] for x in 'PNUE'}})
    return out


def mat4(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', (1, 1, 1)))
    M[:3, 3] = n.get('translation', (0, 0, 0)); return M
def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def materials(g, B):
    """mean colour and glow of each material: what a bounce picks up"""
    im = {}; A, G, cut = [], [], []
    for m in g.get('materials', []):
        p = m.get('pbrMetallicRoughness', {}); c = np.array(p.get('baseColorFactor', (1, 1, 1, 1))[:3], float)
        if 'baseColorTexture' in p:
            i = g['textures'][p['baseColorTexture']['index']]['source']
            if i not in im: q = np.asarray(Image.open(io.BytesIO(image(g, B, i))).convert('RGBA').resize((32, 32), Image.BOX)) / 255.0; im[i] = (lin(q[..., :3]) * q[..., 3:]).sum((0, 1)) / max(q[..., 3].sum(), 1e-6)
            c = c * im[i]
        A.append(np.clip(c, 0, .9)); G.append(np.array(m.get('emissiveFactor', (0, 0, 0)), float) * m.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1) * (0 if 'emissiveTexture' in m else 1)); cut.append(m.get('alphaMode', 'OPAQUE') != 'OPAQUE')
    return np.array(A + [[.6, .6, .6]]), np.array(G + [[0, 0, 0]]), np.array(cut + [False])


CHUNK = 9.0   # metres: the browser skips the parts of a set the lens cannot see


def plain(n): return re.sub(r'\.\d+$', '', n)   # an asset built again gets its materials again, numbered


def parts(g, B):
    for n in g['nodes']:
        if 'mesh' in n and not n['name'].startswith('x_KC'):
            for p in g['meshes'][n['mesh']]['primitives']: yield n, p, plain(g['materials'][p['material']]['name']) if 'material' in p else '', g['accessors'][p['attributes']['POSITION']]['count']


def others(g, B, alts):
    """the machines of a shot in their other states: ({id(primitive): (moved by per state, seen in state)}, parts that exist only in another state). Parts are paired in building order by material and size"""
    A = list(parts(g, B)); D = {id(p): (np.zeros((c, 3 * len(alts))), [True] + [False] * len(alts)) for _, p, _, c in A}; new = []; names = {plain(m['name']): i for i, m in reversed(list(enumerate(g['materials'])))}; at = lambda G, b, n, p: (lambda M: acc(G, b, p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3])(mat4(n))
    for k, (G, b) in enumerate(alts):
        C = list(parts(G, b)); sm = difflib.SequenceMatcher(None, [x[2:] for x in A], [x[2:] for x in C], autojunk=False); used = set()
        for i, j, n in sm.get_matching_blocks():
            for t in range(n): (na, pa, *_), (nc, pc, *_) = A[i + t], C[j + t]; d, see = D[id(pa)]; d[:, 3 * k:3 * k + 3] = at(G, b, nc, pc) - at(g, B, na, pa); see[k + 1] = True; used.add(j + t)
        for j, (n, p, m, c) in enumerate(C):
            if j in used: continue
            if m not in names: print('WARN a part of', m, 'exists only in another state and its material is not in this shot: left out'); continue
            new.append((G, b, n, p, names[m], [q == k + 1 for q in range(len(alts) + 1)]))
    return D, new


def groups(g, B, eyes=(), alts=()):
    D = {}; X = {}; moved, new = others(g, B, alts) if alts else ({}, [])
    for g_, B_, n, p, m, see in [(g, B, n, p, p.get('material'), None) for n in g['nodes'] if 'mesh' in n for p in g['meshes'][n['mesh']]['primitives']] + new:
        M = mat4(n); R = np.linalg.inv(M[:3, :3]).T; flip = np.linalg.det(M[:3, :3]) < 0; name = n.get('name', '')
        # a leaf folded to a line has no normal: it looks up, or its light is not a number
        at = p['attributes']; P = acc(g_, B_, at['POSITION']) @ M[:3, :3].T + M[:3, 3]; N = acc(g_, B_, at['NORMAL']) @ R.T; N = np.nan_to_num(N); l_ = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l_ > 1e-6, N / np.maximum(l_, 1e-9), (0., 1., 0.)); F = acc(g_, B_, p['indices']).reshape(-1, 3).astype('i8'); F = F[:, ::-1] if flip else F; U = acc(g_, B_, at['TEXCOORD_0']) if 'TEXCOORD_0' in at else np.zeros((len(P), 2)); x = {}; lm = 'TEXCOORD_1' in at
        if lm: U = np.hstack([U, acc(g_, B_, at['TEXCOORD_1'])])   # the light picture's own layout rides along (sets never morph)
        card = m is not None and g['materials'][m]['name'].startswith('card_'); held = re.match(r'x_(KCP_.+)_\d+$', name)
        if card: k = (m, len(D)); x = dict(slot=name[2:])
        elif held: k = (m, held[1]); x = dict(mover=held[1])
        else:
            d, see = moved.get(id(p), (None, see)); go = d is not None and np.abs(d).max() > 1e-4; x = dict(see=see) if see and not all(see) else {}; k = (m, str((go, x)))
            if go: U = np.hstack([U, d])
        k = (k, lm); X[k] = x; D.setdefault(k, []).append((P, N, U, F, acc(g_, B_, at['_BAKE']).astype(float) if '_BAKE' in at else None))
    out = []
    for ((m, i_), lm), L in D.items():
        o = np.cumsum([0] + [len(q[0]) for q in L[:-1]]); name = g['materials'][m]['name'] if m is not None else 'none'
        q = dict(m=m, name=name, P=np.vstack([x[0] for x in L]), N=np.vstack([x[1] for x in L]), U=np.vstack([x[2] for x in L]), F=np.vstack([x[3] + s for x, s in zip(L, o)])); q['card'] = name.startswith('card_'); q['x'] = X[((m, i_), lm)]; q['lm'] = lm
        if not q['card'] and '_BAKE' not in g['meshes'][0]['primitives'][0]['attributes']: refine(q, eyes)   # a baked file is already cut
        if '_BAKE' in g['meshes'][0]['primitives'][0]['attributes']: q['E'] = np.vstack([x[4] for x in L])
        out.append(q)
    return out


def refine(q, eyes, rounds=9):
    """split every edge longer than MAX_EDGE at its middle. The rule looks at the edge alone, so both triangles beside it agree and no crack opens. Between two opposite normals (a folded leaf) there is no middle: one of them is kept"""
    P, N, U, F = q['P'], q['N'], q['U'], q['F']
    for _ in range(rounds):
        E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1); mid = (P[E[:, 0]] + P[E[:, 1]]) / 2; near = np.min([np.linalg.norm(mid - e, axis=1) for e in eyes], axis=0) if len(eyes) else np.zeros(len(mid)); long = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) > np.maximum(MAX_EDGE, FAR * near)
        if not long.any(): break
        ue, inv = np.unique(E[long, 0] * len(P) + E[long, 1], return_inverse=True); a, b = ue // len(P), ue % len(P); mid = np.full(len(E), -1); mid[long] = inv.ravel() + len(P); P, U = np.vstack([P, (P[a] + P[b]) / 2]), np.vstack([U, (U[a] + U[b]) / 2]); n = N[a] + N[b]; l = np.linalg.norm(n, axis=1, keepdims=True); N = np.vstack([N, np.where(l > 1e-3, n / np.maximum(l, 1e-9), N[a])])
        m = mid.reshape(3, -1).T; k = (m >= 0).sum(1); new = [F[k == 0]]
        T, X = F[k == 3], m[k == 3]; new += [np.c_[T[:, 0], X[:, 0], X[:, 2]], np.c_[X[:, 0], T[:, 1], X[:, 1]], np.c_[X[:, 2], X[:, 1], T[:, 2]], X]
        for c in (1, 2):   # turn each triangle so its cut edge (or its uncut one) comes first
            s = k == c; T, X = F[s], m[s]; r = np.argmax((X >= 0) if c == 1 else (X < 0), axis=1)[:, None]; ix = (np.arange(3) + r) % 3; T, X = np.take_along_axis(T, ix, 1), np.take_along_axis(X, ix, 1)
            new += [np.c_[T[:, 0], X[:, 0], T[:, 2]], np.c_[X[:, 0], T[:, 1], T[:, 2]]] if c == 1 else [np.c_[T[:, 0], T[:, 1], X[:, 1]], np.c_[T[:, 0], X[:, 1], X[:, 2]], np.c_[X[:, 2], X[:, 1], T[:, 2]]]
        F = np.vstack(new)
    q.update(P=P, N=N, U=U, F=F)


# ---- light
class Sky:
    def __init__(s, path):
        import subprocess; b = open(path, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); h = b[i:j].split(); H, W = int(h[1]), int(h[3]); d = np.frombuffer(b, 'u1', offset=j + 1); a = np.zeros((H, W, 4), 'u1'); p = 0
        for y in range(H):
            if d[p] == 2 and d[p + 1] == 2:
                p += 4
                for c in range(4):
                    x = 0
                    while x < W:
                        n = int(d[p])
                        if n > 128: a[y, x:x + n - 128, c] = d[p + 1]; x += n - 128; p += 2
                        else: a[y, x:x + n, c] = d[p + 1:p + 1 + n]; x += n; p += 1 + n
            else: a[y] = d[p:p + 4 * W].reshape(W, 4); p += 4 * W
        s.px = a[..., :3].astype('f4') * np.ldexp(1.0, a[..., 3:].astype(int) - 136); s.px = s.px.reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3)); s.h, s.w = s.px.shape[:2]
    def __call__(s, d): u = np.arctan2(d[:, 2], d[:, 0]) / math.tau + .5; v = .5 - np.arcsin(np.clip(d[:, 1], -1, 1)) / math.pi; return s.px[np.minimum((v * s.h).astype(int), s.h - 1), (u * s.w).astype(int) % s.w]


def key_of(lamps):
    """the light that draws the shadows: the sun, or indoors the strongest lamp panel. film.js picks the same one"""
    return max([l for l in lamps if l['type'] == 'SUN'] or [l for l in lamps if l['type'] == 'AREA'] or [None], key=lambda l: l['intensity'] if l else 0)


class World:
    def __init__(s, parts, sky, lamps):
        """parts: [(groups, albedo, glow, cut)]. Cards and glass let light through"""
        s.sky, s.lamps = sky, lamps; s.key = key_of(lamps); T, A, G, own = [], [], [], []; o = 0; s.solid = []
        for gs, al, gl, cut in parts:
            for q in gs:
                q['al'] = al[q['m'] if q['m'] is not None else -1]
                if q['card'] or cut[q['m'] if q['m'] is not None else -1]: continue
                q['o'] = o; s.solid.append(q); T.append(q['F'] + o); o += len(q['P']); A.append(np.repeat(q['al'][None], len(q['F']), 0)); G.append(np.repeat(gl[q['m'] if q['m'] is not None else -1][None], len(q['F']), 0))
        s.V = np.vstack([q['P'] for q in s.solid]).astype('f4'); s.F = np.vstack(T); s.A = np.vstack(A); s.G = np.vstack(G); s.scene = rs.EmbreeScene(); s.keep = TriangleMesh(s.scene, s.V[s.F].astype('f4')); s.B = np.zeros((len(s.V), 3)); s.D = np.zeros((len(s.V), 3))
    def hit(s, o, d, far=None): r = s.scene.run(o.astype('f4'), d.astype('f4'), output=True, **({} if far is None else dict(dists=far.astype('f4')))); return r['primID'].astype('i8'), r['tfar'], r['u'], r['v'], r['Ng']
    def direct(s, P, N, rng, sun=True, soft=True):
        E = np.zeros((len(P), 3)); O = P + N * EPS
        for l in s.lamps:
            c = np.array(l['color']) * l['intensity']
            if l is s.key and not sun: continue   # the renderer draws this one with a real shadow
            if l['type'] == 'SUN':
                d = -np.array(l['dir']); cs = np.clip(N @ d, 0, None); k = np.where(cs > 0)[0]
                if len(k): p, *_ = s.hit(O[k], np.repeat(d[None], len(k), 0)); E[k] += (cs[k] * (p < 0))[:, None] * c
            elif soft:
                for _ in range(4):
                    t = np.array(l['pos']) + (rng.random((len(P), 3)) - .5) * l['size']; d = t - O; r = np.linalg.norm(d, axis=1); d /= np.maximum(r, 1e-6)[:, None]; cs = np.clip((N * d).sum(1), 0, None) * (np.clip(-(d @ np.array(l['dir'])), 0, None) if l['type'] == 'AREA' else 1); k = np.where(cs > 1e-4)[0]
                    if len(k): p, tf, *_ = s.hit(O[k], d[k], r[k] * .999); E[k] += ((cs[k] * (p < 0)) / np.maximum(r[k], .25) ** 2)[:, None] * c / 4
        return E
    def gather(s, P, N, rays, rng, first):
        """irradiance from everything around, cosine-weighted. Rays that start inside another part are ignored"""
        a = np.cross(N, np.where(np.abs(N[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]])); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(N, a); E = np.zeros((len(P), 3)); W = np.zeros(len(P)); O = P + N * EPS; r1, r2 = rng.random(len(P)), rng.random(len(P))
        for i in range(rays):
            u = (i + .5) / rays; f = math.tau * ((i * .61803398875 + r1) % 1); u = (u + r2 / rays) % 1; r = np.sqrt(u); d = a * (r * np.cos(f))[:, None] + b * (r * np.sin(f))[:, None] + N * np.sqrt(1 - u)[:, None]; p, t, bu, bv, ng = s.hit(O, d); h = p >= 0; L = np.zeros((len(P), 3)); L[~h] = s.sky(d[~h]); ok = np.ones(len(P), bool)
            if h.any():
                q = p[h]; f3 = s.F[q]; w = np.c_[1 - bu[h] - bv[h], bu[h], bv[h]][:, :, None]; e = (s.D[f3] * w).sum(1) + (s.B[f3] * w).sum(1) * (0 if first else 1); L[h] = s.A[q] * e / math.pi + s.G[q]; fn = np.cross(s.V[f3[:, 1]] - s.V[f3[:, 0]], s.V[f3[:, 2]] - s.V[f3[:, 0]]); ok[h] = ((fn * d[h]).sum(1) < 0) | (t[h] > .12)
            E += L * ok[:, None]; W += ok
        return E * math.pi / np.maximum(W, 1)[:, None], W / rays


def solve(w, gs, rays, first, rng, eyes=()):
    """irradiance on groups: one sample per cell and facing, shared by all corners in it (a cell is CELL wide, or .006 x the distance to the nearest camera), then two light smoothing passes"""
    P = np.vstack([q['P'] for q in gs]); N = np.vstack([q['N'] for q in gs]); off = np.cumsum([0] + [len(q['P']) for q in gs[:-1]]); F = np.vstack([q['F'] + o for q, o in zip(gs, off)]); c = P[F].mean(1); near = np.zeros_like(P); cnt = np.zeros(len(P))
    for j in range(3): np.add.at(near, F[:, j], c); np.add.at(cnt, F[:, j], 1)
    near = near / np.maximum(cnt, 1)[:, None]; v = near - P; ln = np.linalg.norm(v, axis=1, keepdims=True); S = P + v * np.minimum(.35, .05 / np.maximum(ln, 1e-6))   # a little inward: corners often sit inside a neighbour
    lv = np.zeros(len(S)) if not len(eyes) else np.clip(np.floor(np.log2(np.maximum(np.min([np.linalg.norm(S - e, axis=1) for e in eyes], axis=0) * .006 / CELL, 1))), 0, 6)   # doubling steps, so neighbours mostly share a size
    key = np.c_[lv.astype('i8'), np.round(S / (CELL * 2 ** lv)[:, None]).astype('i8'), np.round(N * 2).astype('i8')]; h = (key * np.array([6542989, 73856093, 19349663, 83492791, 1299709, 15485863, 32452843])).sum(1); _, ix, inv = np.unique(h, return_index=True, return_inverse=True); inv = inv.ravel()
    E, ok = [], []
    for i in range(0, len(ix), 120000): j = ix[i:i + 120000]; e, k = w.gather(S[j], N[j], rays, rng, first); E.append(e + w.direct(S[j], N[j], rng, sun=False)); ok.append(k)
    E = np.vstack(E); wt = np.clip(np.concatenate(ok) - .3, 1e-3, 1); fi = inv[F]; same = (N[F[:, 0]] * N[F[:, 1]]).sum(1) > .8
    for _ in range(2):
        s = E * wt[:, None]; n = wt.copy()
        for a, b in ((0, 1), (1, 2), (2, 0)): A, B = fi[same, a], fi[same, b]; np.add.at(s, A, E[B] * wt[B, None] * .5); np.add.at(n, A, wt[B] * .5); np.add.at(s, B, E[A] * wt[A, None] * .5); np.add.at(n, B, wt[A] * .5)
        E = s / n[:, None]
    E = E[inv]
    for q, o in zip(gs, off): q['E'] = E[o:o + len(q['P'])]
    return len(ix)


def people(w, cards, rng):
    """one light per person: mean irradiance around the body, and how much sun reaches it"""
    left = list(cards); who = 0
    while left:
        who += 1; c0 = left[0]['P'].mean(0); cid = lambda q: (re.match(r'KC_(.+)_s\d+$', q['x'].get('slot', '')) or [0, 0])[1]; mine = [q for q in left if (cid(q) == cid(left[0]) if cid(left[0]) else np.hypot(*(q['P'].mean(0) - c0)[[0, 2]]) < .5)]; left = [q for q in left if not any(q is m for m in mine)]; V = np.vstack([q['P'] for q in mine]); lo, hi = V.min(0), V.max(0); mid = (lo + hi) / 2
        D = rng.normal(size=(48, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); P = mid + np.c_[np.zeros(48), np.linspace(-.3, .4, 48) * (hi[1] - lo[1]), np.zeros(48)]; e, _ = w.gather(P, D, 24, rng, False); k = w.key; vis = 0.
        if k: Q = mid + np.c_[np.zeros(9), np.linspace(-.35, .45, 9) * (hi[1] - lo[1]), np.zeros(9)]; d = -np.array(k['dir'])[None] if k['type'] == 'SUN' else np.array(k['pos']) - Q; r = np.linalg.norm(d, axis=1); d = np.broadcast_to(d / r[:, None], (9, 3)); p, *_ = w.hit(Q, d, np.full(9, 1e4) if k['type'] == 'SUN' else r); vis = float((p < 0).mean()) / (1 if k['type'] == 'SUN' else float(r.mean()) ** 2)
        e = e.mean(0) + w.direct(P, D, rng, sun=False).mean(0)
        p, t, *_ = w.hit(mid[None], np.array([[0, -1., 0]])); y = mid[1] - t[0]; on = p[0] >= 0 and abs(y - lo[1]) < .2   # the floor under them, not the edge of the drawing
        for q in mine: q['E'] = np.repeat(e[None], len(q['P']), 0); q['x'] = dict(q['x'], who=who, sun=round(vis, 3), **(dict(feet=float(y)) if on else {}))


def run(d, place, M, rays, only):
    rng = np.random.default_rng(1); t = time.time(); pl = M['places'][place]; lamps = [l for l in pl['lamps'] if l['type'] == 'SUN' or pl['interior'] or l['type'] == 'POINT']; sky = Sky(f'{d}/sky_{place}.hdr'); raw, lit = f'{d}/set_{place}.glb', f'{d}/set_{place}.lit.glb'   # outdoors the studio fill lamps go: real bounce replaces them
    eyes = [np.array(c['eye']) for s in M['shots'] if s['place'] == place for c in (s['a'], *s.get('keys', []), s['b'])]; done = os.path.exists(lit) and os.path.getmtime(lit) > os.path.getmtime(raw); g, B = load(lit if done else raw); S = groups(g, B, eyes); ms = materials(g, B); w = World([(S, *ms)], sky, lamps); w.D = w.direct(w.V, np.vstack([q['N'] for q in w.solid]), rng)
    if not done: n = solve(w, S, max(16, rays // 3), True, rng, eyes); w.B = np.vstack([q['E'] for q in w.solid]); solve(w, S, rays, False, rng, eyes); save(lit, g, B, S); print(f'BAKED {place}: {len(w.V)} corners, {len(w.F)} faces, {n} samples, {time.time() - t:.0f} s', flush=True)
    w.B = np.vstack([q['E'] for q in w.solid])
    for s in M['shots']:
        if s['place'] != place or only and s['id'] not in only: continue
        t = time.time(); g2, B2 = load(f"{d}/{s['id']}.glb"); X = groups(g2, B2, eyes, [load(f"{d}/{s['id']}.s{k}.glb") for k in range(1, 1 + len(s.get('states', {}).get('rows', [])))]); sol = [q for q in X if not q['card']]; w2 = World([(S, *ms), (X, *materials(g2, B2))], sky, lamps); k = len(w.V); w2.B[:k], w2.D[:k] = w.B, w.D
        if sol: N2 = np.vstack([q['N'] for q in w2.solid if 'o' in q and q['o'] >= k]) if len(w2.V) > k else np.zeros((0, 3)); w2.D[k:] = w2.direct(w2.V[k:], N2, rng) if len(N2) else 0; solve(w2, sol, rays // 2, False, rng)
        people(w2, [q for q in X if q['card']], rng); save(f"{d}/{s['id']}.lit.glb", g2, B2, X, f'{d}/relief'); print(f"BAKED {s['id']} {time.time() - t:.0f} s", flush=True)


if __name__ == '__main__':
    import argparse; ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('places', nargs='*'); ap.add_argument('--rays', type=int, default=48); ap.add_argument('--shots', default=''); a = ap.parse_args(); M = json.load(open(f'{a.dir}/manifest.json')); only = [x for x in a.shots.split(',') if x]
    P = [p for p in a.places or list(M['places']) if not only or any(s['id'] in only and s['place'] == p for s in M['shots'])]
    if len(P) > 1:   # places know nothing of each other: three at a time
        import subprocess; from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(min(3, os.cpu_count() or 1)) as X: sys.exit(max(X.map(lambda p: abs(subprocess.call([sys.executable, __file__, a.dir, p, '--rays', str(a.rays), '--shots', a.shots])), P)))
    for p in a.places or list(M['places']):
        if not only or any(s['id'] in only and s['place'] == p for s in M['shots']): run(a.dir, p, M, a.rays, only)
