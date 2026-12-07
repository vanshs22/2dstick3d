"""How much HAPPENS in a video (not just the camera): shot/setup changes, in-frame action, busy frames.

usage: python activity.py OUT.json VIDEO...

At 8 fps, 270x480, caption band masked:
- setup changes / min : the picture's color layout changes a lot within 0.5 s (HSV histogram correlation < 0.6)
                        = new shot, new location, or a whip/cut transition
- action             : optical flow minus the frame's dominant (camera) motion = things moving inside the frame
                        (characters, props, effects). Mean residual px/frame, and % of frames with clear action.
- busy               : edge density (structure/detail on screen)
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

W, H, FPS = 270, 480, 8


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


mask = np.ones((H, W), np.uint8)
mask[int(H * 0.6):int(H * 0.78)] = 0
res = {}
_check_args(__doc__)
for f in sys.argv[2:]:
    hists, grays, act, busy = [], [], [], []
    for im in frames(f):
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1], mask, [24, 8], [0, 180, 0, 256])
        cv2.normalize(h, h)
        hists.append(h)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        if grays:
            fl = cv2.calcOpticalFlowFarneback(grays[-1], g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            v = fl[mask > 0]
            med = np.median(v, axis=0)
            r = np.linalg.norm(v - med, axis=1)
            act.append(float(np.percentile(r, 90)))  # strong local motion (top 10% of pixels)
        grays.append(g)
        e = cv2.Canny(g, 60, 160)
        busy.append(float((e[mask > 0] > 0).mean() * 100))
    n = len(hists)
    dur = n / FPS
    changes, last = 0, -99
    for i in range(4, n):
        c = cv2.compareHist(hists[i - 4], hists[i], cv2.HISTCMP_CORREL)
        if c < 0.6 and i - last > 6:
            changes += 1
            last = i
    act = np.array(act)
    res[f] = {"dur": round(dur, 1), "setup_changes_per_min": round(changes / dur * 60, 1), "action_mean": round(float(act.mean()), 2),
              "action_frames_pct": round(float((act > 1.5).mean() * 100), 1), "busy": round(float(np.median(busy)), 2)}
    print(f.split("/")[-1][:22].ljust(22), res[f], flush=True)
keys = ["setup_changes_per_min", "action_mean", "action_frames_pct", "busy"]
print("MEDIAN", {k: round(float(np.median([r[k] for r in res.values()])), 2) for k in keys})
json.dump(res, open(sys.argv[1], "w"), indent=1)
