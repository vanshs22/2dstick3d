"""materials_lib: one material library for every scene (Blender and, through GLB, the kit).

    mat = materials_lib.get('wood', color='#8a5a32', region='trim')       # cached by (kind, colour, options)
    materials_lib.KINDS                                                    # the 18 kinds
    materials_lib.style('clean'|'soft'|'painted')                          # global shading style, set before get()

Every kind has the same controls (dict `ctl`): base colour, rough, metal, spec, bump (strength), scale (texture size in m),
variation (0..1 colour/roughness break-up), wear (0..1 edge/dirt darkening), normal (optional image path).
Variation and wear are object-space procedural (Noise + Voronoi in object coordinates, so big planes tile correctly), never image files.
Cavity/contact shading: `cavity=True` multiplies the base colour by a Geometry>Pointiness-free AO node (Ambient Occlusion, 'inside'=False)
so creases darken without a baked map. Use it for stylised/clean looks; leave it off for soft PBR where the path tracer already does it.

Region material sets for multi-region assets: `region_set('car', body='#2f62b0')` returns {'body','trim','glass','rubber','light'}.

Styles (when to use which, see references/MATERIALS.md):
  clean   flat-ish colour, low bump, no wear      -> hero props, cards next to characters, cartoon look
  soft    full PBR, mild variation + wear         -> real-world environments, vehicles, interiors (default)
  painted high variation, strong bump, warm wear  -> stylised hand-painted look for terrain, walls, wood
GLB export keeps base colour, roughness, metallic (Principled inputs); procedural variation does not survive export, so
`bake_flat(mat)` below returns the plain Principled twin the exporter should see (export_hero uses it)."""
import bpy
import os
from sbl import hexlin

# kind: base colour, rough, metal, spec, bump, scale(m), variation, wear, extra
KINDS = {
    'wood':       dict(color='#8a5a32', rough=0.62, metal=0.0, spec=0.35, bump=0.35, scale=0.35, variation=0.30, wear=0.25, grain=True),
    'metal':      dict(color='#9aa0a6', rough=0.34, metal=1.0, spec=0.6, bump=0.05, scale=0.5, variation=0.15, wear=0.20),
    'painted_metal': dict(color='#2f62b0', rough=0.36, metal=0.0, spec=0.5, bump=0.04, scale=0.6, variation=0.10, wear=0.25, coat=0.6),
    'rubber':     dict(color='#1b1b1e', rough=0.85, metal=0.0, spec=0.2, bump=0.25, scale=0.08, variation=0.10, wear=0.15),
    'glass':      dict(color='#9fc2d6', rough=0.04, metal=0.0, spec=0.9, bump=0.0, scale=1.0, variation=0.0, wear=0.0, alpha=0.35),
    'plastic':    dict(color='#d8d8d0', rough=0.45, metal=0.0, spec=0.5, bump=0.02, scale=0.4, variation=0.05, wear=0.10),
    'fabric':     dict(color='#a8553f', rough=0.92, metal=0.0, spec=0.15, bump=0.45, scale=0.03, variation=0.18, wear=0.10, weave=True),
    'stone':      dict(color='#8d8a82', rough=0.85, metal=0.0, spec=0.25, bump=0.7, scale=0.9, variation=0.35, wear=0.30),
    'concrete':   dict(color='#a7a49d', rough=0.9, metal=0.0, spec=0.2, bump=0.4, scale=1.5, variation=0.30, wear=0.35),
    'brick':      dict(color='#9b4b36', rough=0.88, metal=0.0, spec=0.2, bump=0.55, scale=0.22, variation=0.35, wear=0.25, bricks=True),
    'soil':       dict(color='#5a4126', rough=0.95, metal=0.0, spec=0.1, bump=0.6, scale=0.6, variation=0.45, wear=0.0),
    'grass':      dict(color='#5f8a35', rough=0.9, metal=0.0, spec=0.1, bump=0.3, scale=0.8, variation=0.40, wear=0.0),
    'leaves':     dict(color='#4a7a2e', rough=0.75, metal=0.0, spec=0.25, bump=0.1, scale=0.4, variation=0.45, wear=0.0),
    'water':      dict(color='#3d7f96', rough=0.06, metal=0.0, spec=0.8, bump=0.08, scale=3.0, variation=0.15, wear=0.0, alpha=0.8),
    'ceramic':    dict(color='#ecebe4', rough=0.18, metal=0.0, spec=0.7, bump=0.0, scale=0.3, variation=0.04, wear=0.05, coat=0.5),
    'leather':    dict(color='#6b3d28', rough=0.55, metal=0.0, spec=0.4, bump=0.3, scale=0.05, variation=0.15, wear=0.25),
    'paper':      dict(color='#efe8d6', rough=0.9, metal=0.0, spec=0.1, bump=0.05, scale=0.2, variation=0.08, wear=0.10),
    'mechanical': dict(color='#4a4d52', rough=0.45, metal=0.85, spec=0.5, bump=0.12, scale=0.3, variation=0.25, wear=0.40),
}
# image textures (tools/cc0.py, Poly Haven CC0): kind -> (texture id, size of one tile in m, how much of the texture's own hue is kept 0..1, relief in m).
# The texture is divided by its mean colour and multiplied by the asked colour, so a palette colour stays that colour and only gains real detail.
TEX = {
    'rope': ('hessian_230', .12, 0.1, 0.001), 'mud': ('brown_mud_02', 2.0, 0.3, 0.02),
    'wood': ('wood_table_001', 0.9, 0.0, 0.002), 'floorboards': ('brown_planks_05', 2.0, 0.35, 0.006), 'planks': ('weathered_planks', 2.0, 0.1, 0.008), 'parquet': ('herringbone_parquet', 1.6, 0.2, 0.003),
    'brick': ('red_brick_03', 1.5, 0.35, 0.012), 'stone': ('brushed_concrete', 2.0, 0.0, 0.004), 'stone_block': ('castle_brick_07', 3.0, 0.3, 0.03), 'concrete': ('concrete_floor_02', 3.0, 0.1, 0.004),
    'cobble': ('cobblestone_floor_04', 2.4, 0.3, 0.04), 'asphalt': ('asphalt_02', 2.5, 0.2, 0.006), 'roof_tile': ('clay_roof_tiles_02', 2.0, 0.3, 0.04), 'slate': ('grey_roof_tiles', 2.0, 0.2, 0.025), 'corrugated': ('corrugated_iron_02', 1.6, 0.3, 0.02),
    'marble': ('marble_01', 1.6, 0.2, 0.0), 'floor_tile': ('floor_tiles_06', 2.0, 0.2, 0.003), 'aged_paint': ('rusty_painted_metal', 1.4, 0.25, 0.003), 'aged_metal': ('rusty_metal_02', 1.2, 0.5, 0.003), 'painted_wood': ('blue_painted_planks', 2.0, 0.0, 0.006),
    'paving': ('concrete_pavement_02', 2.4, 0.2, 0.01), 'sand': ('coast_sand_01', 2.0, 0.3, 0.02), 'wet_sand': ('damp_beach_sand', 2.0, 0.3, 0.015), 'snow': ('snow_03', 3.0, 0.1, 0.03), 'leather': ('brown_leather', 0.6, 0.0, 0.002), 'fabric': ('hessian_230', 0.35, 0.0, 0.001),
    'plaster': ('painted_plaster_wall', 2.4, 0.3, 0.004), 'metal': ('brushed_concrete', 1.4, 0.0, 0.0004), 'painted_metal': ('brushed_concrete', 1.1, 0.0, 0.0006), 'ceramic': ('marble_01', 0.7, 0.0, 0.0), 'paper': ('beige_wall_001', 0.25, 0.0, 0.0002), 'mechanical': ('brushed_concrete', 0.8, 0.0, 0.001), 'rock': ('rock_face', 4.0, 0.4, 0.15), 'soil': ('brown_mud_02', 2.5, 0.3, 0.03), 'grass': ('leafy_grass', 3.0, 0.35, 0.03), 'gravel': ('gravel_floor_02', 2.0, 0.3, 0.03), 'carpet': ('dirty_carpet', 1.5, 0.0, 0.004),
}
for _k, _b in dict(floorboards=('wood', '#7a5636'), planks=('wood', '#8a6a48'), parquet=('wood', '#9a6a3c'), stone_block=('stone', '#a49a88'), cobble=('stone', '#77726c'), asphalt=('concrete', '#4a4b50'), roof_tile=('brick', '#9a5236'), slate=('stone', '#565c66'),
                   corrugated=('metal', '#8a9096'), marble=('ceramic', '#e6e2da'), floor_tile=('ceramic', '#cfc8ba'), aged_paint=('painted_metal', '#5a7a78'), aged_metal=('mechanical', '#7a5a46'), painted_wood=('wood', '#5f8a8a'), sand=('soil', '#d9c08c'),
                   wet_sand=('soil', '#a88a60'), snow=('soil', '#eef2f8'), plaster=('concrete', '#e2d6bf'), rock=('stone', '#7d766c'), gravel=('soil', '#8d8578'), paving=('stone', '#a59d90'), rope=('fabric', '#c9a366'), mud=('soil', '#5b4532'), carpet=('fabric', '#8a3a36')).items():
    KINDS[_k] = dict(KINDS[_b[0]], color=_b[1]); [KINDS[_k].pop(x, None) for x in ('bricks', 'grain', 'weave')]
for _k, _v in dict(corrugated=dict(metal=0.6, rough=0.5), aged_metal=dict(rough=0.7, metal=0.5), aged_paint=dict(coat=0.0, rough=0.6), wet_sand=dict(rough=0.35, spec=0.5), marble=dict(rough=0.2), snow=dict(rough=0.8)).items(): KINDS[_k].update(_v)
_missing = set()


def _image_detail(nt, b, ctl, tid, size, keep, relief, oc):
    """wire a CC0 texture set in object space (box projection, no UVs needed). Returns the colour socket or None when the files are absent."""
    import cc0
    T = cc0.tex(tid)
    if not T:
        if tid not in _missing: _missing.add(tid); print(f'materials_lib: texture {tid} not fetched, procedural shader used (python3 tools/cc0.py fetch)')
        return None
    woody = os.environ.get('PHOTO') and ('wood' in tid or 'plank' in tid or 'parquet' in tid)
    if woody: size *= 1.6   # photo render: larger, calmer grain
    mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0 / size,) * 3; nt.links.new(oc, mp.inputs['Vector'])
    def img(m, data):
        t = _n(nt, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(T[m], check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.2; nt.links.new(mp.outputs[0], t.inputs['Vector'])
        if data: t.image.colorspace_settings.name = 'Non-Color'
        return t.outputs['Color']
    want = hexlin(ctl['color'])[:3]; mean = T['mean']; lum = sum(mean) / 3
    base = img('Diffuse', False)
    g = _n(nt, 'ShaderNodeHueSaturation'); g.inputs['Saturation'].default_value = 0.25 + 0.75 * keep; nt.links.new(base, g.inputs['Color']); base = g.outputs[0]   # keep = share of the texture's hue that survives the tint
    gain = [w / max(lum * (1 - keep) + m * keep, 0.01) for w, m in zip(want, mean)]
    if os.environ.get('PHOTO'):   # photo render: divide by the average the picture has after the hue is taken out, or a dark wood comes out twice as bright as its colour
        s = 0.25 + 0.75 * keep; gain = [w / max(max(mean) - (max(mean) - m) * s, 0.004) for w, m in zip(want, mean)]
        flat_ = [max(mean) - (max(mean) - m) * s for m in mean]; soft = _n(nt, 'ShaderNodeMix'); soft.data_type = 'RGBA'; soft.inputs[0].default_value = .45 if woody else .8   # share of the picture's contrast that stays
        soft.inputs[6].default_value = flat_ + [1]; nt.links.new(base, soft.inputs[7]); base = soft.outputs[2]
    mx = _n(nt, 'ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; nt.links.new(base, mx.inputs[0]); mx.inputs[1].default_value = gain
    if 'Rough' in T:   # texture roughness swings around the kind's own value
        r = _n(nt, 'ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.use_clamp = True; nt.links.new(img('Rough', True), r.inputs[0]); r.inputs[1].default_value = 0.5; r.inputs[2].default_value = max(0.02, ctl['rough'] - 0.3); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    if relief > 0 and 'Displacement' in T:
        bm = _n(nt, 'ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.8; bm.inputs['Distance'].default_value = relief; nt.links.new(img('Displacement', True), bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    return mx.outputs[0]


STYLES = {   # multipliers on (variation, wear, bump) and cavity default
    'clean':   dict(var=0.35, wear=0.0, bump=0.3, cavity=False, rough_add=0.05),
    'soft':    dict(var=1.0, wear=1.0, bump=1.0, cavity=False, rough_add=0.0),
    'painted': dict(var=1.6, wear=1.2, bump=1.4, cavity=True, rough_add=0.08),
}
_state = dict(style='soft')
_cache = {}


def reset():
    """forget cached materials (call after sbl.reset / read_factory_settings)"""
    _cache.clear()


def style(name=None):
    if name: _state['style'] = name
    return _state['style']


class _Mix:
    """shader-tree multiply mix (ShaderNodeMix exists in 4.x and 5.x): .fac .a .b .out"""
    def __init__(self, nt):
        n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'
        self.fac, self.a, self.b, self.out = n.inputs['Factor'], n.inputs[6], n.inputs[7], n.outputs[2]


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _bump_chain(nt, src_out, strength, scale, bump_in, obj_coord):
    tex = _n(nt, 'ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 1.0 / max(scale, 1e-3) * 2.0; tex.inputs['Detail'].default_value = 6
    nt.links.new(obj_coord, tex.inputs['Vector'])
    bm = _n(nt, 'ShaderNodeBump'); bm.inputs['Strength'].default_value = min(1.0, strength); bm.inputs['Distance'].default_value = 0.02
    nt.links.new(tex.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], bump_in)


def get(kind, color=None, region='', style_name=None, cavity=None, **over):
    """material of `kind`; `over` overrides any ctl key (rough, metal, spec, bump, scale, variation, wear, alpha, coat, normal)."""
    base = KINDS[kind]; ctl = dict(base); ctl.update(over)
    if color: ctl['color'] = color
    st = STYLES[style_name or _state['style']]
    key = (kind, ctl['color'], region, tuple(sorted((k, str(v)) for k, v in over.items())), style_name or _state['style'], cavity)
    try:
        if key in _cache and _cache[key].name in bpy.data.materials: return _cache[key]
    except ReferenceError: _cache.clear()
    name = f"ml_{kind}_{region or ctl['color'].lstrip('#')}_{len(_cache)}"
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = min(1.0, ctl['rough'] + st['rough_add']); b.inputs['Metallic'].default_value = ctl['metal']
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs: b.inputs[k].default_value = ctl['spec']; break
    if ctl.get('coat'):
        for k in ('Coat Weight', 'Clearcoat'):
            if k in b.inputs: b.inputs[k].default_value = ctl['coat']; break
    if ctl.get('alpha', 1.0) < 1.0: b.inputs['Alpha'].default_value = ctl['alpha']
    tc = _n(nt, 'ShaderNodeTexCoord'); oc = tc.outputs['Object']
    # colour variation: object-space noise, multiplies the base colour (hue-stable: lightness only)
    var = ctl['variation'] * st['var']; wear = ctl['wear'] * st['wear']
    col = _n(nt, 'ShaderNodeRGB'); col.outputs[0].default_value = hexlin(ctl['color'])
    last = col.outputs[0]
    tx = TEX.get(ctl.get('tex_kind', kind)) if ctl.get('tex', True) and (style_name or _state['style']) != 'clean' and not os.environ.get('NO_TEX') else None
    pic = _image_detail(nt, b, ctl, tx[0], ctl.get('tsize', tx[1]), tx[2], tx[3] * ctl.get('relief', 1.0), oc) if tx else None
    if pic is not None: last = pic; var *= 0.45; ctl['bricks'] = False   # the picture carries the detail; a weak large-scale noise still breaks tiling
    if var > 0.001:
        nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0 / max(ctl['scale'] if pic is None else tx[1] * 1.7, 1e-3); nz.inputs['Detail'].default_value = 4; nt.links.new(oc, nz.inputs['Vector'])
        ramp = _n(nt, 'ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (1 - 0.55 * var,) * 3 + (1,); ramp.color_ramp.elements[1].color = (1 + 0.15 * var,) * 3 + (1,)
        ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.65; nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
        mx = _Mix(nt); mx.fac.default_value = 1.0; nt.links.new(last, mx.a); nt.links.new(ramp.outputs['Color'], mx.b); last = mx.out
    if ctl.get('bricks'):
        br = _n(nt, 'ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0 / ctl['scale'] * 0.8; br.inputs['Mortar Size'].default_value = 0.02; nt.links.new(oc, br.inputs['Vector'])
        br.inputs['Color1'].default_value = hexlin(ctl['color']); br.inputs['Color2'].default_value = hexlin(ctl['color'], 1)[:3] + (1,)
        c2 = [min(1, v * 1.18) for v in hexlin(ctl['color'])[:3]] + [1]; br.inputs['Color2'].default_value = c2; br.inputs['Mortar'].default_value = hexlin(ctl.get('mortar', '#9e9a8c'))
        last = br.outputs['Color']
    if wear > 0.01:   # wear: darken/soil in a second, coarser noise band (edges are handled by the cavity node when on)
        wn = _n(nt, 'ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 2.2 / max(ctl['scale'], 1e-3); wn.inputs['Detail'].default_value = 8; nt.links.new(oc, wn.inputs['Vector'])
        wr = _n(nt, 'ShaderNodeValToRGB'); wr.color_ramp.elements[0].position = 0.55; wr.color_ramp.elements[1].position = 0.8
        wr.color_ramp.elements[0].color = (1, 1, 1, 1); wr.color_ramp.elements[1].color = (1 - 0.45 * wear, 1 - 0.45 * wear, 1 - 0.48 * wear, 1)
        nt.links.new(wn.outputs['Fac'], wr.inputs['Fac']); mx2 = _Mix(nt); mx2.fac.default_value = 1.0; nt.links.new(last, mx2.a); nt.links.new(wr.outputs['Color'], mx2.b); last = mx2.out
    use_cav = st['cavity'] if cavity is None else cavity
    if use_cav:   # cavity / contact shading: AO node (same-object only), creases darken, flats stay
        ao = _n(nt, 'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.08; ao.only_local = True
        cr = _n(nt, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.15; cr.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1); cr.color_ramp.elements[1].position = 0.9
        nt.links.new(ao.outputs['AO'], cr.inputs['Fac']); mx3 = _Mix(nt); mx3.fac.default_value = 1.0; nt.links.new(last, mx3.a); nt.links.new(cr.outputs['Color'], mx3.b); last = mx3.out
    nt.links.new(last, b.inputs['Base Color'])
    bump = ctl['bump'] * st['bump']
    if bump > 0.01 and pic is None: _bump_chain(nt, None, bump, ctl['scale'] * (0.25 if ctl.get('weave') or ctl.get('grain') else 1.0), b.inputs['Normal'], oc)
    if ctl.get('normal'):   # optional normal map image; sits on top of the procedural bump
        try:
            im = bpy.data.images.load(ctl['normal']); im.colorspace_settings.name = 'Non-Color'; t = _n(nt, 'ShaderNodeTexImage'); t.image = im
            nm = _n(nt, 'ShaderNodeNormalMap'); nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        except Exception as e: print('materials_lib normal map', e)
    m['ml_kind'] = kind; m['ml_color'] = ctl['color']; m['ml_region'] = region; _cache[key] = m
    return m


def region_set(kind, **colors):
    """multi-region asset materials. kind 'car' | 'furniture' | 'building' | 'machine' | 'tree'."""
    S = {
        'car':       dict(body=('painted_metal', '#2f62b0'), trim=('rubber', '#222226'), glass=('glass', None), rubber=('rubber', None), light=('plastic', '#ffe9b0'), chrome=('metal', '#c8ccd0')),
        'furniture': dict(frame=('wood', '#8a5a32'), top=('wood', '#a8743f'), pad=('fabric', '#a8553f'), metal=('metal', None)),
        'building':  dict(wall=('brick', None), roof=('stone', '#5c4a42'), trim=('wood', '#e8dcc4'), glass=('glass', None), door=('wood', '#4a2e1e'), base=('concrete', None)),
        'machine':   dict(body=('painted_metal', '#3c6e4f'), steel=('mechanical', None), rubber=('rubber', None), glass=('glass', None)),
        'tree':      dict(bark=('wood', '#5a4330'), leaf=('leaves', None)),
    }[kind]
    out = {}
    for r, (k, c) in S.items(): out[r] = get(k, colors.get(r, c), region=f'{kind}_{r}')
    return out


def bake_flat(mat):
    """Plain Principled twin (colour, roughness, metallic) for GLB export: procedural variation does not survive glTF, and a flat twin keeps the kit
    colour equal to the Blender average. Returns the new material; caller assigns it before export."""
    nm = mat.name + '_flat'
    if nm in bpy.data.materials: return bpy.data.materials[nm]
    kind = mat.get('ml_kind'); c = mat.get('ml_color', '#888888')
    k = KINDS.get(kind, KINDS['plastic']); m = bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexlin(c); b.inputs['Roughness'].default_value = k['rough']; b.inputs['Metallic'].default_value = k['metal']
    return m


def tune_glass(alpha=0.12, spec=0.12, rough=0.05):
    """shooting THROUGH glass (windscreen, shop window): every glass material in the scene gets a low alpha and little specular, so sky reflections do not wash out what is behind it.
    Scene-wide and reversible by rebuilding the scene; call per shot (scene_templates.shoot does it for shots with see_through)."""
    n = 0
    for m in bpy.data.materials:
        if 'glass' not in m.name.lower() or not m.use_nodes: continue
        for b in [x for x in m.node_tree.nodes if x.bl_idname == 'ShaderNodeBsdfPrincipled']:
            for k, v in (('Alpha', alpha), ('Specular IOR Level', spec), ('Roughness', rough)):
                if k in b.inputs: b.inputs[k].default_value = v
            if 'Transmission Weight' in b.inputs: b.inputs['Transmission Weight'].default_value = 0.0
            n += 1
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return n


def swatch_sheet(path, kinds=None, res=(1000, 560), samples=24, cavity=None, style_name=None):
    """render every kind on a bevelled sphere + a cube under one light, one labelled grid: the material test."""
    import math, sbl
    from mathutils import Vector
    sc = bpy.context.scene; sbl.render_settings(sc, samples=samples, motion_blur=False)
    sc.render.resolution_x, sc.render.resolution_y = res
    kinds = kinds or list(KINDS); n = len(kinds); cols = 6; rows = (n + cols - 1) // cols
    w = bpy.data.worlds.new('sw'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.8, 0.82, 0.85, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
    for i, k in enumerate(kinds):
        x, y = (i % cols) * 1.35, -(i // cols) * 1.35
        s = sbl.sphere(f'sw_{k}', r=(0.5, 0.5, 0.5), loc=(x, y, 0.5), mat=get(k, cavity=cavity, style_name=style_name)); bpy.context.view_layer.objects.active = s
        c = sbl.box(f'swb_{k}', size=(0.5, 0.5, 0.5), loc=(x + 0.18, y - 0.55, 0.25), mat=get(k, cavity=cavity, style_name=style_name), bevel=0.02)
    ld = bpy.data.lights.new('k', 'SUN'); ld.energy = 3.0; lo = bpy.data.objects.new('k', ld); sbl.link(lo); lo.rotation_euler = (math.radians(50), 0, math.radians(30))
    cam = sbl.make_camera('swcam', (cols * 1.35 / 2 - 0.5, -rows * 1.35 - 4.5, rows * 1.0 + 2.0), (cols * 1.35 / 2 - 0.5, -rows * 1.35 / 2 + 0.3, 0.3), focal=45, fstop=22)
    sc.camera = cam; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    return kinds
