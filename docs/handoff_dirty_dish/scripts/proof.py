# 6 s test take: Fleming lifts the dish to his eye, one camera glides from the room into the dish. Test folder only, not the film.
import json, shutil, math, os
d = json.load(open('/tmp/dd7/shots.json')); s = [x for x in d['shots'] if x['id'] == 'shot_007'][0]; c = s['characters']['doctor']; D = 6.0
hands = lambda y, x=-.37: {'L': dict(local=[x, y])}
def beat(t, **kv): return [t, kv]
c['hands'] = hands(.62)
c['moves'] = [beat(0, hands=dict(c['hands']), lean=0.0, hd=0.0, expr='worried'),
              [.08, dict(hands=hands(.70)), .15, 'both'], [.32, dict(hands=hands(1.14, -.50)), .24, 'toon'], beat(.45, expr='surprised')]
s.update(start=0, duration=D, movement='path', template='DOLLY_IN', still=.6, line=None, speaker=None, sfx=[], camera_end=None)
# t, camera, aim, lens
K = [(0.0, (.75, -.15, 1.35), (-.15, 4.3, 1.12), 38), (1.5, (.55, .35, 1.3), (-.22, 4.2, 1.16), 42), (3.4, (-.15, 1.7, 1.42), (-.42, 4.1, 1.34), 48),
     (4.7, (-.66, 3.05, 1.49), (-.41, 4.42, 1.5), 50), (5.4, (-.675, 3.9, 1.5), (-.4, 4.54, 1.5), 50), (6.0, (-.68, 3.96, 1.5), (-.4, 4.55, 1.5), 50)]
def cr(p, i, u):   # monotone cubic: never overshoots, so the camera never goes one way and then back
    T = [k[0] for k in K]; out = []
    for j in range(len(p[0])):
        d = [(p[n + 1][j] - p[n][j]) / (T[n + 1] - T[n]) for n in range(len(p) - 1)]
        m = [d[0] * .5] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [0]
        h = T[i + 1] - T[i]; u2, u3 = u * u, u * u * u
        out.append((2 * u3 - 3 * u2 + 1) * p[i][j] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * p[i + 1][j] + (u3 - u2) * h * m[i + 1])
    return out
flat = [list(k[1]) + list(k[2]) + [k[3]] for k in K]; path = []
for f in range(int(D * 30) + 1):
    t = f / 30; i = max(j for j in range(len(K) - 1) if K[j][0] <= t); u = (t - K[i][0]) / (K[i + 1][0] - K[i][0]); v = cr(flat, i, min(1, u))
    path.append(dict(t=round(t, 4), loc=[round(x, 4) for x in v[:3]], tgt=[round(x, 4) for x in v[3:6]], lens=round(v[6], 2), focus=round(math.dist(v[:3], v[3:6]), 3), pull=False))
s['camera_path'] = path; s['camera'] = dict(s['camera'], **{k: path[int(.6 * D * 30)][k] for k in ('loc', 'tgt', 'lens', 'focus')})
W = '/tmp/proof'; json.dump(dict(shots=[s], total_s=D), open(W + '/shots.json', 'w')); shutil.copy('/tmp/dd7/cast.json', W)
os.path.isdir(W + '/scene_specs') and shutil.rmtree(W + '/scene_specs'); shutil.copytree('/tmp/dd7/scene_specs', W + '/scene_specs')
p = W + '/scene_specs/lab_1928.json'; sp = json.load(open(p)); sp['cast_dir'] = W + '/cast'
[q.update(chars=[dict(id=k, **v) for k, v in s['characters'].items()]) for q in sp['shots'] if q['id'] == s['id']]; json.dump(sp, open(p, 'w'))
