"""flashing, side flips"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'studio')]
import final_check as fc, storyboard as sb
assert fc.flashing([20, 200] * 20) and not fc.flashing([100] * 60) and not fc.flashing([20, 200] + [200] * 60), 'flashing'
shot = lambda i, a, b: dict(id=i, location='lab', camera=dict(loc=[0, -3, 1], tgt=[0, 3, 1]), characters={'a': dict(pos=[a, 2, 0]), 'b': dict(pos=[b, 2, 0])})
assert not sb.flips([shot('1', -1, 1), shot('2', -.5, .5)]) and sb.flips([shot('1', -1, 1), shot('2', 1, -1)]) == [('2', 'a', 'b')], 'sides'
print('OK')
