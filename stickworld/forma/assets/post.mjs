// Mooring post / piling / bollard. kind: piling (long rough timber), post (square-ish fence/mooring post), bollard (short iron-capped). Origin: base at z=0 (piling: waterline, extends below with `below`).
import { f, v3, mat, ring } from '../kit.mjs';
export default { name: 'post', defaults: { kind: 'bollard', r: 0.14, h: 1.0, below: 0, seed: 1 },
  build(p, { pal, L }) { const { r, h, kind, below } = p, segs = kind === 'piling' ? 9 : L.seg; let s = '';
    if (kind === 'piling') s = `wood_pile = cyl(${f(r)}, ${f(h + below)}, segs=${segs}, z0=${f(-below)}) | add(cone(${f(r)}, ${f(r * 0.8)}, 0.12, z0=${f(h - 0.02)}))${mat(pal, 'wood_pile')}\niron = ${ring(r, h - 0.25, 0.05, 0.03, segs)}\n  | add(${ring(r, h - 0.55, 0.05, 0.03, segs)})${mat(pal, 'iron')}\n`;
    else if (kind === 'post') s = `wood_pile = box(${f(r * 2)}, ${f(r * 2)}, ${f(h)}, z0=0) | bevel(vertical, 0.02, segs=${L.bevel || 1}) | add(cone(${f(r * 1.2)}, ${f(r * 0.4)}, 0.1, z0=${f(h - 0.01)}))${mat(pal, 'wood_pile')}\niron = ${ring(r * 1.3, h * 0.82, 0.04, 0.03, 8)}${mat(pal, 'iron')}\n`;
    else s = `iron = cyl(${f(r)}, ${f(h * 0.85)}, segs=${segs}, z0=0) | add(sphere(${f(r * 1.22)}) | move(0, 0, ${f(h * 0.88)})) | add(cyl(${f(r * 1.3)}, 0.04, segs=${segs}, z0=0))${mat(pal, 'iron')}\nwood_dark = cyl(${f(r * 1.7)}, 0.03, segs=${segs}, z0=0)${mat(pal, 'wood_dark')}\n`;
    const R = kind === 'bollard' ? r * 1.7 : r * 1.4; return { script: s, meta: { collision: [{ box: [[-R, -R, -below], [R, R, h]], kind: 'cylinder' }], top: h, tags: [kind] } }; } };
