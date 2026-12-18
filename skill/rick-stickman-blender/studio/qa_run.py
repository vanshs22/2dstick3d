"""qa_run: run image_qa over every rendered shot of a scene_specs dir.  python3 studio/qa_run.py <scene_specs_dir> <render_root> <out_prefix> [title]
Reads output/<root>/<scene>/shot_<id>.png, the explicit camera and subject box from each scene spec; writes <out_prefix>.md / .json."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import image_qa as iq


def run(specs, root, prefix, title='Visual QA'):
    items = []
    for f in sorted(glob.glob(os.path.join(specs, '*.json'))):
        sp = json.load(open(f)); sid = sp['id']; asp = sp['res'][0] / sp['res'][1]; kind0 = 'interior' if sp['template'] == 'interior' else 'exterior'
        for sh in sp.get('shots', []):
            p = os.path.join(root, sid, f"shot_{sh['id']}.png")
            if not os.path.exists(p): items.append(dict(path=p, kind=kind0, size=sh['shot'], metrics={}, flags=[('FAIL', 'missing', 'frame not rendered')], passed=False)); continue
            cam = dict(sh['camera']); cam.setdefault('aspect', asp); pts = sp['subjects'].get(sh['subject']); kind = 'closeup' if sh['shot'] in ('CU', 'ECU') else kind0
            it = iq.check_image(p, kind, cam, [tuple(q) for q in pts] if pts else None, sh['shot']); it['scene'] = sid; it['shot'] = sh['id']; items.append(it)
    iq.report(items, prefix + '.md', prefix + '.json', title); return items


if __name__ == '__main__':
    a = sys.argv[1:]; it = run(a[0], a[1], a[2], a[3] if len(a) > 3 else 'Visual QA'); print(sum(i['passed'] for i in it), '/', len(it), 'pass numeric gates')
    for i in it:
        if not i['passed']: print(os.path.basename(os.path.dirname(i['path'])), os.path.basename(i['path']), [c for _, c, _ in i['flags']])
