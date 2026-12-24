"""story_gate: stops a script before anything is built.
    python3 studio/story_gate.py <film dir with story.json> [words.json]        exit 1 when something fails; no argument: self-test
story.json = {teaser, beats: [{beat, link OPEN_LOOP|BUT|THEREFORE|CALLBACK|AND_THEN, quoted_dialogue, text}]}. A teaser is an opening of a longer film."""
import json, re, sys

BAD_START = re.compile(r'^(in (1[5-9]|20)\d\d|hi\b|hello|hey\b|welcome|have you ever|did you know)', re.I)
SPOILER = re.compile(r'saved? .*(lives|millions)|changed the world|penicillin', re.I)


def faults(S, words=None):
    B = S['beats']; out = []; hook = B[0]['text']
    n = len(hook.split()); 9 <= n <= 14 or out.append(f'the hook has {n} words, not 9 to 14')
    BAD_START.search(hook) and out.append('the hook opens with a date, a greeting or a stock question')
    SPOILER.search(hook) and out.append('the hook gives the ending away')
    any(a['link'] == b['link'] == 'AND_THEN' for a, b in zip(B, B[1:])) and out.append('two beats in a row hang together only by "and then"')
    any(b.get('quoted_dialogue') and re.search(r'["\u201c]|\s\'[A-Z]', b['text']) for b in B) or out.append('nobody mocks him: no quoted line')
    if not S.get('teaser'):
        any(b['text'].startswith('You see') for b in B) or out.append('no "You see," explanation')
        len(B) >= 6 or out.append(f'{len(B)} beats, not 6')
    for c in S.get('color_script', []):
        c['shadow_color'].lower() == '#000000' and out.append(f"{c['beat']}: a shadow is pure black")
    if 'color_script' in S: len({c['temp'] for c in S['color_script']}) > 1 or out.append('the colour script never changes temperature')
    if words:
        t = [x for r in words for x in r['words']]; wpm = 60 * len(t) / (t[-1][2] - t[0][1])
        205 <= wpm <= 235 or out.append(f'{wpm:.0f} words a minute, not 205 to 235')
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        good = dict(teaser=True, beats=[dict(link='OPEN_LOOP', text='He put a bronze ball in the mouth of a dragon.'), dict(link='BUT', quoted_dialogue=True, text="His boss said, 'No.'")])
        assert faults(good) == [], faults(good)
        bad = dict(beats=[dict(link='AND_THEN', text='In 1928 a man saved millions of lives.'), dict(link='AND_THEN', text='He left.')])
        assert len(faults(bad)) >= 5, faults(bad)
        print('story gate ok'); sys.exit()
    import os; d = sys.argv[1]; S = json.load(open(d + '/story.json')); os.path.exists(d + '/art_bible.json') and S.update(color_script=json.load(open(d + '/art_bible.json'))['color_script'])
    F = faults(S, json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None)
    for q in F: print('FAULT story', q)
    print('story:', len(F), 'faults'); sys.exit(bool(F))
