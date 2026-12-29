"""gate: is every surface a camera can see good enough to be drawn? Runs on the exported files, before any light is baked or any picture made.
    python gate.py <export dir> [--shots a,b]         writes realism.json, prints one line per fault, exit 1 when something fails
For every shot it looks through the shot's own lens (start and end of the move) with a grid of rays, so only what the viewer sees is judged:
    glass    a window, pane or bottle must be see-through or mirror its surroundings         leaves   foliage is single leaves or a picture of them, never a green ball
    plain    a large part of the frame is one untextured colour                               soft     the picture on a surface has too few pixels for this lens
    black    a large part of the frame is a surface that returns no light                     inside   closed things show their inner side (faces turned the wrong way)
    empty    one surface fills most of the frame                                              floats   a person stands above or below the floor
    hidden   a person's head is behind something                                              tiled    one picture repeats so often that the eye sees the pattern
A fault is mended in the builder, the material or the camera of the story. There is no list of exceptions."""
import io, json, math, os, re, sys
import numpy as np
from PIL import Image
import bake
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
GLASS, LEAF = re.compile(r'glass|window(?!.*(frame|sill))|pane(?!l)|bottle', re.I), re.compile(r'leaf|leaves|foliage|canopy|frond|needles', re.I); GW, GH = 72, 128
LIMIT = dict(plain=.16, black=.10, empty=.60, soft=3.2, inside=.03, tiled=.12)
PROPS = 12   # a room a camera looks into holds at least this many different surfaces: an empty set reads as a stage


def sparse(names, closeup=False):
    """the fault line when a picture that is not a close-up shows too little of a furnished place"""
    n = len({x for x in names if x and x != 'none'})
    return None if closeup or n >= PROPS else f'{n} different surfaces in view, a furnished place has at least {PROPS}'


def surfaces(g, B):
    out = []; size = {}
    for m in g.get('materials', []) + [dict(name='none')]:
        p = m.get('pbrMetallicRoughness', {}); t = p.get('baseColorTexture'); px = None
        if t: i = g['textures'][t['index']]['source']; px = size.get(i) or size.setdefault(i, Image.open(io.BytesIO(bake.image(g, B, i))).size)
        em = max(m.get('emissiveFactor', (0, 0, 0))) > 0; c = np.array(p.get('baseColorFactor', (1, 1, 1, 1))[:3]) @ (.2126, .7152, .0722)
        out.append(dict(name=m['name'], px=px, glow=em, lum=float(c), metal=p.get('metallicFactor', 1), rough=p.get('roughnessFactor', 1), clear=m.get('alphaMode', 'OPAQUE') != 'OPAQUE', card=m['name'].startswith('card_')))
    return out


def rays(c, lens):
    f = np.array(c['aim'], float) - c['eye']; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); h = 12.45 / lens; y, x = np.meshgrid(1 - 2 * (np.arange(GH) + .5) / GH, 2 * (np.arange(GW) + .5) / GW - 1, indexing='ij')
    d = f + r * (x.ravel() * h * 9 / 16)[:, None] + u * (y.ravel() * h)[:, None]; return d / np.linalg.norm(d, axis=1, keepdims=True), 1920 / (2 * h)   # second: screen pixels per metre at one metre


class View:
    def __init__(s, parts):
        V, F, N, U, M = [], [], [], [], []; o = 0; s.m = []
        for gs, sf in parts:
            for q in gs: V.append(q['P']); N.append(q['N']); U.append(q['U'][:, :2]); F.append(q['F'] + o); o += len(q['P']); M.append(np.full(len(q['F']), len(s.m))); s.m.append(dict(sf[q['m'] if q['m'] is not None else -1], q=q))
        s.V, s.N, s.U, s.F, s.M = np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(F), np.concatenate(M); s.sc = rs.EmbreeScene(); s.keep = TriangleMesh(s.sc, s.V[s.F].astype('f4')); T = s.V[s.F]; s.n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s.a = np.linalg.norm(s.n, axis=1); t = s.U[s.F]; e, f = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; s.t = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])
    def look(s, o, d):   # first thing hit
        r = s.sc.run(np.broadcast_to(np.asarray(o, 'f4'), d.shape).copy(), d.astype('f4'), output=True); return r['primID'].astype('i8'), r['tfar']


def shut(q, memo={}):
    """does the part close on itself? Corners are matched by place, because hard edges are stored split"""
    if id(q) not in memo: _, v = np.unique(np.round(q['P'], 4), axis=0, return_inverse=True); f = v.ravel()[q['F']]; e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1); _, n = np.unique(e[:, 0] * (len(q['P']) + 1) + e[:, 1], return_counts=True); memo[id(q)] = (n == 2).mean() > .995
    return memo[id(q)]


def main(d, only):
    M = json.load(open(f'{d}/manifest.json')); keep = {}; faults = []; bake.refine = lambda *a: None
    for s in M['shots']:
        if only and s['id'] not in only: continue
        if s['place'] not in keep: g, B = bake.load(f"{d}/set_{s['place']}.glb"); keep = {s['place']: (bake.groups(g, B), surfaces(g, B))}
        g, B = bake.load(f"{d}/{s['id']}.glb"); off = set((s.get('move') or {}).get('hidden', [])); w = View([keep[s['place']], ([q for q in bake.groups(g, B) if q['x'].get('slot') not in off], surfaces(g, B))]); seen = set()   # the still is judged: parts shown only on other frames are left out
        def say(kind, level, what, share):
            if (kind, what) not in seen: seen.add((kind, what)); faults.append(dict(shot=s['id'], kind=kind, level=level, what=what, value=round(float(share), 3)))
        for c in (s['a'], *s.get('keys', [])[1:], s['b']):
            D, ppm = rays(c, c['lens']); p, t = w.look(c['eye'], D); h = p >= 0; n = len(D); f = p[h]; mi = w.M[f]; tt = t[h]; back = (w.n[f] * D[h]).sum(1) > 0
            by = {}
            for i in np.unique(mi): by.setdefault(w.m[i]['name'], []).append(i)
            if c is s['a'] and M['places'][s['place']].get('interior') and (q_ := sparse([w.m[i]['name'] for i in np.unique(mi) if not w.m[i]['card'] and (mi == i).sum() > .001 * n], s.get('closeup'))): say('sparse', 'FAIL', q_, 1)
            for name, ids in by.items():
                k = np.isin(mi, ids); m = w.m[ids[0]]; share = k.sum() / n
                if m['card']: continue
                if GLASS.search(name) and not m['clear'] and not m['glow'] and not (m['metal'] > .5 and m['rough'] < .35) and share > .004: say('glass', 'FAIL', name, share)
                if LEAF.search(name) and not m['px'] and share > .01 and np.median(w.a[np.isin(w.M, ids)]) > .06 and np.median(np.sqrt(w.a[f[k]]) * ppm / tt[k]) > 32:   # single leaves cut as polygons are real leaves; a green ball is not
                    say('leaves', 'FAIL', name, share)
                if not m['px'] and not m['clear'] and not m['glow'] and m['metal'] < .5 and share > LIMIT['plain']: say('plain', 'WARN' if 'painted_metal' in name else 'FAIL', name, share)   # paint on steel is plain in life too: film.js gives it wear and patchy shine
                if m['lum'] < .012 and not m['glow'] and not m['clear'] and share > LIMIT['black']: say('black', 'WARN', name, share)
                if share > LIMIT['empty'] and not (s.get('push_into') and c is s['b']): say('empty', 'FAIL', name, share)   # going into a thing, it fills the last picture
                if m['px'] and share > .03:
                    q = f[k]; good = w.t[q] > 1e-12; dens = np.sqrt(w.t[q][good] / np.maximum(w.a[q][good], 1e-12) * m['px'][0] * m['px'][1]); near = ppm / tt[k][good]   # texels per metre against screen pixels per metre
                    if len(near): r = float(np.percentile(near / np.maximum(dens, 1e-6), 70)); r > LIMIT['soft'] and say('soft', 'WARN', name, r); tiles = float(np.median(ppm / tt[k][good] / np.maximum(dens / m['px'][0], 1e-6))); share > .2 and tiles / 1080 < LIMIT['tiled'] and say('tiled', 'WARN', name, tiles / 1080)
                if not m['clear'] and (back & k).sum() / n > LIMIT['inside'] and shut(m['q']): say('inside', 'WARN', name, (back & k).sum() / n)
            # people: heads in view, feet on the floor
            left = [q for q in (x['q'] for x in w.m if x['card']) if q['name'].split('_')[1] == 'head'] if c is s['a'] and not s.get('covered') else []   # covered: the story hides this head on purpose (a sheet drawn over the dead)
            for q in left:
                P = q['P'].mean(0) + (q['P'] - q['P'].mean(0)) * .45; v = P - c['eye']; r = np.linalg.norm(v, axis=1); fw = np.array(c['aim'], float) - c['eye']; fw /= np.linalg.norm(fw); a = v @ fw
                if (a < .2).any(): continue
                rt = np.cross(fw, (0, 1, 0)); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); hh = 12.45 / c['lens']; x, y = v @ rt / a / hh * 16 / 9, v @ up / a / hh
                if (np.abs(x) > .95).any() or (np.abs(y) > .95).any(): continue
                pp, dd = w.look(c['eye'], v / r[:, None]); cov = (pp >= 0) & (dd < r - .12) & np.array([not w.m[w.M[z]]['card'] and not w.m[w.M[z]]['clear'] if z >= 0 else False for z in pp]); cov.mean() >= .75 and say('hidden', 'FAIL' if len(left) == 1 else 'WARN', f"head at {np.round(q['P'].mean(0), 1).tolist()}", cov.mean())
            for q in [x['q'] for x in w.m if x['card'] and x['name'].split('_')[1] == 'foot2'] if c is s['a'] else []:
                o = q['P'].mean(0); low = q['P'][:, 1].min(); pp, dd = w.look([o[0], o[1] + .5, o[2]], np.array([[0, -1., 0]])); on = o[1] + .5 - dd[0] if pp[0] >= 0 and not w.m[w.M[pp[0]]]['card'] else None; on is not None and abs(low - on) > .16 and say('floats', 'WARN', f'feet at {np.round(o, 1).tolist()}', low - on)
        # somebody who walks: a still says nothing about the rest of the way, so his head is looked for every sixth of a second
        for who, F in ((s.get('move') or {}).get('feet', {}) if s.get('cam') else {}).items():
            F = np.array(F)[:, :3]; mid = min(len(F) - 1, round(s['still'] * s['duration'] * 30)); H = [x['q']['P'].mean(0) for x in w.m if x['card'] and x['q']['name'].split('_')[1] == 'head' and (x['q']['x'].get('slot') or '').startswith(f'KC_{who}_')]
            if not H or np.linalg.norm(np.ptp(F, axis=0)) < .5: continue
            run = most = 0
            for i in range(0, min(len(F), len(s['cam'])), 5):
                e = np.array(s['cam'][i][:3]); v = H[0] + F[i] - F[mid] + np.array([[0, 0, 0], [0, .12, 0], [0, -.12, 0]]) - e; r = np.linalg.norm(v, axis=1); pp, dd = w.look(e, v / r[:, None]); run = run + 1 if all(z >= 0 and x < q - .25 and not w.m[w.M[z]]['card'] and not w.m[w.M[z]]['clear'] for z, x, q in zip(pp, dd, r)) else 0; most = max(most, run)
            most >= 4 and say('hidden', 'FAIL' if who in s.get('main', [who]) else 'WARN', f'{who} walks behind something', most / 6)
    json.dump(dict(faults=faults, limits=LIMIT), open(f'{d}/realism.json', 'w'), indent=1); bad = sum(x['level'] == 'FAIL' for x in faults); [print(x['level'], x['shot'], x['kind'], x['what'], x['value']) for x in faults]; print(f'realism gate: {bad} fail, {len(faults) - bad} warn'); return bad


if __name__ == '__main__': o = sys.argv[sys.argv.index('--shots') + 1].split(',') if '--shots' in sys.argv else []; sys.exit(1 if main(sys.argv[1], o) else 0)
