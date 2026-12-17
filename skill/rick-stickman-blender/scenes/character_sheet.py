"""Character sheet: a 4-view turnaround and the 12-expression sheet of the canonical stickman (shared/character-specs/goldman.json).
  python character_sheet.py --out /tmp/sheet [--res 360x480] [--samples 24]      (bpy venv or blender -b -P ... -- ...)
Writes turn_0..3.png (front, 3/4, side, back) and expr_<name>.png (head close-up) and sheet.jpg (PIL, labelled)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import bpy
from mathutils import Vector
import sbl
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out', '/tmp/char_sheet'); RES = [int(v) for v in arg('--res', '360x480').split('x')]; SAMPLES = int(arg('--samples', '24')); os.makedirs(OUT, exist_ok=True)
sbl.load_canon()
sc = sbl.reset(fps=30, frames=40, res=(RES[0], RES[1])); sbl.render_settings(sc, samples=SAMPLES, gpu='--gpu' in argv, motion_blur=False)
col = sbl.collection('CHAR')
bpy.context.scene.world = bpy.data.worlds.new('w'); bpy.context.scene.world.use_nodes = True
bg = bpy.context.scene.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = sbl.hexlin('#c9d8e6'); bg.inputs['Strength'].default_value = 2.2
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.5; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(so)
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 120; fill.size = 3; fo = bpy.data.objects.new('fill', fill); fo.location = (3, -3, 2); fo.rotation_euler = (math.radians(70), 0, math.radians(50)); sc.collection.objects.link(fo)
floor = sbl.plane('floor', size=(6, 6), loc=(0, 0, 0), mat=sbl.principled('floor', '#e8e2d4', rough=0.9), col=col)
G = sbl.Stick('goldman', col)
cam = sbl.make_camera('cam', (0, -3, 1), (0, 0, 0.7), focal=50, fstop=16, sc=sc); sc.camera = cam
def shoot(path, frame):
    sc.frame_set(frame); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
names = list(G.EXPR.keys()); fr = 1
for i, yaw in enumerate((0, 0.6, 1.5708, 3.1416)):
    G.pose(fr, (0, 0, 0), yaw=yaw, hand_r=None); G.show_face('neutral', fr)
    sbl.aim(cam, Vector((0, -3.6, 0.78)), Vector((0, 0, 0.66)), fr); shoot(os.path.join(OUT, f'turn_{i}.png'), fr); fr += 1
for n in names:
    G.pose(fr, (0, 0, 0), yaw=0.0); G.show_face(n, fr)
    sbl.aim(cam, Vector((0, -1.5, 1.2)), Vector((0, 0, 1.13)), fr); shoot(os.path.join(OUT, f'expr_{n}.png'), fr); fr += 1
from PIL import Image, ImageDraw
W, H = RES; items = [(f'turn_{i}.png', t) for i, t in enumerate(('front', '3/4', 'side', 'back'))] + [(f'expr_{n}.png', n) for n in names]
cols = 6; rows = (len(items) + cols - 1) // cols; sheet = Image.new('RGB', (cols * W, rows * (H + 22)), (24, 24, 24)); d = ImageDraw.Draw(sheet)
for k, (f, t) in enumerate(items):
    im = Image.open(os.path.join(OUT, f)).convert('RGB'); x, y = (k % cols) * W, (k // cols) * (H + 22); sheet.paste(im, (x, y + 22)); d.text((x + 6, y + 5), t, fill=(240, 240, 240))
sheet.save(os.path.join(OUT, 'sheet.jpg'), quality=85); print('sheet', os.path.join(OUT, 'sheet.jpg'))
