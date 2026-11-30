#!/usr/bin/env python3
"""Aggregate analyze_ref.py JSONs into one table + shot-template JSON.
usage: python3 aggregate.py refs/analysis out.md out_templates.json [name_prefix_filter...]"""
import json, glob, sys, os, numpy as np

src, md, tpl = sys.argv[1], sys.argv[2], sys.argv[3]
flt = sys.argv[4:]
files = [f for f in sorted(glob.glob(f'{src}/*.json')) if not flt or any(os.path.basename(f).startswith(p) for p in flt)]
rows, allshots = [], []
for f in files:
    d = json.load(open(f)); s = d['summary']; sh = d['shots']
    rows.append(s)
    for x in sh: x['video'] = s['name']; allshots.append(x)

def med(k, xs): v = [x[k] for x in xs if k in x]; return round(float(np.median(v)), 2) if v else None
out = ['| video | dur | shots | median shot | max | dissolves | hard cuts | moving | push | pull | lum | sat |', '|' + '---|' * 12]
for s in rows:
    hc = s['shots'] - 1 - s.get('dissolves', 0)
    out.append(f"| {s['name']} | {s['dur']} | {s['shots']} | {s['shot_median']} | {s['shot_max']} | {s.get('dissolves', 0)} | {hc} | {s['moving_frac']} | {s['push_frac']} | {s['pull_frac']} | {s['lum']} | {s['sat']} |")
out.append(f"| **median** | {med('dur', rows)} | {med('shots', rows)} | {med('shot_median', rows)} | {med('shot_max', rows)} | {med('dissolves', rows)} | | {med('moving_frac', rows)} | {med('push_frac', rows)} | {med('pull_frac', rows)} | {med('lum', rows)} | {med('sat', rows)} |")

z = np.array([x['zoom_total'] for x in allshots]); d = np.array([x['dur'] for x in allshots])
zps = np.array([x['zoom_per_s'] for x in allshots]); dof = np.array([x['dof'] for x in allshots])
roll = np.array([abs(x['roll_deg']) for x in allshots]); dec = np.array([x['zoom_decel'] for x in allshots if 'zoom_decel' in x])
kind = {}
for x in allshots: k = x['move'].split('+')[0]; kind[k] = kind.get(k, 0) + 1
out += ['', f'shots: {len(allshots)}; first move component: {kind}',
        f'shot duration p10/p50/p90: {np.percentile(d, [10, 50, 90]).round(2).tolist()} s',
        f'zoom per shot (scale change) p10/p50/p90: {np.percentile(z, [10, 50, 90]).round(2).tolist()}',
        f'|zoom| per second p50/p90: {np.percentile(np.abs(zps), [50, 90]).round(3).tolist()}',
        f'push shots decelerate (first-half/second-half speed) median: {round(float(np.median(dec)), 2) if len(dec) else None}',
        f'|roll| per shot p50/p90: {np.percentile(roll, [50, 90]).round(2).tolist()} deg',
        f'DOF index (edge/centre sharpness, <0.3 = strong blur) p25/p50/p75: {np.percentile(dof, [25, 50, 75]).round(2).tolist()}']
open(md, 'w').write('\n'.join(out) + '\n')
# shot templates: per video ordered list (position in video as 0..1) for shot-for-shot planning
T = {}
for s in rows:
    T[s['name']] = [dict(pos=round(x['t'] / s['dur'], 3), dur=x['dur'], into=x['into'], move=x['move'], zoom=x['zoom_total'],
                         roll=x['roll_deg'], dof=x['dof'], lum=x['lum'], warm=x['warm'], words=x['words'])
                    for x in allshots if x['video'] == s['name']]
json.dump(T, open(tpl, 'w'), indent=1)
print('\n'.join(out))
