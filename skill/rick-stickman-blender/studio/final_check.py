"""final_check: watch and hear the story before a single second of film is drawn.
    python3 studio/final_check.py <film dir> <stills dir> <out dir> --voice-model x.onnx --earshot <python with earshot> [--film drawn.mp4] [--no-measure]
1 voice      every line spoken (piper), fitted to its time; never sped or slowed: a line that does not fit its time is a fault of the script
2 sound      sound_mix.py: every sound event made, placed, mixed
3 animatic   the approved stills at their real lengths, joined as the shot list says, words on screen, full sound -> animatic.mp4. With --film the drawn video takes the place of the stills -> film.mp4
4 panel      PANEL_TIMELINE.md for ten viewers who know nothing (rick-stickman-3d/references/VIEWER_PANEL.md), and the hook checks that need no viewer
5 measure    ricks-clips-check: light, colour, timing and sound against ten originals. Numbers about MOTION mean nothing on stills and are listed apart
Writes final_check.json; exit 1 on a fault. It cannot say that the film is good: look at the frames, listen to the sound, read the panel."""
import math, json, os, re, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..')); FPS = 30; SR = 48000
FONTS = os.path.join(ROOT, '.claude/skills/rick-clips-shorts/templates/public/fonts')
TENSE = re.compile(r"[?!]|\b(never|only|why|how|first|last|secret|truth|nobody|every|accident|mistake|insult|lie|cut|killed|died|ordered|own|against)\b", re.I)
def sh(*a, **k): r = subprocess.run(list(map(str, a)), capture_output=True, text=True, **k); return r
def ff(*a): r = sh('ffmpeg', '-y', '-loglevel', 'error', *a); assert r.returncode == 0, r.stderr[-900:]


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from story_intel import spoken
import voice as takes
def voice(N, model, out, total, film):
    bus = np.zeros(int((total + .6) * SR)); faults = []
    T = {t['text']: (k, t) for k, t in takes.load(film).items()}
    for n in N:
        p = f"{out}/v{n['i']}.wav"; cut = f"{out}/c{n['i']}.wav"; best = None
        if n['text'] in T:   # the take the film was timed to: used as it is
            k, t = T[n['text']]; ff('-i', os.path.join(film, 'voice', k + '.flac'), '-af', 'highpass=f=75,acompressor=threshold=-20dB:ratio=2:attack=8:release=120', '-ar', SR, '-ac', 1, p)
            with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
            i = int(n['t0'] * SR); a = a[:len(bus) - i]; bus[i:i + len(a)] += a; os.remove(p); continue
        for _ in range(6):   # no two takes are equally long: keep the one that needs least stretching
            r = sh('piper', '-m', model, '-f', p, '--sentence-silence', '0', input=spoken(n['text'])); assert r.returncode == 0, r.stderr[-400:]
            ff('-i', p, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', SR, '-ac', 1, cut)
            with wave.open(cut) as w: l = w.getnframes() / SR
            if best is None or abs(np.log(l / (n['t1'] - n['t0']))) < abs(np.log(best / (n['t1'] - n['t0']))): best = l; os.replace(cut, cut + '.best')
            if abs(np.log(best / (n['t1'] - n['t0']))) < .08: break
        os.replace(cut + '.best', cut); L = best
        k = L / (n['t1'] - n['t0'])
        if not .74 < k <= 1.02: faults.append(f"line {n['i'] + 1} ({' '.join(n['text'].split()[:4])} ...): spoken in {L:.1f} s, has {n['t1'] - n['t0']:.1f} s: {'cut words' if k > 1 else 'let it breathe or add a beat'}")
        ff('-i', cut, '-af', f"highpass=f=75,acompressor=threshold=-20dB:ratio=2:attack=8:release=120", p)
        with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
        i = int(n['t0'] * SR); a = a[:len(bus) - i]; bus[i:i + len(a)] += a; [os.remove(q) for q in (cut, p) if os.path.exists(q)]
    with wave.open(f'{out}/voice.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(bus, -1, 1) * 32767).astype('<i2').tobytes())
    return faults


COLOURS = dict(gold='4DD8FF', red='5252FF', teal='F8BD38')   # ASS writes blue green red: payoff, conflict, clue
# the box every phone app leaves free of its own buttons (1080 x 1920): left 60, right 180 off, bottom of the line 520 up
STYLE = 'Style: W,Poppins ExtraBold,112,&H00FFFFFF,&H00000000,&H90000000,0,12,3,2,60,180,520'


def chunks(N):
    """[(start, end, words)]: one to three words on a phrase boundary"""
    L = []
    for n in N:
        g = []
        for w in n['words'] + [None]:
            if g and (w is None or len(g) == 3 or sum(len(x['w']) for x in g) + len(w['w']) > 14 or re.search(r'[,.;:!?]["\']?$', g[-1]['w'])): L.append([g[0]['t0'], g[-1]['t1'], g]); g = []
            w and g.append(w)
    return L


def words(N, out, emph=(), lead=.067):
    """captions two frames ahead of the voice, popping in, inside the safe box. emph: words shown gold, or {word: 'gold'|'red'|'teal'}"""
    t = lambda s: f'{int(s // 3600)}:{int(s // 60) % 60:02d}:{s % 60:05.2f}'; emph = emph if isinstance(emph, dict) else dict.fromkeys(emph, 'gold'); L = []
    bare = lambda w: w.strip('\'"\u2018\u2019\u201c\u201d,.;:')   # a quotation mark split across two chunks reads as a mistake
    for a, b, g in chunks(N):
        text = ' '.join(r'{\1c&H' + COLOURS[emph[k]] + '&}' + bare(x['w']) + r'{\1c&HFFFFFF&}' if (k := bare(x['w']).strip('?!').lower()) in emph else bare(x['w']) for x in g)
        L.append([max(0, a - lead), b, r'{\fscx92\fscy92\t(0,40,\fscx106\fscy106)\t(40,100,\fscx100\fscy100)}' + text])
    for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .35 else min(b[0], a[1] + .35)
    for i, c in enumerate(L): c[1] = max(c[1], min(c[0] + .35, L[i + 1][0] if i + 1 < len(L) else c[0] + .35))   # no caption shorter than a glance
    if L: L[-1][1] += .8   # the last word stays to be read: at its spoken length it flashed for a quarter second
    open(f'{out}/words.ass', 'w').write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\n' + STYLE + '\n[Events]\nFormat: Layer,Start,End,Style,Text\n' + ''.join(f'Dialogue: 0,{t(a)},{t(b)},W,{x}\n' for a, b, x in L))
    return L


def flashing(Y, fps=30, jump=38):
    """seconds where the picture flashes: more than 3 big changes of brightness within one second (WCAG 2.3.1). Y: mean brightness of each frame, 0..255"""
    hit = [i for i in range(1, len(Y)) if abs(Y[i] - Y[i - 1]) > jump]
    return sorted({round(a / fps, 1) for k, a in enumerate(hit) if k + 3 < len(hit) and hit[k + 3] - a <= fps})


def brightness(video):
    r = sh('ffmpeg', '-v', 'error', '-i', video, '-vf', 'signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-', '-f', 'null', '-')
    return [float(x.split('=')[1]) for x in r.stdout.splitlines() if 'YAVG' in x]


XF = dict(dissolve='fade', dip_black='fadeblack', dip_white='fadewhite', flash='fadewhite', whip='smoothleft', wipe='wipeleft')   # match, smash, jump and cut are straight cuts: the pictures and the sound carry them


DARK, LIGHT, MID, STEP = 24, 203, (92, 118), 36   # where the reference films put their shadows, highlights and middle (0-255); no tone moves further than STEP


def curve(p5, mean, p95, warm=0, sat=0):
    """one tone curve for the whole film: shots keep their differences, night stays night"""
    to = lambda x, y: x + min(STEP, max(-STEP, y - x)); P = [(0, 0), (p5, to(p5, DARK)), (mean, to(mean, min(MID[1], max(MID[0], mean)))), (p95, to(p95, LIGHT)), (255, 255)]
    return "curves=all='" + ' '.join(f'{x / 255:.3f}/{y / 255:.3f}' for x, y in P) + f"',eq=saturation={.84 if sat > .47 else .94}" + (f',colorbalance=rm=-{k:.3f}:bm={k:.3f}:rh=-{k:.3f}:bh={k:.3f}' if (k := min(.08, max(0, (warm - 45) / 330))) else '')   # more contrast is also more colour, and an orange film gets more orange: both are held


def grade(film):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', film, '-vf', 'fps=2,scale=135:240,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True); assert r.returncode == 0, r.stderr[-300:]
    a = np.frombuffer(r.stdout, 'u1').reshape(-1, 135 * 240, 3).astype(float); y = a @ np.array([.2126, .7152, .0722]); hi = np.maximum(a.max(2), 1); return curve(*(float(np.median(v)) for v in (np.percentile(y, 5, axis=1), y.mean(1), np.percentile(y, 95, axis=1), (a[..., 0] - a[..., 2]).mean(1), (1 - a.min(2) / hi).mean(1))))


def animatic(S, stills, out, total, film=None):
    """film: the drawn video in place of the stills; a shot that dissolves away holds its last picture for that long. A blend begins with nothing of the new picture in it, so it begins on the last moving frame: begun one later, that frame would stand twice"""
    a, f, D = [], [], .28; cur = None; name = 'film' if film else 'animatic'
    for i, s in enumerate(S): d = round((s['start'] + s['duration']) * FPS) / FPS - round(s['start'] * FPS) / FPS + (D if i + 1 < len(S) and S[i + 1]['transition'] in XF else 0); k0 = round(s['start'] * FPS); k1 = round((s['start'] + s['duration']) * FPS); cut = f"setpts=PTS-STARTPTS,trim=end_frame={k1 - k0},fps={FPS},tpad=stop_mode=clone:stop_duration={D + 1 / FPS:.4f},trim=end_frame={math.ceil(d * FPS - .001)}," if film else ''; a += ['-ss', f'{max(0, k0 - .5) / FPS:.4f}', '-t', f'{(k1 - k0 + 1) / FPS:.4f}', '-i', film] if film else ['-loop', 1, '-framerate', FPS, '-t', f'{d:.4f}', '-i', f"{stills}/{s['id']}.png"]; f.append(f'[{i}:v]{cut}scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p{f",tpad=start=1:start_mode=clone" if i and s["transition"] in XF else ""},settb=1/{FPS}[p{i}]')
    cur = 'p0'
    for i, s in enumerate(S[1:], 1): t = round(s['start'] * FPS) / FPS; f.append(f'[{cur}][p{i}]xfade=transition={XF[s["transition"]]}:duration={D + 1 / FPS:.4f}:offset={t - 1 / FPS:.4f}[q{i}]' if s['transition'] in XF else f'[{cur}][p{i}]concat=n=2:v=1:a=0,settb=1/{FPS},fps={FPS}[q{i}]'); cur = f'q{i}'
    f.append(f"[{cur}]{grade(film) + ',' if film else ''}ass={out}/words.ass:fontsdir={FONTS}[v]"); ff(*a, '-i', f'{out}/mix.wav', '-filter_complex', ';'.join(f), '-map', '[v]', '-map', f'{len(S)}:a', '-c:v', 'libx264', '-preset', 'medium' if film else 'veryfast', '-crf', 18 if film else 19, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{total:.3f}', f'{out}/{name}.mp4'); return f'{out}/{name}.mp4'


def standing(video):
    """seconds at which the finished film shows the same picture twice: a hitch in a camera that always moves. The words are cut away, they stand on purpose"""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-vf', 'crop=iw:ih*.7:0:0,scale=270:336:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE); a, i, T = None, 0, []; import numpy as np
    while len(b := p.stdout.read(270 * 336)) == 270 * 336:
        c = np.frombuffer(b, 'u1').astype(float); a is not None and abs(c - a).mean() < .15 and T.append(round(i / FPS, 2)); a = c; i += 1
    return T


def panel(N, S, out, total):
    W = [w for n in N for w in n['words']]; at = lambda t: [s for s in S if s['start'] <= t][-1]; say = lambda a, b: ' '.join(w['w'] for w in W if a <= w['t0'] < b); L = ['# Panel timeline', '', f'Length {total:.1f} s. Read this and look at the stills only, never the plan. Seconds 0 to 3 are the hook.', '', '| s | said | shot | on the picture |', '|---|---|---|---|']
    for k in range(int(total) + 1): s = at(k + .5); L.append(f"| {k}{' HOOK' if k < 3 else ''} | {say(k, k + 1)} | {s['id']} | {s['shot']}, {s['movement']}: {s['visual_event']} |")
    open(f'{out}/PANEL_TIMELINE.md', 'w').write('\n'.join(L) + '\n'); w = []; first = W[0]['t0']; n3 = sum(s['start'] + k['t'] < 3.4 for s in S for k in s.get('camera_path') or [dict(t=0)])
    if first > .6: w.append(f'the voice starts at {first:.2f} s: start by 0.6 s')
    if not TENSE.search(say(0, 4)): w.append('the first line holds no question, turn or stake')
    if n3 < 2: w.append('one picture for the first 3 s: change it')
    [w.append(f"{s['id']} stands {s['duration']:.1f} s: over 5 s a short loses viewers") for s in S if s['duration'] / max(1, len(s.get('camera_path') or [])) > 5]
    if total - W[-1]['t1'] > 1.6: w.append(f"{total - W[-1]['t1']:.1f} s after the last word: end on the payoff")
    return w


def main(film, stills, out, o):
    os.makedirs(out, exist_ok=True); out = os.path.abspath(out); J = lambda n: json.load(open(f'{film}/{n}.json')); N, S = J('narration'), J('shots')['shots']; total = S[-1]['start'] + S[-1]['duration']; R = dict(faults=[], warnings=[])
    drawn = o('film') if '--film' in sys.argv else None; miss = [s['id'] for s in S if not drawn and not os.path.exists(f"{stills}/{s['id']}.png")]
    if miss: sys.exit(f'no still for {miss}')
    R['faults'] += voice(N, o('voice-model'), out, total, film); r = sh(o('earshot'), os.path.join(HERE, 'sound_mix.py'), film, out, '--voice', f'{out}/voice.wav'); print(r.stdout[-600:], r.stderr[-300:] if r.returncode else ''); R['faults'] += [f"{e['shot']} {e['sound']}: {e['fault']}" for e in json.load(open(f'{out}/sound_report.json'))['events'] if 'fault' in e]
    words(N, out); video = animatic(S, stills, out, total, drawn); R['faults'] += [f'the picture flashes at {t} s' for t in flashing(brightness(video))]; R['warnings'] += panel(N, S, out, total)
    if drawn: R['faults'] += [f'the same picture stands twice at {x} s' for x in standing(video)]
    if '--no-measure' not in sys.argv:
        K = f'{ROOT}/.claude/skills/ricks-clips-check/scripts'; open(f'{out}/cuts.txt', 'w').write(','.join(f"{s['start']:.3f}" for s in S)); r = sh('python3', f'{K}/measure.py', video, '--out', f'{out}/gauge', '--shots', f'{out}/cuts.txt'); W = [dict(w=w['w'], s=w['t0'], e=w['t1']) for n in N for w in n['words']]
        r.returncode or json.dump(dict(model='the timings of our own voice', text=' '.join(n['text'] for n in N), words=W), open(f'{out}/gauge/words.json', 'w')); r2 = sh('python3', f'{K}/compare.py', f'{out}/gauge'); R['measure'] = f'{out}/gauge/report.md' if not r.returncode + r2.returncode else (r.stderr + r2.stderr)[-500:]
    R['not_checked'] = ([] if drawn else ['motion (these are stills)']) + ['whether the film is good: a person looks, listens and reads the panel']; json.dump(R, open(f'{out}/final_check.json', 'w'), indent=1); [print('FAULT', x) for x in R['faults']]; [print('WARN', x) for x in R['warnings']]; print('final check:', len(R['faults']), 'faults,', len(R['warnings']), 'warnings;', R.get('measure', 'not measured')); return len(R['faults'])


if __name__ == '__main__': A = sys.argv; sys.exit(1 if main(*A[1:4], lambda k: A[A.index('--' + k) + 1]) else 0)
