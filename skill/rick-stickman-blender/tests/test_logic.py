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


class Grammar(unittest.TestCase):
    def shot(self, eyes, i='s1', aim=(0, 1, 0), **o): return dict(id=i, place='lab', cam=[[*e, *aim, 35, 4] for e in eyes], **o)

    def test_a_wobbling_camera_is_a_fault_a_push_is_not(self):
        push = [(0, 1, 4 - .02 * i) for i in range(30)]; wobble = [(.02 * (i % 10 if i % 20 < 10 else 10 - i % 10), 1, 4) for i in range(40)]
        self.assertEqual(logic.camera_monotonic_check(self.shot(push)), [])
        self.assertEqual(logic.camera_monotonic_check(self.shot(wobble)), ['x'])
        self.assertEqual(logic.camera_monotonic_check(self.shot(wobble, beat_intent='COMEDY_PUNCH')), [])

    def test_each_move_of_a_long_take_is_judged_on_its_own(self):
        there = [(.02 * i, 1, 4) for i in range(30)]; back = there + there[::-1]
        self.assertEqual(logic.camera_monotonic_check(self.shot(back, legs=[[0, 29], [30, 59]])), [])   # right, then on the next move left
        shake = there + [(.58 + .04 * (i % 2), 1, 4) for i in range(30)]
        self.assertEqual(logic.camera_monotonic_check(self.shot(shake, legs=[[0, 29], [30, 59]])), ['x'])   # to and fro inside one move

    def test_tracking_right_then_snapping_back_left_is_a_fault(self):
        right = self.shot([(0, 1, 4), (1, 1, 4)]); left = self.shot([(1, 1, 4), (0, 1, 4)], 's2'); same = self.shot([(1, 1, 4), (1, 1, 4)], 's2'); wide = self.shot([(0, 1, 9)], 's2')
        self.assertIn('back', logic.cut_direction_continuity([right, left])[0][1])
        self.assertIn('barely', logic.cut_direction_continuity([right, same])[0][1])
        self.assertEqual(logic.cut_direction_continuity([right, wide]), [])

    def test_going_round_is_one_direction_going_round_and_back_is_not(self):
        a = np.radians(np.linspace(-20, 20, 30)); arc = [(4 * np.sin(x), 1, 4 * np.cos(x)) for x in a]; back = arc + arc[::-1]
        self.assertEqual(logic.camera_monotonic_check(self.shot(arc, beat_intent='ARC_ORBIT')), [])
        self.assertEqual(logic.camera_monotonic_check(self.shot(back, beat_intent='ARC_ORBIT')), ['angle'])

    def test_another_room_is_never_the_same_angle(self):
        c = dict(eye=(0, 1, 3), aim=(0, 1, 0), lens=35)
        self.assertEqual(logic.same_angle([c, c], ['lab', 'ward']), []); self.assertEqual(logic.same_angle([c, c], ['lab', 'lab']), [(1, 0)])

    def test_past_a_shoulder_is_not_a_repeat(self):
        s = lambda i, **o: dict(id=i, place='lab', a=dict(eye=(0, 1, 3), aim=(0, 1, 0), lens=35), **o)
        self.assertEqual(logic.repeats([s('a'), s('b')]), ({'b': 'a'}, {'b': 'a'}))
        self.assertEqual(logic.repeats([s('a'), s('b', ots='doctor')]), ({}, {}))

    def test_a_hand_at_the_edge(self):
        c = dict(eye=(0, 1, 4), aim=(0, 1, 0), lens=35); inside = np.array([(0, 1, 0)]); edge = np.array([(0, 1, 0), (.79, 1, 0)])
        self.assertEqual(logic.limb_border_margin(c, inside), 0)
        self.assertEqual(logic.limb_border_margin(c, edge), 1)
        self.assertEqual(logic.limb_border_margin(c, np.array([(3.0, 1, 0)])), 0)   # not in the picture at all

    def test_nobody_stands_in_a_bed(self):
        bed = [dict(tag='bed', box=[-1, 1, 4, 5])]; who = {'kid': (0, 0, -4.5)}
        self.assertEqual(logic.in_furniture(who, {}, bed), [('kid', 'bed')])
        self.assertEqual(logic.in_furniture(who, {'kid': 'lying_in_bed'}, bed), [])
        self.assertEqual(logic.in_furniture({'kid': (0, 0, -6)}, {}, bed), [])


class Staging(unittest.TestCase):
    c = dict(eye=(0, 1, 4), aim=(0, 1, 0), lens=35)

    def test_a_bench_that_swallows_the_actor(self):
        man = box(0, 0, 0, .5, 1.6, .02); low = box(0, 0, 1, 2, .2, .1); high = box(0, 0, 1, 2, 1.1, .1)
        self.assertLess(logic.hidden_share(self.c, man, low), .35); self.assertGreater(logic.hidden_share(self.c, man, high), .35)

    def test_a_tiny_prop_and_a_prop_on_the_lens(self):
        self.assertLess(logic.screen_area(self.c, box(0, 1, 0, .1, .1, .1)), .01); self.assertGreater(logic.screen_area(self.c, box(0, .5, 0, .6, .6, .1)), .03)
        self.assertTrue(logic.too_near(self.c, box(0, .9, 2.5, .2, .2, .2))); self.assertFalse(logic.too_near(self.c, box(0, .9, 0, .2, .2, .2)))


class States(unittest.TestCase):
    def test_a_thing_that_grows_still_pairs_point_for_point(self):
        T = np.array([[(0, 0, 0), (.1, 0, 0), (0, .1, 0)]], float); big = T * 4
        self.assertNotEqual(len(logic.sample(T)), len(logic.sample(big)))   # by area alone the counts differ
        self.assertEqual(logic.sample(big, by=T).shape, logic.sample(T).shape)

if __name__ == '__main__': unittest.main()
