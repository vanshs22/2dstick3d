#!/usr/bin/env python3
"""Jolteon background plate + three.js character layer.  usage: plate_comp.py <scene> <storyfile.js> <frames,comma> [outdir]
Per frame: three.js F1 (full), F0 (no characters), M (exact character mask); Jolteon renders the exported static world from the same camera.
out = plate*shadow*(1-M) + F1*M, shadow = clamp(F1/F0) (the characters' cast shadows, measured in three.js), plate gain-matched to F0."""
import sys, os, re, subprocess, json, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
scene, js, frames = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]; out = sys.argv[4] if len(sys.argv) > 4 else 'out'
JOLT = '/home/user/wrong-nebula/jolteon/target/release/jolteon'; GLB = '/tmp/j/env.glb'; HDR = os.path.abspath('assets/real/hdri/kloofendal_38d_partly_cloudy_puresky.hdr')
VW, VH = int(os.environ.get('VW', 540)), int(os.environ.get('VH', 960)); env = dict(os.environ, VW=str(VW), VH=str(VH), FAST='')
cams = re.findall(r"cam: \{ pos: \[([^\]]*)\], look: \[([^\]]*)\], fov: (\d+)", open(js).read())
def three(tag, f, extra): subprocess.run(['node', 'render.mjs', scene, str(f), out], env=dict(env, TAG=tag, **extra), capture_output=True, timeout=300)
if not os.path.exists(GLB): os.makedirs('/tmp/j', exist_ok=True); subprocess.run(['node', 'render.mjs', scene, '10', out], env=dict(env, EXPORT=GLB), capture_output=True, timeout=300)
def plate(f):
    k = min(len(cams) - 1, f // 10); p, l, fov = cams[k]; p = [float(x) for x in p.split(',')]; l = [float(x) for x in l.split(',')]
    z = lambda v: f'({v[0]}, {-v[2]}, {v[1]})'   # three Y-up -> Jolteon Z-up
    src = f'town = import("{GLB}")\nrig = env("{HDR}", ev=0.3, rot=0) + sun_light("sun", az=-36, el=38, power=6.0, temp=5600, angle=0.8)\ncam = camera(fov={fov}, pos={z(p)}, target={z(l)})\nrender(engine="realtime", res=({VW}, {VH}), csm=3, taa=4, fxaa=true, tone="agx", strict=false)\n'
    jf = f'/tmp/j/p{f}.jolt'; open(jf, 'w').write(src); subprocess.run([JOLT, 'eval', jf, '--backend', 'auto', '--out', f'/tmp/j/plate{f}.png'], capture_output=True, timeout=600)
for f in frames: three('_f1', f, {}); three('_f0', f, {'NOCHARS': '1'}); three('_m', f, {'MASK': '1'})
with ThreadPoolExecutor(4) as ex: list(ex.map(plate, frames))
for f in frames:
    n = lambda t: np.asarray(Image.open(f'{out}/{scene}{t}_{f:04d}.png').convert('RGB'), np.float32) / 255
    F1, F0, M = n('_f1'), n('_f0'), n('_m').mean(2, keepdims=True); P = np.asarray(Image.open(f'/tmp/j/plate{f}.png').convert('RGB').resize(F1.shape[1::-1]), np.float32) / 255
    bg = (M < 0.02)[..., 0]; P = P * (F0[bg].mean(0) / P[bg].mean(0)); sh = np.clip(F1 / np.maximum(F0, 1e-3), 0, 1.0); sh = np.where(M > 0.02, 1, sh)
    R = P * sh * (1 - M) + F1 * M; Image.fromarray((np.clip(R, 0, 1) * 255).astype(np.uint8)).save(f'{out}/{scene}_plate_{f:04d}.png'); print('ok', f)
