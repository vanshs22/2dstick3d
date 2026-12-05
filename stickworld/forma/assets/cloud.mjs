// Sky cloud bank: overlapping spheres (flat-bottomed look). Placed high and far as real geometry (lit by the scene sun).
import { f, mat } from '../kit.mjs';
export default { name: 'cloud', defaults: { w: 14, puffs: 7, seed: 2 },
  build(p, { pal, L, rand }) { const out = [], n = L.lod === 0 ? p.puffs : Math.max(4, p.puffs - 2), s = Math.max(10, L.seg);
    for (let i = 0; i < n; i++) { const t = (i / (n - 1) - 0.5) * p.w, r = (1.6 + rand() * 1.6) * (1 - Math.abs(t) / p.w * 0.9) + 0.8; out.push(`puff${i} = sphere(${f(r)}, segs=${s}) | move(${f(t)}, ${f((rand() - 0.5) * 1.2)}, ${f(r * 0.55)})${mat(pal, 'cloud')}`); }
    return { script: out.join('\n') + '\n', meta: { collision: [], top: 4, tags: ['sky'] } }; } };
