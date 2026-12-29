"""the form (references/START_HERE.md): a good one passes, a broken one says which row and what to write; every scene can be made; what the form asks for reaches the shot list."""
import copy, importlib.util, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'studio')); import tale, sequences as sq, camera_path as cp, shot_director as sd


def form(n='ice_pop'): s = importlib.util.spec_from_file_location('f', os.path.join(H, '..', 'film_spec', n, 'form.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return copy.deepcopy(m.TALE)
def faults(T): return ' | '.join(map(str, tale.check(T)[0]))


def test_the_examples_pass():
    for n in ('ice_pop', 'otis', 'dirty_dish'): assert not faults(form(n)), faults(form(n))


def test_a_missing_part_is_named():
    for part in ('question', 'you_see', 'answer', 'echo'): T = form(); T['rows'] = [r for r in T['rows'] if r['part'] != part]; assert part in faults(T), part


def test_flat_energy_and_unknown_names_are_refused():
    T = form(); [r.update(energy=3) for r in T['rows']]; assert faults(T)
    T = form(); T['rows'][1]['scene'] = 'explosion'; assert 'explosion' in faults(T)
    T = form(); T['rows'][1]['behind'] = ['ghost']; assert 'ghost' in faults(T)
    T = form('otis'); T['rows'][1]['behind'] = ['porter']; assert 'behind' in faults(T)   # he stands on a deck, they on the floor


def test_a_picture_without_a_change_is_refused():
    for n in ('ice_pop', 'dirty_dish'): assert form(n)['direct'] is True
    T = form('dirty_dish'); T['places']['lab']['things']['dish']['opts']['mould'] = True; assert 'given away' in faults(T)
    T = form('dirty_dish'); T['places']['lab']['things']['dish']['opts'] = {}; assert 'does not say how it is before' in faults(T)
    T = form('dirty_dish'); T['rows'][3].update(scene='alone', state=None); assert 'nothing in it changes' in faults(T)
    T = form('dirty_dish'); T['rows'][-1].update(do='hold_up', hold='flask', scene='last_look'); assert 'repeats the pose' in faults(T)
    T = form('ice_pop'); T['rows'][0].pop('now'); assert "now='...'" in faults(T)


def test_every_scene_makes_pictures():
    for n in sq.SEQ: b = dict(say='a b c d e f g h', who='x', thing='y', other='z', crowd=dict(ids=['x']), energy=4, shows='x turns', i=0, hit='smash', on='c', hold='flask', then_do='cheer'); S = sq.SEQ[n][2](b); assert S and all(s['size'] and s['event'] for s in S), n


def test_a_change_happens_in_the_picture():
    b = dict(say='a b c d e f g h', who='x', thing='y', energy=4, shows='x turns', i=0, on='c', hold='flask', state=dict(y=dict(q=1)), then_do='cheer', do='lie_down')
    S = sq.SEQ['before_after'][2](b); assert len(S) == 1 and S[0]['turns'] == ('#2', 2.2) and S[0]['state']; assert sq.SEQ['before_after'][2](dict(b, hit='smash'))[0]['turns'][1] < 1   # slow by itself, at once with a hit
    assert sq.SEQ['pull_out'][2](b)[1]['turns'] is False   # what he holds has already left the glass
    ill, well = sq.SEQ['turned'][2](b); assert ill['who']['x']['do'] == 'lie_down' and ill['state'] == dict(y=dict(lies=True)) and well['who']['x']['do'] == 'cheer' and well['state'] == dict(y=dict(lies=False)) and 'at' not in well['who']['x']


def test_the_camera_stays_with_what_is_left_behind():
    K = [dict(t=0, loc=[0, -4, 1.5], tgt=[0, 0, 1.2], lens=28, focus=4), dict(t=2, loc=[.5, -1.5, 1.4], tgt=[.3, 0, 1], lens=40, focus=1.5, go=False)]; R = cp.table(K, 4); assert R[0][8] == 1 and R[60][8] == 0 == R[-1][8] and all(a[8] >= b[8] for a, b in zip(R, R[1:]))


def test_a_lick_brings_the_thing_to_the_mouth():
    import actions; P = [actions.pose('lick', p, prop='ice_pop') for p in actions.PH]; up = [p['hands']['R']['local'][1] for p in P]
    assert up[0] < up[1] < up[2] and P[2]['held']['deg'] < P[0]['held']['deg'] and P[2]['held']['kind'] == 'ice_pop'


def test_who_lies_down_lies_on_the_bed():
    import types, numpy as np, auto_direct as ad, actions; box = np.array([[1., 2., 0.], [2.75, 3., 1.]]); P = types.SimpleNamespace(np=np, z=0., at={}, m=dict(stage=(0, 0)), cells=lambda wide=1: (np.zeros((1, 2)), np.zeros(1)), box=lambda n: box)
    for tall in (.68, 1.0):
        x, y, z = ad.stand(P, 'kid', dict(do='lie_down', at='bed', tall=tall), [], {}); roll = np.radians(actions.pose('lie_down', 'contact', target=[0, 0, 0])['roll']); h = ad.K * tall / 1.2; head = x + 1.27 * h * np.sin(roll)
        assert abs(head - 1.33) < .02 and x < 2.6 and y == 2.5 and .56 < z < .9   # head on the pillow, feet before the end


def test_the_camera_never_jumps():
    K = [dict(t=0, loc=[0, -4, 1.5], tgt=[0, 0, 1.2], lens=28, focus=4), dict(t=2, loc=[.5, -1.5, 1.4], tgt=[.3, 0, 1], lens=40, focus=1.5)]; R = cp.table(K, 4, True, 5); import math; assert max(math.dist(a[:3], b[:3]) for a, b in zip(R, R[1:])) < .16


def test_the_camera_never_freezes():
    import math; K = [dict(t=0, loc=[0, -4, 1.5], tgt=[0, 0, 1.2], lens=28, focus=4), dict(t=2, loc=[.5, -1.5, 1.4], tgt=[.3, 0, 1], lens=40, focus=1.5)]
    for e in (1, 5): R = cp.table(K, 6, False, e); assert min(math.dist(a[:3], b[:3]) / math.dist(a[:3], a[3:6]) for a, b in zip(R, R[30:])) > .03, e


def test_the_head_goes_softly_with_the_words():
    import motion; s = dict(id='a', start=0, duration=1.5, speaker='x', talk=[[.2, .3], [.5, 1.0]]); W = [q['talkW'] for q in motion.track(s, 'x', dict(act='present', pos=[0, 0, 0], face=[1, 0]), 1.2, None)[0]]
    assert max(W) > .9 and W[-1] == 0 and max(abs(a - b) for a, b in zip(W, W[1:])) < .15


def test_a_reason_ends_on_a_face_and_a_dark_factory_is_dark():
    S = sq.SEQ['how_it_works'][2](dict(say='a b c d e f g h', who='x', thing='y', parts=['p'], energy=3, shows='s', i=0)); assert S[0]['path'][-1]['focus'] == 'x'
    P = tale.movie(form('otis'))['PLACES']; assert P['warehouse']['opts']['night'] and 'night' not in P['hall'].get('opts', {})


def test_one_arm_per_shot():   # the thing is on his other side in the picture: the hand must not change arms on its way to it
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import kit_cast as kc
    for x in (-.4, .4):
        d = dict(act='idle', expr='happy', action='point', phase='main', hands={'R': [x, -.05, .7]}, grip='point', pos=[0, 0, 0], face=[x * .6, -1]); kc.CAST.setdefault('zz', dict(who='kid', cast='zz'))
        E, _, T = kc.motion_list([dict(id='shot_001', start=0, duration=2.0, camera=dict(loc=[0, -3, 1]), characters={'zz': d})]); arms = {tuple(sorted(H)) for H in T['shot_001']['zz']['H'] if H}
        assert len(arms) == 1 and len(next(iter(arms))) == 1, arms


def test_a_leaning_body_keeps_its_hand_on_the_thing():
    import math, kit_cast as kc
    for roll in (-12, 0, 12):
        for x in (-.4, .4): dr = 1 if x > 0 else -1; d = dict(hands={'R': [x, 0, .7]}, roll=roll); (px, pz, _), = kc.hand_points(d, [0, 0, 0], [0, -3, 1], 1.0, dr).values(); t = math.radians(roll) * dr; got = (px * math.cos(t) + pz * math.sin(t), -px * math.sin(t) + pz * math.cos(t)); assert math.dist(got, (x, .7)) < .001, (roll, x, got)   # tipped as Cast.place and export_shots tip it


def test_every_row_has_one_tag_and_a_place_in_the_storyboard():
    import auto_direct
    T = auto_direct.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'film_spec', 'ice_pop', 'form.py')).TALE; B = tale.storyboard(T, tale.movie(T))
    assert len(B) == len(T['rows']) and all(r['tag'] in tale.CAMERA and r['camera_planned'] for r in B) and all(a['t1'] <= b['t0'] + .01 for a, b in zip(B, B[1:])) and '<table>' in tale.sheet(B)


def test_the_tag_chooses_the_camera_unless_the_row_says_why():
    r = dict(part='answer', scene='show_off'); shot = dict(size='CU'); tale.aim(r, shot); assert shot['size'] == 'MWS' and shot['move'] == 'pull'
    shot = dict(size='CU'); tale.aim(dict(r, camera_why='his face is the answer'), shot); assert shot == dict(size='CU')


def test_hooks_are_checked_when_asked_for():
    good = dict(say='A dish grew mould.', shows='a dish of mould on a bench', screen='this dish', thing='dish')
    T = dict(rows=[dict(say=good['say'])], hooks=[dict(good, kind=k) for k in ('question', 'stakes', 'number', 'stakes', 'number', 'question')])
    assert not tale.hooks(T) and not tale.hooks(dict(rows=[], hooks=None))
    bad = tale.hooks(dict(T, hooks=[dict(good, kind='x', shows='a man', screen='wow', say='Hello, look.')]))
    assert len(bad) >= 4, bad


if __name__ == '__main__':
    F = [v for k, v in list(globals().items()) if k.startswith('test_')]
    for f in F: f(); print('ok', f.__name__)
    print(len(F), 'tests passed')
