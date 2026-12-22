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

if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); n += 1; print('ok', k)
    print(n, 'tests passed')
