"""style_rules: checks a film against the measured reference rules (references/film_analysis/STYLE_RULES.json, R01-R22). Rules with a number are tested, the others are listed as questions for the person who looks at the sheet.
   python3 studio/style_rules.py film/<id> [render_root]      render_root/<location>/scene.json and shot_<id>.png add the contact and light rules
A rule that cannot be measured is reported as LOOK, never as a pass."""
import json, math, os, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); RULES = os.path.join(HERE, '..', '..', '..', 'references', 'film_analysis', 'STYLE_RULES.json'); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'tools')]


def pitch(c): d = [c['tgt'][i] - c['loc'][i] for i in range(3)]; return -math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))


def check(film, root=None):
    R = json.load(open(RULES)); R = R if isinstance(R, list) else R['rules']; J = json.load(open(os.path.join(film, 'shots.json')))['shots']; out = []
    def add(i, ok, v): out.append(dict(rule=i, status='PASS' if ok else 'FAIL', value=v, text=next(r['rule'] for r in R if r['id'] == i)))
    rng = {r['id']: r.get('range') for r in R}; D = [s['duration'] for s in J]; m = st.median(D); add('R02', rng['R02'][0] <= m <= rng['R02'][1], f'median shot {m:.2f} s')
    out[-1]['value'] += f', longest {max(D):.1f} s'
    w = [(s['id'], pitch(s['camera'])) for s in J if s['shot'] == 'EWS']
    if w: add('R03', all(rng['R03'][0] <= p <= rng['R03'][1] for _, p in w), ', '.join(f'{i} {p:.0f} deg down' for i, p in w))
    add('R06', any(s['movement'] == 'none' for s in J) and any(s['movement'] != 'none' for s in J), f"{sum(s['movement'] == 'none' for s in J)} locked, {sum(s['movement'] != 'none' for s in J)} moving")
    add('R07', any(s['shot'] in ('OTS', 'POV') for s in J), 'over-the-shoulder shots: ' + str([s['id'] for s in J if s['shot'] in ('OTS', 'POV')]))
    h = J[0]; act = any(c.get('action') for c in h['characters'].values()); add('R17', act, 'first shot actions: ' + str([(k, c.get('action')) for k, c in h['characters'].items() if c.get('action')]))
    n = len({s['shot'] for s in J}); out.append(dict(rule='VARIETY', status='PASS' if n >= 6 else 'FAIL', text='shot sizes vary', value=f'{n} shot sizes: ' + ' '.join(s['shot'] for s in J)))
    if root:
        from PIL import Image; import numpy as np; gaps, dark, nj, ni = [], [], 0, 0
        for s in J:
            d = os.path.join(root, s['location']); sj = os.path.join(d, 'scene.json'); p = os.path.join(d, f"shot_{s['id']}.png")
            nj += os.path.exists(sj); ni += os.path.exists(p)
            if os.path.exists(sj): gaps += [(s['id'], c['char'], c['what'], c['gap']) for c in json.load(open(sj))['result'].get(s['id'], {}).get('contacts', []) if not c['ok']]
            if os.path.exists(p): a = np.asarray(Image.open(p).convert('L').resize((90, 160))) / 2.55; q = float(np.percentile(a, 90)); (rng['R16'][0] <= q <= rng['R16'][1]) or dark.append((s['id'], round(q)))
        if nj == len(J): add('R11', not gaps, f'open contacts: {gaps}')
        if ni == len(J): add('R16', not dark, f'shots whose bright end is out of range: {dark}')
    seen = {o['rule'] for o in out}; out += [dict(rule=r['id'], status='LOOK', value='', text=r['rule']) for r in R if r['id'] not in seen]; return sorted(out, key=lambda o: o['rule'])


if __name__ == '__main__':
    r = check(*sys.argv[1:3]); [print(o['status'], o['rule'], o['value'] or o['text'][:110]) for o in r]; json.dump(r, open(os.path.join(sys.argv[1], 'style_check.json'), 'w'), indent=1); sys.exit(any(o['status'] == 'FAIL' for o in r))
