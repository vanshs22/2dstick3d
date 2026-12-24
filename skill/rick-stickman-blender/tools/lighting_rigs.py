"""lighting_rigs: 12 named lighting + colour-direction setups, scene independent.

    rig = lighting_rigs.apply(sc, 'golden_hour', subject=(0, 0, 1), cam=(3, -6, 1.6), target_look=None)
    lighting_rigs.RIGS['night']        # the numbers (documented below)
    lighting_rigs.grade_toward(name, ref_stats)   # per-reference grade: tweak sat / warmth to a reference's measured stats

Each rig fixes: key (sun or window/area light: azimuth deg, elevation deg, energy, colour), fill (share of key), rim (share, colour), ambient (world strength + colour),
shadow softness (sun angle deg / area size m), exposure (EV), contrast (look), atmosphere (mist colour + amount), face readability (min face-fill share so a face is never in
shade: a camera-side fill is placed when the key is behind or beside the subject), and a grade (lift/gain/sat, chosen per rig, then moved toward the reference).
Interior rigs have no sun disc: the key is a window area light, the practical is a warm point.
Camera-relative placement: key azimuth is given relative to the camera (0 = from the camera, 90 = from the camera's right) so the same rig works for any shot direction.
"""
import bpy, math
from mathutils import Vector
import sbl
from sbl import hexlin
import bcompat

RIGS = {
    # name: kind, key(az_rel, el, energy, colour, soft), fill(share, colour), rim(share, colour), ambient(strength, colour), exposure, atmosphere(colour, amount), grade(lift, gain, sat), notes
    'bright_day':    dict(kind='ext', key=(55, 48, 5.0, '#fff4e0', 1.5), fill=0.35, fill_col='#cfe2ff', rim=0.20, rim_col='#fff4e0', amb=(0.9, '#bcd4ee'), ev=0.0, haze=('#c3d8ee', 0.40), grade=((0.99, 0.995, 1.02), (1.03, 1.0, 0.97), 1.00), tod='day'),
    'warm_afternoon':dict(kind='ext', key=(60, 30, 5.5, '#ffd9a8', 1.8), fill=0.30, fill_col='#c9d8f0', rim=0.30, rim_col='#ffcf99', amb=(0.7, '#d4c7b5'), ev=0.0, haze=('#e2cfb2', 0.45), grade=((1.0, 0.99, 0.98), (1.05, 1.0, 0.92), 1.03), tod='afternoon'),
    'golden_hour':   dict(kind='ext', key=(100, 12, 7.0, '#ffb35c', 2.5), fill=0.25, fill_col='#9fb6d8', rim=0.45, rim_col='#ffb35c', amb=(0.5, '#e8b88a'), ev=-0.1, haze=('#f0c595', 0.50), grade=((1.0, 0.985, 0.97), (1.08, 0.99, 0.86), 1.08), tod='golden'),
    'autumn':        dict(kind='ext', key=(60, 28, 6.0, '#ffc98a', 1.6), fill=0.30, fill_col='#b8c8d8', rim=0.28, rim_col='#ffcf99', amb=(0.6, '#cdb890'), ev=0.0, haze=('#d8c7a4', 0.48), grade=((1.0, 0.99, 0.98), (1.05, 1.0, 0.90), 1.04), tod='afternoon'),
    'overcast':      dict(kind='ext', key=(30, 70, 1.2, '#e8eef5', 14.0), fill=0.60, fill_col='#dfe6ee', rim=0.05, rim_col='#e8eef5', amb=(1.3, '#cdd6e0'), ev=0.1, haze=('#cfd6de', 0.55), grade=((1.0, 1.0, 1.01), (1.0, 1.0, 1.0), 0.82), tod='overcast'),
    'rain':          dict(kind='ext', key=(30, 70, 0.8, '#cfd9e6', 14.0), fill=0.60, fill_col='#c4cfdc', rim=0.10, rim_col='#dfe9f5', amb=(1.0, '#aebac8'), ev=-0.2, haze=('#aab6c4', 0.65), grade=((0.99, 1.0, 1.02), (0.97, 1.0, 1.04), 0.72), tod='rain'),
    'night':         dict(kind='ext', key=(70, 35, 0.6, '#8fa8e0', 2.0), fill=0.50, fill_col='#5a6fa8', rim=0.60, rim_col='#9fb8ff', amb=(0.08, '#1a2448'), ev=0.6, haze=('#10182c', 0.35), grade=((0.97, 0.99, 1.04), (0.95, 1.0, 1.08), 0.90), tod='night', practicals=True),
    'sunset':        dict(kind='ext', key=(110, 5, 6.0, '#ff8a4a', 3.0), fill=0.30, fill_col='#7f8fc0', rim=0.50, rim_col='#ff8a4a', amb=(0.45, '#e09a7a'), ev=-0.2, haze=('#e8a67e', 0.55), grade=((1.0, 0.97, 0.97), (1.08, 0.97, 0.84), 1.10), tod='sunset'),
    'dawn':          dict(kind='ext', key=(80, 8, 3.0, '#ffd2b8', 3.0), fill=0.40, fill_col='#9db4e0', rim=0.30, rim_col='#ffd2b8', amb=(0.55, '#b4bfe0'), ev=0.0, haze=('#c8cfe8', 0.58), grade=((0.99, 0.99, 1.03), (1.02, 1.0, 0.95), 0.92), tod='dawn'),
    'warm_interior': dict(kind='int', key=(40, 45, 900.0, '#ffeacb', 1.2), fill=0.35, fill_col='#ffe9c8', rim=0.15, rim_col='#ffe0b0', amb=(0.12, '#d8b890'), ev=0.3, haze=('#ead4b0', 0.10), grade=((1.0, 0.99, 0.98), (1.015, 1.0, 0.975), .92), tod='interior', practicals=True),
    'industrial_day': dict(kind='ext', key=(52, 36, 5.0, '#fff0d8', 1.8), fill=0.35, fill_col='#cfe0f2', rim=0.28, rim_col='#fff0d8', amb=(0.9, '#bcd0e6'), ev=0.0, haze=('#c9d6e4', 0.22), grade=((1.0, 1.0, 1.01), (1.03, 1.0, 0.96), 1.0), tod='afternoon'),
    'factory_daylight': dict(kind='int', key=(40, 45, 700.0, '#fff0d8', 2.0), fill=0.4, fill_col='#dfe8f5', rim=0.25, rim_col='#fff0d8', amb=(0.25, '#b9c6d6'), ev=0.0, haze=('#b9b8b2', 0.14), grade=((1.0, 1.0, 1.01), (1.03, 1.0, 0.96), 1.0), tod='interior'),
    'warm_afternoon_int': dict(kind='int', key=(40, 45, 420.0, '#ffeacb', 1.6), fill=0.5, fill_col='#ffe9c8', rim=0.3, rim_col='#ffe0b0', amb=(0.30, '#d8c4a4'), ev=0.2, haze=('#e8cfa4', 0.10), grade=((1.0, 0.99, 0.98), (1.015, 1.0, 0.975), .92), tod='interior'),
    'hall_daylight': dict(kind='ext', env_sun=True, key=(55, 48, 2.2, '#fff4e0', 1.5), fill=0.5, fill_col='#fff1dc', rim=0.45, rim_col='#fff4e0', amb=(1.0, '#bcd4ee'), ev=0.1, haze=('#dfe6ea', 0.22), grade=((1.0, 0.995, 0.99), (1.03, 1.0, 0.96), 1.05), tod='day', mist=(12.0, 90.0)),
    'cool_interior': dict(kind='int', key=(40, 45, 700.0, '#e6f0ff', 1.5), fill=0.45, fill_col='#dce8f8', rim=0.15, rim_col='#d0e0ff', amb=(0.15, '#b8c8dc'), ev=0.2, haze=('#c8d4e4', 0.10), grade=((0.99, 1.0, 1.02), (0.98, 1.0, 1.04), 0.90), tod='interior'),
    'ward_night':    dict(kind='int', key=(80, 30, 420.0, '#7fa0ff', 1.0), fill=0.22, fill_col='#33488c', rim=0.55, rim_col='#8fb0ff', amb=(0.05, '#1c2a5c'), ev=0.3, haze=('#0e1636', 0.12), grade=((0.96, 0.99, 1.05), (1.02, 1.0, 0.96), 1.05), tod='interior', practicals=True, window='night'),
    'dramatic_interior': dict(kind='int', key=(85, 30, 1100.0, '#ffcf90', 0.6), fill=0.10, fill_col='#506080', rim=0.50, rim_col='#ffcf90', amb=(0.04, '#303850'), ev=0.4, haze=('#241c18', 0.12), grade=((0.98, 0.985, 1.0), (1.06, 1.0, 0.90), 1.05), tod='interior', practicals=True, window='night'),
}
NAMES = list(RIGS)
# painted sky per time of day: (zenith, middle, horizon, cloud lit side, cloud shade, cloud amount 0..1). The references never show a grey or empty sky (car 26.6 s, 20.0 s; train 21.0 s; scientist 37.6 s).
SKY = {'day': ('#1f6fd0', '#5aa7ea', '#cfe8f7', '#ffffff', '#b9cde6', 0.50), 'afternoon': ('#2f78c8', '#7db6e6', '#f3e2c4', '#fff6e4', '#c3c6dc', 0.52), 'golden': ('#3c6fb4', '#a9b9d6', '#ffcf92', '#ffe6bf', '#b79fb4', 0.55),
       'sunset': ('#5a3f8e', '#d8658c', '#ffc25e', '#ffb38a', '#8e4f8a', 0.55), 'dawn': ('#6f9ad4', '#c9c4e4', '#ffd9c4', '#fff0e8', '#b6b2d6', 0.50), 'overcast': ('#aebccb', '#c3ced9', '#dde4ea', '#e9eef2', '#a9b6c4', 0.75),
       'rain': ('#4f6076', '#74869b', '#a3b0bd', '#8c9aab', '#4c5a6e', 0.85), 'night': ('#070d26', '#101c44', '#243a6a', '#31477a', '#0e1a3c', 0.45)}


def painted_sky(w, tod, strength=1.0, seed=0.0):
    """gradient sky + soft-edged painted cumulus in the world shader (no meshes, no image file). Clouds are wider than high: a tall one reads as smoke. The camera sees it at full strength, surfaces receive it as fill light."""
    zen, mid, hor, lit, shade, amt = SKY[tod]; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0])
    gr = N('ShaderNodeValToRGB'); e = gr.color_ramp.elements; e[0].position = 0.0; e[0].color = hexlin(hor); e[1].position = 0.75; e[1].color = hexlin(zen); m = e.new(0.22); m.color = hexlin(mid); L(sp.outputs['Z'], gr.inputs['Fac'])
    # clouds: direction / (z + k) flattens them toward the horizon like a real cloud deck
    k = N('ShaderNodeMath'); k.operation = 'ADD'; k.inputs[1].default_value = 0.6; L(sp.outputs['Z'], k.inputs[0])
    dv = N('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; L(tc.outputs['Generated'], dv.inputs[0]); L(k.outputs[0], dv.inputs[1])
    def noise(scale, off, detail):
        mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed + off, seed * 1.7, off * 2); mp.inputs['Scale'].default_value = (1, 1, 2.8); L(dv.outputs[0], mp.inputs['Vector']); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = 0.52; L(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    body = noise(2.5, 0.0, 7); edge = N('ShaderNodeValToRGB'); q = edge.color_ramp.elements; q[0].position = 1.02 - amt; q[0].color = (0, 0, 0, 1); q[1].position = min(0.99, 1.02 - amt + 0.045); q[1].color = (1, 1, 1, 1); L(body, edge.inputs['Fac'])
    core = N('ShaderNodeValToRGB'); q = core.color_ramp.elements; q[0].position = 1.03 - amt; q[0].color = hexlin(lit); q[1].position = 1.20 - amt; q[1].color = hexlin(shade); L(noise(2.5, 0.035, 7), core.inputs['Fac'])
    fade = N('ShaderNodeMapRange'); fade.inputs['From Min'].default_value = 0.0; fade.inputs['From Max'].default_value = 0.10; L(sp.outputs['Z'], fade.inputs['Value']); fm = N('ShaderNodeMath'); fm.operation = 'MULTIPLY'; L(edge.outputs[0], fm.inputs[0]); L(fade.outputs[0], fm.inputs[1])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(fm.outputs[0], mx.inputs['Factor']); L(gr.outputs[0], mx.inputs[6]); L(core.outputs[0], mx.inputs[7])
    bg = N('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength; L(mx.outputs[2], bg.inputs['Color']); out = N('ShaderNodeOutputWorld'); L(bg.outputs[0], out.inputs[0])
    return w


def _lamp(name, kind, loc, energy, color, size=1.0, target=None, spot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = hexlin(color)[:3]
    if kind == 'AREA': ld.size = size
    if kind == 'POINT': ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); sbl.link(ob); ob.location = loc
    if target is not None: ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def key_dir(cam, subject, az_rel, el):
    """unit vector from subject to the key light: az_rel deg from the camera direction (0 = behind the camera, +90 = camera right)"""
    v = Vector((cam[0] - subject[0], cam[1] - subject[1], 0)); v = v.normalized() if v.length > 1e-6 else Vector((0, -1, 0))
    a = math.radians(az_rel); c, s = math.cos(a), math.sin(a)
    h = Vector((v.x * c + v.y * s, -v.x * s + v.y * c, 0)); e = math.radians(el)
    return Vector((h.x * math.cos(e), h.y * math.cos(e), math.sin(e)))


def apply(sc, name, subject=(0, 0, 1.0), cam=(0, -6, 1.6), room=None, key_scale=1.0, sun_on=True):
    """build the rig into `sc`. `room`=(w,d,h) for interior rigs (window light placed on the +x wall). Returns dict(key, fill, rim, grade, rig)."""
    R = RIGS[name]; az, el, en, col, soft = R['key']; out = dict(rig=name)
    D = key_dir(cam, subject, az, el); S = Vector(subject)
    sc.view_settings.exposure = R['ev']
    if R['kind'] == 'ext':
        w = bpy.data.worlds.new('rig_sky'); sc.world = w; painted_sky(w, R['tod'], strength=R['amb'][0] * (1.15 if R['tod'] != 'night' else 6.0), seed=R.get('sky_seed', 3.0))
        if sun_on and not R.get('env_sun'):   # env_sun: the environment owns its sun, so shadows stay put between shots
            sun = bpy.data.lights.new('rig_key', 'SUN'); sun.energy = en * key_scale; sun.angle = math.radians(soft); sun.color = hexlin(col)[:3]
            so = bpy.data.objects.new('rig_key', sun); sbl.link(so); so.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); out['key'] = so
        w.mist_settings.use_mist = True; w.mist_settings.start, w.mist_settings.depth = R.get('mist', (25.0, 420.0)); w.mist_settings.falloff = 'QUADRATIC'
        sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True
        fill_E = en * R['fill'] * 90.0
        fpos = S + Vector((cam[0] - S.x, cam[1] - S.y, 0)).normalized() * 3.0 + Vector((0, 0, 2.0))
        out['fill'] = _lamp('rig_fill', 'AREA', fpos, fill_E, R['fill_col'], size=3.0, target=S)
        if R['rim'] > 0.01:
            rp = S - D * 0 + Vector((-D.x, -D.y, 0)).normalized() * 3.5 + Vector((0, 0, 2.5))
            out['rim'] = _lamp('rig_rim', 'AREA', rp, en * R['rim'] * 120.0, R['rim_col'], size=1.5, target=S + Vector((0, 0, 1.0)))
    else:
        w = bpy.data.worlds.new('rig_room'); sc.world = w; tod = R.get('window', 'day')
        if tod: painted_sky(w, tod, strength=.55, seed=3.0)   # what the windows look onto, and the cool light that comes in there
        else: w.use_nodes = True; bgn = w.node_tree.nodes['Background']; bgn.inputs['Color'].default_value = hexlin(R['amb'][1]); bgn.inputs['Strength'].default_value = R['amb'][0]
        rw, rd, rh = room or (5.0, 4.5, 2.6); en = en * key_scale; key_scale, ks = 1.0, key_scale   # key_scale dims the whole rig when the room owns windows, lamps and sun (env_builders)
        wp = Vector((S.x + (rw / 2 - 0.1) * (1 if D.x >= 0 else -1), S.y + D.y * 1.5, rh * 0.62))
        out['key'] = _lamp('rig_key', 'AREA', wp, en * key_scale, col, size=max(0.8, rw * 0.25 * soft), target=S + Vector((0, 0, 0.9)))
        out['fill'] = _lamp('rig_fill', 'AREA', S + Vector((cam[0] - S.x, cam[1] - S.y, 0)).normalized() * 2.0 + Vector((0, 0, 1.8)), en * R['fill'] * 0.55, R['fill_col'], size=2.0, target=S + Vector((0, 0, 1)))
        if R['rim'] > 0.01:
            out['rim'] = _lamp('rig_rim', 'AREA', S + Vector((-D.x, -D.y, 0)).normalized() * 2.0 + Vector((0, 0, 2.0)), en * R['rim'] * 0.5, R['rim_col'], size=1.0, target=S + Vector((0, 0, 1)))
        if R.get('practicals'):
            out['lamp'] = _lamp('rig_practical', 'POINT', (S.x - rw * 0.3, S.y + rd * 0.2, rh * 0.55), (120.0 if name == 'warm_interior' else 80.0) * ks, '#ffe0b8', size=0.12)
    if R['kind'] == 'int':   # interiors: short mist range so the compositor haze pass exists and tints far walls only
        sc.world.mist_settings.use_mist = True; sc.world.mist_settings.start = 3.0; sc.world.mist_settings.depth = 40.0; sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True
    out['grade'] = R['grade']; out['haze'] = R['haze']
    return out


def grade(sc, name, haze_scale=1.0, sat_mul=1.0, warm_shift=0.0, glare=True):
    """compositor stack for the rig (depth haze, glare, lift/gain, saturation); sat_mul / warm_shift come from grade_toward()"""
    R = RIGS[name]; lift, gain, sat = R['grade']; hc, ha = R['haze']
    g = (gain[0] * (1 + warm_shift), gain[1], gain[2] * (1 - warm_shift))
    return sbl.compositor(sc, haze=hc, haze_amount=ha * haze_scale, lift=lift, gain=g, sat=sat * sat_mul, glare=glare)


def grade_toward(name, ref):
    """per-reference grade: ref = dict(sat=0..1, warm=0..1) from ref_db / ref_side. Returns dict(sat_mul, warm_shift).
    The rig's nominal look is sat_nom/warm_nom (measured on the rig swatch test, see docs); the grade moves a fraction of the gap, never more than +-25 %."""
    nom = {'sat': 0.40, 'warm': 0.50}
    sat_mul = max(0.75, min(1.25, 1.0 + 0.8 * (ref.get('sat', nom['sat']) - nom['sat'])))
    warm = max(-0.12, min(0.12, 0.5 * (ref.get('warm', nom['warm']) - nom['warm'])))
    return dict(sat_mul=sat_mul, warm_shift=warm)


def face_readable(sc, cam_obj, face_pts, min_lum=0.18, samples=8):
    """quick numeric check: ray-test each face point toward the key and fill; True when at least one of them reaches it (not in cast shadow). Returns {pt: bool}."""
    dg = bpy.context.evaluated_depsgraph_get(); res = {}
    for p in face_pts:
        ok = False
        for ln in ('rig_key', 'rig_fill'):
            lo = bpy.data.objects.get(ln)
            if lo is None: continue
            d = lo.matrix_world.to_3x3() @ Vector((0, 0, 1)) if lo.data.type == 'SUN' else (lo.location - Vector(p))
            dist = d.length if lo.data.type != 'SUN' else 1000.0; d = d.normalized()
            hit, *_ = sc.ray_cast(dg, Vector(p) + d * 0.02, d, distance=dist)
            ok = ok or (not hit)
        res[tuple(p)] = ok
    return res
