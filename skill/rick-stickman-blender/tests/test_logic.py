"""film3d/logic.py: each rule is broken on purpose (needs GEO: numpy + scipy)"""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'rick-stickman-3d', 'film3d'))
import logic


def box(x, y, z, w=.2, h=.1, d=.2):
    """a box standing with its bottom at y: surface points"""
    c = np.array([(x + i * w / 2, y + j * h, z + k * d / 2) for i in (-1, 1) for j in (0, 1) for k in (-1, 1)])
    F = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return logic.thin(logic.sample(c[np.array(F)]))


TABLE = {'table': box(0, 0, 0, 2, .9, 1)}


class Rest(unittest.TestCase):
    def test_on_the_table_and_stacked(self): self.assertEqual(logic.supported({'a': box(0, .9, 0), 'b': box(0, 1.0, 0)}, TABLE), [])
    def test_hovering_dish(self): self.assertEqual(logic.supported({'a': box(0, .9, 0), 'b': box(0, 1.07, 0)}, TABLE), ['b'])
    def test_two_things_holding_each_other_up_in_the_air(self): self.assertEqual(logic.supported({'a': box(0, 1.5, 0), 'b': box(0, 1.6, 0)}, TABLE), ['a', 'b'])
    def test_held_or_falling_may_be_in_the_air(self): self.assertEqual(logic.supported({'a': box(0, 1.5, 0), 'b': box(.8, 1.5, 0)}, TABLE, held={'a'}, falling={'b'}), [])


    def test_top_of_a_throw_is_flight_hovering_is_not(self):
        self.assertTrue(logic.airborne((0, 1.5, 0), (.05, 1.5, 0)))
        self.assertFalse(logic.airborne((0, 1.5, 0), (0, 1.52, 0)))


class Framing(unittest.TestCase):
    cam = dict(eye=(0, 1, 4), aim=(0, 1, 0), lens=35)

    def test_a_head_that_fills_the_frame_or_sits_under_the_words(self):
        head = lambda y, h: np.array([(-.1, y, 0), (.1, y + h, 0)])
        self.assertEqual(logic.framing_faults(self.cam, head(1.0, .4)), [])
        self.assertIn('high', logic.framing_faults(self.cam, head(.5, 1.2))[0])
        self.assertIn('words', logic.framing_faults(self.cam, head(-.3, .4))[0])
        self.assertFalse(any("high" in w for w in logic.framing_faults(self.cam, head(.5, 1.2), closeup=True)))

    def test_no_dinner_plate_in_a_1928_lab(self):
        self.assertTrue(logic.ERA['1928'].match('plate12'))
        self.assertFalse(logic.ERA['1928'].match('tower3'))


class Grammar(unittest.TestCase):
    c = staticmethod(lambda eye, aim=(0, 1, 0), lens=35: dict(eye=eye, aim=aim, lens=lens))

    def test_same_set_up_twice_in_a_room(self):
        a, b, far = self.c((-1, 1, 5)), self.c((1, 1, 5)), self.c((4, 1, 3))
        self.assertEqual(logic.duplicate_setups([a, b], ['lab', 'lab']), [(1, 0)])
        self.assertEqual(logic.duplicate_setups([a, b], ['lab', 'ward']), [])
        self.assertEqual(logic.duplicate_setups([a, far], ['lab', 'lab']), [])

    def test_crossing_the_line(self):
        self.assertEqual(logic.crossed_line([self.c((0, 1, 5)), self.c((0, 1, -5))], ['lab', 'lab']), [1])
        self.assertEqual(logic.crossed_line([self.c((0, 1, 5)), self.c((3, 1, 4))], ['lab', 'lab']), [])

    def test_depth_needs_a_front_and_a_back(self):
        c = self.c((0, 1, 4))
        self.assertEqual(logic.flat_staging(c, np.array([(0, 1, 0.)])), ['foreground', 'background'])
        self.assertEqual(logic.flat_staging(c, np.array([(0, 1, 2.), (0, 1, -3.)])), [])


class Angle(unittest.TestCase):
    def test_same_side_same_size_is_refused(self):
        c = lambda eye, lens: dict(eye=eye, aim=(0, 1, 0), lens=lens)
        self.assertEqual(logic.same_angle([c((0, 1, 3), 35), c((3, 1, 0), 35), c((0, 1, 3.2), 36)]), [(2, 0)])
        self.assertEqual(logic.same_angle([c((0, 1, 3), 35), c((0, 1, 3), 70)]), [])


class Clash(unittest.TestCase):
    def test_walking_through_a_door(self):
        door = {'leaf': box(0, 0, 0, .05, 2.1, 1)}
        self.assertEqual([c[:2] for c in logic.clashes({'man': (0, 0, 0, 1.2)}, door)], [('man', 'leaf')])
        self.assertEqual(logic.clashes({'man': (.4, 0, 0, 1.2)}, door), [])


if __name__ == '__main__': unittest.main()
