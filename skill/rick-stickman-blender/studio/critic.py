"""critic: looks at a planned and drawn film and names its three weakest pictures, each with what to change in the form. Numbers find weak pictures, they do not find good ones: a person still looks.
    <python with embreex> studio/critic.py <film dir> <export dir> [--stills <dir>] [--out critic.md]
Story, pace, frame and depth get 0 to 10. A picture loses points for: nobody and nothing big enough to read, everything at one distance, a face hidden or cut off, too dark, too flat, the same size as the one before, a camera that hardly moves, no event on it."""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); F3D = os.path.join(HERE, '..', '..', 'rick-stickman-3d', 'film3d'); sys.path[:0] = [HERE, F3D]
SIZE = ['EWS', 'HIGH', 'WS', 'LOW', 'MWS', 'POV', 'TWO', 'MS', 'OTS', 'MCU', 'CU', 'ECU']; STRONG = re.compile(r'react|gasp|cheer|chop|run|fall|pull|push|hold|point|speak|drop|grab|open|operate|walk|carry')


def frames(x):
    """what every camera of every shot sees: share of the frame at each distance and share of people"""
    import bake, gate; M = json.load(open(f'{x}/manifest.json')); bake.refine = lambda *a: None; keep = {}; R = {}
    for s in M['shots']:
        if s['place'] not in keep: g, B = bake.load(f"{x}/set_{s['place']}.glb"); keep = {s['place']: (bake.groups(g, B), gate.surfaces(g, B))}
        g, B = bake.load(f"{x}/{s['id']}.glb"); off = set((s.get('move') or {}).get('hidden', [])); w = gate.View([keep[s['place']], ([q for q in bake.groups(g, B) if q['x'].get('slot') not in off], gate.surfaces(g, B))]); out = []
        for c in (s.get('keys') or [s['a'], s['b']]):
            D, _ = gate.rays(c, c['lens']); p, t = w.look(c['eye'], D); h = p >= 0; card = np.array([m['card'] for m in w.m]); man = np.zeros(len(D), bool); man[h] = card[w.M[p[h]]]; L = [float((h & (t >= a) & (t < b)).mean()) for a, b in ((0, 2.2), (2.2, 6), (6, 16), (16, 1e9))]; L[3] += float((~h).mean()); out.append(dict(layers=L, people=float(man.mean())))
        R[s['id']] = out
    return R


def judge(film, x, stills=None):
    J = lambda n: json.load(open(f'{film}/{n}.json')); S = J('shots')['shots']; V = frames(x); out = []; T = S[-1]['start'] + S[-1]['duration']; man = {s['id']: s for s in json.load(open(f'{x}/manifest.json'))['shots']}
    for i, s in enumerate(S):
        v = V.get(s['id']); p = []
        if not v: continue
        depth = max(sum(l > .04 for l in q['layers']) for q in v); near = max(q['layers'][0] for q in v); ppl = max(q['people'] for q in v); size = s['shot']; E = s.get('energy', 3); m = man[s['id']]
        if depth < 3 and size in ('EWS', 'WS', 'MWS', 'MS', 'TWO'): p.append((2.5, 'depth', f'only {depth} distances in the picture: put the people nearer (spot front or front_left) or choose a deeper place'))
        if near < .02 and size in ('EWS', 'WS'): p.append((1, 'depth', 'nothing passes near the camera'))
        if s['characters'] and ppl < .16: p.append((round(3 * (1 - ppl / .16), 1), 'frame', f'the people fill only {ppl:.0%} of the picture: use a nearer scene (at_work, danger, says) or a spot in front'))
        if not s['characters'] and s['duration'] > 3.5: p.append((min(3, round(s['duration'] - 3, 1)), 'story', f"{s['duration']:.1f} s without a person: shorten the line, or give the row a who and the scene at_work or show_off"))
        if s['duration'] > 4.6 and len(s.get('camera_path') or []) < 3: p.append((1, 'pace', f"one idea for {s['duration']:.1f} s: shorten the line, or use a scene with two pictures (danger, discover, before_after)"))
        if s['duration'] < 1.2: p.append((1, 'pace', f"only {s['duration']:.1f} s: move on='<word>' so that both pictures get time"))
        if E >= 4 and not s.get('fx') and s['duration'] > 2 and STRONG.search(acts): p.append((.8, 'pace', f'energy {E} and nothing in the air: hit=... with on=<word>'))
        if not s['characters'] and i and not S[i - 1]['characters']: p.append((2, 'story', 'two pictures without anybody: give this row a who'))
        if i and S[i - 1]['shot'] == size and not s.get('camera_path'): p.append((1.5, 'pace', f'the same size ({size}) as the picture before: choose another scene'))
        acts = ' '.join(str(c.get('action') or c.get('act')) for c in s['characters'].values())
        if E >= 4 and not s.get('fx') and not STRONG.search(acts): p.append((2, 'pace', f'energy {E} but nothing happens: give the row hit=... with on=<word>, or a stronger do'))
        if E >= 4 and s['characters'] and all(c.get('expr') == 'neutral' for c in s['characters'].values()): p.append((1.5, 'story', 'a loud row with an empty face: give it face=...'))
        if m.get('cam'): C = np.array(m['cam'])[:, :3]; far = float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum()) / s['duration']; far < .12 and p.append((1.5, 'pace', f'the camera moves {far:.2f} m a second: choose a travelling scene (one_take, pull_reveal, how_it_works)'))
        if stills and os.path.exists(f"{stills}/{s['id']}.png"):
            from PIL import Image; a = np.asarray(Image.open(f"{stills}/{s['id']}.png").convert('L').resize((90, 160)), float); lo, hi = np.percentile(a, (5, 95)); L = a.mean(); top = a[:64]; busy = float((abs(np.diff(top, axis=1))[:63, :] > 9).mean()); busy < .035 and p.append((1.2, 'frame', f'the upper part of the picture is empty ({busy:.0%} detail): a nearer scene, or somebody standing higher')); hi - lo < 95 and p.append((1.5, 'frame', f'flat light ({hi - lo:.0f} of 255 between dark and bright): another light for this place')); L < 30 and p.append((2, 'frame', f'too dark to read (brightness {L:.0f})')); L > 178 and p.append((1.5, 'frame', f'washed out (brightness {L:.0f})'))
        out.append(dict(id=s['id'], row=s['narration_i'] + 1, said=s['spoken'][:70], score=round(10 - sum(a for a, _, _ in p), 1), faults=[dict(kind=k, points=a, fix=t) for a, k, t in sorted(p, reverse=True)]))
    k = {q: round(max(0, 10 - 10 * sum(f['points'] for o in out for f in o['faults'] if f['kind'] == q) / (2.0 * len(out))), 1) for q in ('story', 'pace', 'frame', 'depth')}
    e = [s.get('energy', 3) for s in S]; k['pace'] = max(0, k['pace'] - (2 if max(e) - min(e) < 3 else 0)); return dict(seconds=round(T, 1), shots=len(S), scores=k, weakest=sorted((o for o in out if o['faults']), key=lambda o: o['score'])[:3], all=out)


if __name__ == '__main__':
    A = sys.argv; o = lambda k, d=None: A[A.index(k) + 1] if k in A else d; R = judge(A[1], A[2], o('--stills')); t = [f"# Critic: {R['shots']} pictures, {R['seconds']} s", '', ' | '.join(f'{k} {v}/10' for k, v in R['scores'].items()), '', '## The three weakest pictures', '']
    for w in R['weakest']: t += [f"- **row {w['row']}** ({w['id']}, {w['score']}/10): \"{w['said']}\""] + [f"  - {f['fix']}" for f in w['faults']]
    t += ['', 'These numbers find weak pictures. They cannot see an ugly one: open every still.']; open(o('--out', os.path.join(A[2], '..', 'critic.md')), 'w').write('\n'.join(t) + '\n'); json.dump(R, open(os.path.join(A[2], 'critic.json'), 'w'), indent=1); print('\n'.join(t))
