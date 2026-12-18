#!/usr/bin/env python3
"""REF | OURS side-by-side sheets: each of our storyboard frames next to the reference frame it must match, plus a few numbers.
usage: ref_side.py <ours_dir> <refs_dir> <out.jpg> [--film <film dir>] [--sb <storyboard dir>] [--human human.json] [--cols 3]
  ours_dir : our frames (shot_###.png)
  refs_dir : rea-video output root (<clip>/shots/shot_###_first.jpg), e.g. /tmp/refs3/out
  --film   : pairs come from the film's shots.json 'ref' field (every shot); without it the PAIRS table below is used
  --sb     : storyboard dir; its metadata/render_log.json gives our subject box (screen size and position)
  --human  : {"shot_001": "note"}: the human visual assessment printed under each pair
Metrics per frame: saturation, brightness, warm share, colour distribution (12-bin hue histogram weighted by saturation, compared by histogram intersection),
detail density (mean gradient), sky share, horizon row, foreground / midground / background balance (share of detail in the bottom, middle, top third),
subject size and screen position (ours: render-log subject box; ref: rea-video breakdown framing). Green = within tolerance, red = outside.
Numbers alone do not pass a pair: the human assessment line is part of the result."""
import sys, os, json, math, argparse, textwrap
import numpy as np
from PIL import Image, ImageDraw

PAIRS = {   # our shot -> reference shot that sets its look (picked by size, subject and set)
    'shot_001': 'car/001',   # aerial over a crossing, fields
    'shot_003': 'train/013', # train in an autumn landscape, hills
    'shot_005': 'car/002',   # people beside a car on grass
    'shot_008': 'train/031', # train on a viaduct, dense autumn forest
    'shot_009': 'train/007', # MCU at a window, warm interior light
    'shot_014': 'train/024', # crew through the cab window
    'shot_016': 'train/022', # people by the track, trees, depth
    'shot_024': 'train/004', # wide warm establishing
}

def stats(im):
    a = np.asarray(im.convert('RGB').resize((180, 320))).astype(np.float32) / 255
    hsv = np.asarray(im.convert('RGB').resize((180, 320)).convert('HSV')).astype(np.float32) / 255
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    warm = ((h < 0.17) | (h > 0.95)) & (s > 0.25)
    gy = np.abs(np.diff(a.mean(2), axis=0)); gx = np.abs(np.diff(a.mean(2), axis=1))
    g = gy.mean() + gx.mean()
    top = hsv[:107]; sky = ((top[..., 0] > 0.5) & (top[..., 0] < 0.7) & (top[..., 2] > 0.55)).mean() / 3
    hist = np.bincount((h * 12).astype(int).clip(0, 11).ravel(), weights=s.ravel(), minlength=12); hist = hist / max(hist.sum(), 1e-6)
    d = gy[:, :-1] + gx[:-1, :]; thirds = [d[i * len(d) // 3:(i + 1) * len(d) // 3].mean() for i in range(3)]; tot = max(sum(thirds), 1e-6)
    return dict(sat=float(s.mean()), val=float(v.mean()), warm=float(warm.mean()), detail=float(g * 10), sky=float(sky),
                horizon=_horizon(a), bal_bg=float(thirds[0] / tot), bal_mid=float(thirds[1] / tot), bal_fg=float(thirds[2] / tot), hue_hist=[round(float(x), 4) for x in hist])

def _horizon(a):
    g = np.abs(np.diff(a.mean(2).mean(1)))[:int(len(a) * 0.6)]; i = int(g.argmax())
    return float((i + 1) / len(a)) if g[i] > 0.02 else -1.0

def hue_match(a, b): return float(np.minimum(np.array(a), np.array(b)).sum())   # histogram intersection, 1 = same palette

def refs_for(film):
    return {s['id']: s['ref'] for s in json.load(open(os.path.join(film, 'shots.json')))['shots'] if s.get('ref')}, {s['id']: s for s in json.load(open(os.path.join(film, 'shots.json')))['shots']}

def ref_framing(refs, ref):
    clip, n = ref.split('/'); f = os.path.join(refs, clip, 'breakdown.json')
    if not os.path.exists(f): return None
    for sh in json.load(open(f))['shots']:
        if sh['index'] == int(n):
            m = ((sh.get('aspects') or {}).get('framing') or {}).get('measured') or {}
            if m.get('area') is not None: return dict(area=m['area'], cx=m.get('center_x'), cy=m.get('center_y'))
    return None

def our_framing(sb, shot):
    f = os.path.join(sb, 'metadata', 'render_log.json') if sb else None
    if not f or not os.path.exists(f): return None
    for r in json.load(open(f)):
        if r['shot'] == shot and r.get('main') and r.get('gate'):
            bs = [g['bounds'] for g in r['gate'] if g.get('bounds')]
            if not bs: return None
            x0 = min(b[0] for b in bs); y0 = min(b[1] for b in bs); x1 = max(b[0] + b[2] for b in bs); y1 = max(b[1] + b[3] for b in bs)
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, 1), min(y1, 1)
            return dict(area=max(x1 - x0, 0) * max(y1 - y0, 0), cx=(x0 + x1) / 2, cy=(y0 + y1) / 2)
    return None

# --split: which reference frames are a FAIR comparison (same subject domain, so every metric applies) and which are STYLE-ONLY (different content: only grade metrics apply).
# component = the part of the pipeline that most plausibly causes a failing metric; a failure is never reported without it.
FAIR_CLIPS = {'train'}
STYLE_METRICS = ('sat', 'val', 'warm', 'palette')
COMPONENT = dict(sat='materials / vegetation colours / grade (run tools/grade_diagnosis.py to split it by stage)', val='exposure: sun strength, fill, grade', warm='sun colour / grade warm shift / material hues (grade_diagnosis.py)',
                 palette='hue mix: vegetation + material colours vs the reference hue histogram', detail='environment detail density: layers, foreground cover, texture scale', sky='sky share: camera pitch / horizon placement',
                 horizon='camera pitch and height', balance='composition: fg / mid / bg distribution of detail', subject_size='camera distance / lens', subject_pos='camera aim / screen offset')

TOL = dict(sat=0.15, val=0.15, warm=0.15, detail=0.25, sky=0.25)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ours'); ap.add_argument('refs'); ap.add_argument('out'); ap.add_argument('--film'); ap.add_argument('--sb')
    ap.add_argument('--human'); ap.add_argument('--cols', type=int, default=3); ap.add_argument('--pairs'); ap.add_argument('--split', action='store_true', help='score fair pairs on every metric, style-only pairs on grade metrics only, and name the causing component'); ap.add_argument('--fair-clips', default='train'); a = ap.parse_args()
    info = {}
    if a.film: pairs, info = refs_for(a.film)
    elif a.pairs: pairs = json.load(open(a.pairs))
    else: pairs = PAIRS
    human = json.load(open(a.human)) if a.human else {}
    W, H = 200, 356; rows = []; report = {}
    for shot, ref in pairs.items():
        po = os.path.join(a.ours, shot + '.png'); clip, n = ref.split('/'); pr = os.path.join(a.refs, clip, 'shots', f'shot_{n}_first.jpg')
        if not (os.path.exists(po) and os.path.exists(pr)): print('skip', shot, ref); continue
        A, B = Image.open(pr).convert('RGB'), Image.open(po).convert('RGB'); sa, sb_ = stats(A), stats(B)
        fa, fb = ref_framing(a.refs, ref), our_framing(a.sb, shot)
        m = {k: dict(ref=round(sa[k], 3), ours=round(sb_[k], 3), ok=abs(sb_[k] - sa[k]) <= TOL[k] * max(sa[k], 0.05)) for k in TOL}
        hm = hue_match(sa['hue_hist'], sb_['hue_hist']); m['palette'] = dict(ref=1.0, ours=round(hm, 2), ok=hm >= 0.55)
        if sa['horizon'] >= 0 or sb_['horizon'] >= 0: m['horizon'] = dict(ref=round(sa['horizon'], 2), ours=round(sb_['horizon'], 2), ok=abs(sa['horizon'] - sb_['horizon']) <= 0.15)
        bal = sum(abs(sa[k] - sb_[k]) for k in ('bal_bg', 'bal_mid', 'bal_fg')) / 2; m['balance'] = dict(ref=[round(sa[k], 2) for k in ('bal_bg', 'bal_mid', 'bal_fg')], ours=[round(sb_[k], 2) for k in ('bal_bg', 'bal_mid', 'bal_fg')], ok=bal <= 0.2)
        if fa and fb:
            m['subject_size'] = dict(ref=round(fa['area'], 2), ours=round(fb['area'], 2), ok=abs(fa['area'] - fb['area']) <= 0.25 or (fa['area'] > 0 and 0.5 <= fb['area'] / fa['area'] <= 2.0))
            dp = math.hypot(fa['cx'] - fb['cx'], fa['cy'] - fb['cy']); m['subject_pos'] = dict(ref=[round(fa['cx'], 2), round(fa['cy'], 2)], ours=[round(fb['cx'], 2), round(fb['cy'], 2)], ok=dp <= 0.25)
        fair = clip in set(a.fair_clips.split(','))
        scored = {k: v for k, v in m.items() if (not a.split) or fair or k in STYLE_METRICS}
        score = sum(v['ok'] for v in scored.values()) / len(scored)
        report[shot] = dict(ref=ref, size=info.get(shot, {}).get('size'), metrics=m, score=round(score, 2), human=human.get(shot, ''))
        if a.split: report[shot].update(split='fair' if fair else 'style_only', failing={k: COMPONENT.get(k, '?') for k, v in scored.items() if not v['ok']})
        tile = Image.new('RGB', (2 * W + 6, H + 100), 'white'); tile.paste(A.resize((W, H)), (0, 0)); tile.paste(B.resize((W, H)), (W + 6, 0))
        d = ImageDraw.Draw(tile); d.text((4, H + 3), f"REF {ref}", fill='black'); d.text((W + 10, H + 3), f"OURS {shot[-3:]} {info.get(shot, {}).get('size', '')}  match {score:.0%}", fill='black')
        bad = [k for k, v in m.items() if not v['ok']]; d.text((4, H + 16), 'off: ' + (', '.join(bad) if bad else 'none'), fill='red' if bad else 'green')
        d.text((4, H + 30), textwrap.fill(human.get(shot, '(no human note)'), 62)[:330], fill='#222')
        rows.append(tile)
    if not rows: sys.exit('no pairs found')
    cols = a.cols; tw, th = rows[0].size; S = Image.new('RGB', (cols * tw, ((len(rows) + cols - 1) // cols) * th), 'white')
    for i, t in enumerate(rows): S.paste(t, ((i % cols) * tw, (i // cols) * th))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); S.save(a.out, quality=88); json.dump(report, open(os.path.splitext(a.out)[0] + '.json', 'w'), indent=1)
    print(a.out, len(rows), 'pairs, mean match', round(sum(r['score'] for r in report.values()) / len(report), 2))
    if a.split:
        for grp in ('fair', 'style_only'):
            g = [r for r in report.values() if r.get('split') == grp]
            if g:
                print(f'  {grp}: {len(g)} pairs, mean match {sum(r["score"] for r in g) / len(g):.2f}; metric means ours vs ref:', {k: (round(sum(r['metrics'][k]['ours'] for r in g) / len(g), 2), round(sum(r['metrics'][k]['ref'] for r in g) / len(g), 2)) for k in STYLE_METRICS + ('detail',) if k in g[0]['metrics'] and not isinstance(g[0]['metrics'][k]['ours'], list)})
                cnt = {}
                for r in g:
                    for k in r['failing']: cnt[k] = cnt.get(k, 0) + 1
                for k, n in sorted(cnt.items(), key=lambda x: -x[1]): print(f'    {k} fails in {n}/{len(g)} -> {COMPONENT.get(k)}')

if __name__ == '__main__': main()
