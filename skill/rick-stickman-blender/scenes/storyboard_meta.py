"""Writes the storyboard's narration, beats and metadata from the shared film spec + render log.
Usage: python3 storyboard_meta.py --film <film dir> --sb <storyboard dir>"""
import json, os, argparse
ap = argparse.ArgumentParser(); ap.add_argument('--film', required=True); ap.add_argument('--sb', required=True); a = ap.parse_args()
J = lambda n: json.load(open(os.path.join(a.film, n))); SP = J('shots.json'); ST = J('story.json'); PR = J('props.json')
LOG = json.load(open(os.path.join(a.sb, 'metadata', 'render_log.json'))) if os.path.exists(os.path.join(a.sb, 'metadata', 'render_log.json')) else []
os.makedirs(os.path.join(a.sb, 'story'), exist_ok=True); os.makedirs(os.path.join(a.sb, 'metadata'), exist_ok=True)
W = lambda p, d: json.dump(d, open(os.path.join(a.sb, p), 'w'), indent=1)
shots = SP['shots']
with open(os.path.join(a.sb, 'story', 'narration.md'), 'w') as f:
    f.write(f"# Narration: {ST['title']}\n\n{len(shots)} lines, {SP['total_s']:.1f} s, about 2.8 words per second.\n\n| Shot | Start | Line |\n|---|---|---|\n")
    for s in shots: f.write(f"| {s['id'][-3:]} | {s['start']:.1f}s | {s['narration']} |\n")
    f.write('\nThe full text, as read:\n\n> ' + ' '.join(s['narration'] for s in shots) + '\n')
beats = []
for sc_id in dict.fromkeys(s['scene'] for s in shots):
    ss = [s for s in shots if s['scene'] == sc_id]
    beats.append(dict(beat=sc_id, start=ss[0]['start'], end=round(ss[-1]['start'] + ss[-1]['duration'], 2), shots=[s['id'] for s in ss], narration=' '.join(s['narration'] for s in ss),
                      visual_events=[s['visual_objective'] for s in ss]))
W('story/narrative_beats.json', beats)
W('metadata/shot_list.json', [{k: s[k] for k in ('id', 'scene', 'start', 'duration', 'narration', 'location', 'size', 'angle', 'movement', 'composition', 'lighting', 'visual_objective', 'transition')}
                              | dict(characters={c: {k: v for k, v in d.items()} for c, d in s['characters'].items()}, props=[p for p, on in (('car', True), ('train', s['state'].get('train_x', -400) > -200), ('crossing', True)) if on],
                                     state=s['state']) for s in shots])
W('metadata/storyboard.json', [dict(shot=s['id'], frame=f"frames/{s['id']}.png", keyframes=[r['file'] for r in LOG if r['shot'] == s['id'] and r['file'].startswith('keyframes')],
                                    gates=next((r['gate'] for r in LOG if r['shot'] == s['id'] and r.get('main')), [])) for s in shots])
W('metadata/timing.json', dict(fps=SP['fps'], total_s=SP['total_s'], shots=[dict(id=s['id'], start=s['start'], duration=s['duration'], start_frame=round(s['start'] * SP['fps']) + 1, frames=round(s['duration'] * SP['fps'])) for s in shots]))
W('metadata/camera_plan.json', [dict(id=s['id'], size=s['size'], angle=s['angle'], movement=s['movement'], **s['camera']) for s in shots])
W('metadata/asset_manifest.json', dict(props=PR, characters=J('characters.json'), location=J('locations.json'), library='assets/manifest.json'))
print('meta written', len(shots), 'shots', len(LOG), 'frames logged')
