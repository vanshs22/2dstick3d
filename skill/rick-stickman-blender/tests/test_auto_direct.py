"""auto_direct on the laboratory: needs BPY (probes) and a python with embreex; run by run_all.sh when both are there."""
import copy, json, math, os, sys, tempfile, unittest
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path[:0] = [os.path.join(R, 'studio'), os.path.join(R, 'tools')]
import auto_direct as ad
SRC = open(os.path.join(R, 'film_spec', 'mould_1928', 'story.py')).read()


def run(beats=None, things=None):
    d = tempfile.mkdtemp(); p = os.path.join(d, 'story.py'); s = SRC + f'\nOUT = {d!r}\n' + (f'PLACES["lab"]["things"] = {things!r}\n' if things else '') + (f'BEATS = {beats!r}\n' if beats else ''); open(p, 'w').write(s); ad.direct(p); return json.load(open(os.path.join(d, 'directed.json')))
B = lambda **k: [dict(s=0, place='lab', shots=[dict(dict(size='MS', event='he stands in the room', understand='x'), **k)])]


class T(unittest.TestCase):
    def test_story(self):
        J = run(); S = [s for s in J['shots']]; lab = ad.eb.layout('laboratory'); self.assertEqual(len(S), 7)   # seven lines: one has two pictures, one runs on under the picture before
        for s in S:
            self.assertGreater(s['score'], .3, s['note']); x, y, z = s['cam']['loc']; b = lab['bounds']; self.assertTrue(b[0] <= x <= b[1] and b[2] <= y <= b[3] and z > lab['z'])
            for p in s['people'].values(): self.assertLess(abs(p['pos'][2] - lab['z']), .15)   # feet on the floor
    def test_no_overhang(self):
        with self.assertRaisesRegex(SystemExit, 'does not fit'): run(B(who=dict(fleming='idle')), dict(dish=dict(kind='sofa', on='bench_lab')))
    def test_errors_say_why(self):
        with self.assertRaisesRegex(SystemExit, "nothing is called 'piano'"): run(B(size='CU', focus='piano'))
        with self.assertRaisesRegex(SystemExit, 'not in ROLES'): run(B(who=dict(nobody='idle')))
        with self.assertRaisesRegex(SystemExit, "cannot 'fly'"): run(B(who=dict(fleming='fly')))
        with self.assertRaisesRegex(SystemExit, "says 'points'"): run(B(who=dict(fleming='idle'), event='he points at the dish'))

    def test_verbs(self):
        from shot_director import has_action as h
        for e in ('a boy stirs a drink', 'his face lights up', 'he lifts the lid'): self.assertTrue(h(e), e)
        for e in ('two glasses on a table', 'the empty laboratory at night'): self.assertFalse(h(e), e)
        with self.assertRaisesRegex(SystemExit, 'has no verb'): run(B(who=dict(fleming='idle'), event='the laboratory at night'))
    def test_looks(self):
        import costume
        for y in (1720, 1850, 1905, 1930, 1965, 2020):
            C, _ = costume.cast_for(y, {w: dict(who=w) for w in ('man', 'woman', 'boy', 'girl')})
            for w in C: b = C[w]['cast']['body']; self.assertGreaterEqual(b['skin'], .2); self.assertIn(b['hair'], costume.HAIR[w])
            for w in ('boy', 'girl'): self.assertIn('child', C[w]['cast']['outfit'])
    def test_bake_folded_edge(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'rick-stickman-3d', 'film3d')); import bake, numpy as np
        q = dict(P=np.array([[0, 0, 0], [9., 0, 0], [0, 9., 0]]), N=np.array([[0, 0, 1.], [0, 0, -1.], [0, 0, 1.]]), U=np.zeros((3, 2)), F=np.array([[0, 1, 2]])); bake.refine(q, [np.zeros(3)])
        self.assertGreater(len(q['P']), 3); self.assertTrue(np.allclose(np.linalg.norm(q['N'], axis=1), 1))
    def test_rope_inside_head_box(self):
        import types, numpy as np
        from embreex import rtcore_scene; bar = np.array([[[-.02, -.1, 0], [.02, -.1, 0], [0, -.1, 9]]], 'f4'); box = np.array([[[-2, -.2, -2], [2, -.2, -2], [0, -.2, 9]]], 'f4')
        P = types.SimpleNamespace(np=np); P.scene = lambda T: ad.Place.scene(P, T); P.hit = lambda sc, o, d: ad.Place.hit(P, sc, o, d)
        E = ad.Eye.__new__(ad.Eye); E.np, E.P, E.T, E.I, E.L = np, P, np.concatenate([bar, box]), np.array([0, 1]), np.zeros(2, bool)
        self.assertEqual(E.seen(np.array([0, -5., 1.]), np.array([[0, 0, 1.]]), [1]), 0.0); self.assertEqual(E.seen(np.array([1., -5., 1.]), np.array([[1., 0, 1.]]), [1]), 1.0)
    def test_head_clear_of_rope(self):
        import types, numpy as np
        from embreex import rtcore_scene; rope = np.array([[[-.02, 0, 0], [.02, 0, 0], [0, .02, 9]]], 'f4')
        P = types.SimpleNamespace(np=np); sc = ad.Place.scene(P, rope); P.full = lambda: sc; P.hit = lambda sc, o, d: ad.Place.hit(P, sc, o, d)
        near, far = ad.Place.headroom(P, np.array([[0, -.2], [0, -2.0]]), 0.0); self.assertLess(near, .25); self.assertEqual(far, .5)
    def test_nobody_walks_through_a_wall(self):
        import types, numpy as np
        from embreex import rtcore_scene; wall = lambda x: np.array([[[x, -30, -9], [x, 30, -9], [x, 0, 40]]], 'f4')
        P = types.SimpleNamespace(np=np, z=0.0); sc = ad.Place.scene(P, np.concatenate([wall(-2.2), wall(6.0)])); P.full = lambda: sc; P.hit = lambda sc, o, d: ad.Place.hit(P, sc, o, d)
        for side in (-1, 1): m, e = ad.Place.way(P, [-1, 0, 0], side); w = np.hypot(*(e - m)); s = 2 * np.array(m) - e; self.assertGreater(min(e[0], s[0]), -2.21); self.assertGreater(w, 1.9)
    def test_hands_reach(self):   # what somebody touches is within his arm, whichever side of it the camera likes best
        for do in ('push', 'operate'):
            p = run(B(size='MWS', event='he works at the dish', who=dict(fleming=dict(do=do, at='dish')), path=[dict(at=2, size='CU', focus='dish')]), dict(dish=dict(kind='petri_dish', on='bench_lab')))['shots'][0]['people']['fleming']
            self.assertLess(math.dist(p['hands']['R'], [p['pos'][0], p['pos'][1], p['pos'][2] + .77 * ad.K]), .56 * ad.K, do)
    def test_handle(self):   # a thing with a stick is held by the stick, one hand under the other
        p = run(B(size='MWS', event='he pulls at the stick', who=dict(fleming=dict(do='pull', at='drink'))), dict(drink=dict(kind='soda_glass', on='bench_lab')))['shots'][0]['people']['fleming']; h = p['hands']
        self.assertEqual(h['R'][:2], h['L'][:2]); self.assertAlmostEqual(h['R'][2] - h['L'][2], .07, 2); self.assertNotIn('misses', p)
    def test_sit(self):
        p = run(B(who=dict(fleming=dict(do='sit', at='WoodenChair', expr='happy')), size='MWS', event='he sits on the chair'))['shots'][0]['people']['fleming']; self.assertEqual(p['act'], 'sit_chair')


if __name__ == '__main__': unittest.main()
