"""Regression tests for the kit-card pipeline (plain python, no Blender). Run: python3 tests/test_cards.py
Pins: card key = mesh + part (the back-of-head-over-face bug), view-consistent parts per frame, face layering order, every part has a texture,
billboard angle turns the card front (local -Y) toward the camera (the +pi bug that showed the card backs)."""
import os, sys, json, gzip, math, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools')]
from chardump_pack import pack
CAST = os.path.join(HERE, '..', 'film_spec', 'wrong_way_cast')

def chd(f, rows): return 'CHD ' + json.dumps([f, rows])
def mat(z): return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, z, 1]

class Pack(unittest.TestCase):
    def test_same_mesh_two_textures_gives_two_cards(self):
        # the kit reused mesh 'm7' for the back-of-head texture in frame 1 and the front head in frame 2
        tex, cards, frames, bad = pack([chd(1, [['m7', 'head:man:back', mat(0.04)]]), chd(2, [['m7', 'head:man:front', mat(0.038)]])])
        self.assertEqual(len(cards), 2)
        by_pk = {c['pk']: c for c in cards.values()}
        self.assertEqual(set(by_pk['head:man:back']['m']), {'1'}); self.assertEqual(set(by_pk['head:man:front']['m']), {'2'})
    def test_cut_texture_line_is_reported_not_fatal(self):
        tex, cards, frames, bad = pack(['CHT ["head:man:front", 64, 64, "data:image/png;base64,AAA'])
        self.assertEqual(len(bad), 1); self.assertEqual(tex, {})

class Dump(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(gzip.open(os.path.join(CAST, 'cards.json.gz'), 'rt')); cls.idx = json.load(open(os.path.join(CAST, 'index.json')))
    def frame(self, f): return [(c['m'][str(f)][11], c['pk']) for c in self.d['cards'].values() if str(f) in c['m']]
    def test_every_part_has_a_texture(self):
        miss = {c['pk'].replace('#far', '') for c in self.d['cards'].values()} - set(self.d['tex'])
        self.assertFalse(miss, f'parts without texture: {sorted(miss)}')
    def test_parts_match_the_view(self):
        for key, f in self.idx.items():
            view = key.split('|')[3]; pks = [p for _, p in self.frame(f)]
            heads = [p for p in pks if p.startswith('head:')]
            self.assertTrue(heads, key)
            for p in heads: self.assertTrue(p.endswith(':' + view), f'{key}: {p} in a {view} frame')
            if view == 'back': self.assertFalse([p for p in pks if p.startswith(('eyes:', 'mouth'))], f'{key}: face parts on a back view')
    def test_face_layers_over_head_over_body(self):
        for key, f in self.idx.items():
            if key.split('|')[3] != 'front': continue
            z = {}
            for zz, p in self.frame(f): z.setdefault(p.split(':')[0], []).append(zz)
            for part in ('eyes', 'mouth2', 'brows3'):
                if part in z: self.assertGreater(min(z[part]), max(z['head']), f'{key}: {part} not over the head')
            self.assertGreater(min(z['head']), max(z['body']), f'{key}: head not over the body')

class Billboard(unittest.TestCase):
    def bill(self, pos, cam): return math.atan2(cam[0] - pos[0], -(cam[1] - pos[1]))   # same formula as kit_cast.Cast.place
    def test_card_front_faces_camera(self):
        import kit_cast, inspect
        self.assertIn('math.atan2(cam[0] - pos[0], -(cam[1] - pos[1]))', inspect.getsource(kit_cast.Cast.place), 'billboard formula changed: update this test')
        for cam in [(0, -10, 2), (10, 0, 2), (-7, 7, 2), (3, 12, 1), (-12, -1, 5)]:
            pos = (1.0, 2.0, 0.0); b = self.bill(pos, cam)
            front = (math.sin(b), -math.cos(b))   # local -Y after Rz(b)
            to_cam = (cam[0] - pos[0], cam[1] - pos[1]); n = math.hypot(*to_cam)
            self.assertGreater((front[0] * to_cam[0] + front[1] * to_cam[1]) / n, 0.999, cam)

if __name__ == '__main__': unittest.main(verbosity=1)
