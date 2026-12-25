"""motion: what every person does on every frame of a shot. The storyboard frame of a shot is one moment of this track (shot['still'], a fraction of its length, .5 unless the shot says otherwise), so an approved still stays true in the film.
    track(shot, cid, d, scale, before) -> [frame dict]        d = the person as staged; before = where the same action stood when the last shot ended
A named action plays from the phase before the staged one into it, holds it alive, and leans toward the next. Two shots of one chop are one chop, not two. Someone without an action breathes, blinks and shifts weight (the kit's idle). Walkers travel exactly as far as their feet step.
A person may carry moves=[[at, {pos, dz, roll}, lasts, ease]]: at and lasts are fractions of the shot; the first row is where they start. The same rows on an asset (with opts in place of pos) move machines: see scenes/export_shots.py."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')]
import actions
FPS = 30; STRIKE = {'chop'}; STEP = .89   # metres a second of the kit's walk at size 1: 4 x leg .36 x sin .44 x 1.45 strides
WALK = {'walk': 1, 'tiredWalk': .7, 'run': 1.9}


def frames(s): return round((s['start'] + s['duration']) * FPS) - round(s['start'] * FPS) + 1   # one more than is shown: the last picture blurs toward it
def still(s): return s.get('still') or .5
def toon(k):
    """cartoon timing: a small move the wrong way, fast to the goal, a tenth past it, settle"""
    if k < .2: return -.1 * math.sin(math.pi * k / .2)
    if k < .65: return 1.1 * math.sin(math.pi / 2 * (k - .2) / .45)
    return 1 + .1 * math.cos(math.pi * (k - .65) / .35 * 1.5) * (1 - k) / .35


ACT_KEYS = ('hd', 'lean', 'sq', 'look', 'turn')   # whole-body acting a moves row may set: head tilt, torso lean, squash, pupils, head turn


def ease(k, e='both'): k = min(1, max(0, k)); return toon(k) if e == 'toon' else {'in': k * k, 'out': 1 - (1 - k) ** 3, 'snap': 1 - (1 - k) ** 3, 'line': k}.get(e, k * k * (3 - 2 * k))
def along(x, rows):
    """piecewise eased value: rows (x, value, ease into it)"""
    if x <= rows[0][0]: return rows[0][1]
    for (a, u, _), (b, v, e) in zip(rows, rows[1:]):
        if x < b: return u + (v - u) * ease((x - a) / max(1e-6, b - a), e)
    return rows[-1][1]


def plan(p, st, strike, before):
    """phase number over the shot: p is reached before the still and held through it"""
    if strike:
        if p == 0: r = [(0, -.8, ''), (.8 * st, 0, 'both'), (1, 0, 'line')]
        elif p == 1: r = [(0, -.15, ''), (.66 * st, 0, 'both'), (st, 1, 'in'), (1, 1.8, 'line')]
        elif p == 2 and st >= .45: r = [(0, -.15, ''), (.55 * st, 0, 'both'), (.72 * st, .15, 'line'), (st, 2, 'in'), (min(.97, st + .15), 2, 'line'), (1, 2.5, 'both')]   # a late still on the hit: the whole stroke is in this shot
        elif p == 2: r = [(0, 1.5, ''), (.12, 2, 'line'), (max(st, .4), 2, 'line'), (1, 2.7, 'both')]
        else: r = [(0, 2.6, ''), (.3, 3, 'both')]
    else: r = [(0, p - .85, ''), (.72 * st, p, 'both'), (min(.95, st + .12), p, 'line'), (1, min(3, p + .25), 'both')]
    return r if before is None else [(x, max(u, min(before, p)), e) for x, u, e in r]


def phases(d, scale=1.0):
    """the four poses of this person's action, with what the story changed about the staged one kept in all of them"""
    h = d.get('hands') or {}; T = [q for q in (h.get('R'), h.get('L')) if q is not None and not isinstance(q, dict)]; tg = T[0] if T else None; kind = (d.get('held') or {}).get('kind'); at = lambda ph: actions.pose(d['action'], ph, target=tg or [d['pos'][0], d['pos'][1], 1], target2=T[1] if len(T) > 1 else None, prop=kind)
    own = at(d['phase']); fix = {k: d[k] for k in ('expr', 'view', 'dir', 'grip') if k in d and d[k] != own.get(k)}; out = [{**at(p), **fix} for p in actions.PH]; out[actions.PH.index(d['phase'])] = d
    for q in out:   # a hand that must touch something keeps nothing in the air when nobody said where the thing is
        if len(T) == 1 and 'R' in (q.get('hands') or {}) and not isinstance(q['hands'].get('L', {}), dict): q['hands'] = {'R': q['hands']['R']}   # staged with one hand on it
        if len(T) == 1 and q is not d and isinstance((q.get('hands') or {}).get('R'), dict): x, y = q['hands']['R']['local'][:2]; q['hands'] = {**q['hands'], 'R': {**q['hands']['R'], 'local': [x, min(y, .8 * (tg[2] - (list(d['pos']) + [0])[2]) / scale)]}}   # it comes up from below: on its way down past a child's shoulder the arm would swing right round
        if tg is None and any(not isinstance(v, dict) for v in (q.get('hands') or {}).values()): q.pop('hands')
    return out


def track(s, cid, d, scale=1.0, before=None):
    n = frames(s); N = s['duration'] * FPS; st = still(s); P = phases(d, scale) if d.get('action') and d.get('phase') else None; w = WALK.get(d.get('act')); out = []; u = None
    if P: rows = plan(actions.PH.index(d['phase']), st, d['action'] in STRIKE, before)
    pos = list(d['pos']) + [0.0] * (3 - len(d['pos'])); f = d.get('face') or [pos[0], pos[1] - 1]; L = math.hypot(f[0] - pos[0], f[1] - pos[1]) or 1; go = [(f[0] - pos[0]) / L, (f[1] - pos[1]) / L]; pace = .3 if d.get('act') in ('push', 'pull') and not d.get('moves') else 1.45; v = 0   # the kit's push and pull are a walk with a cart: who stands and works at something small leans into it slowly
    if w and not d.get('seat'): v = STEP * w * scale; need = v * (1 - st) * s['duration']; k = min(1, max(.35, (L - .5) / need)) if need > L - .5 else 1; v *= k; pace *= k   # nobody walks through what they walk to
    for i in range(n):
        fast = any(len(r) > 3 and r[3] == 'snap' and r[0] <= i / N < r[0] + r[2] for r in d.get('moves') or [])   # a throw or a snap is drawn on every frame, or it sticks
        j_ = int(i // 2.5 * 2.5) if s.get('twos') and not fast else i; x = j_ / N; q = dict(act=d.get('act', 'stand'), expr=d.get('expr', 'neutral'), pos=[pos[0] + go[0] * v * (x - st) * s['duration'], pos[1] + go[1] * v * (x - st) * s['duration'], pos[2]], dz=d.get('dz', 0.0), roll=d.get('roll', 0.0), hands=d.get('hands'), grip=d.get('grip', 'fist'), deg=(d.get('held') or {}).get('deg', 0), pace=pace)
        if P:
            u = along(x, rows); j = max(-1, min(2, math.floor(u))); k = u - j; a = P[j] if j >= 0 else dict(act='idle', expr=P[0].get('expr', 'neutral'), hands=P[0].get('hands') if d.get('held') else None, held=P[0].get('held'), roll=0); b = P[j + 1]; num = lambda key: a.get(key, 0) * (1 - k) + b.get(key, 0) * k; near = b if k >= .5 else a
            q.update(act=b['act'], expr=near.get('expr') or q['expr'], dz=num('dz'), roll=num('roll'), grip=near.get('grip', 'fist'), deg=(a.get('held') or b.get('held') or {}).get('deg', 0) * (1 - k) + (b.get('held') or a.get('held') or {}).get('deg', 0) * k, hands=None, mix=(a.get('hands'), b.get('hands'), k), **({'from': dict(act=a['act'], expr=a.get('expr', 'neutral')), 'k': k} if a['act'] != b['act'] else {}))
        if d.get('moves'):
            for key in ('pos', 'dz', 'roll'):
                M = [(m[0], m[1][key], m[2] if len(m) > 2 else 0, m[3] if len(m) > 3 else 'both') for m in d['moves'] if key in m[1]]
                if M:
                    val = M[0][1]
                    for at, to, dur, e in M[1:]: k = ease((x - at) / dur, e) if dur else float(x >= at); val = [a + (b - a) * k for a, b in zip(val, to)] if isinstance(to, (list, tuple)) else val + (to - val) * k
                    q[key] = val
            M = [(m[0], m[1]['hands'], m[2] if len(m) > 2 else 0, m[3] if len(m) > 3 else 'both') for m in d['moves'] if 'hands' in m[1]]
            if M:
                val = M[0][1]
                for at, to, dur, e in M[1:]: k = ease((x - at) / dur, e) if dur else float(x >= at); val = {h: dict(local=[a + (b - a) * k for a, b in zip(val[h]['local'], to[h]['local'])]) if isinstance(to[h], dict) else [a + (b - a) * k for a, b in zip(val[h], to[h])] for h in to}
                q['hands'], q['mix'] = val, None
            for key in ACT_KEYS:
                M = [(m[0], m[1][key], m[2] if len(m) > 2 else 0, m[3] if len(m) > 3 else 'both') for m in d['moves'] if key in m[1]]
                if M:
                    val = M[0][1]
                    for at, to, dur, e in M[1:]: val = val + (to - val) * (ease((x - at) / dur, e) if dur else float(x >= at))
                    q[key] = val
            for m in d['moves']:   # the face changes on its moment, and a blink goes with the change
                if 'expr' in m[1] and x >= m[0]: q['expr'] = m[1]['expr']
                if 'expr' in m[1] and m[0] <= x < m[0] + 4 / N: q['blink'] = True
        if d.get('head3q'): q['head3q'] = True
        if d.get('alive', True):   # nobody is a statue: breath in the chest, weight from one leg to the other, the head following
            w_ = j_ / FPS + (len(cid) * 1.7 + sum(map(ord, cid))) % 7
            q['sq'] = q.get('sq', 1.0) * (1 + .014 * math.sin(2 * math.pi * w_ / 3.1)); q['lean'] = q.get('lean', 0.0) + .022 * math.sin(2 * math.pi * w_ / 5.3); q['hd'] = q.get('hd', 0.0) + .03 * math.sin(2 * math.pi * w_ / 4.1 - .9)
        q['talk'] = cid == s.get('speaker') and any(a <= i / FPS < b for a, b in s.get('talk') or []); q['f'] = round((d.get('t', 0.0) * .8 + 3) * FPS) + j_; q['lf'] = 20 + j_; out.append(q)
    T = [float(q['talk']) for q in out]
    for i, q in enumerate(out): J = range(i - 8, i + 9); w = [1 + math.cos(math.pi * (j - i) / 9) for j in J]; q['talkW'] = round(sum(a * T[max(0, min(n - 1, j))] for a, j in zip(w, J)) / sum(w), 3)   # how much the head goes with the words
    return out, u


def weights(moves, x):
    """how far each state row of a machine is in force at x (they add up to 1), and which row shows the parts only it has"""
    w = [1.0] + [0.0] * (len(moves) - 1); on = 0
    for j, m in enumerate(moves[1:], 1):
        dur = m[2] if len(m) > 2 else 0; k = ease((x - m[0]) / dur, m[3] if len(m) > 3 else 'both') if dur else float(x >= m[0])
        w = [a * (1 - k) for a in w]; w[j] += k; on = j if x >= m[0] else on
    return w, on


if __name__ == '__main__':
    P = actions.pose; S = lambda i, a, d, **k: dict(dict(id=i, start=a, duration=d), **k); man = lambda ph: dict(P('chop', ph), pos=[0, 0, 0], face=[1, 0])
    a, u = track(S('a', 0, 2), 'm', man('anticipation')); b, u2 = track(S('b', 2, 1), 'm', man('anticipation'), before=u); assert u == 0 and all(q['mix'][2] in (0, 1) for q in b), 'an axe already up is not lifted again'
    m, _ = track(S('c', 3, 1, still=.85), 'm', man('main')); assert abs(m[26]['mix'][0]['R']['local'][1] * (1 - m[26]['mix'][2]) + m[26]['mix'][1]['R']['local'][1] * m[26]['mix'][2] - 1.0) < .06, 'the still is the staged pose'
    w, _ = track(S('d', 0, 1), 'w', dict(act='walk', pos=[0, 0, 0], face=[9, 0])); assert abs(w[15]['pos'][0]) < .02 and abs(w[30]['pos'][0] - w[0]['pos'][0] - STEP) < .02
    p, _ = track(S('e', 0, 1), 'p', dict(act='push', pos=[0, 0, 0], face=[1, 0])); assert p[5]['pace'] < .5 < w[5]['pace'], 'nobody bounces at a table'
    track(S('f', 0, 1), 'l', dict(act='idle', action='point', phase='main', hands=dict(L=[-.4, 0, .9]), pos=[0, 0, 0], face=[-1, 0]))   # pointing with the left hand
    r, _ = track(S('g', 0, 1), 'h', dict(act='idle', pos=[0, 0, 0], hands=dict(R=[0, 0, 1]), moves=[[0, dict(hands=dict(R=[0, 0, 1]))], [.5, dict(hands=dict(R=[1, 0, 1])), .5, 'line']])); assert r[0]['hands']['R'][0] == 0 and abs(r[30]['hands']['R'][0] - 1) < 1e-9 and r[15]['hands']['R'][0] == 0, 'a hand travels'
    a_, _ = track(S('h', 0, 2), 'b', dict(act='idle', pos=[0, 0, 0], moves=[[0, dict(lean=0.0)], [.2, dict(lean=.2), .2, 'toon']])); assert abs(max(q['sq'] for q in a_) - min(q['sq'] for q in a_)) > .015, 'he breathes'; assert a_[-1]['lean'] > .15 and min(q['lean'] for q in a_[10:20]) < .02, 'winds up, then leans'
    assert toon(0) == 0 and toon(.1) < 0 and abs(toon(.65) - 1.1) < 1e-9 and abs(toon(1) - 1) < 1e-9, 'anticipation, overshoot, settle'
    g, on = weights([[0, 'a'], [.5, 'b', .2, 'line']], .6); assert abs(g[1] - .5) < 1e-6 and abs(sum(g) - 1) < 1e-6 and on == 1 and weights([[0, 'a'], [.1, 'b']], .05)[1] == 0; print('motion ok')
