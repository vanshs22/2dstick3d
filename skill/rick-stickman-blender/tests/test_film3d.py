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

    def test_what_falls_lands_on_the_hit(self):
        from shot_director import timed
        m = timed(dict(clock='s', moves=[[0, {'p': 3}], [1.2, {}, .5, 'in']]), {}, {}, 10, 12)['moves']; self.assertAlmostEqual((m[1][0] + m[1][2]) * 2, 1.2, 2)
        m = timed(dict(clock='s', moves=[[0, {}], [1.2, {}, .5, 'both']]), {}, {}, 10, 12)['moves']; self.assertAlmostEqual(m[1][0] * 2, 1.2, 2)

    def test_calm_rows_are_quieter(self):
        import numpy as np; from sound_mix import swell, SR
        g = 20 * np.log10(swell([dict(start=0, energy=1), dict(start=3, energy=5)], 6 * SR)); self.assertAlmostEqual(g[SR] - g[5 * SR], -3.2, 1); self.assertLess(np.abs(np.diff(g)).max(), .01)

    def test_the_critic_names_its_variables_before_use(self):
        """a strong row without an effect once stopped the critic of a whole film"""
        s = open(os.path.join(SB, 'studio', 'critic.py')).read(); self.assertLess(s.index('acts = '), s.index('search(acts)'))

    def test_the_camera_never_crawls(self):
        """a calm row too: the frame must grow by at least 7 % a second, or the picture looks still"""
        import camera_path as cp, math
        for e in (1, 5): R = cp.table([dict(t=0, loc=[0, -4, 1.5], tgt=[0, 0, 1.2], lens=28, focus=4)], 3, energy=e); d = [math.dist(r[:3], r[3:6]) for r in R]; self.assertGreater((d[0] - d[-1]) / 3 / 4, .07)

    def test_a_dissolve_never_stands_still(self):
        """two moving clips joined by a dissolve: no picture twice, no frame lost"""
        import final_check as fc, subprocess, tempfile, json
        with tempfile.TemporaryDirectory() as d:
            run = lambda *a: subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], check=True); run('-f', 'lavfi', '-i', 'testsrc2=s=270x480:r=30:d=2', '-pix_fmt', 'yuv420p', d + '/in.mp4'); run('-f', 'lavfi', '-i', 'anullsrc=r=48000', '-t', '2', d + '/mix.wav'); fc.words([dict(t0=0, t1=1, text='a', words=[dict(w='a', t0=0, t1=1)])], d)
            v = fc.animatic([dict(id='a', start=0, duration=1, transition='cut'), dict(id='b', start=1, duration=1, transition='dissolve')], d, d, 2, d + '/in.mp4'); self.assertEqual(fc.standing(v), [])
            v3 = fc.animatic([dict(id='a', start=0, duration=.7, transition='cut'), dict(id='b', start=.7, duration=20 / 30, transition='dissolve'), dict(id='c', start=.7 + 20 / 30, duration=19 / 30, transition='cut')], d, d, 2, d + '/in.mp4'); self.assertEqual(fc.standing(v3), [])   # a cut whose length in seconds rounds up
            self.assertEqual(int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-select_streams', 'v', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout), 60)

    def test_no_film_grain(self):
        """the reference films have none, and noise that changes every frame hides small movement"""
        s = open(os.path.join(SB, '..', 'rick-stickman-3d', 'film3d', 'film.js')).read(); self.assertNotIn('FragCoord.xy + seed', s)

    def test_tone_curve(self):
        """flat and bright films both get the shadows and highlights of the reference films, and tones never cross"""
        import re; from final_check import curve
        for p5, mean, p95 in ((34, 100, 166), (48, 142, 216), (15, 60, 120), (20, 105, 203)):
            P = [tuple(float(v) * 255 for v in p.split('/')) for p in re.search("all='(.*?)'", curve(p5, mean, p95)).group(1).split()]
            self.assertEqual(P, sorted(P)); self.assertTrue(all(a[1] < b[1] for a, b in zip(P, P[1:]))); self.assertLess(max(abs(x - y) for x, y in P), 36.5)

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
