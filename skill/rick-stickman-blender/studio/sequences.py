"""sequences: named ways to show one line of a story. The writer names one and says who and what; this file knows the sizes, the camera's way, the moment of the hit, the effect and the sound on it.
    SEQ[name] = (what it is for, slots it needs, function(b) -> shots for auto_direct)
b = one row of the form (studio/tale.py). A moment is a share of the line (0..1); b['on'] = the word on which the main thing happens. No coordinates here either."""
import os, re, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')]
import actions
FEEL = dict(shock='shock', surprised='shock', worried='sweat', scared='sweat')   # a strong face gets the drawn sign for it
HIT = dict(break_=('debris', 'wood splinter'), smash=('debris', 'heavy crash'), fall=('dust', 'soft thud'), spark=('sparks', 'metal clang'), steam=('steam', 'steam hiss'), shine=('glint', 'bright sting'), dust=('dust', 'soft thud'), snap=('debris', 'rope snap'))


def at_of(b, share):
    """share of the line -> number of the word; b['on'] wins"""
    W = b['say'].split()
    if b.get('on'):
        k = re.sub(r'\W', '', b['on'].split()[0]).lower(); i = [n for n, w in enumerate(W) if re.sub(r'\W', '', w).lower() == k]
        if i: return max(0, i[0])
    return max(1, min(len(W) - 1, round(len(W) * share)))
def share(b, x): W = b['say'].split(); return max(1, min(len(W) - 1, round(len(W) * x)))
def man(b, who=None, **k):
    """one person as the form says it; k wins"""
    do = k.pop('do', b.get('do', 'idle')); act = do.partition(':')[0]; t = b.get('thing'); d = dict(do=do, expr=b.get('face', 'neutral'))
    if act in actions.ACTIONS and actions.ACTIONS[act].get('target') and t: d['at'] = t
    elif t and not b.get('hold') and b.get('look', True) is True: d['look'] = t
    for a in ('hold', 'spot', 'on_thing'):
        if b.get(a): d['on' if a == 'on_thing' else a] = b[a]
    if isinstance(b.get('look'), str): d['look'] = b['look']
    d.update(k); return {q: v for q, v in d.items() if v is not None}
def cast(b, **k):
    W = {b['who']: man(b, **k)}
    if b.get('other'): W[b['other']] = {q: v for q, v in dict(do=b.get('other_do', 'idle'), expr=b.get('other_face', 'neutral'), look=b['who'], spot=b.get('other_spot'), on=b.get('other_on')).items() if v}
    return {**W, **life(b)}
def life(b): return {c: dict(do=('talk', 'walk', 'idle')[i % 3], look='away' if i % 3 == 1 else None, spot=('far_left', 'far_right', 'back_left')[i % 3], expr='worried' if b.get('face') in FEEL else 'happy', extra=True) for i, c in enumerate(b.get('behind', []))}
def fx(b, t='hit', on=None):
    h = b.get('hit'); return [dict(kind=HIT[h][0], t=t, on=on or b.get('thing') or 'hit', power=.7 + .12 * b['energy'])] if h else []
def feel(b, who, face, t=.15): return [dict(kind=FEEL[face], t=t, on=who)] if face in FEEL and b['energy'] > 2 else []
STEPS = dict(farm='grass', forest='leaves', mountain='gravel', beach='sand', street_1900s='stone', street_modern='concrete', station='stone', factory='concrete', workshop='wood', exhibition_hall='wood', parlour='wood', living_room='wood', office_modern='tile', office_period='wood', laboratory='tile')
HANDS = {'operate': 'hands at work', 'grab': 'hand takes it', 'pull': 'wood creak', 'push': 'wood creak', 'open': 'door opens', 'close': 'door shuts', 'read': 'paper page', 'sit': 'cloth rustle', 'cheer': 'crowd cheer', 'fall': 'soft thud', 'carry': 'cloth rustle', 'point': 'sleeve whoosh', 'hold_up': 'sleeve whoosh', 'present': 'sleeve whoosh', 'react': 'jump back', 'run': 'running', 'walk': 'footsteps', 'lick': 'wet lick', 'lie_down': 'cloth rustle'}
def foley(b):
    """what the body itself sounds like when the form names no sound"""
    d = b.get('do', '').partition(':')[0]; s = HANDS.get(d); t = b.get('thing') or ''; s = b['touch'] if d == 'operate' and b.get('touch') else s
    return [] if not s else [f"{s} on {STEPS.get(b.get('kind'), 'stone')}@0.1"] if d in ('walk', 'run') else [f'{s}@0.3'] if d not in ('operate',) else [f'{s}@0.2', f'{s}@1.1']
def noise(b, t='hit'): return _noise(b, t) or foley(b)
def _noise(b, t='hit'): return ([f'{HIT[b["hit"]][1]}@{t}'] if b.get('hit') else []) + [s if '@' in s or not s else f'{s}@{t}' for s in ([b['sound']] if isinstance(b.get('sound'), str) else b.get('sound', []))]
def sh(size, focus, event, **k): return {q: v for q, v in dict(size=size, focus=focus, event=event, **k).items() if v is not None}
def then(b, d): return b.get('then') or d
N = lambda b, k: b.get('names', {}).get(b.get(k), (b.get(k) or '').replace('_', ' '))


def odd_object(b):   # the strange thing first, then who it belongs to
    t = f"#{at_of(b, .5)}"; return [sh('CU', b['thing'], b['shows'], who=cast(b) if b.get('who') else None, crowd=b.get('crowd'), fx=[dict(kind='glint', t=.25, on=b['thing'])] + fx(b, t), sfx=['bright sting@0.2'] + noise(b, t), path=[dict(at=at_of(b, .5), size='MWS' if b.get('who') else 'WS', focus=b.get('who') or b['thing'], also=[b['thing']] if b.get('who') else [])])]
def walk_in(b):   # someone comes into a place, the camera meets him
    return [sh('WS', b['who'], b['shows'], who=cast(b, do=b.get('do', 'walk')), sfx=noise(b, '0.6'), fx=fx(b), path=[dict(at=share(b, .55), size='MS', focus=b['who'])])]
def at_work(b):   # hands on the thing, then the thing itself
    k = at_of(b, .5); return [sh('MWS', b['who'], b['shows'], who=cast(b), state=b.get('state'), fx=fx(b), sfx=noise(b), path=[dict(at=k, size='CU', focus=b['thing'])])]
def how_it_works(b):   # one take over the parts of a machine, one part per phrase, and back out
    p = b.get('parts') or [b['thing']]; n = len(p); return [sh('MS', b['thing'], b['shows'], who=cast(b) if b.get('who') else None, state=b.get('state'), fx=fx(b, f'#{share(b, .75)}'), sfx=noise(b, f'#{share(b, .75)}'), path=[dict(at=share(b, .22 + (.4 if b.get('who') else .5) * i / n), size='CU', focus=q) for i, q in enumerate(p)] + [dict(at=share(b, .7), size='MWS', focus=b['who'], also=[b['thing']]) if b.get('who') else dict(at=share(b, .84), size='MS', focus=b['thing'])])]   # ends on somebody who understands it
def danger(b):   # it goes wrong, and we see it on a face
    big = b.get('thing') and b['energy'] > 3   # a big crash fills the frame alone; the person comes with the next picture
    k = at_of(b, .5); f = b.get('then_face', 'shock'); W = cast(b, spot=b.get('spot') or (None if b.get('on_thing') or b.get('do', '').startswith(('operate', 'touch', 'push')) or not b.get('thing') else 'front_left')); back = {**cast(b, do='react' if b['energy'] > 3 else 'gasp', expr=f, at=None, look=b.get('thing'), spot=b.get('spot') or ('front_left' if big else None))}
    return [sh('MS' if b['energy'] < 5 else 'MWS', (b.get('parts') or [b.get('thing') or b['who']])[0], b['shows'], who=None if big else W, also=[b['who']] if b.get('thing') and not big else None, crowd=b.get('crowd'), state=b.get('state'), fx=fx(b), sfx=noise(b)), sh('MCU', b['who'], then(b, f"{N(b, 'who')} jumps back and stares"), at=k, who=back, fx=feel(b, b['who'], f), sfx=['crowd gasp@0.1'] if b.get('crowd') else ['one voice@0.1'], path=[dict(at=min(len(b['say'].split()) - 1, k + max(3, share(b, .3))), size='CU', focus=b['who'])])]
def before_after(b):   # the camera stands still and the thing changes in front of our eyes, from the word on; then we go near and look at it
    n = len(b['say'].split()); k = at_of(b, .5); return [sh('MS', b['thing'], b['shows'] + (', then ' + b['then'] if b.get('then') else ''), who=cast(b, **({'expr': b['then_face']} if b.get('then_face') else {})) if b.get('who') else None, move='none', state=b.get('state'), turns=(f'#{k}', .3 if b.get('hit') else 2.2), fx=fx(b, f'#{k}'), sfx=noise(b, f'#{k}'), path=[dict(at=min(n - 1, k + max(3, share(b, .25))), size='CU', focus=b['thing'])] if n - k > 3 else [])]
def turned(b):   # the same place twice: how somebody was, and how they are now
    k = at_of(b, .5); bed = b.get('do') == 'lie_down'; o = b.get('other'); on = lambda v: {**(b.get('state') or {}), b['thing']: dict(lies=v)} if bed else None
    late = cast(b, do=b['then_do'], expr=b.get('then_face', 'happy'), at=None, look='camera')
    if o: late[o] = {**late[o], 'do': b.get('then_other_do', 'idle'), 'expr': b.get('then_other_face', 'happy')}
    return [sh('MS', b['thing'] if bed else b['who'], b['shows'], who=cast(b), also=[o] if o else None, state=on(True), turns=False, path=[dict(at=share(b, .2), size='CU' if bed else 'MCU', focus=b['who'])]), sh('TWO' if o else 'MWS', b['who'], then(b, f"now {N(b, 'who')} is changed"), at=k, who=late, state=on(False) or b.get('state'), turns=False, transition='dissolve', fx=fx(b, .2), sfx=noise(b, '0.2'), path=[dict(at=min(len(b['say'].split()) - 1, k + max(3, share(b, .3))), size='MCU', focus=b['who'])])]
def pull_reveal(b):   # close on one thing, then the camera backs off and we see what it is part of
    return [sh('CU' if not b.get('who') or b.get('thing') else 'MCU', b.get('thing') or b['who'], b['shows'], who=cast(b) if b.get('who') else None, crowd=b.get('crowd'), state=b.get('state'), fx=fx(b, f'#{at_of(b, .45)}'), sfx=noise(b, f'#{at_of(b, .45)}'), path=[dict(at=at_of(b, .45), size='WS', focus=b.get('who') or b['thing'])])]
def one_take(b):   # a long travelling shot: the place, the person, the thing
    return [sh('EWS' if b['energy'] < 3 else 'WS', b['who'], b['shows'], who=cast(b), crowd=b.get('crowd'), state=b.get('state'), fx=fx(b), sfx=noise(b), path=[dict(at=share(b, .36), size='MS', focus=b['who'])] + ([dict(at=share(b, .7), size='CU', focus=b['thing'])] if b.get('thing') else [dict(at=share(b, .72), size='CU', focus=b['who'])]))]
def says(b):   # someone speaks: we watch the mouth
    q = next((i for i, w in enumerate(b['say'].split()) if re.match(r'["\u201c]', w)), 1); W = cast(b, do=b.get('do', 'speak:contact')); o = b.get('other'); f = feel(b, b['who'], b.get('face'), .2)
    if o:   # both together, then the speaker alone for the line itself (or the other way round when the line comes first)
        n = len(b['say'].split()); near = lambda t: sh('MCU', b['who'], f"{N(b, 'who')} speaks", who={b['who']: {**{q: v for q, v in W[b['who']].items() if q != 'on'}, 'do': 'speak:main', 'look': o}}, talk=True, fx=f, sfx=[]); two = lambda: sh('TWO', b['who'], b['shows'], who=W, talk=True, sfx=noise(b))
        if n >= 9: return [two(), {**near(0), 'at': q}] if 4 <= q <= n - 3 else [near(0), {**two(), 'at': at_of(b, .5)}] if q < 4 else [two(), {**near(0), 'at': at_of(b, .5)}]
        return [two()]
    return [sh('TWO' if o else 'MS', b['who'], b['shows'], who=W, talk=True, fx=f, sfx=noise(b), path=[dict(at=max(1, q), size='MCU', focus=b['who'])])]
def crowd(b):   # many people, then one face among them
    c = b['crowd']; return [sh('WS', 'crowd' if not b.get('who') else b['who'], b['shows'], crowd=c, who=cast(b) if b.get('who') else None, fx=fx(b), sfx=noise(b) or ['crowd gasp@0.2'], path=[dict(at=at_of(b, .5), size='MS', focus='crowd')])]
def strike(b):   # one hits, and it happens to the other: the blow, then what it does
    k = at_of(b, .4); o = b['other']; W = lambda do: {o: {q: v for q, v in dict(do=do, on=b.get('other_on'), expr=b.get('then_face', 'shock'), look=b.get('other_look', 'away')).items() if v}}
    return [sh('MS', b['who'], b['shows'], who={b['who']: man(b)}, fx=fx(b), sfx=['axe whoosh@0.1'] * (b.get('do', '').startswith('chop')) + noise(b)), sh('MWS', o, then(b, f"{N(b, 'other')} drops and lands on bent knees"), at=k, who=W(b.get('other_do', 'drop:main')), crowd=b.get('crowd'), state=b.get('state'), fx=[dict(kind='shock', t=.2, on=o), dict(kind='dust', t=.3, on=b['thing'] if b.get('thing') else o)], sfx=['heavy crash@0.25', 'crowd gasp@0.35'], path=[dict(at=min(len(b['say'].split()) - 1, k + max(4, share(b, .35))), size='MCU', focus=o)])]
INSIDE = ('factory', 'workshop', 'exhibition_hall', 'parlour', 'living_room', 'laboratory', 'office_period', 'office_modern')
def beam(b): return [dict(kind='beam', t=0)] if b.get('kind') in INSIDE else []   # light through a window, seen in the dust
def alone(b):   # the quiet before: one thing in an empty dark place
    return [sh('WS', b.get('thing') or b['who'], b['shows'], who=cast(b) if b.get('who') else None, state=b.get('state'), fx=[dict(kind=b.get('air', 'motes'), t=0)] + beam(b) + fx(b), sfx=noise(b, '0.4'), path=[dict(at=share(b, .5), size='MS', focus=b.get('thing') or b['who'])])]
def discover(b):   # a face that sees something, then what it sees
    k = at_of(b, .5); f = b.get('face', 'surprised'); return [sh('MCU', b['who'], b['shows'], who=cast(b, do=b.get('do', 'look'), look=b['thing'], expr=f), state=b.get('state'), fx=feel(b, b['who'], f), sfx=['one voice@0.15']), sh('ECU' if b['energy'] > 3 else 'CU', b['thing'], then(b, f"the {N(b, 'thing')} stands there, changed"), at=k, who=cast(b, do=b.get('do', 'look'), look=b['thing'], expr=f), fx=fx(b, .2) or [dict(kind='glint', t=.25, on=b['thing'])], sfx=noise(b, '0.15') or ['bright sting@0.2'], path=[dict(at=min(len(b['say'].split()) - 1, k + max(3, share(b, .3))), size='MS', focus=b['thing'])])]
def show_off(b):   # someone holds it up: this is the answer
    return [sh('MCU', b['who'], b['shows'], angle='front', who=cast(b), crowd=b.get('crowd'), state=b.get('state'), fx=fx(b, f'#{at_of(b, .4)}') or ([] if b.get('do') == 'lick' else [dict(kind='glint', t=.4, on='hit')]), sfx=([] if b.get('do') == 'lick' else ['big reveal@0']) + noise(b, f'#{at_of(b, .4)}'), path=[dict(at=share(b, .5), size='CU' if b.get('do') == 'lick' else 'MWS', focus=b['who'], also=[b['other']] if b.get('other') else [])])]
def hurry(b):   # someone runs or works against time: short, near, moving with him
    k = at_of(b, .5); return [sh('MWS', b['who'], b['shows'], who=cast(b, do=b.get('do', 'run')), move='track', fx=[dict(kind='dust', t=.15, on=b['who'], power=.6)] + fx(b), sfx=noise(b)), sh('MCU', b['who'], then(b, f"{N(b, 'who')} pants and worries"), at=k, who=cast(b, do='idle', at=None, expr=b.get('then_face', 'worried')), fx=[dict(kind='sweat', t=.1, on=b['who'])], sfx=[], move='push')]
def last_look(b):   # the end: back to what we began with, the camera comes to rest
    f = b.get('thing') or b['who']; return [sh('MCU' if b.get('who') else 'CU', b.get('who') or f, b['shows'], who=cast(b) if b.get('who') else None, state=b.get('state'), settle=True, fx=[dict(kind='glint', t='#' + str(len(b['say'].split()) - 1), on=f if not b.get('hold') else 'hit')] + fx(b), sfx=noise(b, '#' + str(len(b['say'].split()) - 1)) or ['bright sting#'.replace('#', '@#' + str(len(b['say'].split()) - 1))], path=[dict(at=share(b, .5), size='WS' if b['energy'] > 3 else 'MWS', focus=b.get('who') or f, also=[b['other']] if b.get('other') else [])])]

def pull_out(b):   # the hands strain, then on the word it comes free and is held up: two pictures, so the pull itself is seen
    k = at_of(b, .5); return [sh('LOW', b['who'], b['shows'], also=[b['thing']], who=cast(b, do='pull', at=b['thing'], hold=None, expr=b.get('first_face', 'worried')), sfx=['wood creak@0.1']),
     sh('MCU', b['who'], then(b, f"it comes free in the hands of {N(b, 'who')}"), at=k, who=cast(b, do='hold_up', at=None), state=b.get('state'), turns=False, fx=fx(b, .15) or [dict(kind='glint', t=.15, on='hit')], sfx=['big reveal@0'] + noise(b, '0.15'), path=[dict(at=min(len(b['say'].split()) - 1, k + max(3, share(b, .3))), size='MWS', focus=b['who'])])]
def loop_end(b):   # the end lands on the thing, not on a posing person: the last picture can run into the first
    n = '#' + str(len(b['say'].split()) - 1); return [sh('MWS', b['who'], b['shows'], who=cast(b), state=b.get('state'), settle=True, fx=[dict(kind='glint', t=n, on=b['thing'])] + fx(b), sfx=noise(b) + [f'bright sting@{n}'], path=[dict(at=at_of(b, .5), size='CU', focus=b['thing'])])]


SEQ = dict(
 odd_object=('open on the strange thing, then show whose it is', 'thing', odd_object), walk_in=('someone arrives in a place', 'who', walk_in), at_work=('hands do something to a thing', 'who thing', at_work),
 how_it_works=('one take over the parts of a thing', 'thing', how_it_works), danger=('it goes wrong, then the face', 'who', danger), before_after=('the same view, before and after', 'thing state', before_after),
 pull_reveal=('close, then back off and show what it is part of', 'who|thing', pull_reveal), one_take=('a long travelling shot: place, person, thing', 'who', one_take), says=('somebody speaks, the mouth moves', 'who', says),
 strike=('one hits, and it happens to the other', 'who other', strike), crowd=('many people, then nearer', 'crowd', crowd), alone=('quiet: one thing in an empty dark place', 'who|thing', alone), discover=('a face sees something, then what it sees', 'who thing', discover),
 turned=('a person before and after, in the same place: ill and well, poor and rich', 'who then_do', turned), show_off=('somebody holds the answer up', 'who', show_off), hurry=('against time, near and moving', 'who', hurry), pull_out=('hands pull, then it comes free on the word', 'who thing hold', pull_out), loop_end=('the end: from the person down to the thing the film began with', 'who thing', loop_end), last_look=('the end: rest on what we began with', 'who|thing', last_look))
CUTS = {n: len(f(dict(say='a b c d e f g h', who='x', thing='y', crowd=dict(ids=['x']), energy=4, shows='x turns', other='z', then_do='cheer', i=0))) for n, (_, _, f) in SEQ.items()}
