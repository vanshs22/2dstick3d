// Shared helpers for Forma-Pipe asset generators. Pure string building: nothing here imports Forma.
// FORMA FRAME (what generators write): right-handed, Z up, metres, x = width, y = length/front (+y), ground/base at z = 0.
// GLB/THREE FRAME: Forma's exporter converts to glTF Y-up as (x, z, -y), so asset +y (front) ends up at three -z; coords.mjs/web/formaAssets.js add the yaw so front = three +z.
export const f = (n) => (+n.toFixed(4)).toString();
export const v3 = (x, y, z) => `(${f(x)}, ${f(y)}, ${f(z)})`;
export const rng = (seed = 1) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
// art direction: palette presets (display sRGB) per material ROLE. Role names are stable (three-side texturing keys off the prefix).
export const PALETTES = {
  nightHarbour: { wood_a: [0.34, 0.25, 0.17, 0.9], wood_b: [0.28, 0.2, 0.13, 0.92], wood_c: [0.4, 0.3, 0.2, 0.88], wood_dark: [0.17, 0.12, 0.08, 0.95], wood_pile: [0.2, 0.15, 0.1, 0.97], iron: [0.12, 0.12, 0.13, 0.55, 0.85], rope: [0.55, 0.46, 0.3, 0.95],
    hull: [0.2, 0.14, 0.1, 0.82], hull_trim: [0.3, 0.2, 0.1, 0.75], canvas: [0.68, 0.64, 0.54, 0.95], brick: [0.45, 0.2, 0.15, 0.95], plaster: [0.55, 0.52, 0.46, 0.95], roof: [0.2, 0.2, 0.24, 0.85], stone: [0.35, 0.36, 0.38, 0.95], glass_lit: [1, 0.78, 0.45, 0.4, 0, [1, 0.66, 0.28], 2.2], glass_dark: [0.07, 0.1, 0.14, 0.15, 0.1] },
  dayClean: { wood_a: [0.7, 0.52, 0.32, 0.8], wood_b: [0.62, 0.45, 0.28, 0.8], wood_c: [0.76, 0.58, 0.36, 0.78], wood_dark: [0.38, 0.26, 0.16, 0.85], wood_pile: [0.42, 0.31, 0.2, 0.9], iron: [0.2, 0.2, 0.22, 0.5, 0.85], rope: [0.8, 0.7, 0.45, 0.9], hull: [0.28, 0.18, 0.1, 0.7], hull_trim: [0.78, 0.62, 0.25, 0.6], canvas: [0.92, 0.88, 0.78, 0.9], brick: [0.65, 0.3, 0.22, 0.9], plaster: [0.85, 0.8, 0.7, 0.9], roof: [0.4, 0.28, 0.25, 0.85], stone: [0.55, 0.55, 0.57, 0.9], glass_lit: [0.7, 0.85, 0.9, 0.1, 0, [0, 0, 0], 0], glass_dark: [0.4, 0.55, 0.65, 0.1, 0.1] },
};
PALETTES.tudorWarm = { ...PALETTES.dayClean, plaster: [0.88, 0.82, 0.66, 0.92], roof: [0.5, 0.25, 0.2, 0.85], brick: [0.6, 0.28, 0.2, 0.92] };
export const mat = (pal, role) => { const p = PALETTES[pal.name][role]; if (!p) throw new Error(`no material role ${role} in palette ${pal.name}`);
  const [r, g, b, rough, metal = 0, em, es] = p, sh = pal.tint || 1; const c = [r, g, b].map(x => Math.max(0, Math.min(1, x * sh)));
  return ` | mat("${role}", color=${v3(...c)}, roughness=${f(rough)}, metallic=${f(metal)}${em ? `, emissive=${v3(...em)}, emissive_strength=${f(es)}` : ''})`; };
// level of detail: 0 = hero (close-up), 1 = mid, 2 = distant/background
export const LOD = (lod) => ({ seg: [24, 12, 8][lod], round: [24, 12, 8][lod], detail: [1, 0.55, 0.25][lod], bevel: [2, 1, 0][lod], nails: lod === 0, lod });
// helper: union of a list of primitive expressions (disjoint or overlapping), as a pipe chain on the first
export const union = (list) => list.length ? `${list[0]}${list.slice(1).map(e => `\n  | add(${e})`).join('')}` : 'box(0.001,0.001,0.001)';
// lathe ring (hoop/band) at height z: rectangular cross-section, same facet count as the body so LODs scale together
export const ring = (R, z, w, tk, segs) => `revolve([(${f(R - tk * 0.4)}, ${f(z - w / 2)}), (${f(R + tk * 0.6)}, ${f(z - w / 2)}), (${f(R + tk * 0.6)}, ${f(z + w / 2)}), (${f(R - tk * 0.4)}, ${f(z + w / 2)})], segs=${segs})`;
