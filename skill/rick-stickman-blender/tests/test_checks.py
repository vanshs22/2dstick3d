"""flashing, side flips"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'studio'), os.path.join(H, '..', 'tools')]
import final_check as fc, storyboard as sb
assert fc.flashing([20, 200] * 20) and not fc.flashing([100] * 60) and not fc.flashing([20, 200] + [200] * 60), 'flashing'
shot = lambda i, a, b: dict(id=i, location='lab', camera=dict(loc=[0, -3, 1], tgt=[0, 3, 1]), characters={'a': dict(pos=[a, 2, 0]), 'b': dict(pos=[b, 2, 0])})
assert not sb.flips([shot('1', -1, 1), shot('2', -.5, .5)]) and sb.flips([shot('1', -1, 1), shot('2', 1, -1)]) == [('2', 'a', 'b')], 'sides'
import re, kit_cast as kc
rig = open(os.path.join(H, '..', '..', '..', 'experimental', 'mromi_style', 'kit', 'src', 'engine', 'chars', 'rig.tsx')).read()
acts = set(re.findall(r"'(\w+)'", re.search(r'export type ActName\s*=(.*?);', rig, re.S).group(1)))
assert not acts - kc.KIT_ACTS, f'actions the rig draws but a film cannot name (they turn into talking): {sorted(acts - kc.KIT_ACTS)}'
sys.path.insert(0, os.path.join(H, '..', '..', 'rick-stickman-3d', 'film3d'))
try: import gate, logic, numpy as np
except ImportError: print('skipped gate and logic: no embree here')
else:
    assert gate.sparse(['a'] * 40) and not gate.sparse([str(i) for i in range(12)]) and not gate.sparse(['a'], closeup=True), 'sparse'
    box = {'x_KCP_man_mould_dish': np.array([[0, 0, 0], [.2, .2, .2]], float)}
    assert logic.diving(dict(push_into='mould_dish'), (0, 0, 1), box, set(box)) and not logic.diving(dict(), (0, 0, 1), box, set(box)) and not logic.diving(dict(push_into='mould_dish'), (0, 0, 5), box, set(box)), 'diving'
print('OK')
