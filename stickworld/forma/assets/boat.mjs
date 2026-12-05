// Clinker-style rowing boat (hollow shell): loft outer hull, cut by an inner loft, gunwale rail, 3 thwarts, 2 oars, bow ring. Frame: y = length (bow +y), x = beam, z=0 at the keel (ground contact when beached).
import { f, v3, mat } from '../kit.mjs';
export default { name: 'boat', defaults: { len: 3.8, beam: 1.45, depth: 0.55, oars: true, seed: 5 },
  build(p, { pal, L }) { const { len, beam, depth } = p, M = L.lod === 0 ? 14 : L.lod === 1 ? 10 : 7;
    const prof = (t) => t < 0.12 ? 0.55 + 0.45 * (t / 0.12) : Math.pow(Math.cos(Math.PI / 2 * Math.min(1, (t - 0.12) / 0.88)), 0.7) * 0.97 + 0.03;   // blunt transom at the stern (t=0), pointed bow (t=1)
    const half = (t, z, k = 1) => Math.max(0.02, beam / 2 * (0.22 + 0.78 * Math.pow(z / depth, 0.7)) * prof(t) * k);
    const out = (z, k = 1, ys = 1) => { const st = []; for (let i = 0; i <= M; i++) { const t = i / M; st.push([half(t, z, k), ys * (-len / 2 + len * t) + (t > 0.8 ? 0.35 * Math.pow((t - 0.8) / 0.2, 2) * (z / depth) : 0)]); } const pt = st.slice().reverse().map(([x, y]) => [-x, y]); return st.concat(pt); };
    const pts = (a) => `[${a.map(([x, y]) => `(${f(x)}, ${f(y)})`).join(', ')}]`, zs = [0.0, depth * 0.35, depth * 0.7, depth];
    const outer = `loft([${zs.map(z => `(${f(z)}, ${pts(out(z))})`).join(', ')}], segs=${L.lod === 0 ? 20 : 10})`, tk = 0.035, inner = `loft([${zs.map((z, i) => `(${f(z + (i ? 0 : tk) + 0.0)}, ${pts(out(z + (i ? 0 : tk), 1 - tk * 3, 0.955))})`).join(', ')}, (${f(depth + 0.05)}, ${pts(out(depth, 0.9 - tk * 3, 0.955))})], segs=${L.lod === 0 ? 20 : 10})`;
    const lines = []; const add = (n, e, role) => lines.push(`${n} = ${e}${mat(pal, role)}`);
    add('shell', `${outer} | cut(${inner})`, 'wood_c');
    if (L.lod < 2) add('strakes', [0.2, 0.4].map(k => `loft([(${f(depth * k - 0.015)}, ${pts(out(depth * k - 0.015, 1.01))}), (${f(depth * k + 0.015)}, ${pts(out(depth * k + 0.015, 1.012))})], segs=6)`).reduce((a, e, i) => i ? `${a}\n  | add(${e})` : e, ''), 'wood_dark');
    for (const [i, t] of [0.3, 0.52, 0.72].entries()) add(`thwart${i}`, `box(${f(half(t, depth * 0.62) * 2 * 0.98)}, 0.22, 0.045, at=${v3(0, -len / 2 + len * t, depth * 0.62)})`, 'wood_a');
    add('rail', `loft([(${f(depth - 0.02)}, ${pts(out(depth - 0.02, 1.02))}), (${f(depth + 0.02)}, ${pts(out(depth + 0.02, 1.03))})], segs=6) | cut(${inner})`, 'wood_dark');
    if (p.oars && L.lod < 2) for (const s of [1, -1]) add(`oar${s > 0 ? 'R' : 'L'}`, `cylinder(0.022, ${f(2.1)}, segs=8, at=${v3(s * 0.55, -0.1, depth * 0.62 + 0.05)}, rot=(0, 90, ${s > 0 ? 22 : -22}))`, 'wood_b');
    add('ring', `torus(0.05, 0.012, segs=10, at=${v3(0, len / 2 + 0.28, depth * 0.8)}, rot=(90, 0, 0))`, 'iron');
    return { script: lines.join('\n'), meta: { pivot: 'plan centre; z=0 keel (beached)', ground: 'keel', top: depth + 0.05, collision: [{ box: [[-beam / 2, -len / 2, 0], [beam / 2, len / 2 + 0.3, depth]], kind: 'solid' }], tags: ['boat', 'beach', 'harbour'] } }; } };
