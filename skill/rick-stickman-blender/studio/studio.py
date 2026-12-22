"""studio: production manager CLI for the universal film studio. Pure python (no bpy). Stages follow docs/UNIVERSAL_STUDIO_ARCHITECTURE.md.
   python3 studio/studio.py build  film_spec/<film>/make_story.py          # story -> research -> visual bible -> asset plan -> shots -> film/<id>/*.json (+ scene specs for Blender)
   python3 studio/studio.py check  film/<id>                               # film_spec.validate + qa_visual.spec_checks
   python3 studio/studio.py route  film/<id>                               # which skills the film needs, tools verified to exist
   python3 studio/studio.py sheet  film/<id> <images_dir> out.jpg          # labelled story contact sheet
 A film module (make_story.py) exports BRIEF, SCRIPT, BEATS, WORLD, REFS, NEEDS and calls studio.produce(...)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import direction, story_intel as si, period_db as pdb, shot_director as sd, visual_bible as vb, film_spec as fs, asset_plan as ap, costume, research, audio_plan, router, qa_visual, catalogue, voice
def produce(M, out):
    """M = module/namespace with BRIEF SCRIPT BEATS WORLD REFS NEEDS ROLES. Returns the canonical dict (and writes it)."""
    if hasattr(M, 'PLACES'): import auto_direct; M = auto_direct.apply(M, M.__file__); out = M.OUT
    B = M.BRIEF; year = B['year']
    takes = {t['text']: t for t in voice.load(out).values()}; story = si.develop(B, M.SCRIPT, M.BEATS, takes)
    period = pdb.spec(year, B['region'], B.get('period_notes', '')); period['verification'] = 'studio/period_db.py tables + film research/period_reference.json'
    cast, cinfo = costume.cast_for(year, M.ROLES)
    shots = sd.plan(story, M.BEATS); issues = sd.critique(shots) + (sd.rhythm(shots, story, B.get('rules', 2)) if B.get('rules', 2) > 1 else [])
    if issues: raise ValueError('shot director critique: ' + '; '.join(issues))
    world = dict(locations=M.WORLD['locations'], characters={c: dict(at=M.WORLD.get('stage', {}).get(c, {})) for c in M.ROLES})
    comp = fs.compile_shots(world, shots); high = fs.from_above(comp)
    if high and B.get('rules', 2) > 1: raise ValueError('camera: ' + '; '.join(high))
    lights = {s['id']: dict(rig=s['lighting'], sources=M.WORLD['locations'][s['location']].get('sources', [])) for s in comp}
    locs = {k: dict(id=k, **{a: b for a, b in v.items() if a != 'subjects'}, subjects=v['subjects']) for k, v in M.WORLD['locations'].items()}
    chars = {c: dict(id=c, **({'year': M.ROLES[c]['year']} if M.ROLES[c].get('year') else {}), role=M.ROLES[c].get('role', ''), costume=M.ROLES[c].get('costume', ''), cast=cast[c]['cast'], who=cast[c]['who'], age_range=M.ROLES[c].get('age', 'adult'), height_m=M.ROLES[c].get('height_m', 1.75), personality=M.ROLES[c].get('personality', ''), emotional_range=M.ROLES[c].get('range', ''),
        distinctive=M.ROLES[c].get('distinct', ''), period_context=f'{year}, {B["region"]}; wardrobe era {cinfo["era"]}') for c in M.ROLES}
    plan_ = ap.plan(M.NEEDS, year)
    assets = dict(assets=[dict(year=l.get('year', year), id=a['id'], kind=a['kind'], location=a['location'], at=a['at'], yaw=a.get('yaw', 0), opts=a.get('opts', {}), decision=next((d['decision'] for d in plan_ if d['id'] == a.get('need')), 'REUSE'), source='tools/period_assets.py / assets_lib.py') for l in M.WORLD['locations'].values() for a in l['assets'] + l.get('states', [])], decisions=plan_)
    props = dict(props=[dict(id=p['id'], kind=p['kind'], location=p['location'], at=p['at']) for l in M.WORLD['locations'].values() for p in l.get('props', [])])
    bible = vb.make(B, story, list(chars.values()), list(locs.values()), out)
    canon = dict(story=story, research=dict(references=M.REFS, claims=[f for f in story['facts']]), period=period, visual_bible=bible, characters=chars, locations=locs, assets=assets, props=props,
        scenes=dict(scenes=[dict(id=k, location=k, shots=[s['id'] for s in comp if s['location'] == k]) for k in locs]), shots=comp, camera=dict(shots={s['id']: s['camera'] for s in comp}, sensor_mm=24.9, aspect='9:16'),
        animation=fs.animation_tracks(comp), lighting=dict(shots=lights), audio=audio_plan.plan(story, comp, locs), subtitles=fs.subtitles(story), render_config=dict(width=1080, height=1920, fps=30, engine='cycles', samples=128, denoise=True, preview=dict(width=360, height=640, samples=16), deterministic=True, colour='filmic/agx per rig'))
    story_json = dict(story, logline=B['logline'], facts=[dict(f, source=f['source']) for f in story['facts']])
    canon['story'] = story_json
    fs.write(canon, out); research.write(M.REFS, os.path.join(out, 'research', 'period_reference.json')); json.dump(cast, open(os.path.join(out, 'cast.json'), 'w'), indent=1)
    dr = direction.build(canon, M.BEATS); json.dump(dr, open(os.path.join(out, 'direction.json'), 'w'), indent=1); dp = direction.lint(dr)
    if dp: print('DIRECTION LINT:', *dp, sep='\n  ')
    scene_specs(out, M, comp); qa_visual.review_template(out); return canon
def scene_specs(out, M, comp):
    """one Blender scene design spec per location (scene_templates), shots carry explicit cameras + per-shot staging; run: validate_scenes.py --specs <out>/scene_specs --only <loc,...>"""
    d = os.path.join(out, 'scene_specs'); os.makedirs(d, exist_ok=True)
    for lid, L in M.WORLD['locations'].items():
        sh = []
        for s in [x for x in comp if x['location'] == lid]:
            c = s['camera']; sh.append(dict(id=s['id'], shot=s['shot'], subject=s['subject'], purpose=s['purpose'], camera=dict(loc=c['loc'], target=c['tgt'], lens=c['lens'], fstop=c['fstop']), faces=[], also=[a for a in [s['action'].get('agent')] if a and a != s['subject'] and a in L['subjects']],
                assets=s.get('assets', []), narration=s['narration'], chars=[dict(id=k, **v) for k, v in s['characters'].items()]))
            if s.get('light_mod'): sh[-1]['light_mod'] = s['light_mod']
            if c.get('roll'): sh[-1]['camera']['roll'] = c['roll']
            if c.get('focus'): sh[-1]['camera']['focus'] = c['focus']
        spec = dict(id=lid, template=L['template'], theme=L.get('light', 'bright_day'), seed=L.get('seed', 7), res=[360, 640], samples=24, subjects=L['subjects'], assets=[dict(kind=a['kind'], at=a['at'], yaw=a.get('yaw', 0), z=a.get('z', 0.0), opts=a.get('opts', {}), subject=a.get('subject', False), clear=a.get('clear', 0), layer=a.get('layer', 'main_structures')) for a in L['assets']],
            shots=sh, cast_dir=M.WORLD.get('cast_dir'), zfight_fix=False, zfight=False, scene_gate=False, bounds=L.get('bounds'), **L.get('template_opts', {}))
        json.dump(spec, open(os.path.join(d, lid + '.json'), 'w'), indent=1)
HERE_T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')


def main(a):
    if a[0] == 'build':
        import importlib.util; sp = importlib.util.spec_from_file_location('film_module', a[1]); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); c = produce(M, getattr(M, 'OUT', None)); print('built', M.OUT, len(c['shots']), 'shots', c['story']['duration_s'], 's')
    elif a[0] == 'check':
        e, w = fs.validate(a[1]); q = qa_visual.spec_checks(a[1]); [print('WARN', x) for x in w]; [print('ERROR', x) for x in e + q]; print(len(e) + len(q), 'errors', len(w), 'warnings'); sys.exit(1 if e or q else 0)
    elif a[0] == 'route':
        b = json.load(open(os.path.join(a[1], 'period.json'))); sh = json.load(open(os.path.join(a[1], 'assets.json'))); b['needs_text'] = ' '.join(x['kind'] for x in sh['assets']) + ' factory building street car machine'; b['characters'] = True
        for r in router.route(b): print(r['skill'], '->', ', '.join(r['tools']))
        print('missing tools:', router.verify())
    elif a[0] == 'cast':   # cast <film_dir> <cast_dir>: list the poses the final cameras need, dump them from the kit (Remotion CastDump), pack for Blender. Re-run after any camera / staging change.
        import subprocess; film, cd = a[1], a[2]; T = os.path.join(HERE_T, 'kit_cast.py'); sh = os.path.join(film, 'shots.json'); kit = os.path.abspath(os.path.join(HERE_T, '..', '..', '..', 'experimental', 'mromi_style', 'kit'))
        subprocess.check_call([sys.executable, T, 'list', sh, cd, '--cast', os.path.join(film, 'cast.json')] + (['--motion'] if '--motion' in a else [])); n = len(json.load(open(os.path.join(cd, 'cast.json')))['cast']); log = os.path.join(cd, 'dump.log')
        # three renders side by side over separate frame ranges, logs joined in order for the packer
        k = max(1, min(4 if '--motion' in a else 3, n // 4)); R = [(n * i // k, n * (i + 1) // k - 1) for i in range(k)]; import signal, time
        def start(i): f = open(f'{log}.{i}', 'w'); return subprocess.Popen(['npx', 'remotion', 'render', 'src/cast.tsx', 'CastDump', os.path.abspath(os.path.join(cd, f'dump{i}.mp4')), f'--frames={R[i][0]}-{R[i][1]}', f'--props={os.path.abspath(os.path.join(cd, "cast.json"))}', '--log=verbose', '--concurrency=1', '--public-dir=public_cast'], cwd=kit, env=dict(os.environ, VIDEO='25_toaster'), stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        jobs = {i: start(i) for i in range(k)}; tries = dict.fromkeys(jobs, 1)   # a browser that never comes up writes nothing for ever: stop that part after 75 silent seconds and start it again
        while jobs:
            time.sleep(1)
            for i, p in list(jobs.items()):
                rc = p.poll(); silent = time.time() - os.path.getmtime(f'{log}.{i}') > 75
                if rc == 0: del jobs[i]; continue
                if rc is None and not silent: continue
                if rc is None: os.killpg(p.pid, signal.SIGKILL); p.wait()
                if tries[i] == 3: [os.killpg(q.pid, signal.SIGKILL) for q in jobs.values() if q.poll() is None]; raise RuntimeError(f'cast dump part {i} failed three times: see {log}.{i}')
                tries[i] += 1; print('cast dump part', i, 'started again'); jobs[i] = start(i)
        with open(log, 'w') as f: [f.write(open(f'{log}.{i}').read()) for i in range(k)]
        subprocess.check_call([sys.executable, os.path.join(HERE_T, 'chardump_pack.py'), cd, log]); print('cast packed', n, 'poses')
    elif a[0] == 'approval':   # approval <film_dir> <images_dir> out.jpg : the storyboard contact sheet that is signed before a video render
        import storyboard_sheet as ss; print(*ss.approval(a[1], a[2], a[3]))
    elif a[0] == 'sheet':
        import storyboard_sheet as ss; print(ss.make(a[1], a[2], a[3]))
if __name__ == '__main__': main(sys.argv[1:])
