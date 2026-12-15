# DISSOLVE_FRAMES-frame dissolves (default 6, the references' length) at cuts, as a pass on the encoded picture: from the cut frame n, frames n..n+N-1 blend the OUTGOING shot
# into the incoming shot at 1/(N+1) .. N/(N+1). One render of the scene per frame (no second WebGL canvas), so the outgoing shot has no frames after its cut.
# The outgoing picture KEEPS MOVING: the camera motion between its last two frames (a zoom about the centre plus a shift, found by a small search on a half-size grey
# picture) is carried on for k frames and the last frame is warped by it; empty borders are filled from the unwarped frame. When the search finds no motion that explains
# the two frames better than standing still, the frame is held (the old behaviour). DISSOLVE_HOLD=1 forces the hold.
# usage: python3 tools/dissolve.py in.mp4 out.mp4 t1 [t2 ...]   (cut times in seconds; 30 fps)
import subprocess, sys, json, os
import numpy as np
from PIL import Image

NF = int(os.environ.get('DISSOLVE_FRAMES', '6')); HOLD = os.environ.get('DISSOLVE_HOLD') == '1'
src, dst, cuts = sys.argv[1], sys.argv[2], sorted(round(float(t) * 30) for t in sys.argv[3:])
p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', src], capture_output=True, text=True, check=True).stdout)['streams'][0]
W, H = p['width'], p['height']; N = W * H * 3


def small(fr):
    return np.asarray(Image.fromarray(fr).convert('L').resize((W // 2, H // 2), Image.BILINEAR), np.float32)


def affine(im, s, tx, ty, fill=None, mode=Image.BILINEAR):
    """zoom by s about the centre, then shift by (tx, ty) pixels: out(x, y) = in((x - cx - tx) / s + cx, (y - cy - ty) / s + cy)"""
    w, h = im.size; cx, cy = w / 2, h / 2
    return im.transform((w, h), Image.AFFINE, (1 / s, 0, cx - (cx + tx) / s, 0, 1 / s, cy - (cy + ty) / s), mode)


def phase(a, b):
    """shift (dx, dy) in pixels that moves a onto b, and the residual after it"""
    wa = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])[None, :]
    Fa, Fb = np.fft.rfft2((a - a.mean()) * wa), np.fft.rfft2((b - b.mean()) * wa)
    R = Fb * np.conj(Fa); R /= np.abs(R) + 1e-6
    r = np.fft.irfft2(R, s=a.shape); iy, ix = np.unravel_index(np.argmax(r), r.shape)
    dy = iy - a.shape[0] if iy > a.shape[0] // 2 else iy; dx = ix - a.shape[1] if ix > a.shape[1] // 2 else ix
    return float(dx), float(dy)


def motion(pa, pb):
    """camera motion between two consecutive frames of the outgoing shot: (scale, dx, dy) in FULL-resolution pixels, or None when standing still explains them as well"""
    ga, gb = small(pa), small(pb); h, w = ga.shape
    crop = (slice(h // 8, h - h // 8), slice(w // 8, w - w // 8))
    err0 = float(np.mean((ga[crop] - gb[crop]) ** 2)); best = (err0, 1.0, 0.0, 0.0)
    ia = Image.fromarray(ga)
    for s in np.linspace(0.99, 1.01, 21):
        za = np.asarray(affine(ia, s, 0, 0), np.float32); dx, dy = phase(za, gb)
        if abs(dx) > 10 or abs(dy) > 10: continue
        wa = np.asarray(affine(ia, s, dx, dy), np.float32); e = float(np.mean((wa[crop] - gb[crop]) ** 2))
        if e < best[0]: best = (e, float(s), dx, dy)
    if best[0] > 0.97 * err0 or (abs(best[1] - 1) < 1e-4 and abs(best[2]) + abs(best[3]) < 0.05): return None
    return best[1], best[2] * 2, best[3] * 2


def extrapolate(fr, mo, k):
    """the outgoing frame k steps after its last real frame"""
    if mo is None or HOLD: return fr
    s, dx, dy = mo; im = Image.fromarray(fr)
    w = affine(im, s ** k, dx * k, dy * k)
    ok = np.asarray(affine(Image.fromarray(np.full((H, W), 255, np.uint8)), s ** k, dx * k, dy * k, mode=Image.NEAREST)) > 127
    out = np.where(ok[..., None], np.asarray(w), fr); return out.astype(np.uint8)


dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
i, prev, prev2, held, mo, done, moving = 0, None, None, None, None, 0, 0
while True:
    b = dec.stdout.read(N)
    if len(b) < N: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    k = next((i - c for c in cuts if 0 <= i - c < NF), None)
    if k == 0:
        held = prev
        mo = motion(prev2, prev) if (prev2 is not None and prev is not None and not HOLD) else None
        moving += mo is not None
    if k is not None and held is not None:
        a = (k + 1) / (NF + 1); out_f = extrapolate(held, mo, k + 1)
        out = (out_f.astype(np.float32) * (1 - a) + fr.astype(np.float32) * a + 0.5).astype(np.uint8); done += 1
    else: out = fr
    enc.stdin.write(out.tobytes()); prev2, prev = prev, fr; i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(f'dissolve: {len(cuts)} cuts ({moving} with the outgoing camera kept moving), {done} blended frames, {i} frames')
