"""Measure the LOOK of video frames or stills (compare with the clean-look targets in references/look-ricks.md),
all at 1080x1920 for a fair comparison.

usage: python look_metrics.py OUT.json VIDEO_OR_IMAGE... [--fps 1]

Per frame:
- L*  : mean, p5, p95, std (contrast) of CIE L*
- C*  : mean chroma (Lab), % of pixels with chroma > 40 (vivid)
- sat : mean HSV saturation
- sharp: variance of the Laplacian on luma (higher = crisper), and % of edge pixels (Canny)
- ink : % of near-black pixels (L* < 12) = outline/ink density
- spec: % of very bright pixels (L* > 93) = highlights / shine
- warm: share of warm hues among saturated pixels
- grain: high-frequency noise (residual after a 3x3 median) in flat areas
- dof : sharpness of the top 25% band vs the middle band (background blur ratio)
"""
import json, subprocess, sys
import cv2
import numpy as np

try:  # Windows consoles: never crash on a non-ASCII character
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def _check_args(usage, need_out=True):
    """OUT.json first, then at least one existing input file; a video given first is refused (it would be overwritten)."""
    import os
    args, skip = [], False
    for x in sys.argv[1:]:
        if skip:
            skip = False
        elif x.startswith("--"):
            skip = "=" not in x
        else:
            args.append(x)
    media = (".mp4", ".mov", ".mkv", ".webm", ".jpg", ".jpeg", ".png", ".m4v")
    if len(args) < 2 or (need_out and args[0].lower().endswith(media)):
        print(usage)
        print("ERROR give OUT.json first, then the video(s) or image(s)")
        sys.exit(2)
    for f in args[1:]:
        if not os.path.isfile(f):
            print(f"ERROR file not found: {f}")
            sys.exit(2)
    import shutil
    if not shutil.which("ffmpeg"):
        print("ERROR ffmpeg is not installed or not on PATH (INSTALL.md step 2)")
        sys.exit(2)

_check_args(__doc__)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
fps = 1.0
if "--fps" in sys.argv:
    fps = float(sys.argv[sys.argv.index("--fps") + 1])
out, files = args[0], args[1:]


def frames(path):
    if path.lower().endswith((".jpg", ".png")):
        im = cv2.imread(path)
        yield cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA if im.shape[1] > 1080 else cv2.INTER_CUBIC)
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale=1080:1920:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = 1080 * 1920 * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)


def metrics(im):
    # ignore the caption band (60–78% height) so text doesn't skew the look numbers
    mask = np.ones(im.shape[:2], bool)
    mask[int(1920 * 0.6):int(1920 * 0.78)] = False
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255
    a = lab[..., 1] - 128
    b = lab[..., 2] - 128
    C = np.hypot(a, b)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    S = hsv[..., 1] / 255
    H = hsv[..., 0].astype(np.float32) * 2
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    lap = cv2.Laplacian(g, cv2.CV_64F)
    edges = cv2.Canny(g, 60, 160) > 0
    Lm, Cm = L[mask], C[mask]
    satpx = (S > 0.35) & mask
    warm = ((H < 70) | (H > 330)) & satpx
    med = cv2.medianBlur(g, 3).astype(np.float32)
    resid = np.abs(g.astype(np.float32) - med)
    flat = (cv2.blur(edges.astype(np.float32), (9, 9)) < 0.02) & mask
    top = lap[: int(1920 * 0.25)]
    mid = lap[int(1920 * 0.3): int(1920 * 0.58)]
    return {
        "L": float(Lm.mean()), "L_p5": float(np.percentile(Lm, 5)), "L_p95": float(np.percentile(Lm, 95)), "L_std": float(Lm.std()),
        "C": float(Cm.mean()), "vivid": float((Cm > 40).mean() * 100), "sat": float(S[mask].mean()),
        "sharp": float(lap[mask].var()), "edges": float(edges[mask].mean() * 100),
        "ink": float((Lm < 12).mean() * 100), "spec": float((Lm > 93).mean() * 100),
        "warm": float(warm.sum() / max(1, satpx.sum()) * 100),
        "grain": float(resid[flat].mean()) if flat.any() else 0.0,
        "dof": float(top.var() / max(1e-6, mid.var())),
    }


res = {}
for f in files:
    rows = [metrics(im) for im in frames(f)]
    if not rows:
        continue
    res[f] = {k: float(np.median([r[k] for r in rows])) for k in rows[0]}
    res[f]["n"] = len(rows)
    print(f.split("/")[-1].split("\\")[-1][:28].ljust(28), " ".join(f"{k} {v:7.2f}" for k, v in res[f].items() if k != "n"), flush=True)
allk = list(next(iter(res.values())).keys())
summary = {k: float(np.median([r[k] for r in res.values()])) for k in allk if k != "n"}
print("MEDIAN".ljust(28), " ".join(f"{k} {v:7.2f}" for k, v in summary.items()))
json.dump({"per_file": res, "median": summary}, open(out, "w"), indent=1)
