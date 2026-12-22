"""film3d: the parts that need no browser and no Blender. python3 tests/test_film3d.py"""
import json, os, subprocess, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); SB = os.path.dirname(H); F = os.path.join(SB, '..', 'rick-stickman-3d', 'film3d'); sys.path.insert(0, os.path.join(SB, 'studio'))


class T(unittest.TestCase):
    def test_files_named_by_the_skills_exist(self):
        for k, fs in json.load(open(os.path.join(SB, 'skills', 'index.json'))).items():
            for f in fs: self.assertTrue(os.path.exists(os.path.join(SB, f)), f'{k}: {f}')
            s = open(os.path.join(SB, 'skills', k, 'SKILL.md')).read(); t = s.split('## Test')[1]
            for w in t.split():
                if w.endswith('.py'): self.assertTrue(os.path.exists(os.path.join(SB, w)), f'{k} test: {w}')

    def test_scripts_parse(self):
        subprocess.check_call(['bash', '-n', os.path.join(F, 'film.sh')])
        for f in ('film.js', 'render.mjs'): subprocess.run(['node', '--input-type=module', '--check'], input=open(os.path.join(F, f)).read(), text=True, check=True)

    def test_years_are_spoken(self):
        from final_check import spoken
        self.assertEqual(spoken('In 1854, 1900 and 1905'), 'In eighteen fifty four, nineteen hundred and nineteen oh five'); self.assertEqual(spoken('12 of 300 in 2024'), '12 of 300 in 2024')

    def test_glass_is_not_panel(self):
        import re; g = re.search(r"GLASS, LEAF = re\.compile\(r?'([^']+)'", open(os.path.join(F, 'gate.py')).read()); self.assertTrue(g); r = re.compile(g[1], re.I)
        self.assertTrue(r.search('pane')); self.assertFalse(r.search('panel'))


    def test_shaking_is_seen_and_breathing_is_not(self):
        import importlib.util, numpy as np; q = importlib.util.spec_from_file_location('shake', os.path.join(F, 'shake.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); t = np.arange(60); r = np.random.default_rng(1); at = lambda y: np.stack([np.zeros(60), y], 1)
        self.assertGreaterEqual(m.turns(at(r.uniform(-4, 4, 60))), m.TURNS); self.assertLess(m.turns(at(9 * np.sin(t * 2 * np.pi / 99))), 2); self.assertLess(m.turns(at(60 * np.sin(t * .4))), m.TURNS)   # a tremble, a breath, a cheer


unittest.main()
