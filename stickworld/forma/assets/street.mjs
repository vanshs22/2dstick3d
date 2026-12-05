// Street section along x: asphalt road with centre line, kerbs, one sidewalk (walkable, top 0.15) and a grass verge. Origin: road centre line at y=0; sidewalk toward -y (the buildings side), z=0 at road surface.
import { f, v3, mat } from '../kit.mjs';
export default { name: 'street', defaults: { len: 40, road: 6, walk: 4, seed: 1 },
  build(p, { pal, L }) { const { len, road, walk } = p, out = [], sw = 0.15;
    out.push(`road = box(${f(len)}, ${f(road)}, 0.04, at=${v3(0, 0, -0.02)})${mat(pal, 'asphalt')}`);
    out.push(`walk = box(${f(len)}, ${f(walk)}, ${f(sw)}, at=${v3(0, -road / 2 - walk / 2, sw / 2 - 0.0)})${mat(pal, 'concrete')}`);
    out.push(`kerb = box(${f(len)}, 0.18, ${f(sw + 0.02)}, at=${v3(0, -road / 2 - 0.09, (sw + 0.02) / 2)}) | bevel(all, 0.02, segs=1)${mat(pal, 'stone')}`);
    const dashes = []; for (let x = -len / 2 + 2; x < len / 2 - 1; x += 3) dashes.push(`box(1.6, 0.14, 0.01, at=${v3(x, 0, 0.005)})`);
    out.push(`centre = ${dashes[0]}${dashes.slice(1).map(d => `\n  | add(${d})`).join('')}${mat(pal, 'line_paint')}`);
    if (L.lod < 2) { const jt = []; for (let x = -len / 2 + 2; x < len / 2; x += 2) jt.push(`box(0.03, ${f(walk)}, 0.012, at=${v3(x, -road / 2 - walk / 2, sw + 0.004)})`); out.push(`joints = ${jt[0]}${jt.slice(1).map(d => `\n  | add(${d})`).join('')}${mat(pal, 'stone')}`); }
    out.push(`far = box(${f(len)}, ${f(walk)}, ${f(sw)}, at=${v3(0, road / 2 + walk / 2, sw / 2)})${mat(pal, 'concrete')}`, `farkerb = box(${f(len)}, 0.18, ${f(sw + 0.02)}, at=${v3(0, road / 2 + 0.09, (sw + 0.02) / 2)})${mat(pal, 'stone')}`);
    return { script: out.join('\n') + '\n', meta: { collision: [{ box: [[-len / 2, -road / 2 - walk, 0], [len / 2, -road / 2, sw]], kind: 'walkable' }, { box: [[-len / 2, -road / 2, -0.04], [len / 2, road / 2, 0.02]], kind: 'walkable' }, { box: [[-len / 2, road / 2, 0], [len / 2, road / 2 + walk, sw]], kind: 'walkable' }], top: sw, tags: ['street', 'ground'] } }; } };
