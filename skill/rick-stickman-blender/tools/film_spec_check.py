"""Schema + continuity check for a shared film spec directory (film/<id>/*.json). Plain Python, no Blender. Exit 1 on any error.
Checks: required files and fields, types, shot ids sequential, timing contiguous, narration pace, every character known, every shot has a
visual objective + camera + must_see, actors have a face target or a seat, keyframe names unique, story facts carry a source URL.
Usage: python3 film_spec_check.py <film dir>"""
import json, os, sys
REQ_FILES = ['story.json', 'narration.json', 'characters.json', 'locations.json', 'props.json', 'scenes.json', 'shots.json', 'camera.json', 'lighting.json', 'render_config.json']
SHOT = dict(id=str, scene=str, narration=str, start=(int, float), duration=(int, float), location=str, characters=dict, size=str, angle=str, movement=str,
            camera=dict, visual_objective=str, state=dict, must_see=list, keys=list, composition=str, transition=str, lighting=str)
SIZES = {'EWS', 'WS', 'MS', 'MCU', 'CU', 'ECU'}
def check(d):
    err, warn = [], []
    for f in REQ_FILES:
        if not os.path.exists(os.path.join(d, f)): err.append(f'missing {f}')
    if err: return err, warn
    J = lambda n: json.load(open(os.path.join(d, n)))
    st, sp, ch, loc = J('story.json'), J('shots.json'), J('characters.json'), J('locations.json')
    for k in ('title', 'logline', 'facts', 'structure'):
        if not st.get(k): err.append(f'story.json: missing {k}')
    for i, fct in enumerate(st.get('facts', [])):
        if not str(fct.get('source', '')).startswith('http'): err.append(f'story fact {i}: no source URL')
    t = 0.0
    for i, s in enumerate(sp['shots']):
        sid = s.get('id', f'#{i}')
        for k, ty in SHOT.items():
            if k not in s: err.append(f'{sid}: missing {k}')
            elif not isinstance(s[k], ty): err.append(f'{sid}: {k} has type {type(s[k]).__name__}')
        if s.get('id') != f'shot_{i + 1:03d}': err.append(f'{sid}: id out of sequence')
        if abs(s.get('start', 0) - t) > 0.02: err.append(f'{sid}: starts at {s.get("start")} but previous shot ends at {t:.2f}')
        t = s.get('start', 0) + s.get('duration', 0)
        if s.get('size') not in SIZES: err.append(f'{sid}: size {s.get("size")} not in {sorted(SIZES)}')
        if s.get('location') not in loc: err.append(f'{sid}: unknown location {s.get("location")}')
        cam = s.get('camera', {})
        for k in ('loc', 'tgt', 'lens'):
            if k not in cam: err.append(f'{sid}: camera missing {k}')
        words = len(s.get('spoken', s.get('narration', '')).split()); dur = s.get('duration', 1)
        if dur > 1.2 and words / max(dur, 0.1) > 5.5: warn.append(f'{sid}: narration {words / dur:.1f} words/s (measured references: 3.6-3.9 over a film)')
        if dur > 5.5: warn.append(f'{sid}: {dur:.1f}s is long for this cut rhythm')
        if not s.get('must_see'): warn.append(f'{sid}: no must_see subjects (framing gate skipped)')
        for c, a in s.get('characters', {}).items():
            if c not in ch: err.append(f'{sid}: unknown character {c}')
            if not (a.get('seat') or a.get('cab') or ('pos' in a and 'face' in a)): err.append(f'{sid}: {c} needs pos+face, seat or cab')
        names = [k.get('name') for k in s.get('keys', [])]
        if len(names) != len(set(names)): err.append(f'{sid}: duplicate key names')
        if i and sp['shots'][i - 1].get('size') == s.get('size') and sp['shots'][i - 1].get('scene') == s.get('scene') and s.get('size') not in ('CU',):
            warn.append(f'{sid}: same size {s["size"]} as the previous shot in the scene (jump-cut risk)')
    if abs(t - sp.get('total_s', t)) > 0.05: err.append(f'shots.json total_s {sp.get("total_s")} != sum {t:.2f}')
    return err, warn
if __name__ == '__main__':
    e, w = check(sys.argv[1])
    for x in w: print('WARN', x)
    for x in e: print('ERROR', x)
    print(f'{len(e)} errors, {len(w)} warnings'); sys.exit(1 if e else 0)
