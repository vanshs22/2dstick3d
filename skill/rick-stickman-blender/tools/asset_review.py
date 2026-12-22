"""asset_review: the acceptance sheet of an asset: front, side, rear, three-quarter and close-up on a neutral stage with a 1.7 m figure for scale, plus measured checks. An asset is not approved from its name or its numbers, only from this picture.
   /tmp/bpyenv/bin/python tools/asset_review.py render out_dir hoist,barn,hoist:p=0.1;rope=cut;safety=0      (kind[:opt=value;...])
   python3 tools/asset_review.py sheet out_dir                      -> out_dir/review.jpg + review.json (verdict stays "unreviewed" until someone writes it with: approve out_dir kind "note" / reject ...)"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); VIEWS = ('front', 'side', 'rear', 'three_quarter', 'close')


def parse(s):
    k, _, o = s.partition(':'); d = {}
    for p in filter(None, o.split(';')): a, b = p.split('='); d[a] = float(b) if b.replace('.', '', 1).lstrip('-').isdigit() else b
    return k, {a: (bool(v) if a in ('safety', 'staging', 'lit') else int(v) if isinstance(v, float) and v == int(v) and a in ('floors', 'seed', 'load', 'n') else v) for a, v in d.items()}


def render(out, items, res=300, samples=8):
    import bpy, sbl, materials_lib as ml, assets_lib as al, lighting_rigs as lr, scene_templates, forest_lib; from mathutils import Vector
    os.makedirs(out, exist_ok=True); rep = {}
    for it in items:
        k, o = parse(it); tag = it.replace(':', '_').replace(';', '_').replace('=', ''); sc = sbl.reset(res=(res, res)); ml.reset(); ml.style('soft'); sbl.render_settings(sc, samples=samples, motion_blur=False)
        if k.startswith('cc0/'): import cc0; root = cc0.model(k[4:], height=o.get('height'), length=o.get('length'))
        else: root = al.build(k, **o)
        sc.view_layers[0].update(); lo, hi = al.bounds(root); c = (lo + hi) / 2; r = max((hi - lo).length, .35); sbl.plane('ground', size=(200, 200), loc=(0, 0, -.004), mat=ml.get('concrete', '#a9a59b', region='stage'))
        man = sbl.principled('scale_fig', '#d0563c', rough=.9); x = hi.x + .35 + r * .04; sbl.cylinder('scale_fig', r=.12, h=1.25, loc=(x, c.y, .62), mat=man); sbl.sphere('scale_fig', r=(.2, .2, .22), loc=(x, c.y, 1.48), mat=man)
        A = {'front': (0, -1, .12), 'side': (1, 0, .12), 'rear': (0, 1, .12), 'three_quarter': (.72, -.8, .38), 'close': (.45, -.9, .25)}
        for v in VIEWS:
            d = Vector(A[v]).normalized(); q = r * (1.55 if v != 'close' else .62); t = c if v != 'close' else c + Vector((0, 0, (hi.z - lo.z) * .12)); loc = t + d * q; loc.z = max(loc.z, .12); [bpy.data.objects.remove(w, do_unlink=True) for w in [w for w in sc.objects if w.name.startswith('rig_')]]
            lr.apply(sc, 'bright_day', subject=tuple(c), cam=tuple(loc)); sc.camera = sbl.make_camera('c', tuple(loc), tuple(t), focal=42, fstop=32); sc.render.filepath = os.path.join(out, f'{tag}__{v}.png'); bpy.ops.render.render(write_still=True)
        ck = al.check(root, expect=al.CATALOGUE.get(k, (0, None))[1] if not o else None); rep[tag] = dict(kind=k, opts=o, size=ck['size'], materials=len(ck['regions']), meshes=ck['n_mesh'], problems=ck['problems'], verdict='unreviewed', note=''); print('ASSET', tag, rep[tag]['size'], ck['problems'])
    p = os.path.join(out, 'review.json'); old = json.load(open(p)) if os.path.exists(p) else {}; old.update(rep); json.dump(old, open(p, 'w'), indent=1)


def sheet(out, cell=240):
    from PIL import Image, ImageDraw
    J = json.load(open(os.path.join(out, 'review.json'))); im = Image.new('RGB', (cell * 5 + 190, cell * len(J)), '#f4f1ea'); D = ImageDraw.Draw(im)
    for i, (t, r) in enumerate(J.items()):
        for j, v in enumerate(VIEWS): im.paste(Image.open(os.path.join(out, f'{t}__{v}.png')).convert('RGB').resize((cell, cell)), (190 + j * cell, i * cell)); D.text((196 + j * cell, i * cell + 4), v, fill='#111')
        D.multiline_text((8, i * cell + 12), f"{t[:28]}\n\n{' x '.join(f'{s:.2f}' for s in r['size'])} m\n{r['materials']} materials\n{r['meshes']} parts\n\n{r['verdict']}\n{r['note'][:60]}", fill='#111')
    im.save(os.path.join(out, 'review.jpg'), quality=88); print(os.path.join(out, 'review.jpg'))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['render']: render(a[1], a[2].split(','))
    elif a[:1] == ['sheet']: sheet(a[1])
    elif a[:1] in (['approve'], ['reject']): p = os.path.join(a[1], 'review.json'); J = json.load(open(p)); J[a[2]].update(verdict=a[0] + ('d' if a[0] == 'approve' else 'ed'), note=' '.join(a[3:])); json.dump(J, open(p, 'w'), indent=1); sheet(a[1])
    else: sys.exit(__doc__)
