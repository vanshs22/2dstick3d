"""package: everything the producer signs before a video render, in one folder. Every plan is read from the film files, so it cannot differ from what gets rendered. Called by sheets.py package."""
import glob, json, os, shutil, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import storyboard_sheet as sb
J = lambda f, n: json.load(open(os.path.join(f, n + '.json')))
row = lambda *c: '| ' + ' | '.join(str(x).replace('|', '/').replace('\n', ' ') for x in c) + ' |'
tab = lambda head, rows: '\n'.join([row(*head), row(*['---'] * len(head))] + [row(*r) for r in rows]) + '\n'
short = lambda v: ', '.join(map(str, v)) if isinstance(v, (list, tuple)) else ', '.join(f'{k} {x}' for k, x in v.items()) if isinstance(v, dict) else str(v)


def grid(files, out, title, cols, w):
    """pictures with their names, in rows"""
    ims = [(os.path.splitext(os.path.basename(f))[0], Image.open(f).convert('RGB')) for f in files]; h = max(round(i.height * w / i.width) for _, i in ims); rows = -(-len(ims) // cols)
    S = Image.new('RGB', (cols * (w + 10) + 10, rows * (h + 36) + 66), (18, 19, 24)); d = ImageDraw.Draw(S); d.text((12, 14), title, fill='white', font=sb._f(28))
    for k, (n, i) in enumerate(ims): x, y = 10 + k % cols * (w + 10), 60 + k // cols * (h + 36); S.paste(i.resize((w, round(i.height * w / i.width))), (x, y)); d.text((x, y + h + 6), n, fill=(230, 230, 235), font=sb._f(17))
    S.save(out, quality=92)


def make(film, stills, cast_dir, view_dir, check, out):
    os.makedirs(out, exist_ok=True); W = lambda n, t: open(os.path.join(out, n), 'w').write(t.rstrip() + '\n')
    shots, st, C, L, A, au = J(film, 'shots')['shots'], J(film, 'story'), J(film, 'characters'), J(film, 'locations'), J(film, 'assets'), J(film, 'audio'); T = lambda s: f"{s['start']:.2f}"; n = lambda s: s['id'][5:]
    _, miss = sb.approval(film, stills, os.path.join(out, 'contact_sheet.jpg'))
    if miss: print('FAULT stills missing:', miss)
    W('script.md', f"# {st['title']}\n\n{st['topic']}, {st['year']}, {st['region']}. {st['duration_s']:.1f} s.\n\n" + tab(('from', 'to', 'line', 'delivery'), [(x['t0'], x['t1'], x['text'], x['delivery']) for x in st['narration']]) + '\n## Facts\n\n' + tab(('fact', 'status', 'confidence', 'open point', 'source'), [(f['text'], f['status'], f['confidence'], f.get('uncertainty', ''), f['source']) for f in st['facts']]) + '\n## Invented for the film\n\n' + '\n'.join('- ' + x for x in st['creative_reconstructions']))
    W('story_beats.md', f"# Story beats\n\nStructure: {st['structure']['name']}: {short(st['structure']['stages'])}. Hook: {st['hook']['type']}.\n\n" + tab(('shot', 's', 'job in the story', 'what happens', 'viewer understands', 'viewer notices', 'what changes'), [(n(s), T(s), s['role'], s['visual_event'], s.get('understand', ''), s.get('notice', ''), s.get('change', '')) for s in shots]))
    seen = {c: [n(s) for s in shots if c in s['characters']] for c in C}
    W('cast_sheet.md', '# Cast\n\n![views](character_views.jpg)\n\n' + tab(('id', 'role', 'wardrobe', 'height m', 'character', 'known by', 'shots'), [(c, x['role'], x['costume'], x['height_m'], x['personality'], x['distinctive'], short(seen[c])) for c, x in C.items()]))
    W('camera_plan.md', '# Camera plan\n\nPositions in metres (x across, y away, z up). The sensor is 24.9 mm tall, the picture is 9:16.\n\n' + tab(('shot', 's', 'length', 'size', 'angle', 'move', 'lens', 'stop', 'camera from', 'camera to', 'craft', 'cut'), [(n(s), T(s), s['duration'], s['shot'], s['angle'], s['movement'], s['camera']['lens'], s['camera']['fstop'], short(s['camera']['loc']), short((s['camera_end'] or {}).get('loc', '')) or 'holds', short(s.get('craft', [])), s['transition']) for s in shots]))
    W('animation_plan.md', '# Animation plan\n\nPhases: anticipation, main, contact, settle. A still shows the phase named here.\n\n' + tab(('shot', 'who', 'act', 'phase', 'face', 'holds'), [(n(s), c, x.get('action') or x['act'], x.get('phase', ''), x['expr'], short(x['hold']) if x.get('hold') else '') for s in shots for c, x in s['characters'].items()]))
    W('lighting_plan.md', '# Lighting plan\n\n' + tab(('shot', 'place', 'rig', 'light comes from', 'change for this shot'), [(n(s), s['location'], s['lighting'], short(L[s['location']]['sources']), short(s['light_mod'] or '')) for s in shots]))
    W('sound_plan.md', f"# Sound plan\n\nMusic: {au['music']['direction']}. {au['ducking']}.\n\n## Room tone\n\n" + '\n'.join(f'- {k}: {v}' for k, v in au['ambience'].items()) + '\n\n## Effects\n\n' + tab(('shot', 's', 'sound', 'level dB', 'why'), [(e['shot'][5:], e['t'], e['sound'], e['level_db'], e['why']) for e in au['events']]))
    W('asset_sheet.md', '# Assets\n\n![views](asset_sheet.jpg)\n\n' + tab(('id', 'kind', 'place', 'year', 'decision', 'built by'), [(a['id'], a['kind'], a['location'], a['year'], a['decision'], a['source']) for a in A['assets']]))
    W('environment_sheet.md', '# Places\n\n![views](environment_sheet.jpg)\n\n' + tab(('id', 'what', 'builder', 'light', 'shots'), [(k, x['summary'], x['template_opts']['env']['kind'], x['light'], short([n(s) for s in shots if s['location'] == k])) for k, x in L.items()]))
    for src, dst, t, c, w in ((f'{cast_dir}/*.png', 'character_views.jpg', 'Cast: front, side, back', 1, 1900), (f'{view_dir}/asset_*.png', 'asset_sheet.jpg', 'Built objects: front, two three-quarter views, side', 4, 620), (f'{view_dir}/env_*.png', 'environment_sheet.jpg', 'Places, nobody in them', 3, 800)):
        f = sorted(glob.glob(src), key=lambda p: next((i for i, k in enumerate(('front', 'side', 'back')) if k in p), 9)); grid(f, os.path.join(out, dst), t, c, w) if f else print('FAULT no pictures for', dst)
    for f in ('animatic.mp4', 'PANEL.md', 'final_check.json'):
        if os.path.exists(os.path.join(check, f)): shutil.copy(os.path.join(check, f), out)
    print('package', out, len(shots), 'shots,', len(os.listdir(out)), 'files')
