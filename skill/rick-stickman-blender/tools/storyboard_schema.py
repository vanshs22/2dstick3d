"""storyboard_schema: per-shot production fields + checks that every narration line has something to SEE. Pure python.
    python3 tools/storyboard_schema.py film/<id> [--fix-report out.md]       # exit 1 on any error
Per-shot fields (film_spec/SCHEMA.md): purpose, subject, action (character/object actions), environment, camera, emotion, composition, timing (start/duration),
transition, sfx, narration_relation (illustrates | contrasts | precedes | follows | none) and visual_event (what the viewer SEES that carries the narration line).
Legacy specs (shots.json written before this schema) are accepted: derive() maps visual_objective -> purpose/visual_event, must_see/characters -> subject, location -> environment."""
import json, os, re, sys

RELATIONS = {'illustrates', 'contrasts', 'precedes', 'follows', 'none'}
STOP = set('the a an and of to in on at it its was were is be been had has have with from by for as that this his her their they he she we you i or but not into out up down over after before then than so when while what which who how seconds second'.split())
REQ = ('purpose', 'subject', 'environment', 'camera', 'emotion', 'composition', 'transition', 'sfx', 'narration_relation', 'visual_event')


def words(t):
    return {w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP and len(w) > 2}


def stem(w):
    for suf in ('ing', 'ed', 'es', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3: return w[:-len(suf)]
    return w


def derive(s):
    """fill missing fields from legacy ones (returns a new dict + list of derived keys)"""
    o = dict(s); d = []
    def put(k, v):
        if k not in o or o[k] in (None, '', [], {}): o[k] = v; d.append(k)
    put('purpose', s.get('visual_objective', ''))
    put('subject', ', '.join(s.get('must_see', []) or list((s.get('characters') or {}).keys())) or s.get('visual_objective', '').split(':')[0])
    put('environment', s.get('location', ''))
    put('emotion', s.get('mood', '') or s.get('lighting', ''))
    put('sfx', [])
    put('narration_relation', 'illustrates' if s.get('narration') else 'none')
    put('visual_event', s.get('visual_objective', ''))
    return o, d


def event_overlap(s):
    """share of the narration's content words (stemmed) that appear in what the viewer sees: visual_event + visual_objective + composition + state + characters' actions"""
    nar = {stem(w) for w in words(s.get('narration', ''))}
    seen = ' '.join([str(s.get('visual_event', '')), str(s.get('visual_objective', '')), str(s.get('composition', '')), ' '.join(f'{k} {v}' for k, v in (s.get('state') or {}).items()),
                     ' '.join(f"{c} {a.get('act', '')} {a.get('expr', '')}" for c, a in (s.get('characters') or {}).items() if isinstance(a, dict))])
    sw = {stem(w) for w in words(seen)}
    return (len(nar & sw) / len(nar)) if nar else 1.0, sorted(nar - sw)


def check_shot(s, derived=False):
    """returns (errors, warns) for one shot dict"""
    err, warn = [], []; sid = s.get('id', '?'); s2, d = derive(s)
    if derived is False and d: warn.append(f'{sid}: legacy shot, derived {d}')
    for k in REQ:
        if s2.get(k) in (None, '', [], {}) and k not in ('sfx',): err.append(f'{sid}: missing {k}')
    if s2.get('narration_relation') not in RELATIONS: err.append(f'{sid}: narration_relation {s2.get("narration_relation")} not in {sorted(RELATIONS)}')
    if s2.get('narration'):
        if s2.get('narration_relation') == 'none': err.append(f'{sid}: has narration but narration_relation is none')
        ov, miss = event_overlap(s2)
        if 'visual_event' in d:       # legacy shot: nothing declares what the viewer sees at this line
            warn.append(f"{sid}: narration '{s2['narration'][:40]}' has no declared visual_event (word overlap with the shot description {ov * 100:.0f}%); write one")
        else:
            ve = str(s.get('visual_event', '')).strip()
            if len(ve.split()) < 4: err.append(f"{sid}: visual_event '{ve}' is too short to be an event (who/what does what, 4+ words)")
            elif ov < 0.2 and s2.get('narration_relation') == 'illustrates': warn.append(f"{sid}: visual_event shares {ov * 100:.0f}% of the narration's words; relation is 'illustrates', is it the right event? (unseen: {miss[:4]})")
    if s2.get('duration', 0) < 0.8: warn.append(f'{sid}: {s2.get("duration")}s is shorter than a readable shot')
    return err, warn


def check_film(d, report=None):
    sp = json.load(open(os.path.join(d, 'shots.json'))); err, warn = [], []; rows = []
    for s in sp['shots']:
        e, w = check_shot(s); err += e; warn += w; ov, miss = event_overlap(derive(s)[0]); rows.append((s['id'], s.get('narration', ''), ov, e))
    if report:
        L = ['# narration visual-event audit', '', '| shot | narration | overlap | verdict |', '|---|---|---|---|']
        for sid, n, ov, e in rows: L.append(f'| {sid} | {n[:60]} | {ov * 100:.0f}% | {"FAIL" if e else "ok"} |')
        open(report, 'w').write('\n'.join(L) + '\n')
    return err, warn


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; rep = sys.argv[sys.argv.index('--fix-report') + 1] if '--fix-report' in sys.argv else None
    if rep and rep in args: args.remove(rep)
    e, w = check_film(args[0], rep)
    for x in w[:5]: print('WARN', x)
    for x in e: print('ERROR', x)
    print(f'{len(e)} errors, {len(w)} warnings'); sys.exit(1 if e else 0)
