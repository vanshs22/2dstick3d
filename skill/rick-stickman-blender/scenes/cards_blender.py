"""Kit character cards in Blender: the kit's own part textures (PNG, exported from the skill's charparts.ts) on alpha planes, placed each frame by the matrices the
kit's rig produced (tools/chardump_pack.py). Same art, same pose, same staging as the Remotion render. Kit axes (x, y up, z to camera) -> Blender (x, -z, y)."""
import bpy, os, json, gzip
from mathutils import Matrix, Vector

P = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); PI = P.inverted()

CARD_EMIT, CARD_LIT = 2.5, 0.25   # calibrated by tests/test_render_bpy.py FaceWhite: the head renders within tolerance of its texture under every theme

def card_material(name, png, emit=CARD_EMIT, lit=CARD_LIT):
    """kit card: the art itself (emission, so the white head stays white under warm or orange light) mixed with a small lit share
    (diffuse, so cards still darken a little in cast shadow and pick up the scene's light direction); alpha cut-out from the texture."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(png); t.interpolation = 'Linear'; t.image.alpha_mode = 'STRAIGHT'
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = emit; L.new(t.outputs['Color'], em.inputs['Color'])
    df = N.new('ShaderNodeBsdfDiffuse'); L.new(t.outputs['Color'], df.inputs['Color'])
    mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = lit; L.new(em.outputs[0], mx.inputs[1]); L.new(df.outputs[0], mx.inputs[2])
    tr = N.new('ShaderNodeBsdfTransparent'); al = N.new('ShaderNodeMixShader'); L.new(t.outputs['Alpha'], al.inputs[0]); L.new(tr.outputs[0], al.inputs[1]); L.new(mx.outputs[0], al.inputs[2])
    out = N.new('ShaderNodeOutputMaterial'); L.new(al.outputs[0], out.inputs['Surface'])
    try: m.blend_method = 'CLIP'
    except Exception: pass
    return m

def plane_mesh(name='card'):
    me = bpy.data.meshes.new(name); me.from_pydata([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv'); [setattr(uv.data[i], 'uv', u) for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    return me

def build_cards(cdir, fr, emit=CARD_EMIT):
    """cdir has cards.json.gz + the PNGs. fr = (first, last) Blender frames (kit frame f is Blender frame f + 1). Returns the number of cards."""
    d = json.load(gzip.open(os.path.join(cdir, 'cards.json.gz'), 'rt')); mats = {}; meshes = {}; coll = bpy.context.scene.collection; n = 0
    for cid, c in d['cards'].items():
        base = c['pk'].replace('#far', ''); tx = d['tex'].get(base)
        if not tx: continue
        if base not in mats: mats[base] = card_material('card_' + tx['file'][:8], os.path.join(cdir, tx['file']), emit); meshes[base] = plane_mesh('card_' + tx['file'][:8]); meshes[base].materials.append(mats[base])   # one mesh per texture: materials live on the mesh
        o = bpy.data.objects.new('card_' + cid, meshes[base]); coll.objects.link(o)
        o.rotation_mode = 'QUATERNION'; o.visible_shadow = False; o.visible_glossy = False; o.pass_index = 7   # world_v2.CARD_INDEX
        have = {int(f) + 1: m for f, m in c['m'].items() if fr[0] <= int(f) + 1 <= fr[1]}
        if not have: o.hide_render = True; continue
        prev = None
        for fi in range(fr[0], fr[1] + 1):
            on = fi in have
            if on:
                m = have[fi]; kb = Matrix(((m[0], m[3], m[6], m[9]), (m[1], m[4], m[7], m[10]), (m[2], m[5], m[8], m[11]), (0, 0, 0, 1)))
                mb = P @ kb @ PI; loc, rot, sc = mb.decompose()
                o.location = loc; o.rotation_quaternion = rot; o.scale = sc
                for pth in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(pth, frame=fi)
            if on != prev:
                o.hide_render = not on; o.keyframe_insert('hide_render', frame=fi); prev = on
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        n += 1
    return n
