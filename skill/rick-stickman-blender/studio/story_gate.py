"""story_gate: stops a script before anything is built.
    python3 studio/story_gate.py <film dir with story.json> [words.json]        exit 1 when something fails; no argument: self-test
story.json = {archetype, teaser, beats: [{beat, link OPEN_LOOP|BUT|THEREFORE|CALLBACK|AND_THEN, facts: [FACTS.md ids], quoted_dialogue, text}]}.
What every story keeps: a hook that hides its reason, beats joined by cause, facts that are sourced and hedged when unsure, 170 to 205 words a minute: the voice is never sped up.
What the story chooses: its archetype, and with it whether somebody mocks (only laugh_at_genius needs it). A teaser is an opening of a longer film."""
import json, os, re, sys

ARCHETYPES = ('laugh_at_genius', 'rule_gone_wrong', 'escalating_mystery', 'levels_showdown', 'accidental_hero')
BAD_START = re.compile(r'^(in (1[5-9]|20)\d\d|hi\b|hello|hey\b|welcome|have you ever|did you know)', re.I)
SPOILER = re.compile(r'saved? .*(lives|millions)|changed the world|penicillin', re.I)
HEDGE = re.compile(r'story goes|they say|some say|supposedly|blamed|usually|argued|nobody knows', re.I)


def faults(S, words=None, facts=None):
    B = S['beats']; out = []; hook = B[0]['text']; kind = S.get('archetype')
    kind in ARCHETYPES or out.append(f'archetype {kind!r} is not one of {", ".join(ARCHETYPES)}')
    n = len(hook.split()); 9 <= n <= 15 or out.append(f'the hook has {n} words, not 9 to 15')
    BAD_START.search(hook) and out.append('the hook opens with a date, a greeting or a stock question')
    SPOILER.search(hook) and out.append('the hook gives the ending away')
    any(a['link'] == b['link'] == 'AND_THEN' for a, b in zip(B, B[1:])) and out.append('two beats in a row hang together only by "and then"')
    kind == 'laugh_at_genius' and not any(b.get('quoted_dialogue') for b in B) and out.append('nobody mocks him: no quoted line')
    S.get('teaser') or len(B) >= 6 or out.append(f'{len(B)} beats, not 6 or more')
    if facts is not None:
        for i, b in enumerate(B):
            for f in b.get('facts') or []:
                state = facts.get(f)
                if state is None: out.append(f"beat {b.get('beat')}: fact {f} is not in FACTS.md")
                elif state == 'invented': out.append(f"beat {b.get('beat')}: {f} is invented")
                elif state != 'true' and not any(HEDGE.search(q['text']) for q in B[max(0, i - 1):i + 1]): out.append(f"beat {b.get('beat')}: {f} is {state} and nothing in the words says so")
            b.get('facts') or out.append(f"beat {b.get('beat')}: no fact behind it")
    for c in S.get('color_script', []):
        c['shadow_color'].lower() == '#000000' and out.append(f"{c['beat']}: a shadow is pure black")
    if 'color_script' in S: len({c['temp'] for c in S['color_script']}) > 1 or out.append('the colour script never changes temperature')
    if words:
        t = [x for r in words for x in r['words']]; wpm = 60 * len(t) / (t[-1][2] - t[0][1])
        170 <= wpm <= 205 or out.append(f'{wpm:.0f} words a minute, not 170 to 205 (the voice at its own speed)')
    return out


def load(d):
    S = json.load(open(d + '/story.json')); facts = None
    if os.path.exists(d + '/art_bible.json'): S['color_script'] = json.load(open(d + '/art_bible.json'))['color_script']
    if os.path.exists(d + '/FACTS.md'): facts = dict(re.findall(r'^\|\s*(F\d+)\s*\|\s*(\w+)\s*\|', open(d + '/FACTS.md').read(), re.M))
    return S, facts


if __name__ == '__main__':
    if len(sys.argv) < 2:
        good = dict(archetype='accidental_hero', teaser=True, beats=[dict(link='OPEN_LOOP', facts=['F1'], text='He put a bronze ball in the mouth of a dragon.')])
        assert faults(good, facts=dict(F1='true')) == [], faults(good)
        assert any('disputed' in q for q in faults(good, facts=dict(F1='disputed'))), 'an unhedged doubtful claim'
        bad = dict(archetype='laugh_at_genius', beats=[dict(link='AND_THEN', text='In 1928 a man saved millions of lives.'), dict(link='AND_THEN', text='He left.')])
        assert len(faults(bad)) >= 5, faults(bad)
        print('story gate ok'); sys.exit()
    S, facts = load(sys.argv[1])
    F = faults(S, json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None, facts)
    for q in F: print('FAULT story', q)
    print('story:', len(F), 'faults'); sys.exit(bool(F))
