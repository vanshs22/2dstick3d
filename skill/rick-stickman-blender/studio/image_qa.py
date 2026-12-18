"""image_qa: strict numeric gates on rendered frames (numpy + Pillow, no bpy). A render never passes just because it exists and has no missing frames.
   check_image(path, kind='interior'|'exterior'|'closeup', cam=None, pts=None, size=None) -> dict(metrics, flags[(severity, code, message)])
   report(items, out_md, out_json) -> writes a QA table; a frame is PASS only with zero FAIL flags, and a human visual sign-off is still required (review_template).
Gates: exposure (blown / crushed), empty / negative space, haze (low contrast + low saturation), flat surfaces (low texture), repeated patches (copy-paste geometry or foliage),
       subject size vs the shot size, headroom / safe margins of the subject box, depth cue (luminance + saturation gradient front to back). Thresholds are per kind."""
import json, os
import numpy as np
from PIL import Image
T = dict(interior=dict(empty=0.55, haze=0.20, blown=0.06, crushed=0.30, flat=0.010, repeat=0.45), exterior=dict(empty=0.50, haze=0.16, blown=0.08, crushed=0.25, flat=0.012, repeat=0.55), closeup=dict(empty=0.70, haze=0.12, blown=0.10, crushed=0.40, flat=0.006, repeat=0.65))
SUBJECT = {'EWS': (0.04, 0.55), 'WS': (0.10, 0.75), 'HIGH': (0.05, 0.75), 'MWS': (0.35, 0.92), 'MS': (0.45, 1.0), 'MCU': (0.6, 1.2), 'CU': (0.7, 1.6), 'ECU': (0.7, 3.0)}   # projected subject height as a fraction of the frame height (min, max)


def _lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def metrics(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im, dtype=np.float32) / 255.0; L = _lum(a); h, w = L.shape
    mx, mn = a.max(2), a.min(2); sat = np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0)
    g = 12; th, tw = h // g, w // g; tiles = L[:th * g, :tw * g].reshape(g, th, g, tw).transpose(0, 2, 1, 3).reshape(g * g, -1); tstd = tiles.std(1); empty = float((tstd < 0.012).mean())
    gy, gx = np.gradient(L); edge = float(np.hypot(gx, gy).mean()); p5, p95 = np.percentile(L, [5, 95]); contrast = float(p95 - p5)
    far = slice(0, h // 3); near = slice(2 * h // 3, h); depth = float((sat[near].mean() - sat[far].mean()) + (L[near].mean() - L[far].mean()) * 0.5)
    ps = 8; small = np.asarray(im.resize((w // ps, h // ps)), dtype=np.float32) / 255.0; sh, sw = small.shape[:2]; P = []
    for y in range(0, sh - 3, 4):
        for x in range(0, sw - 3, 4):
            p = small[y:y + 4, x:x + 4].reshape(-1)
            if p.std() > 0.04: P.append(p - p.mean())
    rep = 0.0
    if len(P) > 12:
        Q = np.stack(P); Q = Q / (np.linalg.norm(Q, axis=1, keepdims=True) + 1e-6); S = Q @ Q.T; np.fill_diagonal(S, 0); rep = float((S.max(1) > 0.985).mean())
    return dict(mean_lum=float(L.mean()), blown=float((L > 0.985).mean()), crushed=float((L < 0.03).mean()), empty=empty, contrast=contrast, edge=edge, sat=float(sat.mean()), depth_cue=depth, repeat=rep, size=(w, h))


def subject_fraction(cam, pts):
    """projected height of the subject box as a fraction of the frame (pure python, camera_grammar.project)"""
    import camera_grammar as cg
    (x0, y0, z0), (x1, y1, z1) = cg._bounds(pts); pr = [cg.project(cam, (x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    if any(q[0] is None for q in pr): return None, None
    ys = [q[0][1] for q in pr]; xs = [q[0][0] for q in pr]; return max(ys) - min(ys), (min(xs), max(xs), min(ys), max(ys))


def check_image(path, kind='interior', cam=None, pts=None, size=None):
    m = metrics(path); t = T[kind]; F = []
    def f(sev, code, msg): F.append((sev, code, msg))
    if m['blown'] > t['blown']: f('FAIL' if m['blown'] > 2 * t['blown'] else 'WARN', 'exposure_blown', f"{m['blown']:.0%} of pixels clipped white")
    if m['crushed'] > t['crushed']: f('FAIL' if m['crushed'] > 1.5 * t['crushed'] else 'WARN', 'exposure_crushed', f"{m['crushed']:.0%} of pixels near black")
    if m['mean_lum'] < 0.10 or m['mean_lum'] > 0.82: f('FAIL', 'exposure_mean', f"mean luminance {m['mean_lum']:.2f}")
    if m['empty'] > t['empty']: f('FAIL', 'empty_space', f"{m['empty']:.0%} of the frame is featureless (excess negative space)")
    if m['contrast'] < t['haze']: f('FAIL', 'haze', f"contrast {m['contrast']:.2f} < {t['haze']} (washed out / hazy)")
    if m['edge'] < t['flat']: f('WARN', 'flat_surfaces', f"edge/texture density {m['edge']:.4f} very low (flat, untextured)")
    if m['repeat'] > t['repeat']: f('WARN', 'repeated_patches', f"{m['repeat']:.0%} of textured patches near-duplicate (copy-pasted geometry / foliage)")
    if kind != 'closeup' and m['depth_cue'] < -0.12: f('WARN', 'poor_depth', f"no front-to-back depth cue ({m['depth_cue']:.2f})")
    if cam is not None and pts and size in SUBJECT:
        fr, box = subject_fraction(cam, pts)
        if fr is None: f('FAIL', 'subject_behind_camera', 'subject box is behind the camera')
        else:
            lo, hi = SUBJECT[size]
            if fr < lo: f('FAIL', 'subject_too_small', f'{size}: subject is {fr:.0%} of frame height, expected >= {lo:.0%}')
            if fr > hi and size not in ('ECU',): f('WARN', 'subject_too_large', f'{size}: subject is {fr:.0%} of frame height, expected <= {hi:.0%}')
            if size in ('MWS', 'MS', 'MCU') and (box[3] > 1.02 or box[2] < -0.02): f('FAIL', 'subject_cropped', 'subject box leaves the frame vertically')
            if size in ('WS', 'EWS') and fr < 0.18 and m['empty'] > 0.35: f('FAIL', 'subject_lost', 'wide shot where the subject is a speck in empty space')
    return dict(path=path, kind=kind, size=size, metrics={k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()}, flags=F, passed=not any(s == 'FAIL' for s, _, _ in F))


def report(items, out_md, out_json, title='Visual QA'):
    json.dump(items, open(out_json, 'w'), indent=1)
    L = [f'# {title}', '', 'Numeric gates only. A frame passes the machine check with zero FAIL flags; it is NOT approved until `human_review` below is signed off after looking at the image.', '', '| frame | kind | size | result | flags |', '|---|---|---|---|---|']
    for it in items: L.append(f"| {os.path.basename(it['path'])} | {it['kind']} | {it.get('size') or ''} | {'PASS' if it['passed'] else 'FAIL'} | {'; '.join(f'{s} {c}: {m}' for s, c, m in it['flags']) or '-'} |")
    L += ['', f"{sum(i['passed'] for i in items)}/{len(items)} frames pass the numeric gates.", '', 'human_review: pending']
    open(out_md, 'w').write('\n'.join(L)); return out_md
