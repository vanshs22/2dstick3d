#!/usr/bin/env python3
"""Reference-shot database (Part 2D): one record per reference shot, joined from three sources, plus the camera-grammar table.
  1. docs/reference_analysis/SHOT_BY_SHOT_REFS.md : narration, location, characters, action, size/angle/move, purpose (viewed by eye)
  2. <refs>/<clip>/breakdown.json (rea-video)       : start/end, transition, measured framing (subject share, centre) and camera motion
  3. <refs>/<clip>/shots/shot_###_first.jpg         : measured look (ref_side.stats + main colours + horizon row)
and the planned shot in our film that uses it (ref_side.PAIRS + film_spec/wrong_way/shots.json 'ref').
usage: ref_db.py <refs_root> <out.json> <out_table.md>
Height/angle/lens/move columns are parsed from the viewed size-angle-move text (keywords), not measured: see LENS/HEIGHT below."""
import sys, os, json, re
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
sys.path.insert(0, HERE)
from ref_side import stats, PAIRS

CLIPS = {'Slip coach': 'train', "Dad's rules": 'car', 'Time-slows test': 'sci'}
SIZES = [('ECU', 'ECU'), ('EWS', 'EWS'), ('MCU', 'MCU'), ('MS', 'MS'), ('CU', 'CU'), ('WS', 'WS'), ('insert', 'ECU'), ('aerial', 'EWS')]
HEIGHT = [('aerial', 'aerial'), ('overhead', 'aerial'), ('high', 'elevated'), ('low', 'low/ground'), ('ground', 'low/ground'), ('eye', 'eye level')]
ANGLE = [('overhead', 'overhead'), ('profile', 'side'), ('side', 'side'), ('alongside', 'side'), ('three-quarter', 'three-quarter'), ('3/4', 'three-quarter'), ('pov', 'POV'), ('front', 'front'), ('head-on', 'front'), ('toward', 'front')]
MOVE = [('track', 'tracking'), ('dolly', 'dolly'), ('push', 'push-in'), ('pull', 'pull-out'), ('pan', 'pan'), ('tilt', 'tilt'), ('orbit', 'orbit'), ('crane', 'crane'), ('drift', 'drift'), ('whip', 'whip pan'), ('shake', 'handheld'), ('static', 'static')]
LENS = {'ECU': 'macro/tele feel', 'CU': 'normal-tele (50-85 mm)', 'MCU': 'normal (40-60 mm)', 'MS': 'normal (35-50 mm)', 'WS': 'wide (24-35 mm)', 'EWS': 'wide (18-28 mm)'}

def pick(text, table, default):
    t = text.lower()
    for k, v in table:
        if k.lower() in t: return v
    return default

def parse_md(path):
    rows, clip = [], None
    for ln in open(path, encoding='utf-8'):
        m = re.match(r'^## (.+?) \(', ln)
        if m: clip = CLIPS.get(m.group(1).strip()); continue
        if clip and re.match(r'^\| \d{3} ', ln):
            c = [x.strip() for x in ln.strip().strip('|').split('|')]
            if len(c) >= 9: rows.append(dict(clip=clip, n=c[0], start=float(c[1]), dur=float(c[2]), narration=c[3], location=c[4], characters=c[5], action=c[6], sam=c[7], purpose=c[8]))
    return rows

def colours(im, k=4):
    q = im.convert('RGB').resize((90, 160)).quantize(colors=k, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:k * 3]; cnt = sorted(q.getcolors(), reverse=True)
    return [dict(hex='#%02x%02x%02x' % tuple(pal[i * 3:i * 3 + 3]), share=round(n / (90 * 160), 3)) for n, i in cnt]

def horizon(im):
    """row (0 top .. 1 bottom) with the strongest mean vertical brightness change in the upper 60 %: a crude sky/ground line; None when weak"""
    a = np.asarray(im.convert('L').resize((90, 160))).astype(np.float32)
    g = np.abs(np.diff(a.mean(1)))[:96]; i = int(g.argmax())   # top 60 %: the burnt-in captions sit at 0.62-0.78 and win otherwise
    return round((i + 1) / 160, 3) if g[i] > 6 else None

def main():
    refs, out_json, out_md = sys.argv[1:4]
    rows = parse_md(os.path.join(ROOT, 'docs', 'reference_analysis', 'SHOT_BY_SHOT_REFS.md'))
    bd = {c: {s['index']: s for s in json.load(open(os.path.join(refs, c, 'breakdown.json')))['shots']} for c in set(r['clip'] for r in rows) if os.path.exists(os.path.join(refs, c, 'breakdown.json'))}
    used = {}
    for ours, ref in PAIRS.items(): used.setdefault(ref, []).append(ours)
    spec = os.path.join(HERE, '..', 'film_spec', 'wrong_way', 'shots.json')
    if os.path.exists(spec):
        for s in json.load(open(spec))['shots']:
            if s.get('ref'): used.setdefault(s['ref'], [])
            if s.get('ref') and s['id'] not in used[s['ref']]: used[s['ref']].append(s['id'])
    db = []
    for r in rows:
        i = int(r['n']); b = bd.get(r['clip'], {}).get(i, {}); fr = (b.get('aspects') or {}).get('framing', {}).get('measured', {}); cm = (b.get('aspects') or {}).get('camera', {}).get('measured', {})
        nxt = bd.get(r['clip'], {}).get(i + 1, {})
        size = pick(r['sam'], SIZES, (fr.get('shot_size') or '?'))
        rec = dict(id=f"{r['clip']}/{r['n']}", clip=r['clip'], start=r['start'], end=round(r['start'] + r['dur'], 2), duration=r['dur'], size=size,
                   height=pick(r['sam'], HEIGHT, 'eye level'), angle=pick(r['sam'], ANGLE, 'three-quarter'), lens=LENS.get(size, '?'),
                   move=pick(r['sam'], MOVE, cm.get('move') or 'static'), subject=r['characters'] if r['characters'] not in ('none', '') else r['location'],
                   location=r['location'], action=r['action'], narration=r['narration'], purpose=r['purpose'], viewed=r['sam'],
                   subject_area=fr.get('area'), subject_centre=[fr.get('center_x'), fr.get('center_y')] if fr else None,
                   transition=nxt.get('transition_in', 'end'), used_by=used.get(f"{r['clip']}/{r['n']}", []))
        f = os.path.join(refs, r['clip'], 'shots', f"shot_{r['n']}_first.jpg")
        if os.path.exists(f):
            im = Image.open(f); rec.update(frame=f"{r['clip']}/shots/shot_{r['n']}_first.jpg", look={k: round(v, 3) for k, v in stats(im).items() if not isinstance(v, list)}, colours=colours(im), horizon=horizon(im))
        db.append(rec)
    json.dump(dict(source='SHOT_BY_SHOT_REFS.md + rea-video breakdown + first frames', shots=db), open(out_json, 'w'), indent=1)
    with open(out_md, 'w') as f:
        f.write('| shot | start-end s | dur s | size | height | angle | lens feel | move | subject | composition (measured) | action | transition | used by |\n|' + '---|' * 13 + '\n')
        for r in db:
            comp = f"subject {r['subject_area']:.2f} of frame at ({r['subject_centre'][0]:.2f},{r['subject_centre'][1]:.2f})" if r.get('subject_area') is not None and None not in r['subject_centre'] else '-'
            if r.get('horizon'): comp += f"; horizon {r['horizon']:.2f}"
            f.write(f"| {r['id']} | {r['start']:.1f}-{r['end']:.1f} | {r['duration']:.1f} | {r['size']} | {r['height']} | {r['angle']} | {r['lens']} | {r['move']} | {r['subject'][:40]} | {comp} | {r['action'][:50]} | {r['transition']} | {', '.join(r['used_by']) or '-'} |\n")
    print(out_json, len(db), 'shots')

if __name__ == '__main__': main()
