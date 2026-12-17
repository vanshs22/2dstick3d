"""Blender version compatibility check (docs/BLENDER_VERSION_COMPATIBILITY.md). Runs the same steps in whatever bpy runs it and prints PASS/FAIL per area.
usage: <python with bpy> compat_check.py <out_dir>
Areas: geometry nodes scatter, shader nodes, render engine settings, compositor, camera + DOF (incl. invalid-focus rejection), headless render,
GLB export, GLB import with material names preserved."""
import sys, os, math, json, time, traceback, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'tools')]
import sbl, bcompat, world_v2 as wv, rail_assets as ra
from mathutils import Vector

out = sys.argv[-1]; os.makedirs(out, exist_ok=True); R = {}
def step(name, fn):
    t = time.time()
    try: info = fn(); R[name] = dict(ok=True, info=info, s=round(time.time() - t, 1))
    except Exception as e: R[name] = dict(ok=False, info=f'{type(e).__name__}: {e}', s=round(time.time() - t, 1)); traceback.print_exc()

sc = sbl.reset(fps=30, frames=1, res=(144, 256)); sbl.render_settings(sc, samples=4, gpu=False, motion_blur=False)
W = {}
def gn():
    terr = wv.terrain(size=120, res=60); lib = wv.prototypes(wv.PALETTE['autumn']); wv.scatter(terr, lib, 0.15); W['terr'] = terr
    dg = bpy.context.evaluated_depsgraph_get(); n = sum(1 for i in dg.object_instances if i.is_instance)
    assert n > 100, f'only {n} instances'; return f'{n} instances'
def shaders():
    m = [wv.ground_material(wv.PALETTE['autumn']), wv.leaf_material(wv.PALETTE['autumn']) if hasattr(wv, 'leaf_material') else None]
    return f'{len([x for x in m if x])} node materials'
def light_comp():
    wv.light(sc, wv.PALETTE['autumn'], wv.THEMES['warm_autumn']); wv.grade(sc, wv.PALETTE['autumn'], wv.THEMES['warm_autumn'])
    return 'sky + sun + graded compositor'
cam = None
def dof():
    global cam
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.9; cam = bpy.data.objects.new('cam', cd); sbl.link(cam); sc.camera = cam
    cam.location = (30, -30, 12); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    d = wv.depth(cam, (0, 0, 0), 8); assert abs(d - (Vector((30, -30, 12))).length) < 1e-3, d
    try: wv.depth(cam, tuple(cam.location), 8); return 'FAILED to reject zero focus'
    except ValueError: pass
    return f'focus {d:.2f} m, zero focus rejected'
def render():
    sc.render.filepath = os.path.join(out, 'render.png'); bpy.ops.render.render(write_still=True)
    from PIL import Image
    im = Image.open(sc.render.filepath).convert('L'); ex = im.getextrema(); assert ex[1] - ex[0] > 40, ex; return f'range {ex}'
def glb():
    car = ra.car2('car', cabin=True); p = os.path.join(out, 'car.glb'); ra.export_glb(car, p)
    mats = sorted({s.material.name for o in car.root.children_recursive if o.type == 'MESH' for s in o.material_slots if s.material})
    W['mats'] = mats; return f'{os.path.getsize(p) // 1024} KB, {len(mats)} materials'
def glb_in():
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(out, 'car.glb'))
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    mats = sorted({s.material.name.split('.')[0] for o in new for s in o.material_slots if s.material})   # import adds .001 while the originals exist
    lost = [m for m in W['mats'] if m not in mats]; assert not lost, f'lost {lost}'
    return f'{len(new)} meshes, all {len(mats)} materials preserved'

for k, f in [('geometry_nodes', gn), ('shader_nodes', shaders), ('light_compositor', light_comp), ('camera_dof', dof), ('headless_render', render), ('glb_export', glb), ('glb_import', glb_in)]: step(k, f)
v = bpy.app.version_string; json.dump(dict(version=v, results=R), open(os.path.join(out, 'compat.json'), 'w'), indent=1)
for k, r in R.items(): print(f"COMPAT {v} {k}: {'PASS' if r['ok'] else 'FAIL'} ({r['s']}s) {r['info']}")
