# REAL-look checks on rendered stills (python3 tools/look_check.py <dir> wide1,med1 wide2,med2 ...  frame numbers, files f<N>.png)
#  FLAT   share of 16x16 blocks in the BOTTOM 40 % of the frame (scaled to 540x960) whose luma std < 1.5: real ground always has
#         texture; a smooth fill there = a surface nothing covers (bare ground plane, a sea band in front of the beach). Over 0.05 fails.
#         (Sky is smooth in reality too, so the upper frame is not counted.)
#  MATCH  a wide and the medium after it show the same place, so the same materials must keep their colour: mean CIE Lab of the
#         sky pixels (blue: b* < -12) and of the bottom 12 % (the near ground), wide vs medium. dE76 over 10 = the grade, light or
#         material changed between angles (per-shot pools, lens or ink settings do this).
import sys, cv2, numpy as np
def flat(im):
    g = cv2.cvtColor(cv2.resize(im, (540, 960)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    b = g[576:960, :528].reshape(24, 16, 33, 16).std(axis=(1, 3)); return float((b < 1.5).mean())
def lab(im, part):
    im = cv2.resize(im, (540, 960)); L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); L[..., 0] *= 100 / 255; L[..., 1:] -= 128
    if part == 'sky': r = L[:576][L[:576, :, 2] < -12]; return r.mean(0) if len(r) > 500 else None
    return L[845:].reshape(-1, 3).mean(0)
d, bad = sys.argv[1], 0
for pair in sys.argv[2:]:
    w, m = pair.split(','); A, B = cv2.imread(f'{d}/f{w}.png'), cv2.imread(f'{d}/f{m}.png')
    fa, fb = flat(A), flat(B); sa, sb = lab(A, 'sky'), lab(B, 'sky'); dt = float(np.linalg.norm(sa - sb)) if sa is not None and sb is not None else 0.0
    ds = float(np.linalg.norm(lab(A, 'ground') - lab(B, 'ground')))
    ok = fa <= 0.05 and fb <= 0.05 and dt < 10 and ds < 10; bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  f{w}/f{m}  FLAT {fa:.3f}/{fb:.3f}  MATCH sky dE {dt:4.1f} ground dE {ds:4.1f}")
sys.exit(1 if bad else 0)
