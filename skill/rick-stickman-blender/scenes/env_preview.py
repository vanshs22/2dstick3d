"""env_preview: one still of a place from a low and a high camera, to look at it before any film uses it.
    <bpy python> scenes/env_preview.py <kind> <out prefix> [samples]"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'tools')]
import bpy, scene_templates as st, lighting_rigs as lr, sbl, env_builders as eb

kind, out = sys.argv[1], sys.argv[2]; m = eb.layout(kind); x, y = m['stage']
ctx = st.build(dict(id=kind, template=m.get('template', 'env'), theme=m['theme'], seed=7, subjects={}, shots=[], res=[540, 960], samples=int(sys.argv[3]) if len(sys.argv) > 3 else 24, env=dict(kind=kind), zfight_fix=False, ridges=False))
sc = bpy.context.scene
CAMS = dict(desert=[((-2.5, -6, 2.4), (1.6, 10, 1.6), 28), ((-14, -8, 12), (2, 14, .5), 30)], drop_tower=[((-5, -14, 1.7), (0, 12, 8), 22), ((-20, -16, 20), (0, 12, 5), 30)])
for tag, (loc, tgt, lens) in zip(('low', 'high'), CAMS.get(kind, [((x, y - 9, 1.8), (x, y, 1.4), 28), ((x - 9, y - 10, 9), (x, y, 1), 30)])):
    sc.camera = sbl.make_camera(tag, loc, tgt, focal=lens, fstop=11, sc=sc)
    for o in [o for o in sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    lr.apply(sc, m['theme'], subject=tgt, cam=loc, key_scale=m.get('key_scale', 1.0)); sc.render.filepath = f'{out}_{tag}.png'; bpy.ops.render.render(write_still=True)
