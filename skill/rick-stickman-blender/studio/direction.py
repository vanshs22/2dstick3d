"""direction: per-sentence direction sheet (direction.json). One row per narration sentence, every row filled, no sentence left as 'narration over a static picture'.
   build(canon, beats) -> {sentences:[{i, text, narrative_purpose, main_subject, visual_event, required_characters, required_objects, environment, character_action, object_action,
                                     camera_framing, camera_movement, duration_s, sound_event, transition, shots[], comparison}]}
   lint(rows, script) -> list of problems: missing fields, time/number claims without a comparison event, machine / worker sentences without the machine or the worker on screen."""
import re
PURPOSE = dict(establish='place the viewer: where and how big', orient='show the layout / state of things before it changes', process='show the task being done by a person', mechanism='show how the machine or method works',
               reveal='uncover the key fact', reaction='human response to the fact', consequence='what the change led to', contrast='set old against new', human='put a person to the idea', danger='tension / risk',
               insert='detail that proves the claim', compare='two states side by side or in sequence so the claim can be checked', finale='state the conclusion visually')
NUM = re.compile(r'\b(\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|ninety|hundred|thousand|half)\b|\bminutes?\b|\bhours?\b|\bdays?\b|\bsecond(s)?\b', re.I)
MACH = re.compile(r'\b(machine|line|engine|chassis|assembly|rope|winch|belt|boiler|conveyor|factory|plant|car|clock)\b', re.I)
WORK = re.compile(r'\b(worker|workers|assembler|foreman|man|woman|he|she|they)\b', re.I)
def build(canon, beats):
    story = canon['story']; shots = canon['shots']; rows = []
    for i, text in enumerate([n['text'] for n in story['narration']]):
        bs = [s for s in shots if s['narration_i'] == i or i in s.get('holds', [])]; b = beats[i] if i < len(beats) else {}
        if not bs: rows.append(dict(i=i, text=text, shots=[])); continue
        first = bs[0]; chars = sorted({c for s in bs for c in s['characters']}); objs = sorted({s['action'].get('object') for s in bs if s['action'].get('object')})
        rows.append(dict(i=i, text=text, shots=[s['id'] for s in bs], narrative_purpose=PURPOSE.get(b.get('intent'), first['purpose']), main_subject=first['subject'], visual_event=' / then '.join(s['visual_event'] for s in bs),
            required_characters=chars, required_objects=objs, environment=first['location'], character_action='; '.join(f"{c}: {v['act']} ({v['expr']})" for s in bs[:1] for c, v in s['characters'].items()) or 'none (insert / environment shot)',
            object_action=b.get('event_detail') or b.get('event') or first['action'].get('event', ''), camera_framing=' -> '.join(f"{s['shot']} {s['camera']['lens']}mm" for s in bs), camera_movement=' -> '.join(s['movement'] for s in bs),
            duration_s=round(sum(s['duration'] for s in bs), 2), sound_event='; '.join(sorted({x for s in bs for x in (s['sfx'] if isinstance(s['sfx'], list) else [s['sfx']]) if x})) or 'room tone', transition=bs[-1]['transition'],
            comparison=bool(any(x.get('overlay') for x in bs) or b.get('intent') in ('compare', 'contrast', 'finale') or len(bs) > 1 and NUM.search(text))))
    return dict(sentences=rows)
def lint(rows, script=None):
    P = []; need = ['narrative_purpose', 'main_subject', 'visual_event', 'environment', 'camera_framing', 'camera_movement', 'duration_s', 'sound_event', 'transition']
    for r in rows['sentences']:
        if not r['shots']: P.append(f"sentence {r['i']}: no shot"); continue
        for k in need:
            if not r.get(k): P.append(f"sentence {r['i']}: missing {k}")
        if NUM.search(r['text']) and not r['comparison'] and re.search(r'\b(minutes?|hours?|days?)\b', r['text'], re.I): P.append(f"sentence {r['i']}: time claim without a comparison / before-after shot ({r['text'][:50]})")
        if MACH.search(r['text']) and not r['required_objects']: P.append(f"sentence {r['i']}: names a machine / car / line but no object is required on screen")
        if WORK.search(r['text']) and not r['required_characters'] and 'worker' in r['text'].lower(): P.append(f"sentence {r['i']}: mentions a worker but none is cast")
    return P
