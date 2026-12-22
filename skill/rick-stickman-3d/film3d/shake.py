"""shake: does anything a person shows tremble? Reads the exported tracks, so it runs before a single frame is drawn. A still cannot show shaking and neither can a preview at a low frame rate: this can.
    python3 shake.py <export dir> [--shots a,b]        exit 1 when somebody trembles
Every part's middle and one corner are followed in picture points of a 1920 high frame, seen from the shot's camera. Trembling = the way it goes turns round at least 4 times inside 12 frames. An arm that waves turns twice, a breath never."""
import json, os, struct, sys
import numpy as np
WIN, TURNS, SEEN = 12, 4, .35   # frames, turns, picture points per frame that an eye can see


def boxes(path):
    """middle and corner of every named part, where it stands in the file"""
    with open(path, 'rb') as f: f.read(12); n, _ = struct.unpack('<II', f.read(8)); J = json.loads(f.read(n))
    out = {}
    for q in J['nodes']:
        if 'mesh' not in q: continue
        A = [J['accessors'][p['attributes']['POSITION']] for p in J['meshes'][q['mesh']]['primitives']]; lo, hi = np.min([a['min'] for a in A], 0), np.max([a['max'] for a in A], 0)
        x, y, z, w = q.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.array(q['matrix']).reshape(4, 4).T if 'matrix' in q else None; go = (lambda p: M[:3, :3] @ p + M[:3, 3]) if M is not None else (lambda p: R @ (p * np.array(q.get('scale', (1, 1, 1)))) + np.array(q.get('translation', (0, 0, 0))))
        out[q['name']] = np.array([go((lo + hi) / 2), go(hi)])
    return out


def turns(P):
    """most turns of direction inside WIN frames. P [frame, 2] in picture points; frames not seen are NaN"""
    d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); t = ((d[1:] * d[:-1]).sum(1) < 0) & (l[1:] > SEEN) & (l[:-1] > SEEN)
    return int(np.convolve(t, np.ones(WIN), 'full').max()) if len(t) else 0


def shot(x, s):
    mv = s.get('move')
    if not mv: return []
    B = boxes(os.path.join(x, s['id'] + '.glb')); A = np.fromfile(os.path.join(x, s['id'] + '.move.bin'), 'f4').reshape(len(mv['names']), mv['frames'], 4, 3); e, t = np.array(s['a']['eye']), np.array(s['a']['aim']); f = (t - e) / np.linalg.norm(t - e); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); bad = {}
    C = np.array(s['cam'])[np.minimum(np.arange(mv['frames']), len(s['cam']) - 1)] if s.get('cam') else None   # a travelling camera: each step is measured from where the camera is then, and only while the part is in the picture
    if C is not None: ff = C[:, 3:6] - C[:, :3]; ff /= np.linalg.norm(ff, axis=1)[:, None]; rr = np.cross(ff, (0, 1, 0)); rr /= np.linalg.norm(rr, axis=1)[:, None]; uu = np.cross(rr, ff)
    for n, M in zip(mv['names'], A):
        b = B.get('x_' + n, B.get(n))
        if b is None: continue
        for p in b:
            if C is not None:
                Q = np.einsum('ncd,c->nd', M[:, :3], p) + M[:, 3]; W = Q - C[:, :3]; z = (W * ff).sum(1); k = 1920 * C[:, 6] / 24.9 / np.maximum(z, .1); X, Y = (W * rr).sum(1) * k, (W * uu).sum(1) * k; on = (z > .1) & (abs(X) < 560) & (abs(Y) < 980); d = np.diff(Q, axis=0, prepend=Q[:1]) * on[:, None]; T = turns(np.cumsum(np.nan_to_num(np.stack([(d * rr).sum(1) * k, (d * uu).sum(1) * k], 1)), 0)); who = n.rsplit('_', 1)[0].replace('KC_', '')
                if T >= TURNS: bad[who] = max(bad.get(who, 0), T)
                continue
            W = np.einsum('ncd,c->nd', M[:, :3], p) + M[:, 3] - e; z = W @ f
            if np.nanmin(z) < .1: continue
            k = 1920 * s['a']['lens'] / 24.9; T = turns(np.stack([W @ r / z * k, W @ u / z * k], 1)); who = n.rsplit('_', 1)[0].replace('KC_', '')
            if T >= TURNS: bad[who] = max(bad.get(who, 0), T)
    return [f'{s["id"]}: {w} trembles ({k} turns in {WIN} frames)' for w, k in bad.items()]


def main(x, only=None):
    M = json.load(open(os.path.join(x, 'manifest.json'))); return [q for s in M['shots'] if not only or s['id'] in only for q in shot(x, s)]


if __name__ == '__main__':
    A = sys.argv; F = main(A[1], A[A.index('--shots') + 1].split(',') if '--shots' in A else None); [print('FAULT', q) for q in F]; print('shake:', len(F), 'faults'); sys.exit(bool(F))
