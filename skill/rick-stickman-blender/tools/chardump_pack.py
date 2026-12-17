#!/usr/bin/env python3
"""Pack the kit's character-card dump (console logs of a `remotion render --props={"chardump":true} --log=verbose`) into
film_spec/<name>_cards/: one PNG per part texture + cards.json.gz (per card id: part key, frame -> 12-number matrix, kit axes).
usage: chardump_pack.py <out_dir> <log> [<log> ...]"""
import sys, os, re, json, gzip, base64, hashlib
def pack(lines, out=None):
    """parse CHT (texture) and CHD (per-frame matrices) log lines. Writes PNGs to out when given. Returns (tex, cards, frames, bad)."""
    tex = {}; cards = {}; frames = set(); bad = []
    for line in lines:
        i = line.find('CHT ')
        if i >= 0:
            try: key, w, h, url = json.JSONDecoder(strict=False).raw_decode(line[i + 4:])[0]
            except ValueError: bad.append(line[i + 4:i + 80]); continue   # a log line the console cut short: that part has no texture (reported below)
            fn = hashlib.md5(key.encode()).hexdigest()[:12] + '.png'
            if key not in tex:
                tex[key] = dict(file=fn, w=w, h=h)
                if out: open(os.path.join(out, fn), 'wb').write(base64.b64decode(url.split(',', 1)[1]))
            continue
        i = line.find('CHD ')
        if i < 0: continue
        f, rows = json.JSONDecoder().raw_decode(line[i + 4:])[0]; f = round(f); frames.add(f)
        for cid, pk, m in rows:
            # the kit reuses a mesh with another texture between frames: one card per mesh + part
            c = cards.setdefault(cid + '_' + hashlib.md5(pk.encode()).hexdigest()[:6], dict(pk=pk, m={})); c['m'][str(f)] = [round(v, 4) for v in m[:3] + m[4:7] + m[8:11] + m[12:15]]   # column-major: drop the w row
    return tex, cards, frames, bad

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    tex, cards, frames, bad = pack((ln for lg in sys.argv[2:] for ln in open(lg, errors='replace')), out)
    json.dump(dict(tex=tex, cards=cards, frames=[min(frames), max(frames)] if frames else None), gzip.open(os.path.join(out, 'cards.json.gz'), 'wt'))
    print(len(tex), 'textures,', len(cards), 'cards,', len(frames), 'frames')
    miss = {c['pk'].replace('#far', '') for c in cards.values()} - set(tex)
    if bad or miss: print('WARNING:', len(bad), 'cut texture lines; parts without texture:', sorted(miss))
