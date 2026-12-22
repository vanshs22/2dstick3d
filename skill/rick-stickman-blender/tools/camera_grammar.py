"""camera_grammar: shot types -> explicit camera (position, target, lens, focus, aperture) + composition checks. Renderer independent: the result is plain numbers
that go into the film spec, so Blender and the kit use the SAME camera (kit: Setup.eye/aim, see spec_to_kit.py).

    cam = camera_grammar.place('MS', subject_pts, az=35, el=4, aspect=9/16, purpose='dad realises the sign', screen=(0.5, 0.45))
    -> dict(loc, target, lens, fstop, focus, dist, fov_v, shot='MS', purpose=..., screen=..., path=None)
    camera_grammar.move(cam_a, cam_b, ease='smooth')           # a purposeful move: two explicit cameras + easing, evaluated per frame
    camera_grammar.check(sc, cam_obj, subjects, ...)           # numeric composition gate used by qa_gates
    camera_grammar.variety(shots)                              # not all wides, no jump cuts, a purpose per camera

Shot table (vertical 9:16 default): `frame` = share of frame HEIGHT the framed span (subject_pts) occupies; `lens` = 35mm-equivalent-on-24.9mm-sensor focal range (mm);
`h` = camera height rule relative to the subject eye line; `dof` = f-stop. Each type states what it is FOR so a camera without a purpose is rejected."""
import math

SHOTS = {
    'EWS': dict(frame=0.12, lens=(18, 24), h='high',  dof=11.0, use='place the story in the world; geography and scale'),
    'WS':  dict(frame=0.30, lens=(24, 32), h='eye+',  dof=8.0,  use='whole body in setting; movement across space'),
    'MWS': dict(frame=0.50, lens=(30, 40), h='eye',   dof=5.6,  use='knees up: action with a prop'),
    'MS':  dict(frame=0.70, lens=(35, 50), h='eye',   dof=4.0,  use='waist up: dialogue, reaction, gesture'),
    'MCU': dict(frame=0.80, lens=(45, 65), h='eye',   dof=2.8,  use='chest up: emotion with some context'),
    'CU':  dict(frame=0.85, lens=(60, 85), h='eye',   dof=2.0,  use='face or small object: the beat that matters'),
    'ECU': dict(frame=0.90, lens=(85, 110), h='eye',  dof=1.8,  use='detail insert: hands, sign text, eyes'),
    'OTS': dict(frame=0.60, lens=(40, 55), h='eye',   dof=3.5,  use='two people, one in foreground, relationship'),
    'TWO': dict(frame=0.55, lens=(30, 40), h='eye',   dof=5.6,  use='two people framed together'),
    'LOW': dict(frame=0.60, lens=(24, 30), h='low',   dof=5.6,  use='power / threat / looming object'),
    'HIGH': dict(frame=0.40, lens=(24, 32), h='high', dof=8.0,  use='overview of movement, vulnerability'),
    'POV': dict(frame=0.60, lens=(28, 35), h='eye',   dof=4.0,  use='what a character sees, motivated by a look'),
}
SENSOR_V = 24.9   # mm, sensor_fit VERTICAL (sbl.make_camera)


def _bounds(pts):
    xs, ys, zs = zip(*pts); return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def fov_v(lens):
    return 2 * math.atan(SENSOR_V / (2 * lens))


def place(shot, pts, az=0.0, el=0.0, aspect=9 / 16, purpose='', screen=(0.5, 0.5), lens=None, focus_pt=None, fstop=None, margin=0.06):
    """camera for `shot` framing `pts` (list of world points: head, feet, prop corners...). az = degrees around the subject centre (0 = from -Y, +90 = from +X),
    el = camera elevation angle. screen = where the subject centre lands (x,y in 0..1, 0.5 centred) - the target is shifted so it does."""
    S = SHOTS[shot]; (x0, y0, z0), (x1, y1, z1) = _bounds(pts); c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    span = max(z1 - z0, 0.05); wid = max(x1 - x0, y1 - y0)
    lens = lens or sum(S['lens']) / 2; fv = fov_v(lens)
    frame_h = max(S['frame'], 0.05)
    # vertical span = frame*height; horizontal span must also fit (aspect): the larger need wins, with `margin`
    need_v = span / (frame_h * (1 - 2 * margin)); need_h = wid / (aspect * (1 - 2 * margin)) if wid > span * aspect else 0
    H = max(need_v, need_h)   # visible height at the subject distance
    dist = H / (2 * math.tan(fv / 2))
    a, e = math.radians(az), math.radians(el)
    eye_z = {'high': c[2] + dist * math.sin(max(e, math.radians(15))), 'low': max(0.25, z0 + span * 0.15), 'eye+': c[2] + span * 0.15}.get(S['h'], c[2] + dist * math.sin(e))
    loc = (c[0] + dist * math.cos(e) * math.sin(a), c[1] - dist * math.cos(e) * math.cos(a), eye_z)
    # shift the target so the subject centre sits at `screen` (rule-of-thirds etc.): offset along camera right/up by the screen displacement
    fwd = _norm((c[0] - loc[0], c[1] - loc[1], c[2] - loc[2])); right = _norm(_cross(fwd, (0, 0, 1))); up = _cross(right, fwd)
    sx, sy = (0.5 - screen[0]) * H * aspect, (screen[1] - 0.5) * H   # move target opposite to the desired subject displacement
    target = tuple(c[i] + right[i] * sx * -1 + up[i] * sy * -1 for i in range(3))
    out = dict(shot=shot, loc=loc, target=target, lens=lens, aspect=aspect)
    corners = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for _ in range(40):   # corner-based fit: every bbox corner inside the horizontal safe area (oblique views make the box wider than its x/y extent)
        pr = [project(out, p) for p in corners]
        if any(q[0] is None for q in pr): break
        hx = max(abs(q[0][0] - 0.5) for q in pr)
        if hx <= 0.5 - margin: break
        dist *= 1.06; loc = (c[0] + dist * math.cos(e) * math.sin(a), c[1] - dist * math.cos(e) * math.cos(a), eye_z if S['h'] in ('low',) else c[2] + dist * math.sin(max(e, math.radians(15) if S['h'] == 'high' else e)))
        fwd = _norm((c[0] - loc[0], c[1] - loc[1], c[2] - loc[2])); right = _norm(_cross(fwd, (0, 0, 1))); up = _cross(right, fwd); H = 2 * dist * math.tan(fv / 2)
        sx, sy = (0.5 - screen[0]) * H * aspect, (screen[1] - 0.5) * H; target = tuple(c[i] - right[i] * sx - up[i] * sy for i in range(3)); out = dict(shot=shot, loc=loc, target=target, lens=lens, aspect=aspect)
    focus_pt = focus_pt or c; fd = math.dist(loc, focus_pt)
    return dict(shot=shot, loc=tuple(round(v, 3) for v in loc), target=tuple(round(v, 3) for v in target), lens=round(lens, 1), fstop=fstop or S['dof'], focus=round(fd, 3), dist=round(dist, 3),
                fov_v=round(math.degrees(fv), 2), purpose=purpose or S['use'], screen=screen, aspect=aspect, path=None)


def crane(near, far, height=6.0, back=7.0, side=0.0, horizon=0.80, lens=22.0, aspect=9 / 16, roll_side=0.0, purpose='', fstop=11.0):
    """portrait establishing shot measured on the reference wides (car 0.1, 26.6, 41.4 s; scientist 11.8 s): the camera stands `height` m up, `back` m behind `near`, and looks along the main line of the place
    (near -> far, ground points) so the line runs UP the frame. horizon = where the horizon lands (0 bottom .. 1 top; >1 = out of frame, only ground). side = metres to the camera's right of the line.
    A street seen from eye height gives a thin strip of place between empty ground and empty sky; this fills the frame with the place."""
    dx, dy = far[0] - near[0], far[1] - near[1]; n = math.hypot(dx, dy) or 1.0; ux, uy = dx / n, dy / n; rx, ry = uy, -ux
    loc = (near[0] - ux * back + rx * side, near[1] - uy * back + ry * side, height)
    pitch = math.atan((horizon - 0.5) * 2 * math.tan(fov_v(lens) / 2)); aim = (near[0] + dx * 0.55, near[1] + dy * 0.55); hx, hy = aim[0] - loc[0], aim[1] - loc[1]; h = math.hypot(hx, hy)
    d = height / math.tan(pitch) if pitch > 0.02 else h; target = (loc[0] + hx / h * d, loc[1] + hy / h * d, 0.0 if pitch > 0.02 else height - h * math.tan(pitch)); fd = math.hypot(math.hypot(near[0] - loc[0], near[1] - loc[1]), height)
    return dict(shot='EWS', loc=tuple(round(v, 3) for v in loc), target=tuple(round(v, 3) for v in target), lens=lens, fstop=fstop, focus=round(fd * 1.4, 3), dist=round(fd, 3), fov_v=round(math.degrees(fov_v(lens)), 2),
                purpose=purpose or 'the whole situation in one picture', screen=(0.5, 0.5), aspect=aspect, path=None, pitch=round(math.degrees(pitch), 1))


def _norm(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0; return tuple(x / n for x in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def ease(t, kind='smooth'):
    t = max(0.0, min(1.0, t))
    return {'linear': t, 'smooth': t * t * (3 - 2 * t), 'in': t * t, 'out': 1 - (1 - t) ** 2, 'inout': 0.5 - 0.5 * math.cos(math.pi * t)}[kind]


def move(a, b, kind='push', ease_kind='smooth'):
    """a motivated move between two explicit cameras. kind documents the intent: push (dolly in), pull, truck, pan, orbit, crane. Returns fn(t)->camera dict."""
    def at(t):
        k = ease(t, ease_kind); f = lambda p, q: tuple(p[i] + (q[i] - p[i]) * k for i in range(len(p)))
        return dict(a, loc=f(a['loc'], b['loc']), target=f(a['target'], b['target']), lens=a['lens'] + (b['lens'] - a['lens']) * k, focus=a['focus'] + (b['focus'] - a['focus']) * k, move=kind)
    return at


def in_frame(cam, p, edge=.06):
    q, z = project(cam, p); return q is not None and z > .1 and -edge < q[0] < 1 + edge and -edge < q[1] < 1 + edge
def project(cam, p):
    """normalised screen position (0..1, y up) of world point p for camera dict `cam`; also returns depth. No bpy needed."""
    fwd = _norm(tuple(cam['target'][i] - cam['loc'][i] for i in range(3))); right = _norm(_cross(fwd, (0, 0, 1))); up = _cross(right, fwd)
    d = tuple(p[i] - cam['loc'][i] for i in range(3)); z = sum(d[i] * fwd[i] for i in range(3))
    if z <= 1e-4: return None, z
    th = math.tan(fov_v(cam['lens']) / 2); x = sum(d[i] * right[i] for i in range(3)) / (z * th * 2 * cam['aspect']) + 0.5; y = sum(d[i] * up[i] for i in range(3)) / (z * th * 2) + 0.5
    return (x, y), z


def check(cam, subjects, faces=(), props=(), margin=0.04, occluders=None):
    """numeric composition gate (pure python). subjects: {name: [world pts]}; faces: names whose points must be fully inside the safe area; props: names that must be visible.
    occluders: optional fn(cam_loc, point)->bool true when something blocks the line. Returns list of (code, message, fix)."""
    out = []
    for nm, pts in subjects.items():
        sp = [project(cam, p) for p in pts]
        if any(s[0] is None for s in sp): out.append(('behind_camera', f'{nm}: a point is behind the camera', 'move the camera back or aim at the subject')); continue
        xs = [s[0][0] for s in sp]; ys = [s[0][1] for s in sp]
        lo, hi = (margin if nm in faces else 0.0), (1 - margin if nm in faces else 1.0)
        if min(xs) < lo or max(xs) > hi or min(ys) < lo or max(ys) > hi:
            out.append(('crop' if nm in faces else 'partly_out', f'{nm}: screen x {min(xs):.2f}..{max(xs):.2f} y {min(ys):.2f}..{max(ys):.2f}', 'widen the lens, step back, or shift `screen`'))
        h = max(ys) - min(ys)
        if nm in faces and h > 0.55: out.append(('face_too_big', f'{nm}: {h:.2f} of frame height', 'use a wider shot type or a shorter lens'))
        if nm in props and (max(xs) - min(xs) < 0.04 and h < 0.04): out.append(('prop_unreadable', f'{nm}: {h:.3f} of frame height', 'cut to an insert (ECU) or move closer'))
        if occluders:
            zmin = min(q[2] for q in pts); zmax = max(q[2] for q in pts)
            for p in [q for q in pts if q[2] >= zmin + 0.5 * (zmax - zmin)]:   # feet behind a table are fine; the upper half of the subject must be visible
                if occluders(cam['loc'], p): out.append(('occluded', f'{nm}: line to a point is blocked', 'move the camera or hide/move the foreground object')); break
    return out


def variety(shots):
    """shots = list of cameras (dicts from place). Rules: a purpose on every camera, not all wides, no two adjacent identical shot types AND positions (jump cut)."""
    out = []; types = [s['shot'] for s in shots]
    for i, s in enumerate(shots):
        if not (s.get('purpose') or '').strip(): out.append(('no_purpose', f'camera {i} ({s["shot"]}) has no purpose', 'write what this camera is for'))
        if i and s['shot'] == shots[i - 1]['shot'] and math.dist(s['loc'], shots[i - 1]['loc']) < 0.5 and not s.get('move'):
            out.append(('jump_cut', f'cameras {i - 1},{i}: same type and position', 'change shot type by 2 steps or move 30 degrees'))
    wide = sum(t in ('EWS', 'WS') for t in types)
    if len(shots) >= 6 and wide / len(shots) > 0.6: out.append(('all_wides', f'{wide}/{len(shots)} wide shots', 'add MS/CU inserts for emotion and detail'))
    if len(shots) >= 6 and not any(t in ('CU', 'ECU', 'MCU') for t in types): out.append(('no_close', 'no close shot in a film of 6+ shots', 'add a CU on the key beat'))
    return out


def _inb(b, p): return b[0] <= p[0] <= b[1] and b[2] <= p[1] <= b[3] and b[4] <= p[2] <= b[5]


def fit_in_bounds(cam, pts, bounds, min_lens=14.0, margin=0.05):
    """keep the camera INSIDE an enclosed space (hall, room): bounds = (x0, x1, y0, y1, z0, z1) of where a camera may stand. A solved camera outside it is pulled along the line to the target until it is inside,
    then the lens is widened (never below min_lens) until every subject-box corner is back in frame. Returns (new cam dict, note). Reusable fix for 'the establishing shot is taken from outside the building'."""
    c = dict(cam); loc = tuple(cam['loc']); tg = tuple(min(max(cam['target'][i], bounds[2 * i]), bounds[2 * i + 1]) for i in range(3)); note = ''
    if not _inb(bounds, loc) and _inb(bounds, (loc[0], loc[1], min(max(loc[2], bounds[4]), bounds[5]))):   # only the height is out of range: clamp it, keep the shot
        loc = (loc[0], loc[1], round(min(max(loc[2], bounds[4]), bounds[5]), 3)); c['loc'] = loc; note = 'camera height clamped'
    if not _inb(bounds, loc):
        best = None   # orbit about the target first (keeps the shot size), then shrink along the ray: score = fraction of the distance kept, small orbits preferred
        for da in (0, 15, -15, 30, -30, 45, -45, 60, -60, 90, -90, 120, -120, 150, -150, 180):
            a = math.radians(da); vx, vy = loc[0] - tg[0], loc[1] - tg[1]; rx, ry = vx * math.cos(a) - vy * math.sin(a), vx * math.sin(a) + vy * math.cos(a); t = 1.0
            while t > 0.04:
                q = (tg[0] + rx * t, tg[1] + ry * t, tg[2] + (loc[2] - tg[2]) * t)
                if _inb(bounds, q): break
                t *= 0.97
            if t > 0.04 and (best is None or t > best[0] + 0.12 or (t > best[0] - 0.001 and abs(da) < abs(best[1]))): best = (t, da, q)
        t, da, q = best if best else (0.04, 0, tuple(tg)); loc = tuple(round(v, 3) for v in q); c['loc'] = loc; note = f'camera pulled inside bounds (orbit {da}, x{t:.2f})'
        c['focus'] = round(math.dist(loc, c.get('target', tg)), 3)
    (x0, y0, z0), (x1, y1, z1) = _bounds(pts); corners = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    lens0 = c['lens']; lens = lens0
    for _ in range(60):
        pr = [project(c, q) for q in corners]
        if all(r[0] is not None and margin <= r[0][0] <= 1 - margin and -0.1 <= r[0][1] <= 1.1 for r in pr): break
        if lens <= min_lens: break
        lens = max(min_lens, lens * 0.94); c['lens'] = round(lens, 1)
    if c['lens'] != lens0: note = (note + '; ' if note else '') + f"lens {lens0:g}->{c['lens']:g}"
    c['fov_v'] = round(math.degrees(fov_v(c['lens'])), 2); return c, note


def to_blender(cam, name='cam', sc=None):
    import sbl
    o = sbl.make_camera(name, cam['loc'], cam['target'], focal=cam['lens'], fstop=cam['fstop'], focus=cam['focus'], sc=sc)
    if cam.get('roll'): o.rotation_euler.rotate_axis('Z', math.radians(cam['roll']))
    return o


if __name__ == '__main__':
    # self-test: a 1.8 m person, MS from the front, face fully inside the frame
    P = [(0, 0, 0), (0, 0, 1.8)]; c = place('MS', P, az=0, el=2, screen=(0.5, 0.5)); print(c)
    print(check(c, {'person': [(0, 0, 0.9), (0, 0, 1.8)], 'face': [(0, 0, 1.6), (0, 0, 1.78)]}, faces=('face',)))
