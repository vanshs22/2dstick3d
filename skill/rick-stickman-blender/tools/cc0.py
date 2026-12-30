"""cc0: Poly Haven (CC0) textures and models as reusable inputs. Files are cached outside git in assets/cc0/ and listed with licence and hash in assets/cc0_manifest.json.

    python3 tools/cc0.py fetch                    # everything in the manifest (run once per machine)
    python3 tools/cc0.py add texture cobblestone_floor_04 | add model wine_barrel_01
    cc0.tex('cobblestone_floor_04')               # {'Diffuse': path, 'Rough': path, 'Displacement': path, 'mean': [r,g,b]} or None when not fetched
    cc0.model('wine_barrel_01', height=0.9)       # bpy: root empty, origin at the ground centre, scaled to a height in metres
A missing file never breaks a scene: materials_lib falls back to its procedural shader and says so once."""
import json, os, sys, urllib.request, hashlib
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, '..', 'assets', 'cc0'); MAN = os.path.join(HERE, '..', 'assets', 'cc0_manifest.json')
KITMODELS = os.path.join(HERE, '..', '..', '..', 'experimental', 'mromi_style', 'kit', 'public', 'models')
MAPS = ('Diffuse', 'Rough', 'Displacement')


def manifest():
    return json.load(open(MAN)) if os.path.exists(MAN) else dict(source='https://polyhaven.com', licence='CC0 1.0', textures={}, models={})


def _get(url, path=None):
    d = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'generic-client'}), timeout=90).read()
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(d)
    return d


def add(kind, aid, res='1k'):
    f = json.loads(_get(f'https://api.polyhaven.com/files/{aid}')); out = os.path.join(DIR, kind + 's', aid)
    if kind == 'texture':
        got = {}
        for m in MAPS:
            u = f.get(m, f.get('AO' if m == 'Displacement' else m)); u = u and u[res]['jpg']['url']
            if u: _get(u, os.path.join(out, m + '.jpg')); got[m] = u
        from PIL import Image
        im = Image.open(os.path.join(out, 'Diffuse.jpg')).convert('RGB').resize((64, 64)); px = [[(c / 255) ** 2.2 for c in p] for p in im.getdata()]
        return dict(maps=got, mean=[round(sum(p[i] for p in px) / len(px), 4) for i in range(3)])
    g = f['gltf'][res]['gltf']; name = os.path.basename(g['url']); jobs = [(g['url'], os.path.join(out, name))]
    for rel, v in g['include'].items():
        q = os.path.normpath(os.path.join(out, rel))
        if not q.startswith(os.path.normpath(out)): raise ValueError('path leaves the asset folder: ' + rel)
        jobs.append((v['url'], q))
    for u, q in jobs: _get(u, q)
    return dict(file=name, url=g['url'])


def _ready(kind, aid, e):
    d = os.path.join(DIR, kind + 's', aid); return all(os.path.exists(os.path.join(d, m + '.jpg')) for m in e['maps']) if kind == 'texture' else os.path.exists(os.path.join(d, e['file']))


def fetch(items, res='1k'):
    """items = [(kind, id)]; downloads what is missing, updates the manifest. Returns the ids that failed."""
    M = manifest(); bad = []
    todo = [(k, i) for k, i in items if not (i in M[k + 's'] and _ready(k, i, M[k + 's'][i]))]
    def one(j):
        try: return j, add(*j, res=res)
        except Exception as e: return j, e
    with ThreadPoolExecutor(8) as ex:
        for (k, i), r in ex.map(one, todo):
            if isinstance(r, Exception): bad.append((k, i, repr(r)[:120]))
            else: M[k + 's'][i] = r
    os.makedirs(os.path.dirname(MAN), exist_ok=True); json.dump(M, open(MAN, 'w'), indent=1, sort_keys=True); return bad


_M = None
def tex(aid):
    global _M
    _M = _M or manifest(); e = _M['textures'].get(aid)
    if not e or not _ready('texture', aid, e): return None
    d = os.path.join(DIR, 'textures', aid); return dict({m: os.path.join(d, m + '.jpg') for m in e['maps']}, mean=e['mean'])


def sky(aid, band=(.30, .50), turn=(.10, .40), width=2048):
    """a photograph of a real sky (Poly Haven, CC0) for behind a window: a piece just above the horizon, cached as a JPG"""
    from PIL import Image
    out = os.path.join(DIR, 'skies', f'{aid}_{band[0]}_{turn[0]}.jpg')
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True); raw = out + '.full'; _get(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/{aid}.jpg', raw)
        Image.MAX_IMAGE_PIXELS = None; im = Image.open(raw).convert('RGB'); W, H = im.size; im.crop((int(turn[0] * W), int(band[0] * H), int(turn[1] * W), int(band[1] * H))).resize((width, width // 3), Image.LANCZOS).save(out, quality=90); os.remove(raw)
    return out


def model(aid, height=None, length=None, name=None, tint=None):
    """import a CC0 model under one empty; origin = ground centre. height or length (m) rescales it. The mesh data is shared between copies."""
    import bpy
    from mathutils import Vector
    e = manifest()['models'].get(aid)
    if not e or not _ready('model', aid, e): raise FileNotFoundError(f'cc0 model {aid} not fetched: python3 tools/cc0.py add model {aid}')
    key = 'cc0_src_' + aid; src = [o for o in bpy.data.objects if o.get('cc0') == key]
    if not src:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(DIR, 'models', aid, e['file'])); new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update(); keep = []
        for o in new:
            if o.type == 'MESH': me = o.data.copy() if o.data.users > 1 else o.data; me.transform(o.matrix_world); q = bpy.data.objects.new(key, me); q['cc0'] = key; keep.append(q)
        for o in new: bpy.data.objects.remove(o, do_unlink=True)
        for q in keep: q.use_fake_user = True
        src = keep
    P = [v.co for o in src for v in o.data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)])
    s = height / (hi.z - lo.z) if height else length / max(hi.x - lo.x, hi.y - lo.y) if length else 1.0
    root = bpy.data.objects.new(name or aid, None); bpy.context.scene.collection.objects.link(root)
    for o in src:
        c = bpy.data.objects.new(f'{name or aid}_part', o.data); bpy.context.scene.collection.objects.link(c); c.parent = root; c.scale = (s,) * 3; c.location = (-(lo.x + hi.x) / 2 * s, -(lo.y + hi.y) / 2 * s, -lo.z * s)
    root['cc0_id'] = aid; root['dims'] = [round(v * s, 3) for v in (hi - lo)]; return root


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['fetch']: M = manifest(); print('failed:', fetch([('texture', t) for t in M['textures']] + [('model', t) for t in M['models']]))
    elif a[:1] == ['add'] and len(a) > 2: print('failed:', fetch([(a[1], i) for i in a[2:]]))
    else: sys.exit(__doc__)
