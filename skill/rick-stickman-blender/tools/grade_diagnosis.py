"""grade_diagnosis: find WHICH stage makes a render too saturated / too warm, instead of cutting globally.
Renders the current scene + camera with one stage neutralised at a time and reports the change in saturation and warm share:
    stage        what is switched
    full         the scene as it is
    no_grade     compositor off (lighting_rigs.grade: filmic contrast, tint, haze, glare)
    sun_white    every sun / area key coloured white (keeps strength)
    mat_desat    every material's base colour saturation x0.6 (HueSat node before the Principled base colour)
    veg_desat    only vegetation materials (names with leaf / grass / tree / bush / tuft / flower / ridge) x0.6
    sky_neutral  the world's sky colour -> grey (sun and lights keep their colour)
Usage inside a Blender script after the scene is built and the camera set:
    import grade_diagnosis as gd; rows = gd.run(sc, out_dir, ref=dict(sat=0.31, warm=0.25), res=(270, 480), samples=8)
    print(gd.table(rows))          # also written to <out_dir>/grade_diagnosis.md and .json
The stage with the largest move TOWARD the reference is the fix target; the fix is made at that stage (material colours, vegetation palette, sun colour, grade), never as one global saturation cut."""
import bpy, os, json
from PIL import Image
import numpy as np

VEG = ('leaf', 'leaves', 'grass', 'tree', 'bush', 'tuft', 'flower', 'ridge', 'foliage', 'hedge')


def stats(path):
    im = Image.open(path).convert('RGB').resize((180, 320)); hsv = np.asarray(im.convert('HSV')).astype(np.float32) / 255; h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return dict(sat=float(s.mean()), val=float(v.mean()), warm=float((((h < 0.17) | (h > 0.95)) & (s > 0.25)).mean()))


def _render(sc, path, res, samples):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.cycles.samples = samples if hasattr(sc, 'cycles') else 0
    try: sc.eevee.taa_render_samples = samples
    except Exception: pass
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); return stats(path)


def run(sc, out_dir, ref=None, res=(270, 480), samples=8):
    os.makedirs(out_dir, exist_ok=True); rows = []
    use_nodes = sc.use_nodes
    base = _render(sc, os.path.join(out_dir, 'full.png'), res, samples); rows.append(('full', base))
    # no_grade
    sc.use_nodes = False; rows.append(('no_grade', _render(sc, os.path.join(out_dir, 'no_grade.png'), res, samples))); sc.use_nodes = use_nodes
    # sun_white
    saved = [(l, tuple(l.data.color)) for l in sc.objects if l.type == 'LIGHT']
    for l, _c in saved: l.data.color = (1, 1, 1)
    rows.append(('sun_white', _render(sc, os.path.join(out_dir, 'sun_white.png'), res, samples)))
    for l, c in saved: l.data.color = c
    # sky_neutral
    w = sc.world; sky = None
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.bl_idname == 'ShaderNodeTexSky': sky = n
    if sky is not None:
        old = (sky.sky_type, getattr(sky, 'sun_disc', None)); bg = w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs['Color'].default_value = (0.55, 0.6, 0.66, 1); bg.inputs['Strength'].default_value = 1.0
        out = [n for n in w.node_tree.nodes if n.bl_idname == 'ShaderNodeOutputWorld'][0]; prev = [l.from_socket for l in out.inputs['Surface'].links]
        w.node_tree.links.new(bg.outputs[0], out.inputs['Surface']); rows.append(('sky_neutral', _render(sc, os.path.join(out_dir, 'sky_neutral.png'), res, samples)))
        if prev: w.node_tree.links.new(prev[0], out.inputs['Surface'])
        w.node_tree.nodes.remove(bg)
    # mat_desat / veg_desat: HueSat nodes spliced in, removed again with the original link restored
    for stage, sel in (('mat_desat', lambda m: True), ('veg_desat', lambda m: any(k in m.name.lower() for k in VEG))):
        undo = []
        for m in bpy.data.materials:
            if not m.use_nodes or not sel(m): continue
            nt = m.node_tree
            for b in [n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled']:
                inp = b.inputs['Base Color']; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.6
                src = inp.links[0].from_socket if inp.links else None
                if src is not None: nt.links.new(src, hs.inputs['Color'])
                else: hs.inputs['Color'].default_value = inp.default_value
                nt.links.new(hs.outputs['Color'], inp); undo.append((nt, b, hs, src))
        rows.append((stage, _render(sc, os.path.join(out_dir, stage + '.png'), res, samples)))
        for nt, b, hs, src in undo:
            nt.nodes.remove(hs)
            if src is not None: nt.links.new(src, b.inputs['Base Color'])
    return _analyse(rows, ref, out_dir)


def _analyse(rows, ref, out_dir):
    full = dict(rows)['full']; out = []
    for name, st in rows:
        d = dict(stage=name, sat=round(st['sat'], 3), warm=round(st['warm'], 3), val=round(st['val'], 3), d_sat=round(st['sat'] - full['sat'], 3), d_warm=round(st['warm'] - full['warm'], 3))
        if ref and name != 'full':
            gap_s = abs(full['sat'] - ref['sat']); gap_w = abs(full['warm'] - ref['warm'])
            d['closes_sat'] = round(gap_s - abs(st['sat'] - ref['sat']), 3); d['closes_warm'] = round(gap_w - abs(st['warm'] - ref['warm']), 3)
        out.append(d)
    json.dump(dict(ref=ref, rows=out), open(os.path.join(out_dir, 'grade_diagnosis.json'), 'w'), indent=1); open(os.path.join(out_dir, 'grade_diagnosis.md'), 'w').write(table(out, ref))
    return out


def table(rows, ref=None):
    L = [f'# grade diagnosis (ref {ref})' if ref else '# grade diagnosis', '', '| stage | sat | warm | val | d sat | d warm | closes sat gap | closes warm gap |', '|---|---|---|---|---|---|---|---|']
    for r in rows: L.append(f"| {r['stage']} | {r['sat']} | {r['warm']} | {r['val']} | {r['d_sat']} | {r['d_warm']} | {r.get('closes_sat', '')} | {r.get('closes_warm', '')} |")
    cand = [r for r in rows if r['stage'] != 'full' and 'closes_sat' in r]
    if cand:
        bs = max(cand, key=lambda r: r['closes_sat']); bw = max(cand, key=lambda r: r['closes_warm'])
        L += ['', f"Saturation gap is moved most by **{bs['stage']}** ({bs['closes_sat']:+}); warmth gap by **{bw['stage']}** ({bw['closes_warm']:+}). Fix at that stage."]
    return '\n'.join(L) + '\n'
