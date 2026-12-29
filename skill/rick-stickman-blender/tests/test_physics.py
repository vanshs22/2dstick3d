"""Jolt through film3d/physics.mjs: a box falls, lands and rests; the same spec gives the same rows; nothing moves before it lets go"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import physics
spec = dict(frames=60, statics=[dict(at=[1, 0, .5], half=[.2, .2, .02])], bodies=[dict(at=[0, 0, 1.0], half=[.03, .02, .015]), dict(at=[1, 0, 1.0], half=[.03, .02, .015]), dict(at=[0, 1, 1.0], half=[.03, .02, .015], start=1.0, vel=[1, 0, 0])])
a, b = physics.simulate(spec), physics.simulate(spec)
assert a == b, 'not the same twice'
assert abs(a[0][-1][2] - .015) < .01 and abs(a[0][-1][2] - a[0][-6][2]) < .002, f'it should lie on the floor: {a[0][-1]}'
assert abs(a[1][-1][2] - .535) < .02, f'it should lie on the shelf: {a[1][-1]}'
assert all(r[:3] == [0, 1, 1.0] for r in a[2][:30]) and a[2][-1][0] > .1, 'it holds still until it lets go'
b = physics.bodies([(0, 0, 1), (1, 0, 1)], [(.1,) * 3] * 2, [(0, 0, 0, 1)] * 2, dict(out=1.0), .5)
assert b[0]['vel'][0] < 0 < b[1]['vel'][0] and b[0]['start'] == .5, 'thrown away from the middle'
print('OK')
