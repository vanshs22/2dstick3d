// Street/park tree. kind: oak (round layered crown), poplar (tall narrow), pine (stacked cones). Origin: trunk base at z=0.
import { f, v3, mat } from '../kit.mjs';
export default { name: 'tree', defaults: { kind: 'oak', h: 5.5, crown: 2.0, seed: 3 },
  build(p, { pal, L, rand }) { const { kind, h, crown } = p, s = L.seg, out = [], tr = h * 0.03 + 0.08;
    out.push(`trunk = revolve([(0.001, 0), (${f(tr * 1.5)}, 0), (${f(tr * 1.1)}, ${f(h * 0.3)}), (${f(tr * 0.7)}, ${f(h * 0.78)}), (0.001, ${f(h * 0.78)})], segs=${Math.max(8, s / 2)})${mat(pal, 'bark')}`);
    if (kind === 'pine') { const n = L.lod === 0 ? 6 : 4; for (let i = 0; i < n; i++) { const t = i / n, r = crown * (1 - t * 0.8); out.push(`cone${i} = cone(${f(r)}, ${f(r * 0.12)}, ${f(h * 0.2)}, segs=${Math.max(10, s)}, z0=${f(h * 0.22 + t * h * 0.62)})${mat(pal, i % 2 ? 'leaf' : 'leaf_b')}`); } }
    else { const n = L.lod === 0 ? 26 : L.lod === 1 ? 14 : 6, ry = kind === 'poplar' ? 2.2 : 0.85, rr = kind === 'poplar' ? 0.5 : 1;
      for (let i = 0; i < n; i++) { const a = rand() * Math.PI * 2, d = (i ? 0.3 + rand() * 0.8 : 0) * crown * rr, z = h * 0.7 + (i ? (rand() - 0.2) * crown * ry * 0.9 : crown * 0.3), r = crown * (0.32 + rand() * 0.3) * (kind === 'poplar' ? 0.6 : 1);
        out.push(`crown${i} = sphere(${f(r)}, segs=${Math.max(8, s * 0.6 | 0)}) | move(${f(Math.cos(a) * d)}, ${f(Math.sin(a) * d)}, ${f(z)})${mat(pal, i % 3 ? 'leaf' : 'leaf_b')}`); } }
    const R = crown * 0.5; return { script: out.join('\n') + '\n', meta: { collision: [{ box: [[-0.3, -0.3, 0], [0.3, 0.3, 2.2]], kind: 'cylinder' }], top: h + crown, tags: ['tree', 'nature'] } }; } };
