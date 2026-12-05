// Slatted shipping crate: corner posts, rim battens, jittered planks on all faces, lid planks, diagonal braces, nail heads. Origin: plan centre, base at z=0.
import { f, v3, mat, union } from '../kit.mjs';
export default { name: 'crate', defaults: { w: 0.9, d: 0.7, h: 0.7, boards: 5, brace: true, seed: 1 },
  build(p, { pal, L, rand }) { const { w, d, h } = p, n = Math.max(3, Math.round(p.boards * (L.lod === 2 ? 0.6 : 1))), t = 0.022, post = 0.07, rim = 0.06, gap = 0.008, bh = (h - 2 * rim) / n; const A = [[], [], []], B = [];
    const board = (sx, sy, sz, x, y, z) => A[Math.floor(rand() * 3)].push(`box(${f(sx)}, ${f(sy)}, ${f(sz)}, at=${v3(x, y, z)})`);
    for (let i = 0; i < n; i++) { const z = rim + bh * (i + 0.5), j = (rand() - 0.5) * 0.01, bw = bh - gap;
      for (const s of [1, -1]) { board(w - 2 * post + 0.01 + j, t, bw, 0, s * (d / 2 - t / 2), z); board(t, d - 2 * post + 0.01 - j, bw, s * (w / 2 - t / 2), 0, z); } }   // 4 faces
    const lidN = Math.max(3, Math.round(6 * L.detail)), lw = (w - 0.02) / lidN; for (let i = 0; i < lidN; i++) board(lw - gap, d - 0.02, 0.025, -w / 2 + 0.01 + lw * (i + 0.5), 0, h - 0.0125 + (rand() - 0.5) * 0.004);
    for (const sx of [1, -1]) for (const sy of [1, -1]) B.push(`box(${f(post)}, ${f(post)}, ${f(h)}, at=${v3(sx * (w / 2 - post / 2), sy * (d / 2 - post / 2), h / 2)})`);   // corner posts
    for (const z of [rim / 2, h - rim / 2 - 0.025]) for (const s of [1, -1]) { B.push(`box(${f(w)}, 0.03, ${f(rim)}, at=${v3(0, s * (d / 2 + 0.0), z)})`); B.push(`box(0.03, ${f(d)}, ${f(rim)}, at=${v3(s * (w / 2), 0, z)})`); }   // rim battens (proud of the planks)
    if (p.brace) for (const s of [1, -1]) B.push(`box(${f(Math.hypot(w - 0.2, h - 0.2) * 0.98)}, 0.03, 0.055, at=${v3(0, s * (d / 2 + 0.003), h / 2)}, rot=(0, ${f(Math.atan2(h - 0.2, w - 0.2) * 180 / Math.PI * (s > 0 ? -1 : 1))}, 0))`);   // diagonal braces
    const parts = ['a', 'b', 'c'].map((k, i) => A[i].length ? `wood_${k} = ${union(A[i])}${mat(pal, 'wood_' + k)}` : null).filter(Boolean);
    const nails = L.nails ? `\niron = ${union(B.slice(0, 0).concat([...Array(12)].map((_, i) => `cyl(0.009, 0.01, segs=6, axis=y, at=${v3((i % 6 - 2.5) * (w / 6), d / 2 + 0.016, rim + 0.02 + Math.floor(i / 6) * (h - 2 * rim - 0.04))})`)))}${mat(pal, 'iron')}` : '';
    return { script: `${parts.join('\n')}\nwood_dark = ${union(B)}${mat(pal, 'wood_dark')}${nails}\n`, meta: { collision: [{ box: [[-w / 2, -d / 2, 0], [w / 2, d / 2, h]], kind: 'solid', cover: true }], top: h, tags: ['stackable', 'cover'] } }; } };
