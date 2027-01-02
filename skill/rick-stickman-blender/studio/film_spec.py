"""film_spec: compile + write + validate the canonical film specification (16 json files, one source for Blender and the kit). Pure python.
   compile_shots(world, shots) -> shots.json shots with solved cameras (camera_grammar.place), legacy fields (size/angle/must_see/...) so tools/film_spec_check + spec_to_kit also read them.
   write(canon, dir), validate(dir) -> (errors, warnings). Rejects missing or contradictory data BEFORE rendering."""
import json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, HERE)
import camera_grammar as cg, period_db as pdb
FILES = ['story', 'research', 'period', 'visual_bible', 'characters', 'locations', 'assets', 'props', 'scenes', 'shots', 'camera', 'animation', 'lighting', 'audio', 'subtitles', 'render_config']
LEGACY = ['narration']
ANGLE = {'EWS': 'high', 'HIGH': 'high', 'LOW': 'low'}
def _pts(world, name, loc):
    s = world['locations'][loc]['subjects']
    if name not in s: raise KeyError(f'subject {name} not in location {loc}')
    return [tuple(p) for p in s[name]]
def compile_shots(world, shots, aspect=9 / 16):
    out = []
    for s in shots:
        loc = s['location']; subj = s['subject']; pts = _pts(world, subj, loc)
        obj = s.get('object'); opts = world['locations'][loc]['subjects'].get(obj) if obj else None
        if opts and obj != subj and s['shot'] in ('WS', 'MWS', 'MS', 'TWO', 'OTS', 'HIGH'): pts = list(pts) + [tuple(q) for q in opts]   # the story object is framed WITH the person acting on it
        cam = cg.place(s['shot'], pts, az=s.get('az', 0), el=s.get('el', 2), aspect=aspect, purpose=s['purpose'], screen=tuple(s.get('screen', (0.5, 0.5))), lens=s.get('lens'))
        locd = world['locations'][loc]; notes = []; end = None
        if s.get('cam'): cam = _cam(s['cam'], s, aspect); end = _cam({**{k: v for k, v in s['cam'].items() if k not in s['to']}, **s['to']}, s, aspect) if s.get('to') else None
        if s.get('subject') in world['characters'] and world['characters'][s['subject']]['at'].get(loc) and s['shot'] in ('MWS', 'MS', 'MCU', 'CU', 'TWO', 'OTS') and not s.get('az_abs') and not s.get('cam'):
            st = world['characters'][s['subject']]['at'][loc]; fx, fy = st['face'][0] - st['pos'][0], st['face'][1] - st['pos'][1]
            if math.hypot(fx, fy) > 1e-3:   # character-facing: put the camera in front of where the character looks (3/4 view), never behind them. az: camera direction = (sin az, -cos az)
                base = math.degrees(math.atan2(fx, -fy)); off = max(-40.0, min(40.0, float(s.get('az', 25) or 25))); az2 = base + (off if abs(off) >= 15 else (25 if off >= 0 else -25))
                cam = cg.place(s['shot'], pts, az=az2, el=s.get('el', 2), aspect=aspect, purpose=s['purpose'], screen=tuple(s.get('screen', (0.5, 0.5))), lens=s.get('lens')); notes.append(f'camera faces character (az {az2:.0f})')
        if locd.get('bounds') and not s.get('cam'):
            cam, nt = cg.fit_in_bounds(cam, pts, locd['bounds']); notes += [nt] if nt else []
        ch = {}
        for cid, c in world['characters'].items():
            st = c['at'].get(loc)
            if not st: continue
            if s.get('agent') == cid or cid in s.get('cast', []) or (subj == cid): ch[cid] = dict(act=s['act'] if s.get('agent') == cid or subj == cid else 'stand', expr=s['expr'] if s.get('agent') == cid or subj == cid else 'neutral', pos=st['pos'], face=st['face'])
        if s.get('people') is not None: ch = {cid: dict({'act': 'idle', 'expr': 'neutral'}, **world['characters'].get(cid, {}).get('base', {}), **v) for cid, v in s['people'].items()}
        mv = s['move']; a = dict(loc=[round(v, 3) for v in cam['loc']], tgt=[round(v, 3) for v in cam['target']], lens=round(cam['lens'], 1), fstop=cam['fstop'], **({'focus': cam['focus']} if s.get('cam') and cam.get('focus') else {}), **({'roll': cam['roll']} if cam.get('roll') else {}))
        must = [subj] + ([s['agent']] if s.get('agent') and s['agent'] != subj and s['agent'] in ch and s['shot'] not in ('ECU', 'POV') else [])
        out.append(dict(id=s['id'], start=s['start'], duration=s['duration'], scene=s['scene'], location=loc, purpose=s['purpose'], visual_objective=s['purpose'], subject=subj, size=s['shot'] if s['shot'] in ('EWS', 'WS', 'MS', 'MCU', 'CU', 'ECU') else {'MWS': 'MS', 'HIGH': 'WS', 'LOW': 'WS', 'POV': 'MS', 'TWO': 'MS', 'OTS': 'MS'}[s['shot']],
            shot=s['shot'], angle=ANGLE.get(s['shot'], 'eye'), movement=mv, camera=a, camera_notes=notes, characters=ch, state=s.get('state', {}), must_see=must, keys=[], craft=s.get('craft', []), light_mod=s.get('light_mod'), sfx_fx=s.get('sfx_fx'), time_curve=s.get('time_curve'), still=s.get('still'), camera_path=[dict(t=k['t'], loc=[round(v, 3) for v in q['loc']], tgt=[round(v, 3) for v in q['target']], lens=round(q['lens'], 1), focus=q['focus'], pull=k.get('pull', False), on=k.get('focus')) for k in s['path'] for q in [_cam(k['cam'], s, aspect)]] if s.get('path') else None, settle=s.get('settle', False), energy=s.get('energy', 3), speaker=s.get('agent') if s.get('talk') else None, fx=s.get('fx') or [], talk=s.get('talk') or [], audio_lead=s.get('audio_lead', 0.0), camera_end=dict(loc=[round(v, 3) for v in end['loc']], tgt=[round(v, 3) for v in end['target']], lens=round(end['lens'], 1)) if end else None, assets=s.get('state_assets', []), spoken=s.get('spoken', s['narration']), notice=s.get('notice', ''), understand=s.get('understand', ''), change=s.get('change', ''), char_scale=locd.get('char_scale', 1.2 if locd.get('template') == 'env' else 1.0), composition=f"{s['shot']} subject at {tuple(s.get('screen', (0.5, 0.5)))}", transition=s['transition'], lighting=s.get('light') or world['locations'][loc].get('light', 'bright_day'),
            narration=s['narration'], overlay=s.get('overlay'), narration_i=s['narration_i'], holds=s.get('holds', []), narration_relation=s['narration_relation'], visual_event=s['visual_event'], sfx=s['sfx'], emotion=s['emotion'], role=s['role'], action=dict(agent=s.get('agent'), act=s['act'], object=s.get('object'), event=s['visual_event'])))
        import cine; beat = s.get('beat_intent') or cine.beat_of(out[-1]['size'], mv)   # every shot is on the beat table: lens, path and easing come from studio/cine.py
        env = (locd.get('template_opts') or {}).get('env') or {}; import env_builders as eb; bd = locd.get('bounds') or (eb.layout(env['kind'])['bounds'] if env.get('kind') in eb.ROOMS else None)
        out[-1].update(beat_intent=beat, camera_path=cine.path_of(beat, a, s['duration'], bounds=bd))
    return out
TOP = 17   # degrees
def from_above(shots):
    """people are drawn cards that turn to the camera: from steeper than TOP degrees over a head they look like paper dolls lying down. Checked for every person, at both ends of the move"""
    bad = []
    for s in shots:
        for cid, c in s['characters'].items():
            p = list(c['pos']) + [0, 0]; hz = p[2] + 1.3 * s.get('char_scale', 1.2); e = max([-90.0] + [math.degrees(math.atan2(q['loc'][2] - hz, math.hypot(q['loc'][0] - p[0], q['loc'][1] - p[1]))) for q in (s['camera'], s.get('camera_end'), *(s.get('camera_path') or [])) if q and ('tgt' not in q or any(cg.in_frame(dict(loc=q['loc'], target=q['tgt'], lens=q['lens'], aspect=9 / 16), [p[0], p[1], p[2] + z]) for z in (.1, 1.6)))])   # who is outside the frame does not matter
            if e > TOP: bad.append((e, s['id'], cid))
    return [f'{i} looks down on {c} by {e:.0f} degrees (at most {TOP}): lower the camera, step back, or show the place without people' for i in dict.fromkeys(b[1] for b in bad) for e, _, c in [max(b for b in bad if b[1] == i)]]
def _cam(c, s, aspect):
    """a director's explicit camera: {crane: (near, far, {opts})} or loc / target / lens / fstop / focus_on"""
    if c.get('crane'): n, f, o = c['crane']; return cg.crane(n, f, aspect=aspect, purpose=s['purpose'], **o)
    fo = c.get('focus_on', c['target']); return dict(shot=s['shot'], loc=tuple(c['loc']), target=tuple(c['target']), lens=c['lens'], fstop=c.get('fstop', cg.SHOTS[s['shot']]['dof']), focus=round(math.dist(c['loc'], fo), 3), aspect=aspect, purpose=s['purpose'], roll=c.get('roll', 0))
def animation_tracks(shots):
    A = {}
    for s in shots:
        tr = dict(characters={c: dict(act=v['act'], expr=v['expr'], t0=0.0, t1=s['duration'], anticipation=0.12 if v['act'] not in ('stand',) else 0.0) for c, v in s['characters'].items()},
                  camera=dict(move=s['movement'], ease='smooth', start=s['camera']['loc'], end=(s.get('camera_end') or {}).get('loc') or _end(s['camera'], s['movement']), end_target=(s.get('camera_end') or {}).get('tgt'), end_lens=(s.get('camera_end') or {}).get('lens')), objects=[], environment=[])
        for c, v in s['characters'].items():   # four-phase keys for every named action (tools/actions.py)
            if v.get('action'):
                import actions; h = v.get('hands') or {}; tg = next((q for q in h.values() if not isinstance(q, dict)), None)
                tr['characters'][c].update(action=v['action'], storyboard_phase=v['phase'], keys=[dict(frame=f, **{k: w for k, w in q.items() if k not in ('action',)}) for f, q in actions.track(v['action'], 0.0, s['duration'], target=tg or [v['pos'][0] + .4, v['pos'][1], (v['pos'] + [0])[2] + 1.0])])
        for a in s.get('assets', []): tr['objects'].append(dict(id=a.get('id', a['kind']), kind=a['kind'], state=a.get('opts', {}), t0=0.0, t1=s['duration']))
        if s['action'].get('object'): tr['objects'].append(dict(id=s['action']['object'], event=s['action']['event'], t0=0.0, t1=s['duration'], ease='smooth'))
        A[s['id']] = tr
    return dict(fps=30, deterministic=True, shots=A)
def _end(cam, mv):
    if mv in ('push', 'track'): k = 0.88
    elif mv == 'crane': k = 1.0
    else: return cam['loc']
    l, t = cam['loc'], cam['tgt']; return [round(t[i] + (l[i] - t[i]) * k, 3) for i in range(3)]
def subtitles(story, wpl=7):
    out = []
    for n in story['narration']:
        ws = n['words']
        for j in range(0, len(ws), wpl): ch = ws[j:j + wpl]; out.append(dict(t0=ch[0]['t0'], t1=ch[-1]['t1'], text=' '.join(w['w'] for w in ch), words=ch))
    return dict(style='bottom third, white on dark 60%, word highlight on active word', lines=out)
def write(canon, d):
    os.makedirs(d, exist_ok=True)
    for f in FILES: json.dump(canon[f], open(os.path.join(d, f + '.json'), 'w'), indent=1, default=str)
    json.dump(dict(shots=[], total_s=0), open(os.path.join(d, '_tmp'), 'w')); os.remove(os.path.join(d, '_tmp'))
    sh = canon['shots']; json.dump(dict(shots=sh, total_s=round(sh[-1]['start'] + sh[-1]['duration'], 3)), open(os.path.join(d, 'shots.json'), 'w'), indent=1)
    json.dump(canon['story']['narration'], open(os.path.join(d, 'narration.json'), 'w'), indent=1)
    json.dump({c['id']: c for c in canon['characters']} if isinstance(canon['characters'], list) else canon['characters'], open(os.path.join(d, 'characters.json'), 'w'), indent=1)
    json.dump({l['id']: l for l in canon['locations']} if isinstance(canon['locations'], list) else canon['locations'], open(os.path.join(d, 'locations.json'), 'w'), indent=1)
def validate(d):
    import film_spec_check as fsc
    err, warn = [], []; J = {}
    for f in FILES + LEGACY:
        p = os.path.join(d, f + '.json')
        if not os.path.exists(p): err.append(f'missing {f}.json'); continue
        try: J[f] = json.load(open(p))
        except Exception as e: err.append(f'{f}.json invalid json: {e}')
    if err: return err, warn
    year = J['period']['year']; locs = J['locations']; chs = J['characters']; shots = J['shots']['shots']; T = J['shots']['total_s']
    for k in ('year', 'era', 'light', 'transport', 'clothing'):
        if k not in J['period']: err.append(f'period.json: missing {k}')
    if not J['research'].get('references'): err.append('research.json: no references')
    for r in J['research'].get('references', []):
        for k in ('source', 'date', 'context', 'object', 'relevance', 'confidence', 'uncertainty'):
            if k not in r: err.append(f'research ref {r.get("source", "?")}: missing {k}')
        if not str(r.get('source', '')).startswith('http'): err.append(f'research ref: source is not a URL: {r.get("source")}')
    for f in J['story']['facts']:
        if f['status'] != 'verified' and not f.get('uncertainty'): err.append(f'fact {f["id"]}: status {f["status"]} needs an uncertainty note')
    for e in [x for a in J['assets']['assets'] for x in pdb.check_kinds([a['kind']], a.get('year', year))] + pdb.check_kinds([p['kind'] for p in J['props']['props']], year): (err if e.startswith('ANACH') else warn).append('assets/props: ' + e)
    for e in pdb.check_text(' '.join(n['text'] for n in J['story']['narration']), year): err.append('narration: ' + e)
    try: import lighting_rigs as lr; rigs = set(lr.RIGS)
    except Exception: rigs = None
    for s in shots:
        if s['location'] not in locs: err.append(f'{s["id"]}: unknown location {s["location"]}')
        for c in s['characters']:
            if c not in chs: err.append(f'{s["id"]}: unknown character {c}')
        if not s.get('visual_event') or len(s['visual_event'].split()) < 3: err.append(f'{s["id"]}: no visual event')
        if rigs and s['lighting'] not in rigs: err.append(f'{s["id"]}: lighting rig {s["lighting"]} not in lighting_rigs.RIGS')
        if s['camera']['lens'] < 10 or s['camera']['lens'] > 200: err.append(f'{s["id"]}: lens {s["camera"]["lens"]}')
        if s['duration'] <= 0: err.append(f'{s["id"]}: duration')
    nar_end = J['story']['narration'][-1]['t1']
    if T + 0.6 < nar_end: err.append(f'shots end {T}s before the narration ends {nar_end}s')
    cover = {i for s in shots for i in [s['narration_i'], *s.get('holds', [])]}
    for n in J['story']['narration']:
        if n['i'] not in cover: err.append(f'narration line {n["i"]} has no shot')
    if not J['subtitles'].get('lines'): err.append('subtitles empty')
    for a in J['audio'].get('events', []):
        if a['shot'] not in {s['id'] for s in shots}: err.append(f'audio event references unknown shot {a["shot"]}')
    if set(J['animation']['shots']) != {s['id'] for s in shots}: err.append('animation.json does not cover exactly the shots')
    for k in ('width', 'height', 'fps'):
        if k not in J['render_config']: err.append(f'render_config: missing {k}')
    # legacy check (also what the kit converter needs); its story/fact rules are kept
    e2, w2 = fsc.check(d); err += ['legacy: ' + x for x in e2]; warn += ['legacy: ' + x for x in w2]
    return err, warn
if __name__ == '__main__':
    e, w = validate(sys.argv[1])
    for x in w: print('WARN', x)
    for x in e: print('ERROR', x)
    print(f'{len(e)} errors, {len(w)} warnings'); sys.exit(1 if e else 0)
