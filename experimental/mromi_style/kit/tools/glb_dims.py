# Measure the raw height (m, glTF y-up) of every model in public/models from its own geometry (node transforms applied).
# Poly Haven glTFs are in real metres, so this is the model's true size; tools/scale_check.mjs compares it with PH_H.
# usage: python3 tools/glb_dims.py [models_dir=public/models] [name ...]   prints JSON {name: height} (null = files missing)
import json, sys, struct, os, numpy as np
D = sys.argv[1] if len(sys.argv) > 1 else 'public/models'
def qm(q):
    x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    M = np.eye(4); M[:3, :3] = qm(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M
def height(name):
    g = json.load(open(f'{D}/{name}/{name}.gltf')); bufs = [open(f'{D}/{name}/{b["uri"]}', 'rb').read() for b in g['buffers']]
    lo, hi = [], []
    def walk(i, M):
        n = g['nodes'][i]; M = M @ mat(n)
        if 'mesh' in n:
            for pr in g['meshes'][n['mesh']]['primitives']:
                a = g['accessors'][pr['attributes']['POSITION']]; v = g['bufferViews'][a['bufferView']]
                off = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 12)
                p = np.array([struct.unpack_from('<3f', bufs[v['buffer']], off + k * st) for k in range(a['count'])])
                w = (np.c_[p, np.ones(len(p))] @ M.T)[:, 1]; lo.append(w.min()); hi.append(w.max())
        for c in n.get('children', []): walk(c, M)
    for i in g['scenes'][g.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    return round(float(max(hi) - min(lo)), 3)
def safe(n):   # a model whose buffer file is missing is reported as null (unusable), not a crash
    try: return height(n)
    except (FileNotFoundError, NotADirectoryError): return None
names = sys.argv[2:] or [n for n in sorted(os.listdir(D)) if os.path.exists(f'{D}/{n}/{n}.gltf')]
print(json.dumps({n: safe(n) for n in names}))
