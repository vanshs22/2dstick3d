// Bus shelter: roof, back panel (glass), two posts, bench, sign pole with round sign. Front opens toward +y. Origin plan centre, z=0 ground.
import { f, v3, mat } from '../kit.mjs';
export default { name: 'busstop', defaults: { w: 3.2, d: 1.4, h: 2.5, seed: 6 },
  build(p, { pal, L }) { const { w, d, h } = p, out = [], s = Math.max(10, L.seg);
    out.push(`roof = box(${f(w + 0.3)}, ${f(d + 0.3)}, 0.1, at=${v3(0, 0, h)}) | bevel(all, 0.03, segs=1)${mat(pal, 'paint_green')}`, `rail = box(${f(w)}, 0.05, 0.07, at=${v3(0, -d / 2, 1.1)}) | add(box(${f(w)}, 0.05, 0.07, at=${v3(0, -d / 2, 2.1)}))${mat(pal, 'paint_green')}`, `ad = box(0.9, 0.06, 1.3, at=${v3(w * 0.3, -d / 2 + 0.03, 1.4)})${mat(pal, 'paint_yellow')}`);
    for (const [i, x] of [-w / 2, w / 2].entries()) out.push(`post${i} = box(0.08, 0.08, ${f(h)}, at=${v3(x, -d / 2, h / 2)})${mat(pal, 'paint_green')}`, `post${i}b = box(0.08, 0.08, ${f(h)}, at=${v3(x, d / 2, h / 2)})${mat(pal, 'paint_green')}`);
    out.push(`bench = box(${f(w * 0.8)}, 0.42, 0.06, at=${v3(0, -d / 2 + 0.35, 0.5)})${mat(pal, 'wood_a')}`, `bench_legs = box(0.06, 0.38, 0.5, at=${v3(-w * 0.35, -d / 2 + 0.35, 0.25)}) | add(box(0.06, 0.38, 0.5, at=${v3(w * 0.35, -d / 2 + 0.35, 0.25)}))${mat(pal, 'iron')}`);
    out.push(`pole = cylinder(0.035, 3.0, segs=${Math.max(8, s / 2)}, at=${v3(w / 2 + 0.7, d / 2, 1.5)})${mat(pal, 'iron')}`, `sign = cylinder(0.26, 0.03, segs=${s}, at=${v3(w / 2 + 0.7, d / 2 - 0.03, 2.85)}, rot=(90, 0, 0))${mat(pal, 'paint_yellow')}`);
    return { script: out.join('\n') + '\n', meta: { collision: [{ box: [[-w / 2, -d / 2, 0], [w / 2, -d / 2 + 0.5, 0.55]], kind: 'solid' }], top: h, tags: ['street', 'prop'] } }; } };
