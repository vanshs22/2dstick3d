#!/usr/bin/env python3
"""The eyes step (hard): every shot is looked at before any animatic or final render.

  tools/review.py frames <video>              print 'frame label' lines: each shot's middle frame + the frame of each story noun
  tools/review.py sheet <video> <stills_dir>  contact sheet (review/sheet.jpg) with each still's shot row under it, and a fresh
                                              review.json template (every shot TODO) for the current plan
  tools/review.py ok <video>                  exit 0 only when review.json matches the current plan (hash of plan/*.json and
                                              audio/words.json) and every shot is PASS. render.sh calls this. If build/<v>.draft.mp4 exists and
                                              review.json records its draft_sha256, a changed draft prints a warning.
  tools/review.py ok <video> --final          also needs the draft MP4 (build/<v>.draft.mp4) and its sha256 recorded in
                                              review.json, matching the file: stills alone are not enough for a final render
  tools/review.py ok <video>  also refuses: stills made under NOGATE=1 (review/NOGATE flag, 'nogate' in review.json), any BLACK pixel-QA flag, and any
                                              other flag in review.json qa_flags (tools/still_qa.py) without a reply 'read: ...' in review.json qa
  tools/review.py draft <video>               record the draft MP4's sha256 in review.json (run after watching the draft)

Every gate passed on the first tea-bag animatic while it showed a shop that was not there, a floating white cube, a clipped card and
dangling arms. The gates check numbers; this step makes someone LOOK, shot by shot, and answer the same questions every time.
"""
import hashlib, json, os, sys, subprocess
QUESTIONS = [
    "every noun the voice says in this shot is on screen and recognisable as that thing",
    "the place matches the words (a shop is a shop, a ship is a ship) and the time of day matches",
    "hands touch what they hold or carry; nothing floats or sinks",
    "seated people read as seated (seat visible or clearly implied)",
    "all text (cards, signs, captions) is inside the frame and readable",
    "the subject is clear: faces readable, nobody cut by the frame edge or hidden behind another",
]
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def vdir(v): return os.path.join(root, 'src', 'videos', v)
def draft_path(v): return os.environ.get('DRAFT_MP4') or os.path.join(root, 'build', f'{v}.draft.mp4')   # ship.sh --draft-mp4 sets DRAFT_MP4
def draft_sha(v): return hashlib.file_digest(open(draft_path(v), 'rb'), 'sha256').hexdigest()
def plan_hash(v):
    h = hashlib.sha256()
    for f in sorted(os.listdir(os.path.join(vdir(v), 'plan'))):
        if f.endswith('.json'): h.update(f.encode()); h.update(open(os.path.join(vdir(v), 'plan', f), 'rb').read())
    w = os.path.join(vdir(v), 'audio', 'words.json')
    if os.path.exists(w): h.update(open(w, 'rb').read())
    return h.hexdigest()[:16]
def rows(v):
    """[(shot, frame, label)] from the generated timeline (cut times) and the plan."""
    js = ("import {SHOT_REAL, WORDS_REAL, END_REAL} from '@story/timeline';\nimport * as ST from '@story/stage';\n"
          "import {oldF} from './engine/camera/camera';\nimport {TOTAL} from './engine/core/clock';\n"
          "const body: number[] = [];\n"   # frames where someone sits, kneels, carries or holds, or a held object moves (HELD keeps a set-down object's rest place): their still is looked at full size
          "for (let fr = 0; fr < TOTAL; fr += 3) { const f = oldF(fr / 30), H = (ST as any).HELD ? (ST as any).HELD : () => ({});\n"
          "  if (JSON.stringify(H(f)) !== JSON.stringify(H(f + 6)) || ST.stage(f).people.some((q: any) => q.sit || q.hold || q.basket || /sit|kneel|carry|crouch/.test(q.act ?? ''))) body.push(fr); }\n"
          "console.log(JSON.stringify({cuts: SHOT_REAL, words: WORDS_REAL, end: END_REAL, body}));\n")
    tmp = os.path.join(root, 'src', f'_review_{v}.ts'); open(tmp, 'w').write(js)   # per-video name: two reviews at once must not delete each other's file
    try: out = subprocess.run(['npx', 'tsx', '--tsconfig', f'src/videos/{v}/tsconfig.json', f'src/_review_{v}.ts'], cwd=root, capture_output=True, text=True, check=True).stdout
    finally: os.remove(tmp)
    T = json.loads(out.strip().splitlines()[-1]); shots = json.load(open(os.path.join(vdir(v), 'plan', 'shots.json')))
    story = json.load(open(os.path.join(vdir(v), 'plan', 'story.json')))
    cuts = sorted(T['cuts'].items(), key=lambda x: x[1]); R = []
    norm = lambda s: ''.join(c for c in s.lower() if c.isalnum() or c == "'")
    for i, (n, a) in enumerate(cuts):
        b = cuts[i + 1][1] if i + 1 < len(cuts) else T['end']
        said = ' '.join(w[0] for w in T['words'] if a - 0.01 <= w[1] < b - 0.01)
        sh = next(s for s in shots if s['name'] == n)
        R.append((n, round((a + b) / 2 * 30), ("BODY " if any(a * 30 <= x < b * 30 for x in T['body']) else "") + f"{n} {a:.1f}-{b:.1f}s {sh['intent']} {sh['sub']} {sh.get('from', '')}{'>' + sh['to'] if sh.get('to') else ''} | {said}"))
        for nn in story.get('nouns', []):
            w, k = (nn['word'].split('#') + ['1'])[:2]; hits = [x for x in T['words'] if norm(x[0]) == norm(w)]
            if len(hits) >= int(k) and a - 0.01 <= hits[int(k) - 1][1] < b - 0.01:
                R.append((n, round(hits[int(k) - 1][1] * 30) + 3, f"{n} noun '{nn['word']}' -> {nn['object']}"))
    return R
cmd, v = sys.argv[1], sys.argv[2]
if cmd == 'frames':
    for n, f, lab in rows(v): print(f, lab)
elif cmd == 'sheet':
    from PIL import Image, ImageDraw, ImageFont
    d = sys.argv[3]; R = rows(v); W, H = 270, 480; cols = 6; rws = (len(R) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * W, rws * (H + 64)), '#111'); g = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except Exception: font = ImageFont.load_default()
    for i, (n, f, lab) in enumerate(R):
        x, y = (i % cols) * W, (i // cols) * (H + 64); p = os.path.join(d, f'f{f}.png')
        if os.path.exists(p): sheet.paste(Image.open(p).convert('RGB').resize((W, H)), (x, y))
        else: g.text((x + 8, y + 8), 'MISSING STILL', fill='#f44', font=font)
        words, line, L = lab.split(), '', []
        for w in words:
            if len(line) + len(w) > 40: L.append(line); line = ''
            line += w + ' '
        L.append(line)
        for j, t in enumerate(L[:4]): g.text((x + 4, y + H + 2 + j * 15), t, fill='#eee', font=font)
    os.makedirs(os.path.join(vdir(v), 'review'), exist_ok=True)
    nogate = os.path.join(d, 'NOGATE'); flag = os.path.join(vdir(v), 'review', 'NOGATE')   # stills.sh writes <d>/NOGATE when they were rendered with NOGATE=1 and failing gates
    if os.path.exists(nogate):
        g.rectangle((0, 0, cols * W, 22), fill='#c00'); g.text((6, 4), 'GATES NOT CLEAN: stills are for looking only, review.json cannot be marked PASS from them', fill='#fff', font=font)
        open(flag, 'w').write(open(nogate).read())
    elif os.path.exists(flag): os.remove(flag)
    sheet.save(os.path.join(vdir(v), 'review', 'sheet.jpg'), quality=88)
    rv = {"plan": plan_hash(v), "questions": QUESTIONS, "how": "look at review/sheet.jpg (and the full-size stills); for each shot answer every question; PASS only when all are yes, else FAIL with what is wrong, fix the plan and run review again",
          "shots": {n: {"verdict": "TODO", "notes": ""} for n, _, _ in R}}
    if os.path.exists(nogate): rv['nogate'] = True
    # BODY shots (someone sits, kneels, carries or holds): a 270 px thumbnail hid a sitter whose thighs bent backward, in front of a
    # chair nobody could see (tea-bag review 3, passed by mistake). Their stills go on body.jpg at full size, and their notes must
    # start with "body:" and say what the body does (where the hips are, which way the thighs point, what the hands are on).
    B = [(n, f, lab) for n, f, lab in R if lab.startswith('BODY ')]
    if B:
        bw, bh = 540, 960; bs = Image.new('RGB', (min(3, len(B)) * bw, ((len(B) + 2) // 3) * (bh + 30)), '#111'); bg = ImageDraw.Draw(bs)
        for i, (n, f, lab) in enumerate(B):
            x, y = (i % 3) * bw, (i // 3) * (bh + 30); p = os.path.join(d, f'f{f}.png')
            if os.path.exists(p): bs.paste(Image.open(p).convert('RGB'), (x, y))
            bg.text((x + 4, y + bh + 6), lab[:70], fill='#eee', font=font)
        bs.save(os.path.join(vdir(v), 'review', 'body.jpg'), quality=90)
    rv['body'] = sorted({n for n, _, _ in B})
    rv['how'] += '; BODY shots: look at review/body.jpg at full size and start the note with "body:" saying where the hips are, which way the thighs point and what the hands touch'
    # the direction sheet (tools/direction.sh, run by review.sh) is read too: what the camera and every person do, second by second
    rv['direction'] = ''
    rv['panel'] = ''   # the viewer panel (references/VIEWER_PANEL.md): who would scroll, where, and what was changed
    rv['how'] += '; read review/DIRECTION.md and fill "direction" with "read:" and what you checked (one move per shot, nobody frozen, gaze and hands as the words say)'
    json.dump(rv, open(os.path.join(vdir(v), 'review', 'review.json'), 'w'), indent=1)
    print(f"review: {len(R)} stills -> src/videos/{v}/review/sheet.jpg; fill src/videos/{v}/review/review.json")
elif cmd == 'ok':
    final = '--final' in sys.argv
    p = os.path.join(vdir(v), 'review', 'review.json')
    if not os.path.exists(p): print('REVIEW: none (run tools/review.sh first)'); sys.exit(1)
    rv = json.load(open(p))
    if rv.get('plan') != plan_hash(v): print('REVIEW: stale (the plan or the words changed since the review): run tools/review.sh again'); sys.exit(1)
    bad = []
    if os.path.exists(os.path.join(os.path.dirname(p), 'NOGATE')) or rv.get('nogate'):
        bad.append('stills were made with NOGATE=1 while gates failed (GATES NOT CLEAN): looking only. Fix the gates, then run tools/review.sh again without NOGATE')
    bad += [f"{k}: pixel QA flag BLACK ({', '.join(x)}): the frame is black; fix the shot and run tools/review.sh again" for k, x in rv.get('qa_flags', {}).items() if k.endswith(':BLACK')]
    bad += [f"{k}: pixel QA flag ({'; '.join(rv['qa_flags'].get(k, []))}) has no reply: write 'read: ...' in review.json qa -> {k} (see review/QA.md)" for k, a in rv.get('qa', {}).items() if not str(a).startswith('read:')]
    bad += [f"{n}: {s['verdict']} {s.get('notes', '')}" for n, s in rv['shots'].items() if s.get('verdict') != 'PASS']
    bad += [f"{n}: BODY shot without a 'body:' note (look at review/body.jpg full size)" for n in rv.get('body', []) if not rv['shots'].get(n, {}).get('notes', '').startswith('body:')]
    if not rv.get('direction', 'read:').startswith('read:'): bad.append("direction: review/DIRECTION.md not read (fill 'direction' with 'read: ...')")
    if not rv.get('panel', 'read:').startswith('read:'): bad.append("panel: review/PANEL.md not done (run tools/panel_prep.py, fill 'panel' with 'read: ...')")
    dp = draft_path(v)
    if not os.path.exists(dp): bad += [f"draft: build/{v}.draft.mp4 missing (a final needs a full-length draft with voice, watched)"] if final else []
    elif final and not rv.get('draft_sha256'): bad.append(f"draft: no draft_sha256 in review.json (watch build/{v}.draft.mp4, then run tools/review.py draft {v})")
    elif rv.get('draft_sha256') and rv['draft_sha256'] != draft_sha(v):   # plain ok only warns: a draft re-render must not be blocked by its own stale hash
        (bad.append if final else print)(f"draft: build/{v}.draft.mp4 changed since it was reviewed (watch it, then run tools/review.py draft {v})")
    if bad: print('REVIEW: not passed\n  ' + '\n  '.join(bad)); sys.exit(1)
    print(f"REVIEW: PASS ({len(rv['shots'])} shots{', draft ' + rv['draft_sha256'][:12] if final else ''})")
elif cmd == 'draft':
    p = os.path.join(vdir(v), 'review', 'review.json'); rv = json.load(open(p)); rv['draft_sha256'] = draft_sha(v)
    json.dump(rv, open(p, 'w'), indent=1); print(f"review.json: draft_sha256 {rv['draft_sha256'][:12]} (build/{v}.draft.mp4)")
