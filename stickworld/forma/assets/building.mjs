// Townhouse / warehouse: walls with cut window + door openings, window frames, sills, lit/dark glass, door, string courses, cornice, gable or flat roof, chimney.
// Frame: x = width, y = depth, FRONT FACE at y = -d/2 (faces -y in Forma -> the street side; after the loader yaw it faces three -z; rotate the instance for your street). z=0 ground floor level.
import { f, v3, mat, union } from '../kit.mjs';
export default { name: 'building', defaults: { w: 7, d: 5, floors: 3, floorH: 3.0, wall: 'brick', roof: 'gable', bays: 3, door: true, litChance: 0.55, chimney: true, seed: 5 },
  build(p, { pal, L, rand }) { const { w, d, floors: nf, floorH: fh } = p, H = nf * fh, wallRole = ['plaster', 'stone', 'stucco', 'stucco_b', 'brick_b'].includes(p.wall) ? p.wall : 'brick', bays = Math.max(1, p.bays), bw = w / bays, wwid = Math.min(1.0, bw * 0.45), whgt = 1.4;
    const wall_shut = p.shutters !== false && p.wall !== 'stone', cuts = [], frames = [], litG = [], darkG = [], sills = []; const winZ = (k) => k * fh + 1.05 + whgt / 2;
    for (let k = 0; k < nf; k++) for (let b = 0; b < bays; b++) { const x = -w / 2 + bw * (b + 0.5); if (p.door && k === 0 && b === Math.floor(bays / 2)) continue; const z = winZ(k);
      cuts.push(`box(${f(wwid)}, 0.6, ${f(whgt)}, at=${v3(x, -d / 2, z)})`);
      if (L.lod < 2) { frames.push(`box(${f(wwid + 0.16)}, 0.1, 0.09, at=${v3(x, -d / 2 - 0.02, z + whgt / 2 + 0.06)})`, `box(${f(wwid + 0.24)}, 0.16, 0.07, at=${v3(x, -d / 2 - 0.05, z - whgt / 2 - 0.04)})`, `box(0.07, 0.07, ${f(whgt)}, at=${v3(x - wwid / 2 - 0.02, -d / 2 + 0.02, z)})`, `box(0.07, 0.07, ${f(whgt)}, at=${v3(x + wwid / 2 + 0.02, -d / 2 + 0.02, z)})`, `box(${f(wwid)}, 0.05, 0.05, at=${v3(x, -d / 2 + 0.05, z)})`, `box(0.05, 0.05, ${f(whgt)}, at=${v3(x, -d / 2 + 0.05, z)})`); }
      (rand() < p.litChance ? litG : darkG).push(`box(${f(wwid)}, 0.06, ${f(whgt)}, at=${v3(x, -d / 2 + 0.2, z)})`); }
    const doorX = -w / 2 + bw * (Math.floor(bays / 2) + 0.5), dw = 1.15, dh = 2.3; if (p.door) { cuts.push(`box(${f(dw)}, 0.6, ${f(dh)}, at=${v3(doorX, -d / 2, dh / 2)})`); frames.push(`box(${f(dw + 0.3)}, 0.14, 0.14, at=${v3(doorX, -d / 2 - 0.04, dh + 0.07)})`, `box(0.12, 0.12, ${f(dh)}, at=${v3(doorX - dw / 2 - 0.05, -d / 2 - 0.02, dh / 2)})`, `box(0.12, 0.12, ${f(dh)}, at=${v3(doorX + dw / 2 + 0.05, -d / 2 - 0.02, dh / 2)})`, `box(${f(dw + 0.7)}, 0.5, 0.12, at=${v3(doorX, -d / 2 - 0.3, 0.06)})`); }
    const courses = []; for (let k = 1; k < nf; k++) courses.push(`box(${f(w + 0.12)}, 0.1, 0.14, at=${v3(0, -d / 2 - 0.01, k * fh - 0.07)})`, `box(0.1, ${f(d + 0.12)}, 0.14, at=${v3(-w / 2 - 0.01, 0, k * fh - 0.07)})`, `box(0.1, ${f(d + 0.12)}, 0.14, at=${v3(w / 2 + 0.01, 0, k * fh - 0.07)})`);
    courses.push(`box(${f(w + 0.4)}, ${f(d + 0.4)}, 0.22, at=${v3(0, 0, H + 0.11)})`, `box(${f(w + 0.25)}, ${f(d + 0.25)}, 0.3, at=${v3(0, 0, 0.15)})`);   // cornice + plinth
    const extra = [];   // real-house depth: mullions + transom, shutters, stoop steps, downpipe, quoins
    if (L.lod < 2) { for (let k = 0; k < nf; k++) for (let b = 0; b < bays; b++) { const x = -w / 2 + bw * (b + 0.5); if (p.door && k === 0 && b === Math.floor(bays / 2)) continue; const z = winZ(k);
        extra.push(`box(0.045, 0.07, ${f(whgt)}, at=${v3(x, -d / 2 + 0.1, z)})`, `box(${f(wwid)}, 0.07, 0.045, at=${v3(x, -d / 2 + 0.1, z + whgt * 0.12)})`);
        if (wall_shut && b % 2 === 0) extra.push(`box(0.34, 0.06, ${f(whgt)}, at=${v3(x - wwid / 2 - 0.22, -d / 2 - 0.04, z)})`, `box(0.34, 0.06, ${f(whgt)}, at=${v3(x + wwid / 2 + 0.22, -d / 2 - 0.04, z)})`); }
      if (p.door) { for (let i = 0; i < 3; i++) extra.push(`box(${f(1.9 - i * 0.15)}, ${f(0.42 - i * 0.08)}, 0.16, at=${v3(doorX, -d / 2 - 0.2 - i * 0.2, 0.08 + (2 - i) * 0.0 + (2 - i) * 0.0)})`); }
      extra.push(`box(0.09, 0.09, ${f(H)}, at=${v3(-w / 2 + 0.05, -d / 2 - 0.07, H / 2)})`);
      for (let k = 0; k < Math.floor(H / 0.5); k++) extra.push(`box(0.42, 0.06, 0.2, at=${v3(-w / 2 + 0.14 + (k % 2) * 0.1, -d / 2 - 0.03, 0.4 + k * 0.5)})`, `box(0.42, 0.06, 0.2, at=${v3(w / 2 - 0.14 - (k % 2) * 0.1, -d / 2 - 0.03, 0.4 + k * 0.5)})`); }
    const out = [`walls = box(${f(w)}, ${f(d)}, ${f(H)}, z0=0)${cuts.length ? ` | cut(${cuts[0]})${cuts.slice(1).map(c => `\n  | cut(${c})`).join('')}` : ''}${mat(pal, wallRole)}`, `trim = ${union(frames.concat(courses, extra))}${mat(pal, 'wood_dark')}`];
    if (litG.length) out.push(`glass_lit = ${union(litG)}${mat(pal, 'glass_lit')}`); if (darkG.length) out.push(`glass_dark = ${union(darkG)}${mat(pal, 'glass_dark')}`);
    if (p.door) out.push(`door = box(${f(dw - 0.04)}, 0.08, ${f(dh - 0.03)}, at=${v3(doorX, -d / 2 + 0.15, dh / 2)})${mat(pal, 'wood_a')}`);
    if (p.shop) { const aw = [], av = [], n = Math.max(4, Math.round(w / 0.7)), sw_ = w * 0.9 / n;   // striped awning + valance + hanging sign
      for (let i = 0; i < n; i++) { const x = -w * 0.45 + sw_ * (i + 0.5); (i % 2 ? av : aw).push(`box(${f(sw_)}, 1.0, 0.05, at=${v3(x, -d / 2 - 0.5, 2.85)})`, `box(${f(sw_)}, 0.04, 0.26, at=${v3(x, -d / 2 - 1.0, 2.72)})`); }
      out.push(`awning_a = ${union(aw)}${mat(pal, 'awning_a')}`, `awning_b = ${union(av)}${mat(pal, 'awning_b')}`, `signboard = box(${f(Math.min(w * 0.7, 3.2))}, 0.08, 0.5, at=${v3(0, -d / 2 - 0.06, 3.35)})${mat(pal, 'wood_dark')}`); }
    const rise = Math.min(3.2, w * 0.38), ov = 0.35;
    if (p.roof === 'gable') out.push(`roof = extrude2d([(${f(-w / 2 - ov)}, 0), (${f(w / 2 + ov)}, 0), (0, ${f(rise)})], 0, ${f(d + 2 * ov)}) | rot(90, 0, 0) | align(y, center, 0) | align(z, min, ${f(H + 0.22)})${mat(pal, 'roof')}`);
    else out.push(`roof = box(${f(w + 0.3)}, ${f(d + 0.3)}, 0.2, z0=${f(H + 0.22)})${mat(pal, 'roof')}`);
    if (p.chimney) out.push(`chimney = box(0.8, 0.8, ${f(rise + 1.2)}, at=${v3(w * 0.28, d * 0.2, H + 0.22 + (rise + 1.2) / 2)}) | add(box(1.0, 1.0, 0.15, at=${v3(w * 0.28, d * 0.2, H + 0.22 + rise + 1.2)}))${mat(pal, 'brick')}`);
    return { script: out.join('\n') + '\n', meta: { collision: [{ box: [[-w / 2, -d / 2, 0], [w / 2, d / 2, H + rise]], kind: 'solid' }], top: H + rise, tags: ['architecture'], lights: [] } }; } };
