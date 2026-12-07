"""Cuts / transitions / place changes per second of a Short (is it cutting too often?).
Separates three things the old "new looks/min" metric mixed together:
  HARD CUT    one-frame jump: frame difference spikes on a single frame (neighbours calm), big color change
  TRANSITION  a fast move (whip / flight / push) = a run of >= 3 frames of fast motion; merged within 0.35 s
  PLACE CHANGE the world changes: color histogram 0.6 s before vs 0.6 s after an event differs strongly
HOLD = time between events (how long one framing stays readable).
usage: python cuts.py OUT.json VIDEO...   (also prints a table)"""
import json, subprocess, sys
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

W, H = 36, 64


def frames(p):
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    a, b = pr.split(",")[0].split("/")
    fps = float(a) / float(b)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    return x, fps


def hist(f):
    q = (f // 64).astype(int)  # 4x4x4 color bins
    idx = q[..., 0] * 16 + q[..., 1] * 4 + q[..., 2]
    h = np.bincount(idx.ravel(), minlength=64).astype(np.float32)
    return h / h.sum()


def bhatta(a, b):
    return float(np.sqrt(max(0.0, 1 - np.sum(np.sqrt(a * b)))))


def study(p):
    x, fps = frames(p)
    n = len(x)
    # ignore the caption band (rows ~62-78% height) so word swaps don't count as picture changes
    m = np.ones((H, W), bool)
    m[int(H * 0.6):int(H * 0.8), :] = False
    d = np.zeros(n)
    for i in range(1, n):
        d[i] = np.abs(x[i] - x[i - 1])[m].mean()
    hs = [hist(f[m]) for f in x]
    step = max(1, round(fps / 30))  # compare at ~30 fps granularity
    win = int(round(fps * 0.5))
    cuts, fast = [], np.zeros(n, bool)
    for i in range(1, n):
        lo, hi = max(1, i - win), min(n, i + win + 1)
        nb = np.concatenate([d[lo:i], d[i + 1:hi]])
        base = np.median(nb) if len(nb) else 0
        if d[i] > max(22, 4 * base) and bhatta(hs[i - 1], hs[i]) > 0.25:
            cuts.append(i)
    fast_thr = max(9.0, np.percentile(d, 75) * 1.6)
    fast = d > fast_thr
    # transitions: runs of >= 3 fast frames (at 30 fps; scale by fps), merged within 0.35 s
    runs, i = [], 0
    minrun = max(3, int(round(3 * fps / 30)))
    while i < n:
        if fast[i]:
            j = i
            while j < n and fast[j]:
                j += 1
            if j - i >= minrun:
                runs.append([i, j])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and (r[0] - merged[-1][1]) / fps < 0.35:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    # events = cuts + transitions; place change if 0.6 s before vs after differs
    ev = sorted([(c, c, "cut") for c in cuts if not any(a <= c < b for a, b in merged)] + [(a, b, "move") for a, b in merged])
    k = int(round(0.6 * fps))
    out = []
    for a, b, kind in ev:
        pre = np.mean([hs[j] for j in range(max(0, a - k), max(1, a))], axis=0)
        post = np.mean([hs[j] for j in range(min(n - 1, b + 1), min(n, b + 1 + k))] or [hs[-1]], axis=0)
        out.append({"t": round(a / fps, 2), "dur": round((b - a) / fps, 2), "kind": kind, "place": bhatta(pre, post) > 0.30})
    dur = n / fps
    starts = [0] + [o["t"] + o["dur"] for o in out] + [dur]
    ends = [o["t"] for o in out] + [dur]
    holds = [e - s for s, e in zip(starts, ends) if e - s > 0.05]

    def rate(sel, t0=0, t1=None):
        t1 = dur if t1 is None else t1
        return sum(1 for o in out if sel(o) and t0 <= o["t"] < t1) / (t1 - t0)

    return {
        "dur": round(dur, 1), "fps": round(fps, 2),
        "cuts_per_s": round(rate(lambda o: o["kind"] == "cut"), 3),
        "moves_per_s": round(rate(lambda o: o["kind"] == "move"), 3),
        "events_per_s": round(rate(lambda o: True), 3),
        "place_changes_per_s": round(rate(lambda o: o["place"]), 3),
        "first6_events": sum(1 for o in out if o["t"] < 6), "first6_cuts": sum(1 for o in out if o["t"] < 6 and o["kind"] == "cut"),
        "first6_places": sum(1 for o in out if o["t"] < 6 and o["place"]),
        "median_hold_s": round(float(np.median(holds)), 2) if holds else None,
        "mean_hold_s": round(float(np.mean(holds)), 2) if holds else None,
        "fast_frame_pct": round(100 * fast.mean(), 1),
        "events": out,
    }


if __name__ == "__main__":
    _check_args(__doc__)
    res = {}
    for p in sys.argv[2:]:
        r = study(p)
        res[p] = r
        name = p.replace("\\", "/").split("/")[-1][:22]
        print(f"{name:22s} {r['dur']:5.1f}s cuts/s {r['cuts_per_s']:.2f} moves/s {r['moves_per_s']:.2f} events/s {r['events_per_s']:.2f} "
              f"places/s {r['place_changes_per_s']:.2f} | first 6 s: {r['first6_events']} ev, {r['first6_cuts']} cuts, {r['first6_places']} places | "
              f"hold med {r['median_hold_s']} mean {r['mean_hold_s']} | fast {r['fast_frame_pct']}%")
    keys = ["cuts_per_s", "moves_per_s", "events_per_s", "place_changes_per_s", "first6_events", "first6_cuts", "first6_places", "median_hold_s", "mean_hold_s", "fast_frame_pct"]
    vals = {k: [r[k] for r in res.values() if r[k] is not None] for k in keys}
    print("MEDIAN", {k: round(float(np.median(v)), 2) for k, v in vals.items() if v})
    json.dump(res, open(sys.argv[1], "w"), indent=1)
