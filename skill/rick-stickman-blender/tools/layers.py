"""8-layer scene ladder (idea from the MIT repo InvincibleXray/blender-3d-asset: one scene, built up Blockout -> Model -> Color -> Texture -> Sky -> Sun -> Air -> Grade,
every layer a visible, checkable step and a render of its own). Ours switches layers on a scene that world_v2 + the shot already built, so every layer is the SAME frame:

  1 Blockout  clay override, big masses only (terrain, ridges, road, rail, vehicles), studio key
  2 Model     + vegetation, clouds, cast, props: still clay
  3 Color     real albedo, flat (every material swapped for a plain diffuse of its base colour), flat light: reads like the toy blockout of the reference reels
  4 Texture   real shaders (noise, ramps, per-instance colour), still flat light
  5 Sky       physical sky as the only light
  6 Sun       + the theme sun: shadows, contact, form
  7 Air       + mist haze on geometry (aerial perspective)
  8 Grade     + AgX look, colour balance, bloom, vignette; kit cards graded apart (white faces stay white)

usage (inside a built scene): lad = Ladder(sc, world, cam); lad.apply(n); lad.render_all(out_dir, 'shot_005')  -> L1..L8 pngs, ladder sheet, layers.json (QA: each layer must change the picture)
"""
import bpy, os, json
import numpy as np
import sbl, world_v2 as wr

LAYERS = ['Blockout', 'Model', 'Color', 'Texture', 'Sky', 'Sun', 'Air', 'Grade']

def _first_color(nt, sock, depth=0):
    """base colour of a socket: its default, or the colour found by walking upstream (ramp middle, RGB node, mix input A)"""
    if depth > 6: return None
    if not sock.is_linked: return tuple(sock.default_value) if hasattr(sock.default_value, '__len__') and len(sock.default_value) >= 3 else None
    n = sock.links[0].from_node
    if n.type == 'VALTORGB': e = n.color_ramp.elements; return tuple(e[len(e) // 2].color)
    if n.type == 'RGB': return tuple(n.outputs[0].default_value)
    for name in ('Color', 'A', 'Color1', 'Base Color'):
        s = n.inputs.get(name)
        if s is not None and s.type == 'RGBA':
            c = _first_color(nt, s, depth + 1)
            if c: return c
    for s in n.inputs:
        if s.type == 'RGBA':
            c = _first_color(nt, s, depth + 1)
            if c: return c
    return None

def base_color(mat):
    if not mat or not mat.use_nodes: return tuple(mat.diffuse_color) if mat else (0.5, 0.5, 0.5, 1)
    b = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    c = _first_color(mat.node_tree, b.inputs['Base Color']) if b else None
    return (c[0], c[1], c[2], 1.0) if c else (0.5, 0.5, 0.5, 1.0)

def _flat_mat(src):
    m = bpy.data.materials.new('flat_' + src.name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = base_color(src); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
    return m

class Ladder:
    def __init__(self, sc, world, cam=None):
        self.sc, self.W, self.cam = sc, world, cam; self.P, self.T = world['P'], world['T']
        self.sky_world = sc.world; self.sun = world['sun']; self.sun_e = self.sun.data.energy
        self.flat_world = bpy.data.worlds.new('ladder_flat'); self.flat_world.use_nodes = True
        bg = self.flat_world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.62, 0.62, 0.62, 1); bg.inputs['Strength'].default_value = 1.0
        self.terr = world['terrain']; self.slots = []; self.flat = {}
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.name.startswith('KC_'): continue   # cards keep their own art shader
            for i, s in enumerate(o.material_slots):
                if s.material: self.slots.append((o, i, s.material))
        for _, _, m in self.slots:
            if m not in self.flat: self.flat[m] = _flat_mat(m)
        self.clay = bpy.data.materials.new('ladder_clay'); self.clay.use_nodes = True; self.clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.62, 0.6, 0.57, 1)
        self.late = [o for o in bpy.data.objects if o.name == 'clouds' or o.name.startswith(('KC_', 'steam', 'bonnet'))]   # model-layer extras
        self.late_hidden0 = {o: o.hide_render for o in self.late}

    def _slots(self, mode):
        for o, i, m in self.slots: o.material_slots[i].material = self.flat[m] if mode == 'flat' else m

    def apply(self, n):
        sc = self.sc; vl = sc.view_layers[0]
        vl.material_override = self.clay if n <= 2 else None
        self._slots('flat' if n == 3 else 'real')
        for m in self.terr.modifiers:
            if m.name.startswith('gn_'): m.show_render = n >= 2
        for o in self.late: o.hide_render = self.late_hidden0[o] if n >= 2 else True   # shot-hidden things (no steam in this shot) stay hidden
        sc.world = self.sky_world if n >= 5 else self.flat_world
        self.sun.hide_render = n < 6 and n >= 3; self.sun.data.energy = self.sun_e * (0.35 if n <= 2 else 1.0)
        if n <= 2: self.flat_world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
        else: self.flat_world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
        wr.grade(sc, self.P, self.T, haze_amount=0.0 if n < 7 else None, graded=n >= 8)
        bpy.context.view_layer.update()

    def render_all(self, out, name, layers=range(1, 9)):
        from PIL import Image, ImageDraw
        os.makedirs(out, exist_ok=True); ims = []; rec = []
        for n in layers:
            self.apply(n); p = os.path.join(out, f'{name}_L{n}_{LAYERS[n - 1]}.png'); self.sc.render.filepath = p; bpy.ops.render.render(write_still=True)
            im = Image.open(p).convert('RGB'); ims.append(im); a = np.asarray(im.resize((90, 160))).astype(np.float32)
            prev = np.asarray(ims[-2].resize((90, 160))).astype(np.float32) if len(ims) > 1 else None
            rec.append(dict(layer=n, name=LAYERS[n - 1], file=os.path.basename(p), mean=[round(float(x), 1) for x in a.mean((0, 1))], change_vs_prev=round(float(np.abs(a - prev).mean()), 2) if prev is not None else None,
                            changed_px=round(float((np.abs(a - prev).max(2) > 10).mean()), 3) if prev is not None else None,   # share of pixels that moved by >10 levels: local effects (shadows, haze) show here even when the mean barely moves
                            visible_objects=sum(1 for o in bpy.data.objects if not o.hide_render)))
        w, h = ims[0].size; t = 220; th = int(t * h / w); S = Image.new('RGB', (len(ims) * t, th + 18), 'white'); d = ImageDraw.Draw(S)
        for i, (n, im) in enumerate(zip(layers, ims)): S.paste(im.resize((t, th)), (i * t, 0)); d.text((i * t + 4, th + 3), f'{n} {LAYERS[n - 1]}', fill='black')
        S.save(os.path.join(out, f'{name}_ladder.jpg'), quality=88)
        flat = [r for r in rec if r['change_vs_prev'] is not None and r['change_vs_prev'] < 0.5 and (r['changed_px'] or 0) < 0.01]   # a layer that changes nothing is a layer that did nothing
        json.dump(dict(shot=name, layers=rec, dead_layers=[r['name'] for r in flat], note='Sun and Air legitimately read near zero when the camera is inside the car (roof blocks the sun, no distance to haze): documented in docs/PRODUCTION_QA_ROUND_4.md'), open(os.path.join(out, f'{name}_layers.json'), 'w'), indent=1)
        return rec
