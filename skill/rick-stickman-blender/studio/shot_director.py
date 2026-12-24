"""shot_director: narration sentence + beat -> shots. Pure python. Output shots use the film-spec shot schema (film_spec/SCHEMA.md) and camera_grammar shot codes.
   beat = {s: sentence index, intent, subject, agent?, object?, loc, act?, expr?, event?, sfx?, light?}
   INTENTS decide how many shots a sentence needs, which sizes, which camera move, and what must visibly happen (a 'visual event'); nothing is 'show the nouns'."""
import re
# intent -> list of (shot code, role, weight, el, move, event template). {subject}{agent}{object} come from the beat.
INTENTS = {
 'establish': [('EWS', 'geography', 1.0, 12, 'push', '{subject} seen small inside the whole place; the viewer learns where and when')],
 'orient':    [('WS', 'geography', 1.0, 4, 'pan', '{subject} moves through the place while the layout reads left to right')],
 'process':   [('MWS', 'action', 1.0, 2, 'track', '{agent} works at {object}; the work is visible step by step')],
 'mechanism': [('MWS', 'context', 0.45, 3, 'none', '{agent} reaches toward {object}'), ('ECU', 'detail', 0.55, 0, 'push', '{object} moves: the mechanism shows what the sentence explains')],
 'reveal':    [('WS', 'setup', 0.35, 3, 'none', '{subject} carries on normally before the change'), ('CU', 'reaction', 0.30, 0, 'push', '{agent} notices; eyes widen and head turns'), ('POV', 'discovery', 0.35, 0, 'none', '{object} enters the view and the distance to it reads')],
 'reaction':  [('MCU', 'reaction', 1.0, 0, 'push', '{agent} reacts with the face and shoulders to what was just said')],
 'consequence': [('HIGH', 'overview', 0.55, 22, 'crane', 'the result spreads across {subject} and can be seen from above'), ('MS', 'human', 0.45, 0, 'none', '{agent} looks at the result and takes it in')],
 'contrast':  [('WS', 'before', 0.5, 3, 'none', '{subject} in the old state, slow and crowded'), ('WS', 'after', 0.5, 3, 'none', '{subject} in the new state, same framing, different speed')],
 'human':     [('MS', 'human', 1.0, 0, 'none', '{agent} speaks or decides; the face tells what the line means')],
 'danger':    [('LOW', 'threat', 0.5, -6, 'push', '{object} looms over {agent}'), ('CU', 'reaction', 0.5, 0, 'none', '{agent} freezes; fear on the face')],
 'insert':    [('ECU', 'detail', 1.0, 0, 'none', '{object} fills the frame while its state changes')],
 'compare':   [('MS', 'human', 0.45, 0, 'none', '{agent} looks up at {object} and weighs what it shows'), ('ECU', 'detail', 0.55, 0, 'push', '{object} moves on: the number it shows is the argument')],
 'finale':    [('HIGH', 'overview', 1.0, 24, 'crane', 'the whole place opens up from above and the result shows in how everything moves')],
}
SFX = [(r'hammer|rivet|clang|strike', 'metal hammering'), (r'steam|boiler|whistle', 'steam hiss'), (r'engine|motor|start|crank', 'engine turning over'), (r'rope|winch|chain|belt', 'chain and rope creak'),
       (r'crowd|workers|men|hundreds', 'workshop murmur'), (r'clock|minute|hour|time', 'clock tick'), (r'train|locomotive', 'locomotive chuff'), (r'rain', 'rain'), (r'footstep|walk', 'footsteps on boards'), (r'door', 'door'), (r'horse|carriage', 'hooves on cobbles')]
ORDER = ['EWS', 'HIGH', 'WS', 'LOW', 'MWS', 'POV', 'MS', 'TWO', 'OTS', 'MCU', 'CU', 'ECU']
def sfx_for(text, extra=None):
    out = [s for p, s in SFX if re.search(p, text.lower())]
    return list(dict.fromkeys((extra or []) + out))[:3]
def fill(t, beat): return t.format(subject=beat.get('subject', 'the scene'), agent=beat.get('agent', beat.get('subject', 'the worker')), object=beat.get('object', 'the work'))
def plan(story, beats, min_dur=1.2, loc_default='main'):
    """story.narration (timed) + beats -> shot list with contiguous start/duration. A beat with intent 'none' reuses the previous shot."""
    shots = []; n = 0; by = {b['s']: b for b in beats}
    nar = story['narration']
    for k, sent in enumerate(nar):
        b = by.get(sent['i'])
        if not b: raise ValueError(f'sentence {sent["i"]} has no beat: every line needs a visual direction')
        if b.get('hold'):   # the last picture runs on under this line
            if not shots: raise ValueError('the first line has nothing to hold')
            e = nar[k + 1]['t0'] if k + 1 < len(nar) else story['duration_s']; shots[-1].setdefault('holds', []).append(sent['i']); shots[-1].update(duration=round(e - shots[-1]['start'], 3), spoken=(shots[-1].get('spoken') or shots[-1]['narration']) + ' ' + sent['text']); continue
        if b.get('shots'):
            if b['shots'][0].get('at') and shots:   # it starts inside the line: until that word the last picture runs on
                a = anchor(sent, b['shots'][0]['at'], 0)[1]; shots[-1].update(duration=round(a - shots[-1]['start'], 3), spoken=(shots[-1].get('spoken') or shots[-1]['narration']) + ' ' + ' '.join(w['w'] for w in sent['words'] if w['t0'] + .06 < a)); sent = dict(sent, t0=a)
            for x in directed(sent, b, 0.0 if k == 0 else sent['t0'], nar[k + 1]['t0'] if k + 1 < len(nar) else story['duration_s'], loc_default): n += 1; x['id'] = f'shot_{n:03d}'; shots.append(x)
            continue
        tmpl = INTENTS[b['intent']]; t = 0.0 if k == 0 else sent['t0']; span = (nar[k + 1]['t0'] if k + 1 < len(nar) else sent['t1'] + 0.6) - t   # shots tile the timeline: each runs until the next line starts
        ws = [x[2] for x in tmpl]
        while len(tmpl) > 1 and span * min(ws) / sum(ws) < min_dur: i = ws.index(min(ws)); tmpl = tmpl[:i] + tmpl[i + 1:]; ws = [x[2] for x in tmpl]
        tot = sum(ws)
        for code, role, w, el, move, ev in tmpl:
            n += 1; d = span * w / tot
            shots.append(dict(id=f'shot_{n:03d}', start=round(t, 3), duration=round(d, 3), scene=b.get('scene', b.get('loc', loc_default)), location=b.get('loc', loc_default),
                purpose=f'{role}: ' + sent['text'][:70], subject=b.get('subject_' + role) or b.get('subject'), agent=b.get('agent'), object=b.get('object'), shot=(b.get('shot') if code == tmpl[0][0] and b.get('shot') else code), el=b.get('el', el), lens=(b.get('lens') if code == tmpl[0][0] else None), move=move, role=role,
                act=b.get('act', 'stand'), expr=b.get('expr', 'neutral'), visual_event=b.get('event_' + role) or b.get('event') or fill(ev, b), narration=sent['text'], overlay=b.get('overlay'), narration_relation='illustrates',
                narration_i=sent['i'], sfx=sfx_for(sent['text'] + ' ' + b.get('event', ''), b.get('sfx')), light=b.get('light'), emotion=sent.get('delivery', ''), transition='cut', az=b.get('az', 0)))
            t += d
    for a, b2 in zip(shots, shots[1:]): b2['transition'] = b2['transition'] or ('dissolve' if a['location'] != b2['location'] else 'cut')   # another place melts in unless the director said how
    if shots: shots[0]['transition'] = shots[0]['transition'] or 'cut'
    return shots
def anchor(sent, word, j):
    """(index, time) of the first such word from j on; two frames early: a cut on the word reads as late"""
    if isinstance(word, int): return word, round(sent['words'][min(word, len(sent['words']) - 1)]['t0'] - 0.07, 3)   # the n-th word of the line
    c = lambda w: re.sub(r'\W', '', w).lower(); hit = [q for q in range(j, len(sent['words'])) if c(sent['words'][q]['w']) == c(word)]
    if not hit: raise ValueError(f"line {sent['i']}: anchor word '{word}' not found after the previous one")
    return hit[0], round(sent['words'][hit[0]]['t0'] - 0.07, 3)
def rhythm(shots, story, rules=2):
    """what makes a short feel nervous or slow. Limits from ten Rick's Clips Shorts and from our own first film, which cut twice as often as they do"""
    p = []; T = shots[-1]['start'] + shots[-1]['duration']; bare = lambda s: s.get('people') is not None and not s['people']; run = 0
    top = 26 if rules < 3 else 23; long = lambda s: max(b - a for a, b in zip([0] + [k['t'] for k in (s.get('path') or [])[1:]], [k['t'] for k in (s.get('path') or [])[1:]] + [s['duration']]))   # a take with several framings counts by its longest one
    if len(shots) * 60 / T > top: p.append(f'{len(shots)} shots in {T:.0f} s: at most {int(T * top / 60)}. Let one picture run on: hold=True on a beat, or at=<word> on its first shot')
    for s in shots:
        run = run + 1 if bare(s) else 0
        if run == 3: p.append(f'{s["id"]}: three pictures in a row without a person')
        if s['duration'] > 5.6 and (rules < 3 or long(s) > 5.6): p.append(f'{s["id"]} stands {s["duration"]:.1f} s: cut to something new inside it')
    if shots[0]['duration'] > 3.6 and (rules < 3 or long(shots[0]) > 3.6): p.append(f'the first picture stands {shots[0]["duration"]:.1f} s: change it by 3.6 s')
    turn = [n['t0'] for n in story['narration'] if TURN.search(n['text'])] + [T]; a = 0
    for t in turn if rules < 3 else []:   # the form (studio/tale.py) already holds question, worse, reason, answer in place
        if t - a > 9: p.append(f'nothing turns between {a:.0f} s and {t:.0f} s: put a but, then, until, a question or a stake there')
        a = t
    return p
TURN = re.compile(r"\?|\b(but|then|until|instead|suddenly|yet|still|only|never|nobody|no one|except|however|till|snapped|broke|died|secret|wrong|why|how|almost|now|that night|by morning|in the morning|years later)\b", re.I)
def directed(sent, b, t0, t1, loc_default):
    """a beat whose shots the director wrote out: b['shots'] = [dict(at=<word of the line this shot starts on>, shot, subject, event, cam | az/el/lens, to, people, assets, ...)]. The cut lands on the start of that spoken word, so picture and
    word stay locked when real voice timings replace the estimated ones. The first shot starts with the line."""
    out = []; ts = []; j = 0
    for i, x in enumerate(b['shots']):
        if i == 0: ts.append(t0); continue
        j, t = anchor(sent, x['at'], j); j += 1; ts.append(max(t0, t))
    import craft
    for i, x in enumerate(b['shots']):
        x = craft.apply(x); a, e = ts[i], (ts[i + 1] if i + 1 < len(ts) else t1); g = lambda k, d=None: x.get(k, b.get(k, d)); lo = g('loc', loc_default)
        out.append(dict(start=round(a, 3), duration=round(e - a, 3), scene=lo, location=lo, purpose=g('purpose') or f"{g('role', b['intent'])}: {sent['text'][:70]}", subject=g('subject'), agent=g('agent'), object=g('object'), shot=x['shot'], el=x.get('el', 2), lens=x.get('lens'), az=x.get('az', 0), az_abs=True, screen=x.get('screen', (.5, .5)),
            move=x.get('move', 'none'), role=x.get('role', b['intent']), act=g('act', 'stand'), expr=g('expr', 'neutral'), visual_event=x['event'], narration=sent['text'], spoken=' '.join(w['w'] for w in sent['words'] if a - .001 <= w['t0'] + .07 < e), overlay=x.get('overlay'), narration_relation=x.get('relation', 'illustrates'), narration_i=sent['i'],
            sfx=[n + (f'@{when(sent, t, x, a, e)}' if t else '') for q in x['sfx'] for n, _, t in [q.partition('@')]] if x.get('sfx') is not None else sfx_for(x['event']), light=g('light'), emotion=sent.get('delivery', ''), transition=x.get('transition'), craft=x.get('craft', []), light_mod=x.get('light_mod'), audio_lead=x.get('audio_lead', 0.0), still=x.get('still'), beat_intent=g('beat_intent'), path=route(sent, x, a, e, 0), fx=[dict(f, t=when(sent, f.get('t', 'hit'), x, a, e)) for f in x.get('fx') or []], talk=x.get('talk') and said(sent, a, e), settle=x.get('settle', False), energy=b.get('energy', 3), cam=x.get('cam'), to=x.get('to'), people={c: timed(p, sent, x, a, e) for c, p in (x.get('people') or {}).items()} if x.get('people') is not None else None, state_assets=[timed(q, sent, x, a, e) for q in x.get('assets', [])], notice=x.get('notice', ''), understand=x.get('understand', ''), change=x.get('change', '')))
    return out
def route(sent, x, a, e, j):
    """the framings a camera passes through, in seconds of the shot. at = word (or its number in the line) on which that framing has arrived; without a word they are spread evenly"""
    P = x.get('path')
    if not P: return None
    out = []; n = len(P)
    for i, k in enumerate(P): t = 0.0 if i == 0 else (anchor(sent, k['at'], j)[1] + .12 - a if k.get('at') is not None else (e - a) * i / n); out.append(dict(k, t=round(min(max(t, out[-1]['t'] + .5 if out else 0), max(.1, e - a - .3)), 3)))
    return [k for i, k in enumerate(out) if i == 0 or k['t'] - out[i - 1]['t'] > .45]   # no room for the move: that framing is left out
def when(sent, t, x, a, e):
    """second of the shot: a number, 'hit' (the moment the staged action lands, as studio/motion.py plays it) or a word of the line"""
    if t == 'hit': import motion; st = x.get('still') or .5; return round((e - a) * st * (1 if any(p.get('action') in motion.STRIKE for p in (x.get('people') or {}).values()) else .72), 3)
    try: return round(float(t), 3)
    except ValueError: return round(max(0, anchor(sent, int(t[1:]) if re.match(r'#\d+$', t) else t, 0)[1] + .07 - a), 3)
def timed(q, sent, x, a, e):
    """moves written in seconds, words or 'hit' (auto_direct) become fractions of the shot. What falls ('in') lands at its time, so it starts earlier"""
    if q.get('clock') != 's': return q
    return {**{k: v for k, v in q.items() if k != 'clock'}, 'moves': [[round(min(.9, max(.02, when(sent, m[0], x, a, e) - (m[2] if m[3:] == ['in'] else 0)) / (e - a)), 3) if m[0] else 0, *m[1:2], *[round(min(.8, v / (e - a)), 3) for v in m[2:3]], *m[3:]] for m in q['moves']]}
def said(sent, a, e):
    """the words a person in the picture speaks: those between quotation marks. Seconds of the shot"""
    on = False; out = []
    for w in sent['words']:
        on = on or bool(re.match(r'["\u201c]', w['w'])); on and a <= w['t0'] < e and out.append([round(w['t0'] - a, 3), round(w['t1'] - a, 3)]); on = on and not re.search(r'["\u201d][.,!?]*$', w['w'])
    return out
def critique(shots):
    import craft; return _critique(shots) + craft.lint([dict(s, movement=s['move']) for s in shots])
NOT_VERB = r'(?:of|the|an?|his|her|its|their|some|many|few|all|two|three|four|five|six|ten|and|or|in|with|under|over|at|on|from|to|by|into|between|behind)'
def has_action(event):
    """a known verb, or a word in -s that stands where a verb stands ('a boy stirs', 'his face lights up'), not a plural ('two glasses', 'a row of bottles')"""
    return bool(re.search(r'\b(mov|turn|reach|notic|enter|work|carr|look|speak|freez|spread|fill|read|react|walk|pull|push|lift|run|roll|open|tighten|show|seen|chang|loom|decid|learn|slid|point|wait|nod|fit|catch|stand|sit|drag|drive|weigh|cut|go|goes|swing|stop|hold|jam|bite|rise|hang|throw|open|wait|snap|spring|drop|lift|parts|climb|smash|lies|sit|widen|watch|star|grow|smil|laugh|cheer|gasp|call|shout|kneel|bend|fly|flies|burn|melt|break|broke)\w*', event) or re.search(r"(?<!\S)(?!" + NOT_VERB + r"\s)[a-z'-]+\s+[a-z]+(?<![sui])s\b", event.lower()))


def _critique(shots):
    """director's gates. returns list of problems: size monotony, missing establishing shot, no action, jump cuts, reaction after reveal, sentence with only nouns shown"""
    p = []
    if shots and not any(s['shot'] in ('EWS', 'WS', 'HIGH', 'LOW') for s in shots[:3]): p.append('no establishing shot among the first three: the viewer does not know where he is')   # a close detail may open a film
    run = 1
    for a, b in zip(shots, shots[1:]):
        run = run + 1 if a['shot'] == b['shot'] and a['subject'] == b['subject'] else 1
        if run >= 3: p.append(f'{b["id"]}: three shots in a row of the same size and subject')
        if not b.get('cam') and a['shot'] == b['shot'] and a['subject'] == b['subject'] and abs(a.get('az', 0) - b.get('az', 0)) < 30 and a['location'] == b['location'] and a['narration_i'] != b['narration_i']: p.append(f'{b["id"]}: jump cut risk (same size+subject, <30 deg apart); change az or size')
    for s in shots:
        if len(s['visual_event'].split()) < 3: p.append(f'{s["id"]}: no visual event')
        if s['duration'] < (0.75 if s.get('cam') else 0.9):   # written-out impact inserts may be short
             p.append(f'{s["id"]}: {s["duration"]}s too short to read')
        if not has_action(s['visual_event']): p.append(f'{s["id"]}: visual event has no verb of action')
    sizes = {s['shot'] for s in shots}
    if len(sizes) < 4: p.append(f'only {len(sizes)} shot sizes used; a film needs variety')
    for i, s in enumerate(shots):
        if s.get('people') is None and s['role'] == 'discovery' and (i == 0 or shots[i - 1]['role'] != 'reaction'): p.append(f'{s["id"]}: discovery without a reaction shot before it')
    return p
