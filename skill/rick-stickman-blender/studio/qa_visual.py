"""qa_visual: period/continuity review of a film spec + the human-review sheet (spec 3.4, 17). Pure python.
   spec_checks(film_dir) -> automated findings (anachronistic kinds/words/costume/lighting tech, continuity);  review_template(film_dir) -> period_review.md (human signs each shot after viewing the contact sheet).
   Automated checks cannot see pixels: a scene passes only after review_template is signed (`signed_off: true`) by someone who looked at the renders."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import period_db as pdb, costume
def spec_checks(d):
    J = lambda n: json.load(open(os.path.join(d, n + '.json'))); per = J('period'); year = per['year']; out = []
    out += [x for a in J('assets')['assets'] for x in pdb.check_kinds([a['kind']], a.get('year', year))] + pdb.check_kinds([p['kind'] for p in J('props')['props']], year)
    for s in J('shots')['shots']: out += [f'{s["id"]}: ' + x for x in pdb.check_text(s['visual_event'] + ' ' + ' '.join(s['sfx']), year)]
    ch = J('characters'); out += costume.check({k: dict(cast=v.get('cast'), **({'year': v['year']} if v.get('year') else {})) for k, v in ch.items()}, year)
    lt = ' '.join(per.get('light', [])).lower()
    ly = {k: v.get('year', year) for k, v in J('locations').items()}; sl = {s['id']: ly[s['location']] for s in J('shots')['shots']}
    for sid, s in J('lighting')['shots'].items():
        year = sl[sid]
        for src in s.get('sources', []):
            if year < 1925 and src in ('led', 'neon', 'fluorescent'): out.append(f'lighting source {src} is anachronistic in {year}')
    return out
def review_template(d, out=None):
    J = lambda n: json.load(open(os.path.join(d, n + '.json'))); sh = J('shots')['shots']; per = J('period'); lines = [f"# Period review: {J('story')['title']} ({per['year']}, {per['era']})", '', 'Sign each line after LOOKING at the contact sheet. `signed_off` stays false until then.', '',
        'Checklist per shot: [ ] vehicles  [ ] clothing  [ ] architecture  [ ] signage/typography  [ ] lighting technology  [ ] materials  [ ] props  [ ] nothing modern in the background', '']
    for s in sh: lines.append(f"- {s['id']} ({s['location']}, {s['shot']}): visible kinds -> {', '.join(sorted(set(sum([[a['kind']] for a in J('assets')['assets'] if a.get('location') == s['location']], []))))}; review: ____")
    lines += ['', 'signed_off: false']; p = out or os.path.join(d, 'period_review.md'); open(p, 'w').write('\n'.join(lines)); return p
if __name__ == '__main__': 
    r = spec_checks(sys.argv[1]); print('\n'.join(r) or 'period spec checks: clean'); sys.exit(1 if r else 0)
