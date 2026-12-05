// Casement window: frame, sill, mullion grid, panes (lit/dark/clear), optional shutters. Origin: bottom-centre of the opening in the plane y=0, facing -y.
import { f, v3, mat, union } from '../kit.mjs';
export default { name: 'window', defaults: { w: 0.9, h: 1.4, cols: 2, rows: 3, lit: true, shutters: false, seed: 4 },
  build(p, { pal, L }) { const { w, h } = p, fr = 0.07, cols = Math.max(1, p.cols), rows = Math.max(1, p.rows), F = [`box(${f(fr)}, 0.1, ${f(h + fr)}, at=${v3(-w / 2 - fr / 2, 0, h / 2)})`, `box(${f(fr)}, 0.1, ${f(h + fr)}, at=${v3(w / 2 + fr / 2, 0, h / 2)})`, `box(${f(w + 2 * fr)}, 0.1, ${f(fr)}, at=${v3(0, 0, h + fr / 2)})`, `box(${f(w + 0.2)}, 0.18, 0.06, at=${v3(0, -0.05, -0.03)})`];
    for (let i = 1; i < cols; i++) F.push(`box(0.035, 0.05, ${f(h)}, at=${v3(-w / 2 + w * i / cols, 0.02, h / 2)})`); for (let j = 1; j < rows; j++) F.push(`box(${f(w)}, 0.05, 0.03, at=${v3(0, 0.02, h * j / rows)})`);
    const out = [`frame = ${union(F)}${mat(pal, 'wood_dark')}`, `glass = box(${f(w)}, 0.02, ${f(h)}, at=${v3(0, 0.05, h / 2)})${mat(pal, p.lit ? 'glass_lit' : 'glass_dark')}`.replace(/^glass =/, p.lit ? 'glass_lit =' : 'glass_dark =')];
    if (p.shutters) out.push(`shutters = box(${f(w / 2)}, 0.04, ${f(h)}, at=${v3(-w / 2 - w / 4 - 0.1, -0.09, h / 2)}) | add(box(${f(w / 2)}, 0.04, ${f(h)}, at=${v3(w / 2 + w / 4 + 0.1, -0.09, h / 2)}))${mat(pal, 'wood_b')}`);
    return { script: out.join('\n') + '\n', meta: { collision: [], top: h, tags: ['window'], lights: p.lit ? [{ pos: [0, -0.6, h / 2], color: '#ffb560', intensity: 3, distance: 5 }] : [] } }; } };
