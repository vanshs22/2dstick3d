"""film_analysis: reference-film study tool (Part B). Measures what can be measured and joins it with setups a person wrote after LOOKING at the sheets.
   python3 film_analysis.py sheets  <video> <out_dir>                 10 fps labelled contact sheets (40 frames each)
   python3 film_analysis.py cuts    <video>                           cut candidates at full frame rate (hard cuts only: fly-throughs and dissolves must be found by eye)
   python3 film_analysis.py build   <video> <film_dir> [words.json]   setups.psv + crops.psv -> video_metadata.json, shot_breakdown.csv, timeline.md, reference_crops/, metrics.json
   setups.psv columns = COLS. A 'shot' is delimited by an edit; a 'setup' is one framing inside it (long takes hold several).
   Measured columns (never typed by hand): duration, narration, zoom_pct_s, pan_w_s, L10/L50/L90, sat, warm, bottom_quarter_detail. Lens is a class judged from perspective, not millimetres."""
import csv, json, math, os, subprocess, sys
import cv2, numpy as np
COLS = ['shot', 'setup', 'start', 'end', 'size', 'subject', 'screen_position', 'camera_height', 'camera_angle', 'movement', 'lens_class', 'focus', 'foreground', 'midground', 'background', 'lighting', 'visual_event', 'transition_in']
MEAS = ['duration', 'narration', 'zoom_pct_s', 'pan_w_s', 'L10', 'L50', 'L90', 'sat', 'warm_share', 'bottom_quarter_detail']
def frames(video, fps, width):
    c = cv2.VideoCapture(video); src = c.get(cv2.CAP_PROP_FPS); n = 0; k = 0
    while True:
        ok = c.grab()
        if not ok: break
        if n >= round(k * src / fps):
            ok, f = c.retrieve(); h = round(f.shape[0] * width / f.shape[1]); yield k / fps, cv2.resize(f, (width, h), interpolation=cv2.INTER_AREA); k += 1
        n += 1
def sheets(video, out, fps=10, cols=10, rows=4, tw=180):
    os.makedirs(out, exist_ok=True); buf = []; made = []
    def flush():
        if not buf: return
        h, w = buf[0][1].shape[:2]; S = np.zeros((h * rows, w * cols, 3), np.uint8)
        for i, (t, f) in enumerate(buf):
            f = f.copy(); s = f'{t:.1f}s'; cv2.putText(f, s, (4, 17), 0, .55, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(f, s, (4, 17), 0, .55, (0, 255, 255), 1, cv2.LINE_AA)
            y, x = divmod(i, cols); S[y * h:(y + 1) * h, x * w:(x + 1) * w] = f
        p = os.path.join(out, f'sheet_{len(made) + 1:02d}_{buf[0][0]:04.1f}s.jpg'); cv2.imwrite(p, S, [cv2.IMWRITE_JPEG_QUALITY, 72]); made.append(p); buf.clear()
    for t, f in frames(video, fps, tw):
        buf.append((t, f))
        if len(buf) == cols * rows: flush()
    flush(); return made
def cuts(video, d_min=35, h_min=0.24):
    p = h0 = None; out = []
    for t, f in frames(video, 30, 54):
        s = f.astype(float); q = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h = np.concatenate([np.histogram(q[..., i], 16, (0, 256))[0] for i in range(3)]) / q[..., 0].size
        if p is not None:
            d = np.abs(s - p).mean(); hd = np.abs(h - h0).sum() / 3
            if d > d_min and hd > h_min: out.append((round(t, 2), round(d, 1), round(float(hd), 2)))
        p, h0 = s, h
    return out
def look(f):
    lab = cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L = lab[..., 0]; q = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    b = g[int(g.shape[0] * .75):]
    return dict(L10=np.percentile(L, 10), L50=np.percentile(L, 50), L90=np.percentile(L, 90), sat=q[..., 1].mean() / 255, warm_share=float((lab[..., 2] > 6).mean()), bottom_quarter_detail=float(np.abs(cv2.Laplacian(b, cv2.CV_32F)).mean()))
def motion(a, b):
    ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); m = np.full(ga.shape, 255, np.uint8); H = ga.shape[0]; m[int(H * .65):int(H * .75)] = 0   # caption band
    p = cv2.goodFeaturesToTrack(ga, 300, .01, 6, mask=m)
    if p is None or len(p) < 12: return None
    q, st, _ = cv2.calcOpticalFlowPyrLK(ga, gb, p, None, winSize=(31, 31), maxLevel=4); k = st[:, 0] == 1
    if k.sum() < 12: return None
    M, inl = cv2.estimateAffinePartial2D(p[k], q[k], ransacReprojThreshold=2.0)
    if M is None or inl.mean() < .35: return None
    c = np.array([ga.shape[1] / 2, H / 2]); d = M[:, :2] @ c + M[:, 2] - c
    return math.hypot(M[0, 0], M[1, 0]), float(np.hypot(*d) / ga.shape[1])
def load_words(p):
    out = []
    for s in json.load(open(p)): out += [(w[0], float(w[1] if w[1] is not None else s['s']), float(w[2] if w[2] is not None else s['e'])) for w in s['w']]
    return out
def read_psv(p, cols):
    rows = []
    for ln in open(p, encoding='utf8'):
        ln = ln.rstrip('\n')
        if not ln.strip() or ln.startswith('#'): continue
        c = [x.strip() for x in ln.split('|')]
        if len(c) != len(cols): raise ValueError(f'{p}: {len(c)} columns, need {len(cols)}: {ln[:80]}')
        rows.append(dict(zip(cols, c)))
    return rows
def build(video, d, words=None):
    P = read_psv(os.path.join(d, 'setups.psv'), COLS); W = load_words(words) if words else []; F = list(frames(video, 10, 360)); T = np.array([t for t, _ in F])
    meta = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels', '-of', 'json', video], capture_output=True, text=True, check=True).stdout)
    for a, b in zip(P, P[1:]):
        if abs(float(a['end']) - float(b['start'])) > .051: raise ValueError(f'gap/overlap between {a["setup"]} and {b["setup"]}')
    for r in P:
        s, e = float(r['start']), float(r['end']); ix = np.where((T >= s + .02) & (T < e - .02))[0]
        if not len(ix): ix = np.array([int(np.argmin(abs(T - (s + e) / 2)))])
        r['duration'] = round(e - s, 2); r['narration'] = ' '.join(w for w, a, b in W if s - .05 <= a < e - .05)
        mo = [motion(F[i][1], F[i + 1][1]) for i in ix[:-1]]; ok = [m for m in mo if m]
        r['zoom_pct_s'] = round(float(np.median([(m[0] - 1) * 1000 for m in ok])), 1) if ok else ''; r['pan_w_s'] = round(float(np.median([m[1] * 10 for m in ok])), 2) if ok else ''
        L = [look(F[i][1]) for i in ix[::max(1, len(ix) // 5)]]
        for k in L[0]: r[k] = round(float(np.mean([x[k] for x in L])), 2)
    with open(os.path.join(d, 'shot_breakdown.csv'), 'w', newline='', encoding='utf8') as fh:
        w = csv.DictWriter(fh, COLS[:4] + ['duration', 'narration'] + COLS[4:] + MEAS[2:]); w.writeheader(); w.writerows(P)
    shots = {}
    for r in P: shots.setdefault(r['shot'], []).append(r)
    D = [float(v[-1]['end']) - float(v[0]['start']) for v in shots.values()]; SD = [r['duration'] for r in P]
    trans = {}
    for v in shots.values(): trans[v[0]['transition_in']] = trans.get(v[0]['transition_in'], 0) + 1
    summ = dict(shots=len(shots), setups=len(P), shot_s=dict(median=round(float(np.median(D)), 2), min=round(min(D), 2), max=round(max(D), 2)), setup_s=dict(median=round(float(np.median(SD)), 2), min=min(SD), max=max(SD)), sizes={k: sum(r['size'] == k for r in P) for k in sorted({r['size'] for r in P})}, transitions=trans,
                words_per_s=round(len(W) / (W[-1][2] - W[0][1]), 2) if W else None, cuts_within_80ms_of_a_word=round(float(np.mean([min(abs(a - float(v[0]['start'])) for _, a, _ in W) <= .08 for v in list(shots.values())[1:]])), 2) if W else None)
    json.dump(dict(source=os.path.basename(video), probe=meta, summary=summ), open(os.path.join(d, 'video_metadata.json'), 'w'), indent=1)
    with open(os.path.join(d, 'timeline.md'), 'w', encoding='utf8') as fh:
        fh.write(f'# Timeline\n\nGenerated by `studio/film_analysis.py` from `setups.psv` (written after viewing every 10 fps sheet). Zoom, pan and luminance are measured.\n\n{len(shots)} edited shots, {len(P)} camera setups, median shot {summ["shot_s"]["median"]} s, median setup {summ["setup_s"]["median"]} s.\n\n')
        for k, v in shots.items():
            fh.write(f'## Shot {k}: {float(v[0]["start"]):.2f}-{float(v[-1]["end"]):.2f} s (in: {v[0]["transition_in"]})\n\n')
            for r in v: fh.write(f'- **{r["setup"]}** {float(r["start"]):.1f}-{float(r["end"]):.1f} s, {r["size"]}, {r["movement"]} (zoom {r["zoom_pct_s"]} %/s, pan {r["pan_w_s"]} w/s). {r["visual_event"]}.' + (f' Narration: "{r["narration"]}"' if r['narration'] else '') + '\n')
            fh.write('\n')
    cp = os.path.join(d, 'crops.psv'); n = 0
    if os.path.exists(cp):
        od = os.path.join(d, 'reference_crops'); os.makedirs(od, exist_ok=True); c = cv2.VideoCapture(video); fps = c.get(cv2.CAP_PROP_FPS)
        for r in read_psv(cp, ['name', 't', 'box', 'shows']):
            c.set(cv2.CAP_PROP_POS_FRAMES, round(float(r['t']) * fps)); ok, f = c.read()
            if not ok: raise ValueError(f'crop {r["name"]}: no frame at {r["t"]}')
            x0, y0, x1, y1 = (float(v) for v in r['box'].split(',')); H, Wd = f.shape[:2]; cv2.imwrite(os.path.join(od, f'{r["name"]}_{float(r["t"]):.1f}s.jpg'), f[int(y0 * H):int(y1 * H), int(x0 * Wd):int(x1 * Wd)], [cv2.IMWRITE_JPEG_QUALITY, 82]); n += 1
    return summ, n
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'sheets': print(len(sheets(a[2], a[3])), 'sheets')
    elif a[1] == 'cuts': [print(*c) for c in cuts(a[2])]
    elif a[1] == 'build': print(json.dumps(build(a[2], a[3], a[4] if len(a) > 4 else None), indent=1))
