"""python3 tests/test_studio.py  (pure python, no bpy)"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools')); sys.path.insert(0, os.path.join(H, '..', 'studio'))
import camera_grammar as cg, period_db, router, direction, image_qa
from PIL import Image

def test_fit_in_bounds_keeps_camera_inside():
    pts = [(-2, 20, 0), (2, 30, 2)]; c = cg.place('WS', pts, az=0, el=3, aspect=9 / 16, purpose='t'); b = (-7, 7, 0.9, 43, 0.25, 6.4)
    c2, _ = cg.fit_in_bounds(c, pts, b); assert cg._inb(b, tuple(c2['loc'])), c2['loc']; assert c2['lens'] >= 14

def test_place_az_convention():
    c = cg.place('MS', [(0, 0, 0), (0, 0, 1.7)], az=0, el=2, aspect=9 / 16, purpose='t'); assert c['loc'][1] < 0   # az 0: camera at -Y

def test_era_gate():
    assert period_db.ERA_KINDS['model_t_car'][0] >= 1905 and period_db.ERA_KINDS['model_t_car'][0] <= 1910
    assert period_db.ERA_KINDS['modern_sedan'][0] > 1950

def test_router_tools_exist():
    assert not router.verify(), router.verify()

def test_image_qa_flags_flat_frame(tmp=os.environ.get('TMPDIR', '/tmp')):
    p = os.path.join(tmp, 'flat_test.png'); Image.new('RGB', (180, 320), (128, 128, 128)).save(p)
    r = image_qa.check_image(p, 'exterior'); assert not r['passed'] and any(c in ('haze', 'empty_space') for _, c, _ in r['flags'])

def test_direction_lint_time_claim():
    row = dict(i=0, text='It took 12 hours.', shots=['s1'], comparison=False, required_objects=['x'], required_characters=[], narrative_purpose='a', main_subject='b', visual_event='c', environment='d', camera_framing='e', camera_movement='f', duration_s=3, sound_event='g', transition='cut')
    p = direction.lint(dict(sentences=[row])); assert any('time claim' in q for q in p), p
    row['comparison'] = True; assert not any('time claim' in q for q in direction.lint(dict(sentences=[row])))


def test_a_year_gets_the_time_it_takes_to_say():
    import story_intel as si
    w = lambda t: (lambda q: q['t1'] - q['t0'])(si.timing([t])[0][0]['words'][1])
    assert si.spoken('In 1854, 1900 and 1905') == 'In eighteen fifty four, nineteen hundred and nineteen oh five'; assert w('In 1854') > 2 * w('In rope')

def test_a_picture_may_run_on_and_the_film_keeps_a_calm_rhythm():
    import story_intel as si, shot_director as sd
    L = ['He stood on the roof.', 'Then the rope broke.', 'Nobody moved.']; st = dict(narration=si.timing(L, wpm=150)[0], duration_s=si.timing(L, wpm=150)[1])
    for n in st['narration']: n['delivery'] = ''
    sh = lambda **k: dict(dict(shot='WS', event='a man stands on a roof', people={'a': {}}), **k); B = [dict(s=0, intent='human', shots=[sh()]), dict(s=1, intent='human', loc='yard', shots=[sh(at='broke')]), dict(s=2, hold=True)]
    q = sd.plan(st, B, loc_default='roof'); assert len(q) == 2 and q[0]['spoken'].endswith('Then the rope') and abs(q[0]['duration'] - q[1]['start']) < .01 and abs(q[1]['start'] + q[1]['duration'] - st['duration_s']) < .01 and q[1]['holds'] == [2] and q[1]['transition'] == 'dissolve', q
    many = [dict(id=f's{i}', start=i, duration=1, people={}) for i in range(10)]; r = ' '.join(sd.rhythm(many, dict(narration=[dict(t0=0, text='But why?')]))); assert 'at most 4' in r and 'without a person' in r and 'nothing turns' in r, r

def test_nobody_is_filmed_from_above():
    import film_spec as fs
    s = lambda z, **k: dict(id='x', characters={'a': dict(pos=[0, 0, 0])}, camera=dict(loc=[0, -5, z]), **k); assert not fs.from_above([s(2.5)]) and fs.from_above([s(6)]) and fs.from_above([s(1.5, camera_end=dict(loc=[0, -3, 5]))])

def test_the_take_sets_the_time():
    import story_intel as si
    q, T = si.timing(['He cut it.', 'It held.'], pause_stop=.2, lead=.1, tail=.5, takes={'He cut it.': dict(sec=2.0, words=[[0, .4], [.5, 1], [1.2, 2]])}); assert q[0]['words'][1]['t0'] == .6 and abs(q[1]['t0'] - 2.3) < 1e-6, q

if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); n += 1; print('ok', k)
    print(n, 'tests passed')
