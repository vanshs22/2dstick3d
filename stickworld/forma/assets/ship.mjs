// Three-masted sailing ship. Hull = loft of waterline sections (keel -> main deck) with flare, tumblehome-free sheer, rubbing wales, hollow bulwark with gun ports, deck, stern castle with lit windows,
// forecastle, bowsprit, tapered masts, tops, yards, furled sails, shrouds with ratlines, stays, rudder, stern lantern.
// Frame: y = length (stern at -len/2, bow at +len/2), x = beam, z=0 at the WATERLINE (keel at -draft). Origin at hull plan centre.
import { f, v3, mat, union } from '../kit.mjs';
const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export default { name: 'ship', defaults: { len: 22, beam: 6.4, draft: 1.5, freeboard: 2.4, masts: 3, gunPorts: 5, sails: true, lanterns: true, seed: 3 },
  build(p, { pal, L, rand }) { const { len, beam, draft, freeboard } = p, zk = -draft, zd = freeboard, M = L.lod === 0 ? 16 : L.lod === 1 ? 10 : 7;
    const prof = (t) => t < 0.38 ? 0.74 + 0.26 * Math.sin(Math.PI / 2 * t / 0.38) : Math.max(0.12, Math.pow(Math.cos(Math.PI / 2 * (t - 0.38) / 0.62), 0.85));
    const half = (t, z) => { const s = 0.34 + 0.66 * Math.pow(sm(zk, zd, z), 0.55); return beam / 2 * s * prof(t) * (1 + 0.07 * sm(0, zd, z)); };   // flare above the waterline
    const outline = (z, k = 1, pad = 0) => { const st = [], pt = []; for (let i = 0; i <= M; i++) { const t = i / M, y = -len / 2 + len * t - (t > 0.9 ? 0 : 0); st.push([half(t, z) * k + pad, y + (t > 0.7 ? 0.9 * Math.pow((t - 0.7) / 0.3, 2) : 0)]); } for (let i = M; i >= 0; i--) pt.push([-st[i][0], st[i][1]]); return st.concat(pt); };
    const pts = (a) => `[${a.map(([x, y]) => `(${f(x)}, ${f(y)})`).join(', ')}]`; const zs = [zk, zk + 0.5, 0, 0.8, 1.6, zd];
    const lines = [], parts = []; const add = (name, expr, role) => lines.push(`${name} = ${expr}${mat(pal, role)}`);
    add('hull', `loft([${zs.map(z => `(${f(z)}, ${pts(outline(z))})`).join(', ')}], segs=${L.lod === 0 ? 24 : 12})`, 'hull');
    if (L.lod < 2) add('strakes', [-0.7, -0.2, 0.3, 0.8, 1.3, 1.8].map(z => `loft([(${f(z - 0.04)}, ${pts(outline(z - 0.04, 1.008))}), (${f(z + 0.04)}, ${pts(outline(z + 0.04, 1.008))})], segs=8)`).reduce((a, e, i) => i ? `${a}\n  | add(${e})` : e, ''), 'wood_dark');   // plank seams: raised strakes break up the flat hull
    if (L.lod < 2) add('wales', [0.55, 1.45].map(z => `loft([(${f(z - 0.09)}, ${pts(outline(z - 0.09, 1.012))}), (${f(z + 0.09)}, ${pts(outline(z + 0.09, 1.012))})], segs=8)`).reduce((a, e, i) => i ? `${a}\n  | add(${e})` : e, ''), 'hull_trim');
    const rail = 0.95, ob = outline(zd, 1.0), ib = outline(zd, 1.0).map(([x, y]) => [Math.sign(x) * Math.max(0.05, Math.abs(x) * 0.9 - 0.08), y * 0.975]);   // bulwark ring
    const portY = [...Array(p.gunPorts)].map((_, i) => -len * 0.22 + (len * 0.46) * i / Math.max(1, p.gunPorts - 1)), portZ = zd + 0.5;
    const portsCut = L.lod < 2 ? portY.flatMap(y => [1, -1].map(s => `${f(s * half(0.5 + y / len, zd))}, ${f(y)}`)) : [];
    add('bulwark', `extrude2d(${pts(ob.map(([x, y]) => [x * 1.0, y]))}, ${f(zd)}, ${f(zd + rail)}, holes=[${pts(ib)}])${L.lod < 2 ? ` | cut(box(0.7, 0.5, 0.42), at=[${portY.flatMap(y => [1, -1].map(s => v3(s * half(0.5 + y / len, zd + 0.5) * 0.99, y, portZ))).join(', ')}])` : ''}`, 'hull_trim');
    add('deck', `extrude2d(${pts(ib)}, ${f(zd - 0.12)}, ${f(zd + 0.04)})`, 'wood_a');
    // stern castle + lit windows, forecastle, quarter galleries
    const sy = -len / 2, cw = half(0.07, zd) * 2 * 0.86, ch = 2.1, cl = 5.2, cz = zd + 0.04;
    add('castle', `box(${f(cw)}, ${f(cl)}, ${f(ch)}, at=${v3(0, sy + cl / 2 + 0.2, cz + ch / 2)})${L.lod < 2 ? ` | cut(box(${f(cw * 0.12)}, 0.6, 0.55), at=[${[-2, -1, 0, 1, 2].map(i => v3(i * cw * 0.2, sy + 0.25, cz + 1.2)).join(', ')}])` : ''} | add(box(${f(cw + 0.5)}, ${f(cl - 0.6)}, 0.14, at=${v3(0, sy + cl / 2 + 0.3, cz + ch + 0.07)}))`, 'hull');
    if (L.lod < 2) add('windows', union([-2, -1, 0, 1, 2].map(i => `box(${f(cw * 0.1)}, 0.08, 0.45, at=${v3(i * cw * 0.2, sy + 0.42, cz + 1.2)})`)), 'glass_lit');
    add('forecastle', `box(${f(half(0.93, zd) * 2 * 0.8)}, 3.0, 1.2, at=${v3(0, len / 2 - 2.9, zd + 0.64)})`, 'hull');
    add('bowsprit', `cyl(0.16, 7.5, segs=${L.lod === 0 ? 10 : 6}, axis=y, at=${v3(0, len / 2 + 2.3, zd + 1.7)}, rot=(-14, 0, 0))`, 'wood_dark');   // rot about X pitches the +y end up
    // masts
    const mastY = [len * 0.2, -len * 0.08, -len * 0.3].slice(0, p.masts), mastH = [17, 19.5, 12].slice(0, p.masts), W = [], IR = [], SAIL = [], ROPE = [];
    mastY.forEach((y, i) => { const H = mastH[i], base = zd;
      W.push(`cone(0.34, 0.17, ${f(H)}, z0=${f(base)}, at=${v3(0, y, 0)})`);
      W.push(`cyl(0.72, 0.1, segs=${L.lod === 0 ? 14 : 8}, at=${v3(0, y, base + H * 0.62)})`);   // top (platform)
      for (const [k, yl, yw] of [[0.3, 9.2, 0.13], [0.72, 7.0, 0.11], [0.9, 4.4, 0.09]].slice(0, i === 2 ? 2 : 3)) { const zz = base + H * k; W.push(`cyl(${yw}, ${yl}, segs=8, axis=x, at=${v3(0, y, zz)})`); if (p.sails) SAIL.push(`cyl(${f(0.34 - k * 0.14)}, ${f(yl * 0.86)}, segs=${L.lod === 0 ? 12 : 8}, axis=x, at=${v3(0, y, zz - 0.2)})`); }
      if (L.lod < 2) for (const s of [1, -1]) for (let j = 0; j < 4; j++) { const dx = half(0.5 + y / len, zd) * 0.95, ty = y + (j - 1.5) * 0.45; ROPE.push(`tube([${v3(s * 0.45, ty * 0.35 + y * 0.65, base + H * 0.62)}, ${v3(s * dx, ty, zd + 0.9)}], r=0.018)`);
        if (L.lod === 0) for (let k2 = 1; k2 < 7; k2++) { const t = k2 / 7, x0 = s * (0.45 + (dx - 0.45) * t), z0 = base + H * 0.62 + (zd + 0.9 - base - H * 0.62) * t; if (j === 3) ROPE.push(`tube([${v3(x0, (y + (-1.5) * 0.45) * 1 + (0) , z0)}, ${v3(x0, y + 1.5 * 0.45, z0)}], r=0.011)`); } }
      if (i < p.masts - 1 || p.masts === 1) ROPE.push(`tube([${v3(0, y, base + H * 0.95)}, ${v3(0, mastY[i + 1] ?? y - 5, base + (mastH[i + 1] ?? 12) * 0.9)}], r=0.02)`); });
    ROPE.push(`tube([${v3(0, mastY[0], zd + mastH[0] * 0.95)}, ${v3(0, len / 2 + 5.4, zd + 2.7)}], r=0.025)`);   // forestay to the bowsprit tip
    if (W.length) add('spars', union(W), 'wood_pile'); if (SAIL.length) add('sails', union(SAIL), 'canvas'); if (ROPE.length) add('rigging', union(ROPE), 'rope');
    add('rudder', `box(0.14, 0.7, ${f(draft + 1.2)}, at=${v3(0, sy - 0.25, (zk + zd - 1.0) / 2)})`, 'wood_dark');
    const lan = []; if (p.lanterns) { lan.push([0, sy + 0.1, zd + ch + 0.7], [0, len / 2 - 1.6, zd + 1.55]); add('lanterns', union(lan.map(([x, y, z]) => `sphere(0.2, at=${v3(x, y, z)})`)) + ` | mat("glass_lit", color=(1, 0.78, 0.45), roughness=0.4, emissive=(1, 0.66, 0.28), emissive_strength=2.6)`.replace(/^/, ''), 'glass_lit'); }
    const script = lines.join('\n').replace(/(\| mat\("glass_lit"[^\n]*)\) \| mat\("glass_lit"[^\n]*$/m, '$1)') + '\n';
    return { script, meta: { pivot: 'hull plan centre; z=0 waterline; bow = +y (Forma) -> +z in the scene after the loader yaw', ground: 'keel (floats: place waterline at sea level)', collision: [{ box: [[-beam / 2, -len / 2, zk], [beam / 2, len / 2 + 2, zd + rail]], kind: 'solid' }], top: zd + 0.04, lights: lan.map(([x, y, z]) => ({ pos: [x, y, z], color: '#ffb560', intensity: 14, distance: 14 })), tags: ['floating', 'walkable-deck'] } }; } };
