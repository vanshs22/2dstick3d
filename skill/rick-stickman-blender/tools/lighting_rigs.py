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
    'night':         dict(kind='ext', key=(70, 35, 0.35, '#8fa8e0', 2.0), fill=0.50, fill_col='#5a6fa8', rim=0.60, rim_col='#9fb8ff', amb=(0.08, '#1a2448'), ev=0.6, haze=('#10182c', 0.35), grade=((0.97, 0.99, 1.04), (0.95, 1.0, 1.08), 0.90), tod='night', practicals=True),
    'sunset':        dict(kind='ext', key=(110, 5, 6.0, '#ff8a4a', 3.0), fill=0.30, fill_col='#7f8fc0', rim=0.50, rim_col='#ff8a4a', amb=(0.45, '#e09a7a'), ev=-0.2, haze=('#e8a67e', 0.55), grade=((1.0, 0.97, 0.97), (1.08, 0.97, 0.84), 1.10), tod='sunset'),
    'dawn':          dict(kind='ext', key=(80, 8, 3.0, '#ffd2b8', 3.0), fill=0.40, fill_col='#9db4e0', rim=0.30, rim_col='#ffd2b8', amb=(0.55, '#b4bfe0'), ev=0.0, haze=('#c8cfe8', 0.58), grade=((0.99, 0.99, 1.03), (1.02, 1.0, 0.95), 0.92), tod='dawn'),
    'warm_interior': dict(kind='int', key=(40, 45, 900.0, '#ffd9a0', 1.2), fill=0.35, fill_col='#ffe9c8', rim=0.15, rim_col='#ffe0b0', amb=(0.12, '#d8b890'), ev=0.3, haze=('#ead4b0', 0.10), grade=((1.0, 0.99, 0.97), (1.04, 1.0, 0.92), 1.00), tod='interior', practicals=True),
    'industrial_day': dict(kind='ext', key=(52, 36, 5.0, '#fff0d8', 1.8), fill=0.35, fill_col='#cfe0f2', rim=0.28, rim_col='#fff0d8', amb=(0.9, '#bcd0e6'), ev=0.0, haze=('#c9d6e4', 0.22), grade=((1.0, 1.0, 1.01), (1.03, 1.0, 0.96), 1.0), tod='afternoon'),
    'factory_daylight': dict(kind='int', key=(40, 45, 700.0, '#fff0d8', 2.0), fill=0.4, fill_col='#dfe8f5', rim=0.25, rim_col='#fff0d8', amb=(0.25, '#b9c6d6'), ev=0.0, haze=('#b9b8b2', 0.14), grade=((1.0, 1.0, 1.01), (1.03, 1.0, 0.96), 1.0), tod='interior'),
    'cool_interior': dict(kind='int', key=(40, 45, 700.0, '#e6f0ff', 1.5), fill=0.45, fill_col='#dce8f8', rim=0.15, rim_col='#d0e0ff', amb=(0.15, '#b8c8dc'), ev=0.2, haze=('#c8d4e4', 0.10), grade=((0.99, 1.0, 1.02), (0.98, 1.0, 1.04), 0.90), tod='interior'),
    'dramatic_interior': dict(kind='int', key=(85, 30, 1100.0, '#ffcf90', 0.6), fill=0.10, fill_col='#506080', rim=0.50, rim_col='#ffcf90', amb=(0.04, '#303850'), ev=0.4, haze=('#241c18', 0.12), grade=((0.98, 0.985, 1.0), (1.06, 1.0, 0.90), 1.05), tod='interior', practicals=True),
}
NAMES = list(RIGS)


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
        w = bpy.data.worlds.new('rig_sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
        elev = math.radians(max(el, 3)); sk = nt.nodes.new('ShaderNodeTexSky'); bcompat.sky_physical(sk, air=1.3, dust=1.8 if R['tod'] not in ('rain', 'overcast') else 5.0, ozone=1.0)
        sk.sun_elevation = elev; sk.sun_rotation = math.atan2(D.x, D.y) + math.pi; sk.sun_disc = False
        bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = R['amb'][0]
        tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 0.5; tint.inputs[7].default_value = hexlin(R['amb'][1])
        outn = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(sk.outputs[0], tint.inputs[6]); nt.links.new(tint.outputs[2], bg.inputs['Color']); nt.links.new(bg.outputs[0], outn.inputs[0])
        if sun_on:
            sun = bpy.data.lights.new('rig_key', 'SUN'); sun.energy = en * key_scale; sun.angle = math.radians(soft); sun.color = hexlin(col)[:3]
            so = bpy.data.objects.new('rig_key', sun); sbl.link(so); so.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); out['key'] = so
        w.mist_settings.use_mist = True; w.mist_settings.start, w.mist_settings.depth = R.get('mist', (6.0, 70.0)); w.mist_settings.falloff = 'QUADRATIC'
        sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True
        fill_E = en * R['fill'] * 90.0
        fpos = S + Vector((cam[0] - S.x, cam[1] - S.y, 0)).normalized() * 3.0 + Vector((0, 0, 2.0))
        out['fill'] = _lamp('rig_fill', 'AREA', fpos, fill_E, R['fill_col'], size=3.0, target=S)
        if R['rim'] > 0.01:
            rp = S - D * 0 + Vector((-D.x, -D.y, 0)).normalized() * 3.5 + Vector((0, 0, 2.5))
            out['rim'] = _lamp('rig_rim', 'AREA', rp, en * R['rim'] * 120.0, R['rim_col'], size=1.5, target=S + Vector((0, 0, 1.0)))
    else:
        w = bpy.data.worlds.new('rig_room'); sc.world = w; w.use_nodes = True; bgn = w.node_tree.nodes['Background']; bgn.inputs['Color'].default_value = hexlin(R['amb'][1]); bgn.inputs['Strength'].default_value = R['amb'][0]
        rw, rd, rh = room or (5.0, 4.5, 2.6)
        wp = Vector((S.x + (rw / 2 - 0.1) * (1 if D.x >= 0 else -1), S.y + D.y * 1.5, rh * 0.62))
        out['key'] = _lamp('rig_key', 'AREA', wp, en * key_scale, col, size=max(0.8, rw * 0.25 * soft), target=S + Vector((0, 0, 0.9)))
        out['fill'] = _lamp('rig_fill', 'AREA', S + Vector((cam[0] - S.x, cam[1] - S.y, 0)).normalized() * 2.0 + Vector((0, 0, 1.8)), en * R['fill'] * 0.55, R['fill_col'], size=2.0, target=S + Vector((0, 0, 1)))
        if R['rim'] > 0.01:
            out['rim'] = _lamp('rig_rim', 'AREA', S + Vector((-D.x, -D.y, 0)).normalized() * 2.0 + Vector((0, 0, 2.0)), en * R['rim'] * 0.5, R['rim_col'], size=1.0, target=S + Vector((0, 0, 1)))
        if R.get('practicals'):
            out['lamp'] = _lamp('rig_practical', 'POINT', (S.x - rw * 0.3, S.y + rd * 0.2, rh * 0.55), 120.0 if name == 'warm_interior' else 80.0, '#ffcf90', size=0.12)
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
