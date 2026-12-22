"""story_intel: story understanding, hook selection, structure choice, script lint, narration timing. Pure python.
   brief = {topic, kind, year, region, audience, duration_s, facts:[{id,text,status,source,confidence}], ...}
   facts[].status in verified | uncertain | disputed | reconstruction  (a script line may only state `verified` facts as fact)."""
import re, math, json
KINDS = ['history', 'science', 'engineering', 'disaster', 'mystery', 'true_event', 'biography', 'technology', 'business', 'invention', 'transportation', 'human', 'fiction', 'educational', 'documentary', 'survival', 'unusual']
STRUCTURES = {
 'invention': ['hook', 'context', 'challenge', 'experiments', 'breakthrough', 'consequences'],
 'mystery': ['hook', 'clues', 'investigation', 'discovery', 'explanation'],
 'event': ['hook', 'causes', 'sequence', 'consequences', 'lessons'],
 'human': ['hook', 'decision', 'conflict', 'consequences', 'conclusion'],
 'explainer': ['hook', 'context', 'problem', 'escalation', 'explanation', 'reveal', 'resolution'],
}
KIND_TO_STRUCT = {'invention': 'invention', 'engineering': 'invention', 'technology': 'invention', 'business': 'invention', 'mystery': 'mystery', 'unusual': 'mystery',
    'disaster': 'event', 'true_event': 'event', 'history': 'event', 'transportation': 'event', 'survival': 'human', 'biography': 'human', 'human': 'human', 'fiction': 'human'}
HOOKS = ['unexpected_event', 'surprising_fact', 'dangerous_situation', 'unanswered_question', 'contradiction', 'dramatic_consequence', 'unusual_mechanism', 'human_dilemma', 'visual_mystery', 'before_after']
GENERIC = ['have you ever wondered', 'did you know', 'in this video', 'let me tell you', 'imagine a world', 'since the dawn of time', 'in today', 'buckle up', 'welcome back']
FILLER = ['very', 'really', 'basically', 'actually', 'just', 'in order to', 'it is important to note', 'needless to say', 'as you can see']
def classify(brief):
    return brief.get('kind') if brief.get('kind') in KINDS else 'history'
def choose_structure(brief):
    return KIND_TO_STRUCT.get(classify(brief), 'explainer') if not brief.get('structure') else brief['structure']
def hook_candidates(brief):
    """score each hook type against what the facts actually contain; returns ranked [(hook, score, why)]. The author supplies brief['hook_material'][type]=sentence."""
    mat = brief.get('hook_material', {}); out = []
    for h in HOOKS:
        s = 0.0; why = ''
        if h in mat:
            line = mat[h]; s += 1.0; why = line
            if re.search(r'\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|thousand|million|ninety|half)\b', line.lower()): s += 0.5       # a concrete number
            if len(line.split()) <= 18: s += 0.3      # fits one breath
            if any(g in line.lower() for g in GENERIC): s -= 2
            if brief.get('visual_hooks', {}).get(h): s += 0.7   # has a strong picture
            if h in brief.get('prefer_hooks', []): s += 0.5
        out.append((h, round(s, 2), why))
    return sorted(out, key=lambda t: -t[1])
def pick_hook(brief):
    h = hook_candidates(brief)[0]
    if h[1] <= 0: raise ValueError('no usable hook material')
    return dict(type=h[0], line=h[2], score=h[1], alternatives=[x for x in hook_candidates(brief)[1:4] if x[1] > 0])
def sentences(text): return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text.strip()) if s.strip()]
def lint_script(sents, facts=None, filler=FILLER):
    """returns (errors, warnings). Errors: generic opener, filler, repeated sentence, empty. Warnings: long sentence, no specific detail (number/name)."""
    err, warn = [], []
    if sents and any(g in sents[0].lower() for g in GENERIC): err.append('generic opener: ' + sents[0])
    seen = set()
    for i, s in enumerate(sents):
        l = s.lower(); n = len(s.split())
        for f in filler:
            if re.search(r'\b' + re.escape(f) + r'\b', l): err.append(f'line {i}: filler "{f}"')
        key = re.sub(r'\W+', ' ', l).strip()
        if key in seen: err.append(f'line {i}: repeated sentence')
        seen.add(key)
        if n > 28: warn.append(f'line {i}: {n} words, split it')
        if n < 3: warn.append(f'line {i}: very short')
    if sents and not any(re.search(r'\d|[A-Z][a-z]+ [A-Z]', ' '.join(sents[1:])) for _ in [0]): warn.append('no specific detail (number or name) in body')
    return err, warn
def check_claims(sents, facts):
    """each sentence must cite fact ids via {f:id} OR be tagged {r} (reconstruction). Untagged numbers are errors. Returns problems."""
    byid = {f['id']: f for f in facts}; out = []
    for i, s in enumerate(sents):
        ids = re.findall(r'\{f:([\w-]+)\}', s)
        for fid in ids:
            f = byid.get(fid)
            if not f: out.append(f'line {i}: unknown fact {fid}')
            elif f['status'] != 'verified' and not re.search(r'\b(sources?|accounts?|one account|historians?|differ|argue|about|roughly|reported|quoted|or)\b', s.lower()): out.append(f'line {i}: fact {fid} is {f["status"]}; the line must hedge (sources differ / one account / quoted) or be tagged {{r}}')
        if re.search(r'\d', re.sub(r'\{[^}]*\}', '', s)) and not ids and '{r}' not in s: out.append(f'line {i}: number without a cited fact')
    return out
def clean(s): return re.sub(r'\s*\{[^}]*\}', '', s).strip()
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); TENS = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def two(n): return ONES[n] if n < 20 else TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
def spoken(t): return re.sub(r'\b(1[1-9])(\d\d)\b', lambda m: two(int(m[1])) + (' hundred' if m[2] == '00' else ' oh ' + ONES[int(m[2])] if m[2][0] == '0' else ' ' + two(int(m[2]))), t)   # 1854 is said eighteen fifty four


def timing(sents, wpm=150, pause_comma=0.18, pause_stop=0.45, lead=0.4, tail=0.6, speed=1.0, takes=None):
    """sentence + word timestamps from a speaking rate. Real TTS/forced alignment replaces these numbers via set_words(); the structure is identical."""
    t = lead; out = []
    for i, raw in enumerate(sents):
        s = clean(raw); ws = s.split(); a = t; words = []; take = takes and takes.get(s)
        if take: words = [dict(w=w, t0=round(t + p, 3), t1=round(t + q, 3)) for w, (p, q) in zip(ws, take['words'])]; t += take['sec']; ws = []   # spoken already (studio/voice.py): the real voice sets the time
        for w in ws:
            d = sum(max(0.16, 60.0 / wpm * (0.55 + 0.09 * len(re.sub(r'\W', '', x)))) for x in spoken(w).split()); words.append(dict(w=w, t0=round(t, 3), t1=round(t + d, 3))); t += d
            if w.endswith(','): t += pause_comma
        t += pause_stop if s[-1:] in '.!?' else 0.1
        out.append(dict(i=i, text=s, t0=round(a, 3), t1=round(t - 0.05, 3), words=words, pause_after=round(pause_stop, 2), emphasis=[w['w'] for w in words if re.search(r'\d', w['w']) or w['w'][:1].isupper() and w is not words[0]][:3]))
    return out, round(t + tail, 2)
def delivery(sent, tension):
    """emotional delivery tag per sentence from the story arc value 0..1"""
    return 'hushed, slow' if tension > .85 else 'driving, faster' if tension > .6 else 'curious, even' if tension > .3 else 'calm, warm'
def arc(n):
    """tension curve over n sentences: rises to ~75%, brief drop for the reveal, resolves"""
    return [round(min(1, math.sin(min(i / max(n - 1, 1) / 0.78, 1) * math.pi / 2) * (1 if i / max(n - 1, 1) < 0.9 else 0.55)), 2) for i in range(n)]
def develop(brief, script_lines, beats, takes=None):
    """-> story.json: facts, hook, structure, beats->sentences, tension, narration timing. Raises on lint/claims errors."""
    hook = pick_hook(brief); struct = choose_structure(brief); sents = script_lines
    e, w = lint_script([clean(s) for s in sents], filler=[f for f in FILLER if brief.get('rules', 2) < 3 or f not in ('just', 'actually')]); c = check_claims(sents, brief.get('facts', []))
    if e or c: raise ValueError('script rejected: ' + '; '.join(e + c))
    tm, dur = timing(sents, **brief.get('voice', {}), takes=takes); tens = arc(len(sents))
    for t, k in zip(tm, tens): t['tension'] = k; t['delivery'] = delivery(t['text'], k)
    return dict(title=brief['title'], mood=brief.get('mood'), topic=brief['topic'], year=brief['year'], region=brief['region'], kind=classify(brief), structure=dict(name=struct, stages=STRUCTURES[struct]), hook=hook,
        facts=brief.get('facts', []), beats=beats, narration=tm, duration_s=dur, warnings=w, audience=brief.get('audience', 'general'), creative_reconstructions=brief.get('reconstructions', []))
