"""storyboard: the whole film on paper before any video is rendered, and the lock that keeps it so.
    python3 studio/storyboard.py build <film dir> <spec dir>      stills in <film>/st, st_a, st_b -> <film>/board: panels, storyboard.png/.md/.html
    python3 studio/storyboard.py serve <film dir> [port]          the review page: arrows step, notes are kept per shot, Approve writes the lock (a person presses it)
    python3 studio/storyboard.py verdict <film dir>               board/jury/*.json -> pass only when every one of the five critics gives 8 or more
    python3 studio/storyboard.py check <film dir>                 exit 0 only when the lock matches the storyboard as it is now (render.mjs asks this)
    python3 studio/storyboard.py                                  self-test"""
import glob, hashlib, html, json, os, subprocess, sys, tempfile, time

CRITICS = ('story', 'camera', 'lookdev', 'acting', 'viewer')
LOCK = 'storyboard_approved.lock'
CAMERA = dict(hold='holds, creeps', establish='wide, slow push', follow='travels with him', look='swings to it', discover='pushes in', loss='pulls out', dive='dives in', snap='snaps on the burst', whip='whips across')   # shots.json movement


def digest(film):
    """of everything the pictures and the sound are made from"""
    h = hashlib.sha1()
    for f in ('shots.json', 'words.json', 'audio.json', 'cast.json'):
        p = os.path.join(film, f); h.update(open(p, 'rb').read() if os.path.exists(p) else b'-')
    return h.hexdigest()


def approved(film):
    p = os.path.join(film, LOCK); return os.path.exists(p) and json.load(open(p)).get('hash') == digest(film)


def verdict(film):
    """(passed, {critic: score or None}): one failed critic fails the board, high scores elsewhere do not make up for it"""
    S = {}
    for c in CRITICS:
        p = os.path.join(film, 'board', 'jury', c + '.json'); S[c] = json.load(open(p))['score'] if os.path.exists(p) else None
    return all(v is not None and v >= 8 for v in S.values()), S


def size_of(s):
    """wide, medium or close: how much of the world the picture holds where it looks"""
    c = s['camera']; d = sum((a - b) ** 2 for a, b in zip(c['loc'], c['tgt'])) ** .5; high = d * 24.9 / c['lens']
    return 'W' if high > 2.9 else 'M' if high > 1.45 else 'C'


def flips(J):
    """two people who change sides of the picture from one shot to the next in the same place (the camera crossed their line)"""
    def order(s):
        c = s['camera']; fx, fy = c['tgt'][0] - c['loc'][0], c['tgt'][1] - c['loc'][1]; n = (fx * fx + fy * fy) ** .5 or 1
        return {k: ((d['pos'][0] - c['loc'][0]) * fy - (d['pos'][1] - c['loc'][1]) * fx) / n for k, d in s.get('characters', {}).items() if d.get('pos')}
    out = []
    for a, b in zip(J, J[1:]):
        if a.get('location') != b.get('location'): continue
        A, B = order(a), order(b); who = sorted(set(A) & set(B))
        out += [(b['id'], p, q) for i, p in enumerate(who) for q in who[i + 1:] if (A[p] - A[q]) * (B[p] - B[q]) < -.01]
    return out


def panel(src, t, ass, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-i', src, '-vf', f'setpts=PTS+{t:.3f}/TB,ass={ass}', '-frames:v', '1', '-q:v', '2', out], check=True)


def captioned(caps, t, t0, t1):
    """the moment nearest t, inside the shot, at which a caption is on screen: no panel without words"""
    near = [min(max(t, a + .08), b - .02) for a, b, _ in caps if b > t0 and a < t1]
    return min(near, key=lambda x: abs(x - t)) if near else t


PAGE = """<!doctype html><meta charset=utf-8><title>Storyboard</title>
<style>body{margin:0;background:#141210;color:#eee;font:15px/1.45 system-ui}#top{display:flex;gap:12px;align-items:center;padding:8px 14px;position:sticky;top:0;background:#1e1b18}
#view{display:flex;gap:16px;padding:14px;flex-wrap:wrap}#view img{height:78vh;border-radius:6px}#info{max-width:430px}textarea{width:100%;height:110px;background:#0d0c0b;color:#eee;border:1px solid #444}
button{font:inherit;padding:6px 14px}b{color:#ffd84d}</style>
<div id=top><button onclick=go(-1)>&larr;</button><button onclick=go(1)>&rarr;</button><span id=n></span><span style=flex:1></span><span id=jury></span><button onclick=approve()>Approve this storyboard</button><span id=ok></span></div>
<div id=view><div id=pics></div><div id=info></div></div>
<script>const D=__DATA__;let i=0;const notes=D.notes||{};
function go(k){i=Math.max(0,Math.min(D.shots.length-1,i+k));const s=D.shots[i];n.textContent=(i+1)+' / '+D.shots.length;pics.innerHTML=s.pics.map(p=>'<img src="'+p+'">').join(' ');
info.innerHTML='<h3>'+s.id+' · '+s.time+'</h3><p><b>'+s.words+'</b></p>'+s.rows.map(r=>'<p>'+r+'</p>').join('')+'<textarea placeholder="note for this shot">'+(notes[s.id]||'')+'</textarea>';
info.querySelector('textarea').onchange=e=>{notes[s.id]=e.target.value;fetch('notes',{method:'POST',body:JSON.stringify(notes)})}}
function approve(){fetch('approve',{method:'POST',body:'{}'}).then(r=>r.text()).then(t=>ok.textContent=t)}
addEventListener('keydown',e=>{if(e.target.tagName==='TEXTAREA')return;if(e.key===' '||e.key==='ArrowRight'){e.preventDefault();go(1)}if(e.key==='ArrowLeft')go(-1)});jury.textContent=D.jury;go(0)</script>
"""


def build(film, spec):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import final_check
    J = json.load(open(os.path.join(film, 'shots.json')))['shots']; said = json.load(open(os.path.join(film, 'words.json'))); B = os.path.join(film, 'board'); os.makedirs(B + '/jury', exist_ok=True)
    bible = json.load(open(os.path.join(spec, 'art_bible.json'))); colour = {c['line']: c for c in bible.get('color_script', [])}; why = bible.get('why', {})
    caps = final_check.words([dict(words=[dict(w=w, t0=a, t1=b) for w, a, b in r['words']]) for r in said], B, emph=bible.get('emphasis', {}))
    W = [x for r in said for x in r['words']]; D = []; md = ['# Storyboard', '']
    for k, s in enumerate(J):
        t0, t1 = s['start'], s['start'] + s['duration']; pics = []
        frames = [('a', .06), ('m', .52), ('b', .94)] if s['beat_intent'] == 'TAKE' else [('a', .04), ('b', .96)]   # every shot moves: show where the camera starts and where it ends
        for tag, at in frames:
            src = os.path.join(film, 'st' + ('_' + tag if tag else ''), s['id'] + '.png')
            if not os.path.exists(src): src, at = os.path.join(film, 'st', s['id'] + '.png'), s.get('still', .5)
            name = f"{s['id']}{tag}.jpg"; panel(src, captioned(caps, t0 + at * s['duration'], t0, t1), B + '/words.ass', os.path.join(B, name)); pics.append(name)
        words = ' '.join(w for w, a, b in W if t0 - .05 <= a < t1 - .05) or '(no words)'; c = colour.get(s.get('line'), {})
        move = CAMERA.get(s.get('movement'), s['beat_intent']); join = 'last shot' if k == len(J) - 1 else 'blends into the next place' if s.get('join') == 'dissolve' else 'hard cut'
        chars = ', '.join(f"{n}: {d.get('act')} / {d.get('expr')}" for n, d in s['characters'].items()) or 'no people'
        quoted = f"mouth moves for quoted words only ({s['speaker']})" if s.get('talk') else 'no lip movement'
        rows = [f"<b>{size_of(s)}</b> · {s['camera']['lens']:.0f} mm · {move} · then {join} · {s['scene']}", html.escape(why.get(s['id'], '')), html.escape(chars) + ' · ' + quoted,
                'sound: ' + html.escape(', '.join(n for n, _, _ in s['sfx']) or 'room') + f" · music: {s.get('mood')}" + (' · J-cut .22 s' if k and J[k - 1].get('mood') != s.get('mood') else ''),
                f"colour: {c.get('temp', '?')} <span style=color:{c.get('key_color', '#888')}>key</span> <span style=background:{c.get('shadow_color', '#000')}>shadow</span>"]
        D.append(dict(id=s['id'], time=f'{t0:.2f}-{t1:.2f} s ({s["duration"]:.2f})', words=html.escape(words), pics=pics, rows=rows))
        md += [f"## {s['id']}  {t0:.2f}-{t1:.2f} s", f'**"{words}"**', f"- {size_of(s)} shot, {s['camera']['lens']:.0f} mm, camera {move}, then {join}. {why.get(s['id'], '')}", f'- {chars}; {quoted}', f"- sound: {', '.join(n for n, _, _ in s['sfx']) or 'room'}; music: {s.get('mood')}; colour: {c.get('temp')} {c.get('key_color')}", '']
    sizes = [size_of(s) for s in J]; runs = [i for i in range(2, len(J)) if sizes[i] == sizes[i - 1] == sizes[i - 2]]
    md += ['## Checks'] + [f'- {p} and {q} change sides at {i}' for i, p, q in flips(J)]
    md += [f'- shot sizes: {"".join(sizes)}' + (f'; three alike in a row ending at {", ".join(J[i]["id"] for i in runs)}' if runs else '; never three alike in a row'), '']
    open(B + '/storyboard.md', 'w').write('\n'.join(md))
    label = []
    for s, d in zip(J, D):
        for p in d['pics']: label += ['-label', f"{p[:-4].replace('shot_', '')} {CAMERA.get(s.get('movement'), '')}", os.path.join(B, p)]
    subprocess.run(['montage', '-pointsize', '18', '-fill', '#eee', '-background', '#141210', *label, '-tile', '8x', '-geometry', '270x480+4+4', '-depth', '8', 'PNG24:' + B + '/storyboard.png'], check=True)
    hi = sorted(glob.glob(os.path.join(film, 'st_hi', '*.png')))   # full-size stills, if drawn: the middle of each, pixel for pixel
    if hi: subprocess.run(['montage', '-background', '#141210', *[a for p in hi for a in ('(', p, '-gravity', 'center', '-crop', '720x900+0+0', '+repage', ')')], '-tile', '4x', '-geometry', '+4+4', '-depth', '8', 'PNG24:' + B + '/crops.png'], check=True)
    write_page(film, D); print(len(J), 'shots on the board,', sum(len(d['pics']) for d in D), 'panels;', B + '/storyboard.html')


def write_page(film, D=None):
    B = os.path.join(film, 'board'); p = B + '/data.json'
    if D is None: D = json.load(open(p))
    else: json.dump(D, open(p, 'w'))
    ok, S = verdict(film); notes = json.load(open(B + '/notes.json')) if os.path.exists(B + '/notes.json') else {}
    jury = 'critics: ' + ', '.join(f'{k} {v if v is not None else "-"}' for k, v in S.items()) + ('  PASS' if ok else '  NOT PASSED')
    open(B + '/storyboard.html', 'w').write(PAGE.replace('__DATA__', json.dumps(dict(shots=D, notes=notes, jury=jury)).replace('</', '<\\/')))


def serve(film, port=8765):
    import functools, http.server
    B = os.path.join(film, 'board')

    class H(http.server.SimpleHTTPRequestHandler):
        def do_POST(s):
            body = s.rfile.read(min(100000, int(s.headers.get('content-length') or 0))); say = 'no'
            if s.path == '/notes': json.dump(json.loads(body), open(B + '/notes.json', 'w'), indent=1); say = 'saved'
            elif s.path == '/approve': json.dump(dict(hash=digest(film), when=time.strftime('%Y-%m-%d %H:%M:%S'), jury=verdict(film)[1]), open(os.path.join(film, LOCK), 'w')); say = 'approved: the render is unlocked'
            s.send_response(200 if say != 'no' else 404); s.end_headers(); s.wfile.write(say.encode())
    print(f'http://127.0.0.1:{port}/storyboard.html'); http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(H, directory=B)).serve_forever()


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        d = tempfile.mkdtemp(); os.makedirs(d + '/board/jury'); open(d + '/shots.json', 'w').write('{}')
        assert not approved(d); json.dump(dict(hash=digest(d)), open(d + '/' + LOCK, 'w')); assert approved(d)
        open(d + '/shots.json', 'w').write('{"changed": 1}'); assert not approved(d), 'a changed storyboard loses its approval'
        for c in CRITICS: json.dump(dict(score=9), open(f'{d}/board/jury/{c}.json', 'w'))
        assert verdict(d)[0]; json.dump(dict(score=7.9), open(d + '/board/jury/viewer.json', 'w')); assert not verdict(d)[0], 'one low score fails it'
        assert captioned([(1.0, 2.0, '')], 0.2, 0.0, 3.0) == 1.08 and captioned([(1.0, 2.0, '')], 1.5, 0.0, 3.0) == 1.5
        print('storyboard ok')
    elif a[0] == 'build': build(a[1], a[2])
    elif a[0] == 'serve': serve(a[1], int(a[2]) if len(a) > 2 else 8765)
    elif a[0] == 'verdict': ok, S = verdict(a[1]); os.path.exists(a[1] + '/board/data.json') and write_page(a[1]); print(json.dumps(S), 'PASS' if ok else 'NOT PASSED'); sys.exit(not ok)
    elif a[0] == 'check':
        if not approved(a[1]): print('storyboard not approved (or changed since): python3 studio/storyboard.py serve', a[1]); sys.exit(1)
