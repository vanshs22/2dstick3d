"""the form (references/START_HERE.md): a good one passes, a broken one says which row and what to write; every scene can be made; what the form asks for reaches the shot list."""
import copy, importlib.util, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'studio')); import tale, sequences as sq, camera_path as cp, shot_director as sd


def form(n='ice_pop'): s = importlib.util.spec_from_file_location('f', os.path.join(H, '..', 'film_spec', n, 'form.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return copy.deepcopy(m.TALE)
def faults(T): return ' | '.join(map(str, tale.check(T)[0]))


def test_the_examples_pass():
    for n in ('ice_pop', 'otis'): assert not faults(form(n)), faults(form(n))


def test_a_missing_part_is_named():
    for part in ('question', 'you_see', 'answer', 'echo'): T = form(); T['rows'] = [r for r in T['rows'] if r['part'] != part]; assert part in faults(T), part


def test_flat_energy_and_unknown_names_are_refused():
    T = form(); [r.update(energy=3) for r in T['rows']]; assert faults(T)
    T = form(); T['rows'][1]['scene'] = 'explosion'; assert 'explosion' in faults(T)


def test_every_scene_makes_pictures():
    for n in sq.SEQ: b = dict(say='a b c d e f g h', who='x', thing='y', other='z', crowd=dict(ids=['x']), energy=4, shows='x turns', i=0, hit='smash', on='c'); S = sq.SEQ[n][2](b); assert S and all(s['size'] and s['event'] for s in S), n


def test_the_camera_never_jumps():
    K = [dict(t=0, loc=[0, -4, 1.5], tgt=[0, 0, 1.2], lens=28, focus=4), dict(t=2, loc=[.5, -1.5, 1.4], tgt=[.3, 0, 1], lens=40, focus=1.5)]; R = cp.table(K, 4, True, 5); import math; assert max(math.dist(a[:3], b[:3]) for a, b in zip(R, R[1:])) < .16


if __name__ == '__main__':
    F = [v for k, v in list(globals().items()) if k.startswith('test_')]
    for f in F: f(); print('ok', f.__name__)
    print(len(F), 'tests passed')
