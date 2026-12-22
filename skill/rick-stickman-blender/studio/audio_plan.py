"""audio_plan: narration timeline + voice direction + music + sfx events tied to shots + ambience per location (spec 12). Pure python.
   plan(story, shots, locations) -> audio.json: every sfx event cites a shot and the visible event that justifies it."""
AMBIENT = {'factory': 'machine hall: belts, distant hammering, steam hiss', 'street': 'street: hooves on cobbles, distant voices, wind', 'interior': 'room tone, clock tick', 'railway': 'station: steam, whistle, distant carriages',
           'office': 'office: pens, murmur', 'woodland': 'wind in leaves, birds', 'modern': 'traffic hum, crowd'}
def plan(story, shots, locations, music='sparse strings under narration, tempo follows tension; drop out for the reveal line'):
    ev = []; 
    for s in shots:
        for k, name in enumerate(s['sfx']):   # 'rope snap@.12': that many seconds into the shot, on the hit
            name, _, at = name.partition('@'); ev.append(dict(shot=s['id'], t=round(max(0, s['start'] - s.get('audio_lead', 0)) + (float(at) if at else 0.15 + 0.35 * k), 2), sound=name, why=s['visual_event'][:80], level_db=-18 if k else -12))
    amb = {lid: AMBIENT.get(l.get('ambience', 'street'), l.get('ambience', 'room tone')) for lid, l in locations.items()}
    tr = [dict(at=s['start'], kind='dissolve', sound='soft low swell', shot=s['id']) for s in shots if s['transition'] == 'dissolve']
    voice = [dict(i=n['i'], t0=n['t0'], t1=n['t1'], delivery=n['delivery'], emphasis=n['emphasis'], pause_after=n['pause_after']) for n in story['narration']]
    ducking = 'music and ambience duck 9 dB while narration plays; sfx peaks kept under narration level'
    rows = [[round(s['start'], 3), round(s['start'] + s['duration'], 3), s.get('energy', 3)] for s in shots]; ans = next((s['start'] for s in shots if s.get('role') == 'answer'), None)   # studio/score.py plays from these
    return dict(narration=voice, music=dict(rows=rows, answer=ans, mood=story.get('mood') or ('playful' if any(s.get('role') == 'answer' for s in shots) else 'warm'), direction=music, tension_curve=[n['tension'] for n in story['narration']]), ambience=amb, events=ev, transitions=tr, ducking=ducking, subtitle_sync='subtitles.json words are narration word timestamps', total_s=story['duration_s'])
