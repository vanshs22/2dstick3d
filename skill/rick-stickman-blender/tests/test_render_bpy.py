"""Blender regression tests (needs bpy). Run: <python with bpy> tests/test_render_bpy.py [out_dir]
Pins: DOF focus from the evaluated camera (parented and animated cameras, animated targets), invalid focus raises,
the kit head card stays white under every scene theme (lighting must not turn the white head brown or orange)."""
import os, sys, math, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools'), os.path.join(HERE, '..', 'scenes')]
import bpy
from mathutils import Vector
import sbl, world_v2 as wv, kit_cast as kc
GRASS = 'tp_grass'
OUT = os.environ.get('RS_TEST_OUT', '/tmp/rs_tests'); os.makedirs(OUT, exist_ok=True)   # not argv: unittest test names land there

def new_cam(name='cam'):
    cd = bpy.data.cameras.new(name); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.9; o = bpy.data.objects.new(name, cd); sbl.link(o); return o

class DOF(unittest.TestCase):
    def setUp(self): sbl.reset(fps=30, frames=10, res=(64, 64))
    def test_parented_camera(self):
        rig = bpy.data.objects.new('rig', None); sbl.link(rig); cam = new_cam(); cam.parent = rig
        cam.location = (0, -10, 2); rig.location = (100, 0, 0)   # world camera = (100, -10, 2); cam.location alone is the local offset
        d = wv.depth(cam, (100, 0, 0), 4); self.assertAlmostEqual(d, math.hypot(10, 2), places=3)
    def test_animated_camera_and_target(self):
        sc = bpy.context.scene; cam = new_cam(); tgt = bpy.data.objects.new('tgt', None); sbl.link(tgt)
        for f, cx, tx in ((1, 0, 0), (10, 30, 50)):
            cam.location = (cx, -20, 2); cam.keyframe_insert('location', frame=f); tgt.location = (tx, 0, 1); tgt.keyframe_insert('location', frame=f)
        for f in (1, 10):
            sc.frame_set(f); d = wv.depth(cam, tgt, 2.8)
            want = (Vector(tgt.matrix_world.translation) - Vector(cam.matrix_world.translation)).length
            self.assertAlmostEqual(d, want, places=3); self.assertAlmostEqual(cam.data.dof.focus_distance, want, places=3)
    def test_zero_focus_raises(self):
        cam = new_cam(); cam.location = (3, 3, 3)
        with self.assertRaises(ValueError): wv.depth(cam, (3, 3, 3), 4)

class ShotMask(unittest.TestCase):
    """vegetation never hides the subject: shot_mask thins grass at the actors' feet and removes bushes/trees near them and in the lens foreground"""
    def count(self, src, p, r):
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); n = 0
        for i in dg.object_instances:
            if i.is_instance and i.object.name.startswith(src):
                t = i.matrix_world.translation
                if math.hypot(t.x - p[0], t.y - p[1]) < r: n += 1
        return n
    def test_subject_and_foreground_clear(self):
        sbl.reset(fps=30, frames=1, res=(64, 64)); terr = wv.terrain(size=160, res=120); lib = wv.prototypes(wv.PALETTE['autumn']); wv.scatter(terr, lib, 1.0)
        subj = (12.0, 38.0); cam = (12.0, 30.0, 1.7)   # an actor at the forest edge, camera 8 m south of them looking north
        TALL = ('tp_broad', 'tp_tall', 'tp_birch', 'tp_con', 'tp_bush'); tall = lambda p, r: sum(self.count(t, p, r) for t in TALL)
        g0 = self.count(GRASS, subj, 1.0); t0 = tall(subj, 3.0); f0 = tall((12, 33), 2.5)
        wv.shot_mask(terr, cam, (subj[0], subj[1], 1), [subj])
        g1 = self.count(GRASS, subj, 1.0); t1 = tall(subj, 3.0); f1 = tall((12, 33), 2.5)
        print(f'MASK grass@feet {g0}->{g1}, bush+tree@subject {t0}->{t1}, bush+tree in lens {f0}->{f1}')
        self.assertGreater(g0, 0); self.assertGreater(f0, 0); self.assertGreater(t0, 0); self.assertLess(g1, 0.5 * g0); self.assertEqual(t1, 0); self.assertEqual(f1, 0)
        wv.shot_mask(terr); self.assertGreaterEqual(self.count(GRASS, subj, 1.0), int(0.8 * g0))

class FaceWhite(unittest.TestCase):
    """dad's front head card under each theme's light + grade: the face (median of its bright pixels) renders near white and keeps its hue:
    value > 0.78, saturation < 0.15, red-blue gap < 0.12 (no orange skin). Texture: (0.96, 0.87, 0.80)."""
    def test_head_white_under_themes(self):
        from PIL import Image
        cast = kc.Cast(os.path.join(HERE, '..', 'film_spec', 'wrong_way_cast')); f = cast.index['dad|talk|shock|front|1|0.0']
        for th in ('warm_autumn', 'bright_summer', 'cool_overcast', 'sunset', 'warm_interior'):
            sc = sbl.reset(fps=30, frames=1, res=(120, 160)); sbl.render_settings(sc, samples=8, gpu=False, motion_blur=False)
            P = wv.PALETTE['autumn']; T = wv.THEMES[th]; wv.light(sc, P, T); wv.grade(sc, P, T)
            g = sbl.box('ground', size=(40, 40, 0.1), loc=(0, 0, -0.05), mat=sbl.principled('g', '#4f7a22', rough=0.9))
            cast.mats.clear(); cast.meshes.clear(); cast.live.clear(); cast.build('dad', f, Vector((0, 0, 0)), 0.0, 1.25)
            head = [o for o in cast.live['dad'] if o.get('pk', '').startswith('head:')][0]
            bpy.context.view_layer.update(); hp = head.matrix_world.translation
            cam = new_cam(); cam.location = hp + Vector((0, -2.2, 0)); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.lens = 50; sc.camera = cam
            sc.render.filepath = os.path.join(OUT, f'face_{th}.png'); bpy.ops.render.render(write_still=True)
            im = Image.open(sc.render.filepath).convert('RGB'); W, H = im.size
            import numpy as np
            a = np.asarray(im).astype(float) / 255; box = a[int(H * .45):int(H * .75), int(W * .2):int(W * .8)].reshape(-1, 3); r, g_, b = np.median(box[box.max(1) > 0.5], 0)
            v, s = max(r, g_, b), (max(r, g_, b) - min(r, g_, b)) / max(r, g_, b, 1e-6)
            print(f'FACE {th}: rgb=({r:.2f},{g_:.2f},{b:.2f}) value {v:.2f} sat {s:.2f}')
            with self.subTest(theme=th):
                self.assertGreater(v, 0.78); self.assertLess(s, 0.15); self.assertLess(r - b, 0.12)

class Shaft(unittest.TestCase):
    """an axe held in both fists points where the action says (0 = the way the person faces, negative = up), for people facing left too: it once swung to the mirror side."""
    def test_axe_direction(self):
        import json, props_held
        F = os.path.join(HERE, '..', '..', '..', 'film', 'otis_1854'); J = lambda n: json.load(open(os.path.join(F, n))); cast = kc.Cast(J('scene_specs/hall.json')['cast_dir']); seen = set()
        for s in J('shots.json')['shots']:
            c = s['characters'].get('cutter')
            if not c or not (c.get('held') or {}).get('shaft'): continue
            cam = tuple(s['camera']['loc']); pos = tuple(c['pos']); yaw = math.atan2(c['face'][0] - pos[0], -(c['face'][1] - pos[1])); d = dict(act=c['act'], expr=c['expr'], t=c.get('t', 0), seat=None); d.update({k: c[k] for k in ('hands', 'grip', 'view', 'dir') if k in c})
            cast.place('cutter', d, pos, yaw, cam, scale=1.2); props_held.attach(cast, 'cutter', c['held'], cam, 1.2, c['dir']); bpy.context.view_layer.update(); live = cast.live['cutter']; root = [o for o in live if o.get('held_by')][0]
            v = (live[0].matrix_world.to_3x3().inverted() @ root.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); a = math.radians(c['held']['deg']); seen.add(c['phase'])
            self.assertGreater(v.x * c['dir'] * math.cos(a) - v.z * math.sin(a), .7, (s['id'], c['phase'], tuple(v)))
        self.assertLessEqual({'anticipation', 'contact'}, seen)   # raised and landed

    def test_what_grows_keeps_its_parts(self):
        """a change is drawn by moving the points of one state to the next, so every state has the same parts of the same size and material; and more of it shows more"""
        import assets_lib as al, materials_lib as ml, env_assets as ea; ea.register()
        def parts(kind, **o):
            bpy.ops.wm.read_factory_settings(use_empty=True); ml.reset(); al.build(kind, **o); bpy.context.view_layer.update(); return [(len(q.data.vertices), q.data.materials[0].name.split('.')[0], [q.matrix_world @ v.co for v in q.data.vertices]) for q in bpy.data.objects if q.type == 'MESH']
        for kind, key, S in (('petri_dish', 'mould', (0, .5, 1)), ('soda_glass', 'frozen', (0, .5, 1)), ('germ_wall', 'broken', (False, True)), ('bed', 'lies', (False, True))):
            Q = [parts(kind, **{key: v}) for v in S]
            for q in Q[1:]: self.assertEqual([p[:2] for p in q], [p[:2] for p in Q[0]], kind)
            if kind == 'petri_dish': w = [max(v.x for n, m, V in q if 'mould' in m for v in V) - min(v.x for n, m, V in q if 'mould' in m for v in V) for q in Q]; self.assertLess(w[0], .002); self.assertLess(w[0], w[1]); self.assertLess(w[1], w[2])
            if kind == 'soda_glass': top = [max(v.z for n, m, V in q if 'soda' in m for v in V) for q in Q]; self.assertLess(top[0], .23); self.assertLess(top[1], top[2]); self.assertGreater(top[2], .24)   # over the rim

    def test_camera_drift_stops_at_a_fence(self):
        sys.path.insert(0, os.path.join(HERE, '..', 'scenes')); import export_shots as ex
        bpy.ops.wm.read_factory_settings(use_empty=True); s = dict(id='shot_001', duration=3); a = dict(eye=[0, 1, 5], aim=[0, 1, 0], lens=35); sc = bpy.context.scene
        q = ex.drift(sc, s, a, a); self.assertGreater(q[0]['eye'][2], 5.3); self.assertLess(q[1]['eye'][2], 4.7)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -5.2, 1)); bpy.context.object.scale = (6, .02, 3); bpy.context.view_layer.update()
        q = ex.drift(sc, s, a, a); self.assertLess(q[0]['eye'][2], 5.2); self.assertLess(q[1]['eye'][2], 4.7)

if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]], verbosity=1)
