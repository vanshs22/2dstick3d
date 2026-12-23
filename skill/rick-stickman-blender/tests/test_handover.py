"""props_held.handover: no jump when picked up or let go, and it stays where it landed (needs BPY)"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import bpy
from mathutils import Matrix
import props_held


class Handover(unittest.TestCase):
    def test_pick_carry_drop(self):
        G = [Matrix.Translation((i * .01, 0, 1.2)) for i in range(31)]
        M = props_held.handover(G, dict(pick=dict(t=.2, pos=[.06, 0, 1.2]), drop=dict(t=.5, pos=[.5, .3, .9], lasts=.3, arc=.3)))
        P = [m.translation for m in M]
        self.assertAlmostEqual(P[0].x, .06, 5)                                      # lies where it was until picked up
        self.assertLess(max((b - a).length for a, b in zip(P, P[1:])), .20)         # hand to flight: its fastest step, well under logic.LEAP
        for i in (25, 30): self.assertLess((P[i] - P[24]).length, 1e-5)            # stays where it landed
        self.assertAlmostEqual(P[30].z, .9, 5)
        self.assertGreater(max(p.z for p in P[15:25]), 1.3)                        # it flew


if __name__ == '__main__': unittest.main()
