"""fast tests (no bpy): craft library arithmetic, directed shot lists, actions, hand targets, environment layouts, style rules. python3 tests/test_craft_env.py"""
import math, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'studio')]
import craft, camera_grammar as cg, actions, kit_cast, env_builders as eb, shot_director as sd, period_db

CAM = dict(loc=(0, -4, 1.5), target=(0, 0, 1.5), lens=35)


def test_craft_terms_move_the_camera_as_named():
    for n, e in craft.C.items():
        for f in (e['start'], e['end']):
            if f: c = f(dict(CAM)); assert c['lens'] > 5 and math.dist(c['loc'], c['target']) > .3, n
    low = craft.C['low_angle']['start'](CAM); assert low['loc'][2] < 1.5 and abs(math.dist(low['loc'], low['target']) - 4) < .01
    assert craft.C['high_angle']['start'](CAM)['loc'][2] > 3
    near = craft.C['dolly_in']['end'](CAM); assert -4 < near['loc'][1] < 0
    z = craft.C['dolly_zoom']['end'](CAM); size = lambda c: c['lens'] / math.dist(c['loc'], c['target']); assert abs(size(z) - size(CAM)) < .05   # subject keeps its size
    l = craft.C['thirds_left']['start'](CAM); p, _ = cg.project(dict(l, aspect=9 / 16, focus=4), (0, 0, 1.5)); assert p[0] < .42, p


def test_craft_apply_rules():
    s = craft.apply(dict(shot='MS', cam=CAM, craft=['low_angle', 'dolly_in'])); assert s['move'] == 'push' and 'loc' in s['to']
    assert craft.apply(dict(shot='MS', cam=CAM, craft=['dolly_in'], move='none'))['move'] == 'none'   # the author's value wins
    for bad in (dict(shot='MS', cam=CAM, craft=['dolly_in', 'pan']), dict(shot='MS', craft=['low_angle'])):
        try: craft.apply(bad); raise SystemExit('accepted ' + str(bad))
        except ValueError: pass
    try: craft.get('sparkle shot'); raise SystemExit('unknown term accepted')
    except KeyError: pass
    assert craft.lint([dict(id=str(i), craft=['dolly_zoom'], movement='none', location='a') for i in range(2)])


def test_directed_cut_lands_on_the_word():
    sent = dict(i=0, text='one two three', words=[dict(w=w, t0=i, t1=i + .9) for i, w in enumerate(('one', 'two', 'three'))])
    r = sd.directed(sent, dict(intent='human', subject='a', shots=[dict(shot='MS', event='he walks in'), dict(at='three', shot='CU', event='he stops')]), 0, 3, 'x'); assert abs(r[1]['start'] - 1.93) < .01 and r[0]['spoken'] == 'one two' and r[1]['spoken'] == 'three'
    try: sd.directed(sent, dict(intent='human', shots=[dict(shot='MS', event='x'), dict(at='nine', shot='CU', event='y')]), 0, 3, 'x'); raise SystemExit('missing anchor accepted')
    except ValueError: pass


def test_actions_and_hands():
    for n in 'walk run stop turn look point grab carry push pull open close sit stand fall react speak operate'.split(): assert len(actions.track(n, 0, 1, target=[0, 0, 1])) == 4
    try: actions.pose('grab', 'contact'); raise SystemExit('grab without a target accepted')
    except ValueError: pass
    pos, cam, tg = (1, 2, 0), (1.5, -3, 1.4), (1.3, 1.8, 1.0); H = kit_cast.hand_points(dict(hands={'R': list(tg)}), pos, cam, 1.2)['R']   # back to world: must sit on the camera -> target line
    b = kit_cast.bill_of(pos, cam); w = [pos[0] + math.cos(b) * H[0] * 1.2, pos[1] + math.sin(b) * H[0] * 1.2, H[1] * 1.2]; d = [w[i] - cam[i] for i in range(3)]; q = [tg[i] - cam[i] for i in range(3)]
    k = sum(a * c for a, c in zip(d, q)) / sum(c * c for c in q); assert math.dist(d, [k * c for c in q]) < .005


def test_env_layouts():
    for k in eb.ENVS:
        L = eb.layout(k); b = L['bounds']; x, y = L['stage']; assert b[0] < x < b[1] and b[2] < y < b[3], k; assert set('ABCDEF') == set(L['marks'])
    assert not [x for x in period_db.check_kinds(['hoist', 'bookcase', 'lift_modern'], 2024) if 'UNCL' in x] and period_db.check_kinds(['lift_modern'], 1854)


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); n += 1; print('ok', k)
    print(n, 'passed')
