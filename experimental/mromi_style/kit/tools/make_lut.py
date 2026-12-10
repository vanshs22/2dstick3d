#!/usr/bin/env python3
"""Build the per-scene-kind colour LUTs (33^3 .cube) from the reference frames.   REALISM_PLAN 1.8

usage: tools/make_lut.py [--out assets/lut] --ours FAMILY=GLOB [--ours FAMILY=GLOB ...]
  --ours  neutral frames WE rendered (LUT off: `tools/looktest.sh <video> <dir> <frames> nolut`) for a LUT family; families without frames fall back to
          the pool of all of them. Families: day overcast golden interior dusk night (src/engine/look/lut.ts LUT_OF maps scene kinds to them).

What it does, per family:
  REFERENCE  every analysed reference video (refs/analysis/<name>.json + <name>_sheet_N.jpg: 8 shots per sheet, 3 frames per shot, 135x240 cells) gives
             per-shot lum / sat / warm (the measured numbers, RICK_MEASURED.md / STYLE_BIBLE.md); each shot goes to a family by those numbers:
               warm < -15: night (lum < 95) or dusk;  warm >= 40: golden;  warm 20..40: interior;  else sat < 60: overcast, else day.
             The pixels of the mid and late frame of those shots (label strip and caption band masked) give the family's luma quantiles, mean HSV
             saturation and the (Cb, Cr) tint of shadows / mids / highlights.
  OURS       the same statistics from our neutral frames.
  TRANSFER   tone: luma quantile matching (our CDF -> the reference quantile function), smoothed, slope-limited, blended 65 % toward the measured
             curve, black pinned to 0 and white to 1 (no lifted or tinted black), applied per channel;
             saturation: one vibrance-style factor (low-chroma pixels gain more) that lands our mean HSV saturation on the reference's;
             split tone: shadow / mid / highlight (Cb, Cr) shifts, 70 % of the gap, each clipped to +-0.035, weights vanish at pure black and white.
  The result is sampled on a 33^3 grid (red fastest) and written as <out>/<family>.cube, plus <out>/stats.json with every fitted number.
Checks (always run, assert): value range, NaN, monotone neutral ramp, black stays black, white stays white.
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.normpath(os.path.join(HERE, '../../../../refs/analysis'))
FAMILIES = ['day', 'overcast', 'golden', 'interior', 'dusk', 'night']
N = 33
W709 = np.array([0.2126, 0.7152, 0.0722])
E_CB = np.array([0.0, -0.18733, 1.8556]); E_CR = np.array([1.5748, -0.46813, 0.0])   # unit Cb / Cr as RGB offsets (as GradeEffect tintRGB)
CELL_W, CELL_H, LABEL, CAP = 135, 240, 16, (0.60, 0.80)   # contact sheet cell, label strip px, caption band (fraction of the cell)


def family_of(lum, sat, warm):
    if warm < -15: return 'night' if lum < 95 else 'dusk'
    if warm >= 40: return 'golden'
    if warm >= 20: return 'interior'
    return 'overcast' if sat < 60 else 'day'


def ref_pixels():
    """family -> (n, 3) float sRGB pixels from the reference contact sheets"""
    out = {f: [] for f in FAMILIES}; nshots = {f: 0 for f in FAMILIES}
    for jf in sorted(glob.glob(os.path.join(REFS, '*.json'))):
        d = json.load(open(jf))
        if not isinstance(d, dict) or 'shots' not in d: continue
        name = os.path.basename(jf)[:-5]
        sheets = {}
        for i, s in enumerate(d['shots']):
            if 'warm' not in s: continue
            k, row = divmod(i, 8)
            if k not in sheets:
                p = os.path.join(REFS, f'{name}_sheet_{k}.jpg')
                sheets[k] = np.asarray(Image.open(p).convert('RGB')) if os.path.exists(p) else None
            im = sheets[k]
            if im is None or im.shape[1] < 3 * CELL_W or im.shape[0] < (row + 1) * CELL_H: continue
            fam = family_of(s['lum'], s['sat'], s['warm']); nshots[fam] += 1
            for c in (1, 2):   # mid and late frame (the first is the dissolve in)
                cell = im[row * CELL_H + LABEL:(row + 1) * CELL_H, c * CELL_W:(c + 1) * CELL_W].astype(np.float64) / 255
                h = cell.shape[0]; a, b = int(CAP[0] * CELL_H) - LABEL, int(CAP[1] * CELL_H) - LABEL
                out[fam].append(np.concatenate([cell[:a], cell[b:h]]).reshape(-1, 3))
    return {f: np.concatenate(v) for f, v in out.items() if v}, nshots


def our_pixels(pattern):
    px = []
    for p in sorted(glob.glob(pattern)):
        im = Image.open(p).convert('RGB'); im = im.resize((im.width // 4, im.height // 4), Image.BILINEAR)
        a = np.asarray(im).astype(np.float64) / 255; h = a.shape[0]
        px.append(np.concatenate([a[:int(CAP[0] * h)], a[int(CAP[1] * h):]]).reshape(-1, 3))
    return np.concatenate(px) if px else None


def luma(c): return c @ W709
def hsv_s(c): m = c.max(-1); return np.where(m > 1e-4, (m - c.min(-1)) / np.maximum(m, 1e-4), 0)
def smooth(x, lo, hi): t = np.clip((x - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def zones(y):
    ws = 1 - smooth(y, 0, 0.55); wh = smooth(y, 0.45, 1); return ws, 1 - ws - wh, wh


def tints(c):
    """mean (Cb, Cr) of the shadow (Y<.25), mid (.35..65) and highlight (Y>.75) pixels"""
    y = luma(c); r = []
    for m in (y < 0.25, (y > 0.35) & (y < 0.65), y > 0.75):
        p = c[m] if m.sum() > 50 else c
        yy = luma(p); r.append([float(np.mean((p[:, 2] - yy) / 1.8556)), float(np.mean((p[:, 0] - yy) / 1.5748))])
    return np.array(r)


def stats(c):
    y = luma(c); P = np.linspace(0, 1, 513)
    return {'q': np.quantile(y, P), 'mean': float(y.mean()), 'std': float(y.std()), 'sat': float(hsv_s(c).mean()), 'tint': tints(c)}


def tone_curve(so, sr, alpha=0.65, sigma=0.05, slope=(0.55, 1.7)):
    """g(y): luma quantile matching ours -> reference on a 257 grid, smoothed, slope-limited, black 0 / white 1"""
    G = np.linspace(0, 1, 257); P = np.linspace(0, 1, 513)
    qo = np.maximum.accumulate(so['q'] + np.linspace(0, 1e-6, 513))
    u = np.interp(G, qo, P); t = np.interp(u, P, sr['q'])
    k = np.exp(-0.5 * (np.arange(-30, 31) / (sigma * 256)) ** 2); k /= k.sum()
    t = np.convolve(np.pad(t, 30, mode='edge'), k, mode='valid')
    t = np.maximum.accumulate(t); g = G + alpha * (t - G)
    d = np.clip(np.diff(g) * 256, *slope); g = np.concatenate([[0], np.cumsum(d) / 256]); g /= g[-1]
    return G, g


def apply_sat(c, s): return (lambda y: y[:, None] + (c - y[:, None]) * np.maximum(0, 1 + (s - 1) * (1 - hsv_s(c)))[:, None])(luma(c))


def apply_tint(c, d):
    y = luma(c); ws, wm, wh = zones(y); ws = ws * smooth(y, 0, 0.12); wh = wh * (1 - smooth(y, 0.96, 1)); wm = np.clip(wm, 0, 1) * smooth(y, 0, 0.12) * (1 - smooth(y, 0.96, 1))
    off = lambda t: t[0] * E_CB + t[1] * E_CR
    return c + ws[:, None] * off(d[0]) + wm[:, None] * off(d[1]) + wh[:, None] * off(d[2])


def fit(so, sr, ours):
    G, g = tone_curve(so, sr)
    tone = lambda c: np.interp(np.clip(c, 0, 1), G, g)
    c1 = tone(ours)
    lo, hi = 0.6, 1.8
    for _ in range(30):   # bisection: mean HSV saturation of our tone-mapped pixels -> the reference's
        s = (lo + hi) / 2
        if hsv_s(np.clip(apply_sat(c1, s), 0, 1)).mean() < sr['sat']: lo = s
        else: hi = s
    s = float(np.clip((lo + hi) / 2, 0.7, 1.4))
    c2 = np.clip(apply_sat(c1, s), 0, 1)
    d = np.clip(0.7 * (sr['tint'] - tints(c2)), -0.035, 0.035)
    return (G, g, s, d), np.clip(apply_tint(c2, d), 0, 1)


def transform(c, p):
    G, g, s, d = p
    return np.clip(apply_tint(np.clip(apply_sat(np.interp(np.clip(c, 0, 1), G, g), s), 0, 1), d), 0, 1)


def write_cube(path, p, title):
    ax = np.linspace(0, 1, N); B, Gg, R = np.meshgrid(ax, ax, ax, indexing='ij')   # blue slowest, red fastest
    out = transform(np.stack([R, Gg, B], -1).reshape(-1, 3), p)
    with open(path, 'w') as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n'); np.savetxt(f, out, fmt='%.5f')
    return out


def check(out, name):
    assert out.shape == (N ** 3, 3) and np.isfinite(out).all() and out.min() >= 0 and out.max() <= 1, name + ': range/NaN'
    ramp = transform(np.repeat(np.linspace(0, 1, 65)[:, None], 3, 1), PARAMS[name]); yr = luma(ramp)
    assert (np.diff(yr) > -1e-4).all(), name + ': neutral ramp not monotone'
    assert ramp[0].max() <= 0.003, f'{name}: black lifted/tinted {ramp[0]}'
    assert ramp[-1].min() >= 0.985, f'{name}: white not white {ramp[-1]}'


PARAMS = {}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.join(HERE, '../assets/lut')); ap.add_argument('--ours', action='append', default=[])
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    R, nshots = ref_pixels(); mine = {}
    for o in a.ours:
        f, pat = o.split('=', 1); px = our_pixels(pat)
        if px is None: sys.exit(f'no frames for {o}')
        mine[f] = px
    if not mine: sys.exit('give at least one --ours FAMILY=GLOB')
    pool = np.concatenate(list(mine.values())); report = {}
    for fam in FAMILIES:
        if fam not in R: sys.exit(f'no reference pixels for {fam}')
        ours = mine.get(fam, pool); so, sr = stats(ours), stats(R[fam])
        PARAMS[fam], after = fit(so, sr, ours); sa = stats(after)
        out = write_cube(os.path.join(a.out, fam + '.cube'), PARAMS[fam], f'rick-stickman-3d {fam} (make_lut.py)'); check(out, fam)
        G, g, s, d = PARAMS[fam]
        report[fam] = {'ref_shots': nshots[fam], 'ours_frames_from': 'family' if fam in mine else 'pool',
                       'lum_mean': {'ours': so['mean'], 'ref': sr['mean'], 'after': sa['mean']}, 'lum_std': {'ours': so['std'], 'ref': sr['std'], 'after': sa['std']},
                       'sat_mean': {'ours': so['sat'], 'ref': sr['sat'], 'after': sa['sat']}, 'sat_factor': s,
                       'tint_shadow_mid_high_CbCr': {'ref': sr['tint'].round(4).tolist(), 'ours': so['tint'].round(4).tolist(), 'after': sa['tint'].round(4).tolist(), 'shift': d.round(4).tolist()},
                       'curve_at_0.1_0.25_0.5_0.75_0.9': [round(float(np.interp(x, G, g)), 4) for x in (0.1, 0.25, 0.5, 0.75, 0.9)]}
        print(f"{fam:9s} ref shots {nshots[fam]:3d}  luma mean ours {so['mean']:.3f} -> {sa['mean']:.3f} (ref {sr['mean']:.3f})  std {so['std']:.3f} -> {sa['std']:.3f} (ref {sr['std']:.3f})  "
              f"sat {so['sat']:.3f} -> {sa['sat']:.3f} (ref {sr['sat']:.3f}, x{s:.2f})")
    json.dump(report, open(os.path.join(a.out, 'stats.json'), 'w'), indent=1)
    print('wrote', len(FAMILIES), 'cubes to', a.out)
