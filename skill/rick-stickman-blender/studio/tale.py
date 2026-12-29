"""tale: the story form. A writer fills one short form; this file checks the script like an editor, plans the energy, turns every row into directed shots and writes an ordinary film module.
    python3 studio/tale.py <form.py>            -> story.py beside it (or every fault, each with what to write instead)
    python3 studio/tale.py --rows               the parts of a story and the sequences, printed from the code
The form is references/START_HERE.md. Rules come from ten Rick's Clips Shorts: a strange fact, a question by a third, it gets worse, "You see," the reason, the answer at two thirds, an end that says the beginning again."""
import html, json, os, pprint, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'tools')]
import sequences as sq
from story_intel import GENERIC, spoken
# part: (what it does, energies that suit it, example line)
PARTS = dict(oddity=('the strangest true thing, first, no year, no greeting', (3, 5), 'The ice pop was invented by a boy who forgot to clean up.'), setup=('who and what, one short line', (1, 4), 'He was eleven, and stirring himself a soda.'),
 question=('the puzzle the film answers; ends with ?', (2, 4), 'So how does a forgotten drink become the most famous sweet in the world?'), worse=('it gets worse or stranger; one or more rows', (1, 5), 'But that night the cold came down like a hammer.'),
 you_see=('the reason, begins with "You see,"', (2, 4), 'You see, ice grips wood like glue.'), answer=('what happened in the end, the strongest picture', (4, 5), 'He pulled the stick, and the whole drink came with it.'), after=('what came of it; optional', (1, 4), 'So eighteen years later he sold it.'), echo=('says the beginning again with what we know now', (2, 4), 'All because one boy never cleaned up.'))
ORDER = ['oddity', 'setup', 'question', 'worse', 'you_see', 'answer', 'after', 'echo']
JOIN = re.compile(r"^(but|so|and|then|because|until|now|yet|instead|except|which|that|this|meanwhile|even|still|if|when|by|in the|you see|all because|only|suddenly|unfortunately|naturally|of course)\b", re.I); WEAK = ['very', 'really', 'basically', 'in order to', 'needless to say', 'as you can see', 'it is important']
STOP = set('the a an and of to in on at it he she his her they was were is are had has have with for that this who by from as not so but all him them its one be been did do when then what how into up out over no'.split()); stem = lambda w: re.sub(r"(ing|ed|es|s|e)$", '', re.sub(r"\W", '', w.lower()))
DARK = {'night', 'dramatic_interior', 'candle', 'sunset'}
wc = lambda t: len(spoken(t).split())
sents = lambda t: [x for x in re.split(r'(?<=[.!?])["\u201d]?\s+', t.strip()) if x]


def check(T, places=None):
    """every fault of the form with what to write instead. (faults, notes)"""
    E, W = [], []; R = T.get('rows') or []; parts = [r.get('part') for r in R]
    for k in ('title', 'year', 'region', 'facts', 'roles', 'places', 'rows'):
        if not T.get(k): E.append(f"'{k}' is missing at the top of the form")
    if E: return E, W
    row = lambda i: f"row {i + 1} ({parts[i]})"
    for i, r in enumerate(R):
        if parts[i] not in PARTS: E.append(f"row {i + 1}: part '{parts[i]}' is not one of {', '.join(PARTS)}"); continue
        s = r.get('scene'); miss = [k for k in ('say', 'shows', 'energy', 'scene') if not r.get(k)]
        if miss: E.append(f"{row(i)}: give {', '.join(miss)}"); continue
        if s not in sq.SEQ: E.append(f"{row(i)}: scene '{s}' does not exist. There are: {', '.join(sq.SEQ)}"); continue
        for need in sq.SEQ[s][1].split():
            if not any(r.get(k) for k in need.split('|')): E.append(f"{row(i)}: scene '{s}' needs {need.replace('|', ' or ')}=...")
        for k in ('who', 'other'):
            if r.get(k) and r[k] not in T['roles']: E.append(f"{row(i)}: {k}='{r[k]}' is not in roles ({', '.join(T['roles'])})")
        if r.get('place') and r['place'] not in T['places']: E.append(f"{row(i)}: place '{r['place']}' is not in places ({', '.join(T['places'])})")
        if r.get('hit') and r['hit'].replace('break', 'break_') not in sq.HIT: E.append(f"{row(i)}: hit '{r['hit']}' is not one of {', '.join(h.rstrip('_') for h in sq.HIT)}")
        for c in r.get('behind') or []:
            if c not in T['roles']: E.append(f"{row(i)}: behind='{c}' is not in roles ({', '.join(T['roles'])})")
        if r.get('behind') and r.get('on_thing'): E.append(f"{row(i)}: nobody on the floor is seen behind somebody who stands on a thing: move behind=... to a row on the ground, or use crowd=...")
        lo, hi = PARTS[parts[i]][1]
        if not isinstance(r['energy'], int) or not lo <= r['energy'] <= hi: E.append(f"{row(i)}: energy {r['energy']} does not suit this part: {lo} to {hi}")
        if r.get('fact') is None and not r.get('invented'): E.append(f"{row(i)}: say where the line comes from: fact='<id>' or invented=True for things nobody recorded")
        if r.get('fact') and r['fact'] not in T['facts']: E.append(f"{row(i)}: fact '{r['fact']}' is not in facts ({', '.join(T['facts'])})")
        if r.get('on') and re.sub(r'\W', '', r['on'].split()[0]).lower() not in [re.sub(r'\W', '', w).lower() for w in r['say'].split()]: E.append(f"{row(i)}: on='{r['on']}' is not a word of its line")
        n = wc(r['say']); n > 34 and E.append(f"{row(i)}: {n} words in one row: split it into two rows"); [E.append(f"{row(i)}: a sentence of {wc(x)} words cannot be said in one breath: cut it to 24 or fewer: '{x[:60]}...'") for x in sents(r['say']) if wc(x) > 24]
        l = r['say'].lower(); [E.append(f"{row(i)}: take out '{w}'") for w in WEAK if re.search(r'\b' + w + r'\b', l)]; [E.append(f"{row(i)}: '{g}' is how everybody starts: say the thing itself") for g in GENERIC if g in l]
        if re.search(r"\b(subscribe|follow me|like this video|welcome)\b", l): E.append(f"{row(i)}: no greeting and no asking for clicks")
        if re.search(r"\bI\b", re.sub(r'["\u201c][^"\u201d]*["\u201d]', '', r['say'])): E.append(f"{row(i)}: the teller never says I")
        if re.search(r'["\u201c]', r['say']) and s != 'says': E.append(f"{row(i)}: words in quotation marks are spoken by a person: use scene='says' with who=<speaker>")
    if E: return E, W
    for p in ('oddity', 'question', 'worse', 'you_see', 'answer', 'echo'):
        if p not in parts: E.append(f"no '{p}' row: {PARTS[p][0]}. Like: {PARTS[p][2]}")
        elif p != 'worse' and parts.count(p) > 1: E.append(f"{parts.count(p)} '{p}' rows: keep the best one")
    if [ORDER.index(p) for p in parts] != sorted(ORDER.index(p) for p in parts): E.append(f"the rows are out of order: {' > '.join(ORDER)}. A setup line that comes later is a 'worse' or 'after' row")
    if E: return E, W
    n = [wc(r['say']) for r in R]; tot = sum(n); at = lambda p: sum(n[:parts.index(p)]) / tot; first, last = R[0]['say'], R[-1]['say']
    q = R[parts.index('question')]['say']; y = R[parts.index('you_see')]['say']
    if tot < 85: E.append(f'{tot} words: a film needs 95 to 150 (30 to 45 s). Add a worse row')
    if tot > 200: E.append(f'{tot} words: over a minute. Cut the row that would be missed least')
    if wc(first) > 16: E.append(f'the first line has {wc(first)} words: at most 16, one clause')
    if re.search(r'\b1[0-9]{3}\b|\b20\d\d\b', first): E.append('the first line has a year: move it to a later row, open on the strange thing')
    if '?' not in q: E.append(f"the question row has no question mark. Like: {PARTS['question'][2]}")
    if '?' in first: E.append('the first line is a question: state the strange fact, ask in the question row')
    if not .10 <= at('question') <= .36: E.append(f"the question comes at {at('question'):.0%} of the words: between 11 and 35 %. {'Cut the rows before it' if at('question') > .3 else 'Put a setup row before it'}")
    if not y.lower().startswith('you see,'): E.append('the you_see row begins with "You see,"')
    if sum(r['say'].lower().count('you see,') for r in R) > 1: E.append('"You see," is said once')
    if not .52 <= at('answer') <= .80: E.append(f"the answer comes at {at('answer'):.0%} of the words: between 55 and 78 %. {'Cut after rows' if at('answer') < .5 else ''}{'Cut a worse row or add an after row' if at('answer') > .8 else 'Add a worse row before it' if at('answer') < .55 else ''}")
    if '?' in last: E.append('the last line is a statement, not a question')
    if wc(last) > 20: E.append(f'the last line has {wc(last)} words: at most 20')
    A, B = ({stem(w) for w in t.split() if w.lower().strip('.,!?') not in STOP and len(stem(w)) > 2} for t in (first, last))
    if not A & B: E.append(f"the last line does not say the beginning again: use one of its words ({', '.join(sorted(A))}). Like: {PARTS['echo'][2]}")
    J = T.get('joke'); alltext = ' '.join(r['say'] for r in R)
    if not J or J.lower() not in alltext.lower(): E.append("joke='...' : copy here the words of the script that make people smile, word for word. A plain comparison is enough: 'the cold came down like a hammer'")
    if not re.search(r'["\u201c]', alltext): E.append("nobody speaks: let one person say a short line in quotation marks, scene='says'. Like: He told his mother, \"It's a drink on a stick.\"")
    S = [x for r in R for x in sents(r['say'])]; join = sum(bool(JOIN.match(x)) for x in S[1:]) / max(1, len(S) - 1); short = sum(wc(x) <= 6 for x in S)
    if join < .25: E.append(f"only {join:.0%} of the sentences lean on the one before: begin three or more with But, So, Then, And, Until, Because")
    if short == 0: E.append('every sentence is long: one of two to six words makes the rest move. Like: It was solid ice.')
    if (y_ := len(re.findall(r'\b(1[0-9]{3}|20\d\d)\b', alltext))) > 1: E.append(f'{y_} years are said: one is enough')
    if len(re.findall(r'\d[\d,.]*', alltext)) > 3: E.append('more than three figures: keep the one that surprises')
    e = [r['energy'] for r in R]
    for i, (a, b) in enumerate(zip(e, e[1:])):
        if a == b and R[i]['scene'] == R[i + 1]['scene']: E.append(f"rows {i + 1} and {i + 2} feel the same ({R[i]['scene']}, energy {a}): change the scene or the energy of one")
        if b == 5 and a > 3: E.append(f"row {i + 2} is the loudest (5) and the row before it is {a}: put a quiet row (1 to 3) before it")
        if i + 2 < len(e) and a == b == e[i + 2]: E.append(f"rows {i + 1} to {i + 3} all have energy {a}: go up or down")
    if max(e) < 5: E.append('no row has energy 5: the answer or the worst moment should')
    if min(e) > 2: E.append('no row is quiet: give one energy 1 or 2')
    if len({r['scene'] for r in R}) < min(5, len(R) - 2): E.append('too few kinds of scenes: use at least five different ones')
    if not any(p.get('light') in DARK for p in T['places'].values()): E.append(f"no dark place: give one place light='night' or 'dramatic_interior' and play a quiet row there")
    if not any(r.get('hit') for r in R): E.append(f"nothing hits: give one row hit=... ({', '.join(h.rstrip('_') for h in sq.HIT)}) with on='<the word it happens on>'")
    k = sum(sq.CUTS[r['scene']] for r in R); sec = tot / WPS + .25 * len(R)
    if k * 60 / sec > 22: E.append(f"{k} pictures in about {sec:.0f} s: at most {int(sec * 22 / 60)}. danger, discover, turned and hurry have two each: swap one for at_work or one_take")
    if k * 60 / sec < 10: E.append(f'{k} pictures in about {sec:.0f} s: too few')
    E += hooks(T)
    E += [f"row {i + 1}: tag='{r['tag']}' is not one of {', '.join(CAMERA)}" for i, r in enumerate(R) if r.get('tag') and r['tag'] not in CAMERA]
    if T.get('direct'): E += direct(T)
    W += weakest(R)
    W.append(f'{tot} words, about {sec:.0f} s, {k} pictures, question at {at("question"):.0%}, answer at {at("answer"):.0%}, {join:.0%} joined sentences'); return E, W


WPS = 3.1   # words a second of the voice at its own speed (never sped up)


def hooks(T):
    """form 'hooks': six openings or more, three kinds or more, each a picture (shows), a spoken line (say) and words on screen (screen). It must name a thing that is in the picture and be read with the sound off. None: not asked for"""
    H = T.get('hooks')
    if not H: return []
    E = [f'hooks: {len(H)} openings written, write at least 6'] * (len(H) < 6)
    E += ['hooks: use at least 3 kinds (kind=...): question, strange_fact, stakes, contradiction, number'] * (len({h.get('kind') for h in H}) < 3)
    for i, h in enumerate(H):
        n = f'hook {i + 1}'; miss = [k for k in ('say', 'shows', 'screen', 'thing') if not h.get(k)]
        if miss: E.append(f"{n}: missing {', '.join(miss)}"); continue
        t = h['thing'].replace('_', ' ').lower()
        if t not in h['shows'].lower(): E.append(f"{n}: '{t}' is not in the picture (shows): the first frame must show what is named")
        if t not in (h['screen'] + ' ' + h['say']).lower(): E.append(f"{n}: neither the screen words nor the line names '{t}': with no sound it must still make sense")
        if wc(h['screen']) > 7: E.append(f'{n}: {wc(h["screen"])} words on screen: at most 7')
        if re.match(r'^(in (1[5-9]|20)\d\d|hi\b|hello|hey\b|welcome|have you ever|did you know)', h['say'], re.I): E.append(f'{n}: opens with a year or a greeting')
    if not any(h.get('say') == T['rows'][0]['say'] for h in H): E.append('hooks: the first row must be one of them: pick the best and copy its line')
    return E


def weakest(R, n=3):
    """the lines a person should look at first: long to say, nothing to picture, or starting like the one before"""
    out = []
    for i, r in enumerate(R):
        w = r['say'].split(); why = []
        if len(w) > 18: why.append(f'{len(w)} words, about {len(w) / WPS:.0f} s without a breath')
        if not (r.get('thing') or r.get('who')): why.append('no person or thing to picture')
        if i and w[0].lower() == R[i - 1]['say'].split()[0].lower(): why.append(f'starts with "{w[0]}" like the line before')
        if why: out.append((len(why) + len(w) / 100, f'row {i + 1}: ' + '; '.join(why)))
    return [t for _, t in sorted(out, reverse=True)[:n]]


MOVES = {'walk', 'run', 'grab', 'carry', 'push', 'pull', 'open', 'close', 'fall', 'drop', 'react', 'gasp', 'cheer', 'operate', 'chop', 'tip_hat', 'point', 'lick'}


def direct(T):
    """directing faults (TALE['direct'] = True): every row shows a change, no picture gives the change away early, the end is not the answer again"""
    E = []; R = T['rows']; place = None; seen = []
    for i, r in enumerate(R):
        n = f"row {i + 1} ({r['part']})"; place = r.get('place') or place or next(iter(T['places'])); here = T['places'][place].get('things', {})
        if not r.get('was') or not r.get('now') or r['was'] == r['now']: E.append(f"{n}: say what the picture looks like before and after the line: was='...', now='...'")
        do = {str(r.get(k) or '').partition(':')[0] for k in ('do', 'other_do')}
        if not (r.get('state') or r.get('hold') or do & MOVES or r['scene'] in ('says', 'pull_out', 'strike', 'turned')): E.append(f"{n}: nothing in it changes: give it state={{...}}, an action that moves something ({', '.join(sorted(MOVES))}) or something to hold")
        for thing, new in (r.get('state') or {}).items():
            for j, h in seen + [(i, here)]:
                for q in h.values():
                    if thing not in here or q['kind'] != here[thing]['kind']: continue
                    for k, v in new.items():
                        if k not in q.get('opts', {}): E.append(f"{n}: '{thing}' becomes {k}={v}, but row {j + 1} does not say how it is before: put opts={{'{k}': ...}} in its place")
                        elif q['opts'][k] == v: E.append(f"{n}: '{thing}' becomes {k}={v}, but row {j + 1} already shows it so: the change is given away")
        seen.append((i, here))
    a, e = (next(r for r in R if r['part'] == p) for p in ('answer', 'echo'))
    if (a.get('do'), a.get('hold')) == (e.get('do'), e.get('hold')) and a['scene'] != 'pull_out': E.append('the echo row repeats the pose of the answer: end on the thing the film began with, scene=\'loop_end\'')
    return list(dict.fromkeys(E))


def movie(T):
    """form -> the pieces of a film module"""
    names = {k: v.get('name', k) for k, v in T['roles'].items()}; first = T['rows'][0]['say']; F = [dict(id=k, **(v if isinstance(v, dict) else dict(text=v[0], source=v[1], status='verified', confidence=(v[2] if len(v) > 2 else 'medium')))) for k, v in T['facts'].items()]
    [f.setdefault('status', 'verified') for f in F]; brief = dict(title=T['title'], topic=T.get('topic', T['title']), kind=T.get('kind', 'invention'), year=T['year'], region=T['region'], rules=3, duration_s=0, voice=dict(dict(speed=1.0, pause_stop=.2, lead=.08, tail=.45), **T.get('voice', {})), logline=T.get('logline', first), hook_material=dict(contradiction=first), visual_hooks=dict(contradiction=True), facts=F, reconstructions=T.get('invented', ['Places, clothes and small gestures are invented.']), joke=T['joke'], mood=T.get('mood', 'playful'), parts=[r['part'] for r in T['rows']])
    B, S = [], []
    for i, r in enumerate(T['rows']):
        b = dict(r, i=i, kind=T['places'][pl := r.get('place') or (pl if i else next(iter(T['places'])))]['kind'], names={**names, **{k: k for p in T['places'].values() for k in p.get('things', {})}}); b['hit'] = 'break_' if b.get('hit') == 'break' else b.get('hit'); shots = sq.SEQ[r['scene']][2](b); shots[0].setdefault('transition', r.get('join') or ('dissolve' if i and r['energy'] < 5 else 'cut' if i else None)); shots = [{k: v for k, v in s.items() if v is not None} for s in shots]
        aim(r, shots[0])
        for s in shots: s['understand'] = r.get('understand') or r['shows']; s['role'] = r['part']
        B.append(dict(s=i, intent='process', energy=r['energy'], shots=shots, **({'place': r['place']} if r.get('place') else {}))); S.append(r['say'] + (f"{{f:{r['fact']}}}" if r.get('fact') else '{r}'))
    return dict(BRIEF=brief, SCRIPT=S, ROLES={k: {q: w for q, w in v.items() if q != 'name'} for k, v in T['roles'].items()}, PLACES={n: {**p, 'opts': {'night': True, **p.get('opts', {})}} if p['kind'] == 'factory' and p.get('light') in ('night', 'dramatic_interior', 'candle') else p for n, p in T['places'].items()}, BEATS=B)


# one purpose per beat, and the camera the target spec prefers for it
CAMERA = dict(establish='high-angle long shot or push', action='tracking / follow', reaction='slow push-in, medium close-up', explanation='medium shot or cutaway to a diagram', prop_focus='close-up or push on the object', scale='high-angle long shot or push', payoff='pull-back or elevated view of the result')
BY_PART = dict(setup='establish', you_see='explanation', answer='payoff', echo='payoff')
BY_SCENE = dict(odd_object='prop_focus', alone='prop_focus', how_it_works='explanation', crowd='scale', pull_reveal='scale', turned='reaction', discover='reaction', says='reaction', one_take='establish', loop_end='payoff', last_look='payoff')
def tag(r): return r.get('tag') or BY_PART.get(r['part']) or BY_SCENE.get(r['scene'], 'action')
# what each tag lets the first picture of its row be (references/SHOT_CARDS.md): sizes allowed (first is the one used), and the camera's way
CARD = dict(establish=(('WS', 'HIGH', 'EWS', 'MWS'), 'push'), scale=(('HIGH', 'WS', 'EWS', 'MWS'), 'push'), action=(('MS', 'MWS', 'WS', 'TWO', 'CU'), 'push'), reaction=(('MCU', 'CU', 'MS', 'TWO'), 'push'),
            explanation=(('MS', 'MWS', 'TWO', 'MCU', 'CU', 'OTS'), 'push'), prop_focus=(('CU', 'ECU', 'MCU', 'MS'), 'push'), payoff=(('MWS', 'WS', 'HIGH', 'EWS'), 'pull'))
def aim(r, shot):
    """the tag chooses the camera: a picture whose size does not fit its tag takes the card's, unless the row says why not (camera_why)"""
    sizes, move = CARD[tag(r)]
    if r.get('camera_why'): return
    if shot.get('size') not in sizes: shot['size'] = sizes[0]
    shot.setdefault('move', move)


def storyboard(T, M):
    """timed rows to read before anything is built. Times are estimates from word count until the voice is recorded"""
    t, out = 0.0, []
    for i, (r, b) in enumerate(zip(T['rows'], M['BEATS'])):
        d = wc(r['say']) / WPS + .2
        cam = ', then '.join(f"{s.get('size', '?')} {s.get('move', 'push')}" for s in b['shots'])
        out.append(dict(row=i + 1, t0=round(t, 2), t1=round(t + d, 2), tag=tag(r), spoken=r['say'], action=r['shows'], expression=r.get('face', ''), camera_planned=cam, camera_wanted=CAMERA[tag(r)], caption=r['say'])); t += d
    return out


def sheet(rows):
    K = list(rows[0]); e = lambda v: html.escape(str(v))
    return '<!doctype html><meta charset="utf-8"><title>Storyboard</title><style>body{font:14px sans-serif}table{border-collapse:collapse}td,th{border:1px solid #999;padding:6px;vertical-align:top}</style><table><tr>' + ''.join(f'<th>{k}</th>' for k in K) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{e(r[k])}</td>' for k in K) + '</tr>' for r in rows) + '</table>'


def write(form):
    import auto_direct; T = auto_direct.load(os.path.abspath(form)).TALE; E, W = check(T)
    if E: print(f'THE FORM IS NOT READY: {len(E)} thing{"s" * (len(E) > 1)} to change'); [print(f'  {i + 1}. {e}') for i, e in enumerate(E)]; return None
    out = os.path.join(os.path.dirname(os.path.abspath(form)), 'story.py'); M = movie(T); open(out, 'w').write(f'"""Written by studio/tale.py from {os.path.basename(form)}: change the form, not this file."""\n' + '\n'.join(f'{k} = ' + pprint.pformat(v, width=220, sort_dicts=False) for k, v in M.items()) + '\n'); print(*W); print('energy  ' + ' '.join('▁▂▄▆█'[r['energy'] - 1] for r in T['rows'])); B = storyboard(T, M); d = os.path.dirname(out); json.dump(B, open(os.path.join(d, 'storyboard.json'), 'w'), indent=1); open(os.path.join(d, 'storyboard.html'), 'w').write(sheet(B)); print('wrote', out, 'and storyboard.html'); return out


if __name__ == '__main__':
    if '--rows' in sys.argv: print('PARTS, in this order'); [print(f'  {k:9} energy {a}-{b}  {t}. "{x}"') for k, (t, (a, b), x) in PARTS.items()]; print('SCENES'); [print(f'  {k:13} {t} (needs {n}; {sq.CUTS[k]} picture{"s" * (sq.CUTS[k] > 1)})') for k, (t, n, _) in sq.SEQ.items()]; print('HIT     ', ', '.join(h.rstrip('_') for h in sq.HIT)); sys.exit()
    sys.exit(0 if write(sys.argv[1]) else 1)
