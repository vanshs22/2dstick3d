#!/usr/bin/env python3
"""Viewer panel prep (idea from the scroll-test skill by Scouty: a simulated focus group, not a forecast).
usage: panel_prep.py <kitDir> <videoId>
Writes src/videos/<id>/review/PANEL_TIMELINE.md: second by second, the words said, the shot on screen (size, move, subject), who is
on screen and what changes. A panel of ten viewers (see references/VIEWER_PANEL.md) reads ONLY this file plus the stills, never the plan,
and says the second each would scroll. Also prints the hook checks that need no panel."""
import json, sys, re, os
kit, vid = sys.argv[1], sys.argv[2]
V = f'{kit}/src/videos/{vid}'; P = V + '/plan'
words = json.load(open(V + '/audio/words.json')); shots = json.load(open(P + '/shots.json')); story = json.load(open(P + '/story.json'))
cards = json.load(open(P + '/cards.json')) if os.path.exists(P + '/cards.json') else []
def tm(ref, nth=None):
    if isinstance(ref, (int, float)): return float(ref)
    m = re.match(r'(.*?)(?:#(\d+))?$', str(ref)); w, n = re.sub(r"[^a-z0-9']", '', m.group(1).lower()), int(m.group(2) or 1); k = 0
    for a, s, e in words:
        if re.sub(r"[^a-z0-9']", '', a.lower()) == w:
            k += 1
            if k == n: return s
    raise SystemExit(f'word {ref} not found')
cuts = sorted((tm(s.get('cut_word', s['start'])) if s['name'] != shots[0]['name'] else 0.0, s) for s in shots)
end = max(float(story.get('length', 30)), words[-1][2] + 0.6)
def shot_at(t):
    cur = cuts[0][1]
    for c, s in cuts:
        if c <= t + 1e-6: cur = s
    return cur
def say(t0, t1): return ' '.join(a for a, s, e in words if t0 <= s < t1)
out = [f'# Panel timeline: {vid}', '', f'Length {end:.1f} s. Read this and the stills only. Seconds 0-3 are the hook.', '',
       '| s | said | on screen | what is on the picture |', '|---|---|---|---|']
for k in range(int(end) + 1):
    s = shot_at(k + 0.5); cd = [c for c in cards if tm(c['t0']) <= k + 0.5 < tm(c['t1'])]
    pic = f"{s['from']}{('>' + s['to']) if s.get('to') else ''} {s['intent']}: {s['sub']}" + (f" + CARD \"{cd[0]['title']}\"" if cd else '')
    out.append(f"| {k}{' HOOK' if k < 3 else ''} | {say(k, k + 1)} | {s['name']} | {pic} |")
open(V + '/review/PANEL_TIMELINE.md', 'w').write('\n'.join(out) + '\n')
# hook checks that need no panel (what the panel found first in every run: a slow or silent start)
first = words[0][1]; h = shot_at(1.0); n3 = len({s['name'] for c, s in cuts if c < 3})
warn = []
if first > 0.6: warn.append(f'first word at {first:.2f} s: the voice must start by 0.6 s')
if first and not re.search(r"[?!]|\b(never|only|why|how|first|last|secret|truth|nobody|every|accident|mistake|insult|lie)\b", say(0, 3).lower()): warn.append('hook line has no tension word (a question, a "never/first/accident/lie" turn): say what is odd or at stake in the first sentence')
if shot_at(0.0)['intent'] == 'calm': warn.append('first shot is calm: open with a face or a thing in motion')
print(f'panel timeline -> {V}/review/PANEL_TIMELINE.md  ({n3} shots in the first 3 s)')
for w in warn: print('HOOK WARN', w)
