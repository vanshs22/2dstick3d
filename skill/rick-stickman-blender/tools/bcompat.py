"""Blender 4.2 .. 5.x compatibility layer. Every API that changed between the versions we run goes through here, so scene code stays version-free.
Changes covered (see docs/BLENDER_VERSION_COMPATIBILITY.md):
  - compositor: 4.x scene.node_tree + Composite node; 5.x scene.compositing_node_group (a node group) + Group Output
  - compositor Math/MixRGB: 4.x CompositorNodeMath/MixRGB; 5.x the shared ShaderNodeMath/ShaderNodeMix
  - compositor node settings: 4.x node properties (glare_type, threshold, lift...); 5.x input sockets (menus are strings)
  - sky texture: 4.x 'NISHITA' + dust_density; 5.x 'MULTIPLE_SCATTERING' + aerosol_density"""
import bpy

V5 = bpy.app.version >= (5, 0, 0)

def comp_tree(sc):
    """fresh, empty compositor tree for the scene; returns (tree, output_node) where output_node.inputs[0] takes the final image"""
    sc.render.use_compositing = True
    if V5:
        g = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = g
        g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        return g, g.nodes.new('NodeGroupOutput')
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
    return nt, nt.nodes.new('CompositorNodeComposite')

def math(nt, op, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath' if V5 else 'CompositorNodeMath'); n.operation = op; n.use_clamp = clamp
    if b is not None: n.inputs[1].default_value = b
    return n

def rand_node(N, kind, lo, hi, seed=0):
    """Random Value node. Up to 5.2 it holds one hidden Min / Max / Value set per data type; 5.3 keeps only the set in use. The enabled sockets are the right ones in both. Returns (node, value output)"""
    n = N.new('FunctionNodeRandomValue'); n.data_type = kind; on = lambda c, nm: next(s for s in c if s.name == nm and s.enabled)
    on(n.inputs, 'Min').default_value = lo; on(n.inputs, 'Max').default_value = hi; on(n.inputs, 'Seed').default_value = seed; return n, on(n.outputs, 'Value')

class Mix:
    """colour mix with the same handles in both versions: .fac .a .b .out"""
    def __init__(self, nt, blend='MIX', fac=None):
        if V5:
            n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend
            self.fac, self.a, self.b, self.out = n.inputs['Factor'], n.inputs[6], n.inputs[7], n.outputs[2]
        else:
            n = nt.nodes.new('CompositorNodeMixRGB'); n.blend_type = blend
            self.fac, self.a, self.b, self.out = n.inputs[0], n.inputs[1], n.inputs[2], n.outputs[0]
        if fac is not None: self.fac.default_value = fac
        self.node = n

def glare_fog(nt, threshold=0.9, amount=0.2):
    """fog-glow bloom; amount = share of glare added (4.x mix = 2*amount-1, 5.x strength = amount)"""
    n = nt.nodes.new('CompositorNodeGlare')
    if V5:
        n.inputs['Type'].default_value = 'Fog Glow'; n.inputs['Quality'].default_value = 'Medium'
        n.inputs['Threshold'].default_value = threshold; n.inputs['Strength'].default_value = amount; n.inputs['Size'].default_value = 0.6
    else:
        n.glare_type = 'FOG_GLOW'; n.quality = 'MEDIUM'; n.threshold = threshold; n.size = 8; n.mix = 2 * amount - 1
    return n, n.inputs[0], n.outputs[0]

def color_balance(nt, lift, gamma, gain):
    n = nt.nodes.new('CompositorNodeColorBalance')
    if V5:
        n.inputs['Type'].default_value = 'Lift/Gamma/Gain'
        for k, v in (('Lift', lift), ('Gamma', gamma), ('Gain', gain)):
            s = [i for i in n.inputs if i.name == k and i.type == 'RGBA'][0]; s.default_value = (*v, 1)
        return n, n.inputs['Image'], n.outputs[0]
    n.correction_method = 'LIFT_GAMMA_GAIN'; n.lift = lift; n.gamma = gamma; n.gain = gain
    return n, n.inputs[1], n.outputs[0]

def hue_sat(nt, sat=1.0, val=1.0):
    n = nt.nodes.new('CompositorNodeHueSat'); n.inputs['Saturation'].default_value = sat; n.inputs['Value'].default_value = val
    return n, n.inputs['Image'], n.outputs[0]

def vignette_mask(nt, w=1.05, h=0.95, blur_px=260):
    """soft ellipse mask, 1 inside, falls off to 0 at the frame corners; returns its output socket"""
    e = nt.nodes.new('CompositorNodeEllipseMask'); b = nt.nodes.new('CompositorNodeBlur')
    if V5:
        e.inputs['Size'].default_value = (w, h); b.inputs['Size'].default_value = (blur_px, blur_px); b.inputs['Type'].default_value = 'Gaussian'
    else:
        e.width = w; e.height = h; b.size_x = b.size_y = blur_px; b.filter_type = 'FAST_GAUSS'
    nt.links.new(e.outputs[0], b.inputs['Image'])
    return b.outputs[0]

def id_mask(nt, index, aa=True):
    """object-index mask (anti-aliased); returns (input socket for IndexOB, output socket)"""
    n = nt.nodes.new('CompositorNodeIDMask')
    if V5: n.inputs['Index'].default_value = index; n.inputs['Anti-Alias'].default_value = aa
    else: n.index = index; n.use_antialiasing = aa
    return n.inputs[0], n.outputs[0]

def sky_physical(sk, air=1.3, dust=1.8, ozone=1.0):
    """physical sky in either version"""
    if V5:
        sk.sky_type = 'MULTIPLE_SCATTERING'; sk.aerosol_density = dust
    else:
        sk.sky_type = 'NISHITA'; sk.dust_density = dust
    sk.air_density = air; sk.ozone_density = ozone

def eval_location(ob):
    """world position of an object after the depsgraph update (never the stale matrix_world of a just-moved object)"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    return ob.evaluated_get(dg).matrix_world.translation.copy()

if __name__ == '__main__':   # self-check: builds a tiny compositor graph in the running version
    sc = bpy.context.scene; nt, out = comp_tree(sc); rl = nt.nodes.new('CompositorNodeRLayers')
    m = Mix(nt, fac=0.3); nt.links.new(rl.outputs['Image'], m.a); g, gi, go = glare_fog(nt); nt.links.new(m.out, gi)
    c, ci, co = color_balance(nt, (1, 1, 1), (1, 1, 1), (1, 1, 1)); nt.links.new(go, ci); h, hi, ho = hue_sat(nt, 1.2); nt.links.new(co, hi)
    v = Mix(nt, 'MULTIPLY', 0.5); nt.links.new(ho, v.a); nt.links.new(vignette_mask(nt), v.b); nt.links.new(v.out, out.inputs[0])
    w = bpy.data.worlds.new('w'); w.use_nodes = True; sky_physical(w.node_tree.nodes.new('ShaderNodeTexSky'))
    assert abs(math(nt, 'MULTIPLY', 2.0).inputs[1].default_value - 2.0) < 1e-6
    print('bcompat OK', bpy.app.version_string)
