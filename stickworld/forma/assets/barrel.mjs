// Staved barrel: faceted lathe body (the facets read as staves), recessed head, 4 iron hoops. Origin: plan centre, base z=0.
import { f, v3, mat, ring } from '../kit.mjs';
export default { name: 'barrel', defaults: { r: 0.3, h: 0.9, bulge: 0.07, hoops: 4, seed: 1 },
  build(p, { pal, L }) { const { r, h, bulge } = p, N = L.lod === 0 ? 7 : 5, prof = []; const rr = (z) => r + bulge * Math.sin(Math.PI * z / h);
    prof.push([0.001, 0.0], [rr(0) * 0.9, 0.0]); for (let i = 0; i <= N; i++) { const z = h * i / N; prof.push([rr(z), z]); } prof.push([rr(h) * 0.9, h], [rr(h) * 0.9, h - 0.035], [0.001, h - 0.035]);
    const segs = L.lod === 0 ? 20 : L.lod === 1 ? 14 : 10;
    const body = `wood_a = revolve([${prof.map(([a, b]) => `(${f(a)}, ${f(b)})`).join(', ')}], segs=${segs})${mat(pal, 'wood_a')}`;
    const zs = [0.1, 0.27, h - 0.27, h - 0.1].slice(0, p.hoops === 2 ? 2 : 4), hoops = `iron = ${zs.map((z, i) => (i ? 'add(' : '') + ring(rr(z), z, 0.045, 0.022, segs) + (i ? ')' : '')).join('\n  | ')}${mat(pal, 'iron')}`;
    return { script: `${body}\n${hoops}\n`, meta: { collision: [{ box: [[-r - p.bulge, -r - p.bulge, 0], [r + p.bulge, r + p.bulge, h]], kind: 'cylinder' }], top: h, tags: ['rolls', 'cover'] } }; } };
