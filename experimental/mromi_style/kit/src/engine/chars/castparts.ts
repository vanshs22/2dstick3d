// CAST (REALISM_PLAN 5.1 + 5.2): who a character is, as data. Shared by chars/ and chars_full/ (both charparts.ts import this file and
// call it from a few one-line hooks), so the two trees cannot drift. No three.js here: pure functions + canvas painters that take the
// host's drawing helpers (H) so the host's ink / line-weight code still applies to every stroke.
//   resolveCast(who, base, spec) -> the Look + Shape + a signature for one character. A character id (or body.seed) always gives the
//   same person: every number not given in `body` comes from a hash of the seed, never from Math.random.
//   Wardrobe: wardrobe/<era>.json -> outfit -> {silhouette, colours, hat, layers[]}; paintLayers draws the layers over the body sack.
// Docs: skill references/CHARACTERS.md.
// @ts-ignore json import
import W1850 from './wardrobe/1850s.json';
// @ts-ignore json import
import W1890 from './wardrobe/1890s.json';
// @ts-ignore json import
import W1910 from './wardrobe/1910s.json';
// @ts-ignore json import
import W1940 from './wardrobe/1940s.json';
// @ts-ignore json import
import W1950 from './wardrobe/1950s.json';
// @ts-ignore json import
import W1970 from './wardrobe/1970s.json';
// @ts-ignore json import
import W1990 from './wardrobe/1990s.json';
// @ts-ignore json import
import W1700 from './wardrobe/1700s.json';
// @ts-ignore json import
import W1920 from './wardrobe/1920s.json';
// @ts-ignore json import
import W1960 from './wardrobe/1960s.json';
// @ts-ignore json import
import W1980 from './wardrobe/1980s.json';
// @ts-ignore json import
import WNOW from './wardrobe/today.json';

type G = CanvasRenderingContext2D;
type Pt = [number, number];
export type Era = '1980s' | '1960s' | '1920s' | '1700s' | '1850s' | '1890s' | '1910s' | '1940s' | '1950s' | '1970s' | '1990s' | 'today';
export const ERAS: Record<Era, any> = {'1980s': W1980, '1960s': W1960, '1920s': W1920, '1700s': W1700, '1850s': W1850, '1890s': W1890, '1910s': W1910, '1940s': W1940, '1950s': W1950, '1970s': W1970, '1990s': W1990, today: WNOW};
export type Hair = 'part' | 'slick' | 'kid' | 'bob' | 'wave' | 'bun' | 'bald' | 'buzz' | 'curly' | 'long' | 'ponytail' | 'pigtails';
export const HAIR12: Hair[] = ['part', 'slick', 'kid', 'bob', 'wave', 'bun', 'bald', 'buzz', 'curly', 'long', 'ponytail', 'pigtails'];
export type Body = {height?: number; torso?: number; head?: number; nose?: number; ears?: number; hair?: Hair; skin?: number; seed?: string; hairCol?: string};
export type CastSpec = {era?: Era; outfit?: string; body?: Body};
export type Garment = {k: string; col?: string; col2?: string; [x: string]: any};
/** drawing helpers of the host charparts.ts (its ink / line-weight / cel-band versions) */
export type Host = {
  INK: string; fillInk: (g: G, col: string, w?: number) => void; inkS: (g: G, w?: number, col?: string) => void;
  ell: (g: G, x: number, y: number, rx: number, ry: number, rot?: number) => void;
  brush: (g: G, p0: Pt, c: Pt, p1: Pt, w0: number, wm: number, w1: number, col?: string) => void;
  inkUnder: (g: G, path: () => void, k?: number) => void; celBand: (g: G, path: () => void, dx: number, dy: number, col?: string) => void;
  hairFront: (g: G, L: any, rx: number, ry: number) => void; hairSideBack: (g: G, L: any, rx: number, ry: number, view: string) => void;
};
export const BODY_RANGE = {height: [0.6, 1.15], torso: [0.8, 1.5], head: [0.85, 1.3], nose: [0, 1], ears: [0, 1], skin: [0, 1]} as const;

// ---------- deterministic numbers ----------
const h32 = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
const rng = (seed: string) => { let a = h32(seed) || 1; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const clamp = (v: number, [a, b]: readonly [number, number]) => Math.min(b, Math.max(a, v));

// ---------- skin: one dial 0..1, light -> deep (head fill, hands of big arms, ears). 0 = the kit's white-ball face ----------
const SKIN: [number, string][] = [[0, '#fdf9f6'], [0.2, '#f6dfcb'], [0.4, '#ecc6a2'], [0.6, '#d29c70'], [0.8, '#aa7650'], [1, '#7c5236']];
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
export function skinTone(t: number): string {
  t = Math.min(1, Math.max(0, t)); let i = 1; while (i < SKIN.length - 1 && SKIN[i][0] < t) i++;
  const [t0, c0] = SKIN[i - 1], [t1, c1] = SKIN[i], k = (t - t0) / (t1 - t0), a = hex(c0), b = hex(c1);
  return '#' + a.map((v, j) => Math.round(v + (b[j] - v) * k).toString(16).padStart(2, '0')).join('');
}
const HAIR_COLS = ['#1e1612', '#2a1f1a', '#3a2a22', '#4a2a1e', '#6a4a2a', '#8a5a30', '#b8782a', '#e0b050', '#a8442a', '#8d8a90', '#a9a5ab'];

// ---------- wardrobe lookup ----------
export const eraOf = (year: number): Era | null => (Object.keys(ERAS) as Era[]).find((e) => year >= ERAS[e].from && year <= ERAS[e].to) ?? null;
export const outfitsOf = (era: Era): string[] => Object.keys(ERAS[era]?.outfits ?? {});

/** The resolved person: a Look (charparts.ts type), a head Shape, and a cache signature (changes whenever the person changes). */
export function resolveCast(who: string, base: {look: any; shape: any}, spec: CastSpec): {look: any; shape: any; sig: string} {
  const body0 = spec.body ?? {}, seed = body0.seed ?? who, r = rng(seed + '|' + (spec.era ?? ''));
  let look: any = {...base.look}, hairPool: Hair[] = HAIR12, outfitBody: Body = {};
  if (spec.era) {
    const E = ERAS[spec.era]; if (!E) throw new Error(`cast: unknown era "${spec.era}" (${Object.keys(ERAS).join(', ')})`);
    const names = Object.keys(E.outfits), name = spec.outfit ?? names[Math.floor(rng(seed + '|outfit')() * names.length)], O = E.outfits[name];
    if (!O) throw new Error(`cast: era ${spec.era} has no outfit "${name}" (${names.join(', ')})`);
    const p = (v: any) => (typeof v === 'number' ? r() < v : !!v);
    look = {skin: base.look.skin, hair: base.look.hair, hairStyle: 'part', outfit: O.shape, main: O.main, second: O.second ?? O.main, accent: O.accent ?? '#d0532f', pants: O.pants,
      shoe: O.shoe ?? '#2a1d1a', layers: O.layers, hem: O.hem ?? 0, glasses: p(O.glasses), mustache: p(O.mustache)};
    if (O.hat) Object.assign(look, {hat: O.hat, hatCol: O.hatCol, hatBand: O.hatBand});
    hairPool = O.hair ?? HAIR12; outfitBody = O.body ?? {};
  }
  const b: Body = {...outfitBody, ...body0};
  const pick = <T,>(a: readonly T[]) => a[Math.floor(r() * a.length)];
  const fresh = !!spec.era || body0.seed !== undefined;   // era or seed given: a whole new person; else only the fields named in body change the preset
  const num = (k: keyof typeof BODY_RANGE, lo: number, hi: number, keep: any) => { const v = r(); const x = (b as any)[k] ?? (fresh ? lo + (hi - lo) * v : undefined); return x === undefined ? keep : clamp(x, BODY_RANGE[k] as any); };
  const height = num('height', 0.9, 1.08, base.look.scale), torso = num('torso', 0.9, 1.3, base.look.wide), head = num('head', 0.95, 1.15, base.look.headK);
  const nose = num('nose', 0, 1, undefined), ears = num('ears', 0, 1, undefined), skin = num('skin', 0, 1, undefined);
  const hp = pick(hairPool), hc = pick(HAIR_COLS);
  look.hairStyle = b.hair ?? (spec.era ? hp : base.look.hairStyle); if (!HAIR12.includes(look.hairStyle)) throw new Error(`cast: hair "${look.hairStyle}" is not one of ${HAIR12.join(', ')}`);
  look.hair = b.hairCol ?? (fresh ? hc : base.look.hair);
  if ((b as any).glasses) look.glasses = true;
  if ((b as any).mustache) look.mustache = true;
  if ((b as any).bowtie) look.layers = [...(look.layers ?? []), {k: 'tie', style: 'bow', col: (b as any).bowtie}];
  Object.assign(look, {scale: height, wide: torso, headK: head, nose, ears});
  if (skin !== undefined) Object.assign(look, {face: skinTone(skin), skin: skinTone(Math.min(1, skin + 0.04))});
  const rs = [r(), r(), r(), r(), r(), r()], shape = fresh ? {...base.shape, w: 0.97 + 0.08 * rs[0], h: 0.95 + 0.05 * rs[1], jaw: -0.06 + 0.2 * rs[2], sq: 2 + 0.45 * rs[3], sk: (rs[4] - 0.5) * 0.08, lean: (rs[5] - 0.5) * 0.044, tilt: (r() - 0.5) * 0.4} : {...base.shape};
  const sig = h32(JSON.stringify([look, shape])).toString(36);
  return {look, shape, sig};
}

// ---------- hats (anchor = head centre, canvas y down; `by` = the brim line, ~0.58 head radii above the centre) ----------
export type HatArgs = {rx: number; ry: number; by: number; sd: number; col: string; band: string};
export function newHat(g: G, H: Host, kind: string, {rx, ry, by, sd, col, band}: HatArgs): boolean {
  const lens = (cx: number, hw: number, th: number, up: number, half: boolean) => {
    g.beginPath(); g.moveTo(cx - hw, by - up);
    if (!half) g.quadraticCurveTo(cx, by - th * 1.9, cx + hw, by - up); else g.quadraticCurveTo(cx, by + th * 0.1, cx + hw, by - up);
    g.quadraticCurveTo(cx, by + th * 2.1, cx - hw, by - up); g.closePath(); H.fillInk(g, col);
  };
  const crown = (C: () => void, k = 0.6) => { H.inkUnder(g, C, k); g.beginPath(); C(); g.fillStyle = col; g.fill(); H.celBand(g, C, 0.04, 0.0, '#c8bccf'); };
  const bandIn = (C: () => void, y0: number, y1: number) => { g.save(); g.beginPath(); C(); g.clip(); g.fillStyle = band; g.fillRect(-rx * 2, y0, rx * 4, y1 - y0); g.restore(); g.beginPath(); C(); H.inkS(g); };
  if (kind === 'top') {
    lens(sd * 0.02, rx * 1.2, 0.03, 0.02, false);
    const C = () => { g.moveTo(-rx * 0.74, by); g.lineTo(-rx * 0.66, by - 0.3); g.quadraticCurveTo(0, by - 0.32, rx * 0.66, by - 0.3); g.lineTo(rx * 0.74, by); g.closePath(); };
    crown(C); bandIn(C, by - 0.085, by - 0.015); g.beginPath(); H.ell(g, 0, by - 0.3, rx * 0.66, 0.022); H.fillInk(g, col, 0.008); lens(sd * 0.02, rx * 1.2, 0.03, 0.02, true);
  } else if (kind === 'bowler') {
    lens(sd * 0.02, rx * 1.2, 0.03, 0.02, false);
    const C = () => { g.moveTo(-rx * 0.78, by + 0.005); g.bezierCurveTo(-rx * 0.84, by - 0.3, rx * 0.84, by - 0.3, rx * 0.78, by + 0.005); g.closePath(); };
    crown(C); bandIn(C, by - 0.055, by - 0.005); lens(sd * 0.02, rx * 1.2, 0.03, 0.02, true);
  } else if (kind === 'bonnet') {
    lens(sd * 0.02, rx * 1.38, 0.034, 0.03, false);
    const C = () => { g.moveTo(-rx * 0.8, by); g.bezierCurveTo(-rx * 0.85, by - 0.2, rx * 0.85, by - 0.2, rx * 0.8, by); g.closePath(); };
    crown(C); bandIn(C, by - 0.05, by - 0.004);
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(rx * 0.55, by - 0.04); g.quadraticCurveTo(rx * (0.55 + 0.42 * s), by - 0.15, rx * (0.55 + 0.2 * s), by + 0.02); g.closePath(); H.fillInk(g, band, 0.006); }   // bow loops
    g.beginPath(); g.arc(rx * 0.55, by - 0.04, 0.014, 0, 7); H.fillInk(g, band, 0.005);
    g.beginPath(); g.moveTo(-rx * 0.42, by - 0.03); g.bezierCurveTo(-rx * 0.5, by - 0.2, -rx * 0.95, by - 0.3, -rx * 1.22, by - 0.16); g.bezierCurveTo(-rx * 1.0, by - 0.14, -rx * 0.85, by - 0.06, -rx * 0.42, by - 0.03); H.fillInk(g, band, 0.006);   // feather: its foot is tucked behind the ribbon
    g.beginPath(); g.moveTo(-rx * 0.45, by - 0.04); g.quadraticCurveTo(-rx * 0.75, by - 0.17, -rx * 1.12, by - 0.17); g.lineWidth = 0.004; g.strokeStyle = 'rgba(36,23,38,.55)'; g.stroke();
    lens(sd * 0.02, rx * 1.38, 0.034, 0.03, true);
  } else if (kind === 'beanie') {
    const C = () => { g.moveTo(-rx * 1.04, by + 0.04); g.bezierCurveTo(-rx * 1.2, -ry * 1.5, rx * 1.2, -ry * 1.5, rx * 1.04, by + 0.04); g.lineTo(-rx * 1.04, by + 0.04); g.closePath(); };
    crown(C, 0.8); for (const x of [-0.6, -0.25, 0.1, 0.45]) { g.beginPath(); g.moveTo(rx * x, by + 0.03); g.quadraticCurveTo(rx * x * 1.05, by - 0.1, rx * x * 1.1, by - 0.19); g.lineWidth = 0.004; g.strokeStyle = 'rgba(36,23,38,.28)'; g.stroke(); }
    const U = () => { g.moveTo(-rx * 1.07, by + 0.02); g.lineTo(rx * 1.07, by + 0.02); g.lineTo(rx * 1.05, by + 0.1); g.quadraticCurveTo(0, by + 0.135, -rx * 1.05, by + 0.1); g.closePath(); };
    H.inkUnder(g, U, 0.6); g.beginPath(); U(); g.fillStyle = band; g.fill(); H.celBand(g, U, 0.04, 0.0, '#c8bccf'); g.beginPath(); U(); H.inkS(g);
    g.beginPath(); g.arc(0, -ry * 1.2, 0.03, 0, 7); H.fillInk(g, band, 0.006);
  } else if (kind === 'bucket') {
    const C = () => { g.moveTo(-rx * 0.84, by + 0.01); g.lineTo(-rx * 0.7, by - 0.15); g.quadraticCurveTo(0, by - 0.17, rx * 0.7, by - 0.15); g.lineTo(rx * 0.84, by + 0.01); g.closePath(); };
    crown(C); bandIn(C, by - 0.05, by - 0.0);
    const B = () => { g.moveTo(-rx * 0.84, by + 0.0); g.lineTo(-rx * 1.36, by + 0.075); g.quadraticCurveTo(0, by + 0.15, rx * 1.36, by + 0.075); g.lineTo(rx * 0.84, by + 0.0); g.quadraticCurveTo(0, by + 0.055, -rx * 0.84, by + 0.0); g.closePath(); };
    H.inkUnder(g, B, 0.6); g.beginPath(); B(); g.fillStyle = col; g.fill(); H.celBand(g, B, 0.04, 0.02, '#c8bccf'); g.beginPath(); B(); H.inkS(g);
  } else if (kind === 'band') {   // headband across the brow, over the hair
    const C = () => { g.moveTo(-rx * 1.04, by + 0.07); g.quadraticCurveTo(0, by + 0.0, rx * 1.04, by + 0.07); g.lineTo(rx * 1.02, by + 0.13); g.quadraticCurveTo(0, by + 0.07, -rx * 1.02, by + 0.13); g.closePath(); };
    H.inkUnder(g, C, 0.6); g.beginPath(); C(); g.fillStyle = col; g.fill(); g.save(); g.clip(); g.fillStyle = band; g.fillRect(-rx * 0.2, by - 0.02, rx * 0.4, 0.2); g.restore(); g.beginPath(); C(); H.inkS(g);
  } else return false;
  return true;
}

// ---------- hair: styles beyond the original six ----------
const NEW_HAIR = new Set<string>(['bald', 'buzz', 'curly', 'long', 'ponytail', 'pigtails']);
export const isNewHair = (s: string) => NEW_HAIR.has(s);
const scallop = (g: G, cx: number, cy: number, rx: number, ry: number, a0: number, a1: number, n: number, out: number, first: boolean) => {
  const pt = (a: number, k = 1): Pt => [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k];
  if (first) g.moveTo(...pt(a0)); else g.lineTo(...pt(a0));
  for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * i / n, b = a0 + (a1 - a0) * (i + 1) / n, c = pt((a + b) / 2, out); g.quadraticCurveTo(c[0], c[1], ...pt(b)); }
};
const hairDone = (g: G, H: Host, col: string, P: () => void) => { g.beginPath(); P(); g.fillStyle = col; g.fill(); H.celBand(g, P, 0.03, 0.02, '#c9bccc'); g.beginPath(); P(); H.inkS(g); };
/** drawn BEFORE the head: tails / curtains behind it, and ears (front view). Returns nothing. */
export function castBehind(g: G, H: Host, L: any, view: string, rx: number, ry: number) {
  const st = L.hairStyle, col = L.hair, e = L.ears === undefined ? 0 : 0.5 + 1.25 * L.ears;
  if (view === 'front' && L.ears !== undefined) for (const s of [-1, 1]) { g.beginPath(); H.ell(g, s * rx * 1.03, ry * 0.12, 0.036 * e * (rx / 0.258), 0.052 * e * (rx / 0.258)); H.fillInk(g, L.face ?? '#fdf9f6', 0.009); }
  if (st === 'pigtails') {
    const tails: number[] = view === 'side' ? [-1] : [-1, 1];
    for (const s of tails) { const x0 = view === 'side' ? -rx * 0.9 : s * rx * 1.05, y0 = view === 'side' ? -ry * 0.15 : -ry * 0.05;
      // a braid: plaits that get smaller, a ribbon, a loose brush of hair at the end
      const at = (i: number): Pt => [x0 + s * rx * (0.2 + 0.05 * i), y0 + ry * (0.22 + 0.27 * i)], [ex, ey] = at(3.4);
      hairDone(g, H, col, () => { g.moveTo(ex - rx * 0.09, ey); g.quadraticCurveTo(ex - rx * 0.16, ey + ry * 0.26, ex + s * rx * 0.05, ey + ry * 0.36); g.quadraticCurveTo(ex + rx * 0.18, ey + ry * 0.2, ex + rx * 0.09, ey); g.closePath(); });
      for (const i of [3, 2, 1, 0]) { const [cx, cy] = at(i), k = 1 - 0.13 * i; hairDone(g, H, col, () => { g.ellipse(cx, cy, rx * 0.2 * k, ry * 0.2 * k, s * (i % 2 ? -0.5 : 0.5), 0, Math.PI * 2); }); }
      g.beginPath(); g.arc(ex, ey, 0.024, 0, 7); H.fillInk(g, L.accent ?? '#d0532f', 0.006); }
  } else if (st === 'ponytail' && view !== 'back') {
    const s = view === 'side' ? -1 : 1, x0 = view === 'side' ? -rx * 0.75 : rx * 0.5, y0 = -ry * 0.82;
    const P = () => { g.moveTo(x0, y0); g.bezierCurveTo(x0 + s * rx * 1.1, y0 - ry * 0.35, x0 + s * rx * 1.5, y0 + ry * 0.4, x0 + s * rx * 0.9, y0 + ry * 1.5);
      g.bezierCurveTo(x0 + s * rx * 0.8, y0 + ry * 0.8, x0 + s * rx * 0.3, y0 + ry * 0.35, x0 - s * rx * 0.05, y0 + ry * 0.35); g.closePath(); };
    hairDone(g, H, col, P);
  } else if (st === 'long' && view === 'back') {
    const P = () => { g.moveTo(-rx * 1.12, -ry * 0.1); g.lineTo(-rx * 1.15, ry * 1.25); g.quadraticCurveTo(0, ry * 1.4, rx * 1.15, ry * 1.25); g.lineTo(rx * 1.12, -ry * 0.1); g.closePath(); };
    hairDone(g, H, col, P);
  }
}
/** front view hair for the new styles; returns false when `L.hairStyle` is one of the original six */
export function castHairFront(g: G, H: Host, L: any, rx: number, ry: number): boolean {
  const st = L.hairStyle, col = L.hair, SC = 'rgba(36,23,38,.55)';
  if (st === 'ponytail' || st === 'pigtails') { H.hairFront(g, {...L, hairStyle: 'part'}, rx, ry); return true; }
  if (!isNewHair(st)) return false;
  let P: () => void;
  if (st === 'bald') {
    P = () => { for (const s of [-1, 1]) { g.moveTo(s * rx * 0.99, -ry * 0.22); g.quadraticCurveTo(s * rx * 1.2, -ry * 0.1, s * rx * 1.15, ry * 0.3); g.quadraticCurveTo(s * rx * 1.06, ry * 0.34, s * rx * 0.99, ry * 0.2); g.quadraticCurveTo(s * rx * 1.04, 0, s * rx * 0.99, -ry * 0.22); } };
  } else if (st === 'buzz') {
    P = () => { g.moveTo(-rx * 1.01, ry * 0.0); g.ellipse(0, -ry * 0.06, rx * 1.03, ry * 1.01, 0, Math.PI * 1.0, Math.PI * 2.0); g.lineTo(rx * 1.0, ry * 0.0); g.quadraticCurveTo(rx * 0.9, -ry * 0.3, rx * 0.6, -ry * 0.44); g.quadraticCurveTo(0, -ry * 0.58, -rx * 0.6, -ry * 0.44); g.quadraticCurveTo(-rx * 0.9, -ry * 0.3, -rx * 1.01, ry * 0.0); g.closePath(); };
  } else if (st === 'curly') {
    P = () => { scallop(g, 0, -ry * 0.1, rx * 1.12, ry * 1.12, Math.PI, Math.PI * 2, 9, 1.13, true); g.lineTo(rx * 1.2, ry * 0.3); g.quadraticCurveTo(rx * 1.02, ry * 0.12, rx * 1.0, -ry * 0.1);
      g.bezierCurveTo(rx * 0.95, -ry * 0.3, rx * 0.5, -ry * 0.5, 0, -ry * 0.5); g.bezierCurveTo(-rx * 0.5, -ry * 0.5, -rx * 0.95, -ry * 0.3, -rx * 1.0, -ry * 0.1); g.quadraticCurveTo(-rx * 1.02, ry * 0.12, -rx * 1.2, ry * 0.3); g.closePath(); };
  } else {   // long: centre part, falls past the chin on both sides
    P = () => { g.moveTo(-rx * 0.98, ry * 1.3); g.bezierCurveTo(-rx * 1.3, ry * 1.0, -rx * 1.12, ry * 0.4, -rx * 1.12, -ry * 0.1); g.ellipse(0, -ry * 0.08, rx * 1.1, ry * 1.06, 0, Math.PI, Math.PI * 2); g.bezierCurveTo(rx * 1.12, ry * 0.4, rx * 1.3, ry * 1.0, rx * 0.98, ry * 1.3);
      g.bezierCurveTo(rx * 0.7, ry * 1.0, rx * 0.98, ry * 0.4, rx * 0.8, -ry * 0.12); g.quadraticCurveTo(rx * 0.4, -ry * 0.5, 0, -ry * 0.62); g.quadraticCurveTo(-rx * 0.4, -ry * 0.5, -rx * 0.8, -ry * 0.12); g.bezierCurveTo(-rx * 0.98, ry * 0.4, -rx * 0.7, ry * 1.0, -rx * 0.98, ry * 1.3); g.closePath(); };
  }
  hairDone(g, H, col, P!);
  if (st === 'long') for (const s of [-1, 1]) { H.brush(g, [s * rx * 0.95, -ry * 0.2], [s * rx * 1.02, ry * 0.5], [s * rx * 0.98, ry * 1.1], 0.002, 0.008, 0.001, SC); }
  if (st === 'buzz') for (let i = 0; i < 22; i++) { const a = Math.PI * (1.05 + 0.9 * (i % 11) / 10), k = 0.78 + 0.16 * (i > 10 ? 1 : 0); g.beginPath(); g.moveTo(Math.cos(a) * rx * k, -ry * 0.06 + Math.sin(a) * ry * k); g.lineTo(Math.cos(a) * rx * (k + 0.08), -ry * 0.06 + Math.sin(a) * ry * (k + 0.08)); g.lineWidth = 0.004; g.strokeStyle = 'rgba(36,23,38,.35)'; g.stroke(); }
  if (st === 'curly') for (const [x, y] of [[-0.55, -0.82], [0.0, -0.95], [0.55, -0.82], [-0.95, -0.35], [0.95, -0.35]]) { g.beginPath(); g.arc(rx * x, ry * y, 0.022, 0.6, 5.2); g.lineWidth = 0.0055; g.strokeStyle = SC; g.stroke(); }
  if (st === 'bald') { g.beginPath(); g.moveTo(-rx * 0.1, -ry * 0.98); g.quadraticCurveTo(0, -ry * 1.1, rx * 0.12, -ry * 0.97); g.lineWidth = 0.004; g.strokeStyle = SC; g.stroke(); }
  return true;
}
/** side / back view hair for the new styles; false = an original style */
export function castHairSideBack(g: G, H: Host, L: any, rx: number, ry: number, view: string): boolean {
  const st = L.hairStyle, col = L.hair;
  if (st === 'ponytail' || st === 'pigtails' || st === 'buzz') { H.hairSideBack(g, {...L, hairStyle: 'part'}, rx, ry, view);
    if (st === 'ponytail' && view === 'back') { const P = () => { g.moveTo(-rx * 0.12, -ry * 0.62); g.bezierCurveTo(-rx * 0.3, -ry * 0.1, -rx * 0.34, ry * 0.8, 0, ry * 1.18); g.bezierCurveTo(rx * 0.34, ry * 0.8, rx * 0.3, -ry * 0.1, rx * 0.12, -ry * 0.62); g.closePath(); }; hairDone(g, H, col, P); g.beginPath(); g.arc(0, -ry * 0.58, 0.024, 0, 7); H.fillInk(g, L.accent ?? '#d0532f', 0.006); }
    return true; }
  if (!isNewHair(st)) return false;
  if (st === 'long' && view === 'back') {   // one fall of hair from crown to shoulder: a line across it reads as a chin
    hairDone(g, H, col, () => { g.moveTo(-rx * 1.12, -ry * 0.1); g.ellipse(0, -ry * 0.06, rx * 1.12, ry * 1.04, 0, Math.PI, Math.PI * 2); g.lineTo(rx * 1.15, ry * 1.25); g.quadraticCurveTo(0, ry * 1.4, -rx * 1.15, ry * 1.25); g.closePath(); });
    g.lineWidth = 0.006; g.strokeStyle = 'rgba(255,255,255,.13)'; for (const x of [-0.7, -0.38, -0.08, 0.3, 0.66]) { g.beginPath(); g.moveTo(rx * x * 0.5, -ry * 0.85); g.quadraticCurveTo(rx * x * 1.15, 0, rx * x, ry * 1.12); g.stroke(); }
    return true; }
  if (st === 'long') { hairDone(g, H, col, () => { g.moveTo(-rx * 0.96, -ry * 0.3); g.bezierCurveTo(-rx * 1.22, ry * 0.4, -rx * 1.2, ry * 0.95, -rx * 0.86, ry * 1.32); g.bezierCurveTo(-rx * 0.45, ry * 1.2, -rx * 0.3, ry * 0.8, -rx * 0.4, ry * 0.2); g.closePath(); }); H.hairSideBack(g, {...L, hairStyle: 'bob'}, rx, ry, view); return true; }
  if (st === 'bald' && view === 'back' && L.hat) { H.hairSideBack(g, {...L, hairStyle: 'part'}, rx, ry, view); return true; }   // under a hat only the hair below the brim shows: a bare band there reads as a bandage
  let P: () => void;
  if (st === 'bald') P = view === 'back' ? () => { g.moveTo(-rx * 1.0, ry * 0.0); g.quadraticCurveTo(-rx * 0.6, ry * 0.12, 0, ry * 0.12); g.quadraticCurveTo(rx * 0.6, ry * 0.12, rx * 1.0, ry * 0.0); g.lineTo(rx * 0.97, ry * 0.5); g.quadraticCurveTo(rx * 0.68, ry * 0.97, 0, ry * 1.0); g.quadraticCurveTo(-rx * 0.68, ry * 0.97, -rx * 0.97, ry * 0.5); g.closePath(); }
    : () => { g.moveTo(-rx * 0.5, ry * 0.0); g.quadraticCurveTo(-rx * 1.0, ry * 0.05, -rx * 1.02, -ry * 0.1); g.quadraticCurveTo(-rx * 1.0, ry * 0.5, -rx * 0.55, ry * 0.58); g.quadraticCurveTo(-rx * 0.45, ry * 0.3, -rx * 0.5, ry * 0.0); g.closePath(); };
  else if (view === 'back') P = () => { scallop(g, 0, -ry * 0.04, rx * 1.1, ry * 1.08, Math.PI * 0.97, Math.PI * 2.03, 10, 1.12, true); g.lineTo(rx * 0.98, ry * 0.5); g.quadraticCurveTo(rx * 0.72, ry * 0.98, 0, ry * 1.02); g.quadraticCurveTo(-rx * 0.72, ry * 0.98, -rx * 0.98, ry * 0.5); g.closePath(); };
  else P = () => { scallop(g, 0, -ry * 0.04, rx * 1.1, ry * 1.08, Math.PI * 0.6, Math.PI * 1.85, 8, 1.13, true); g.quadraticCurveTo(rx * 0.3, -ry * 0.5, -rx * 0.1, -ry * 0.1); g.quadraticCurveTo(-rx * 0.3, ry * 0.2, -rx * 0.45, ry * 0.55); g.closePath(); };
  hairDone(g, H, col, P);
  return true;
}

// ---------- side-view nose: pushes the head outline out at the nose height (L.nose 0..1; undefined / ~0 = the kit's noseless head) ----------
export function noseBump(L: any, x: number, y: number, c: number, rx: number, ry: number): number {
  const n = L.nose ?? 0; if (n < 0.05 || c <= 0) return 0;
  const d = (y / ry - 0.1) / 0.17; return rx * (0.04 + 0.1 * n) * Math.exp(-d * d) * Math.min(1, c * 3);
}
/** front-view nose, painted in the face group (follows the 3/4 turn): a hook line + nostril tick, y 0.04..0.09 below the eye line */
export function paintNose(g: G, H: Host, L: any) {
  const n = L.nose ?? 0; if (n < 0.05) return; const w = 0.018 + 0.04 * n, h = 0.03 + 0.032 * n, y0 = 0.02;
  H.brush(g, [0.002, y0], [w * 1.5, y0 + h * 0.55], [w * 0.15, y0 + h], 0.004, 0.011 + 0.005 * n, 0.005);   // tapered hook, heavy in the middle
  if (n > 0.45) { g.beginPath(); g.arc(-w * 0.55, y0 + h * 0.98, 0.0055, 0, 7); g.fillStyle = H.INK; g.fill(); }   // nostril
}

// ---------- garment layers, painted over the body sack (clip already set by the host) ----------
export function paintLayers(g: G, H: Host, L: any, view: string, top: number, bot: number) {
  const side = view === 'side', back = view === 'back', INK = H.INK, thin = 0.0075, cx = side ? 0.09 : 0, n0 = top + 0.115, yEnd = bot + 0.3;
  let under: string = L.main;
  const line = (pts: Pt[], w = thin, col = INK) => { g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.lineWidth = w; g.strokeStyle = col; g.stroke(); };
  const poly = (pts: Pt[], col: string, w = thin) => { g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = w; g.strokeStyle = INK; g.stroke(); };
  const rect = (y0: number, y1: number, col: string, edge = true) => { g.fillStyle = col; g.fillRect(-0.5, y0, 1, y1 - y0); if (edge) line([[-0.5, y0], [0.5, y0]]); };
  const dot = (x: number, y: number, r: number, col: string, w = 0.004) => { g.beginPath(); g.arc(x, y, r, 0, 7); H.fillInk(g, col, w); };
  rect(top - 0.1, yEnd, L.main, false);
  for (const l of (L.layers ?? []) as Garment[]) {
    const col = l.col ?? '#cccccc';
    switch (l.k) {
      case 'shirt': {
        rect(top - 0.1, yEnd, col, false); under = col; const w = side ? 0.05 : 0.085, c2 = l.col2 ?? col;
        if (back) { g.beginPath(); g.ellipse(0, n0 - 0.035, 0.07, 0.035, 0, 0, Math.PI); H.fillInk(g, c2, 0.006); break; }
        if (l.collar === 'band' || l.collar === 'round') { g.beginPath(); g.ellipse(cx, n0 - 0.02, side ? 0.05 : 0.085, 0.04, 0, 0, Math.PI); H.fillInk(g, c2, 0.006); }
        else if (l.collar === 'high') { g.beginPath(); g.rect(cx - (side ? 0.04 : 0.07), n0 - 0.055, side ? 0.08 : 0.14, 0.07); H.fillInk(g, c2, 0.006); }
        else if (l.collar !== 'none') { poly([[cx - w, n0 - 0.045], [cx - 0.008, n0 + 0.075], [cx - 0.008, n0 - 0.03]], c2, 0.006); if (!side) poly([[cx + w, n0 - 0.045], [cx + 0.008, n0 + 0.075], [cx + 0.008, n0 - 0.03]], c2, 0.006); }
        if (!side) line([[0, n0 + 0.075], [0, -0.09]], 0.005, 'rgba(36,23,38,.4)');
        break; }
      case 'coat': {
        const to = l.to ?? yEnd; rect(top - 0.1, to, col, false); if (to < bot + 0.2) line([[-0.5, to], [0.5, to]], 0.008);
        if (back) { line([[0, n0], [0, to]], 0.005, 'rgba(36,23,38,.5)'); g.beginPath(); g.ellipse(0, n0 - 0.035, 0.08, 0.035, 0, 0, Math.PI); H.fillInk(g, l.col2 ?? col, 0.006); break; }
        const ow = l.open ?? 0.075, ay = top + (l.depth ?? 0.26);
        if (side) { line([[cx + 0.03, n0], [cx + 0.03, to]], 0.005, 'rgba(36,23,38,.5)'); if (l.buttons || l.zip) for (const y of [ay + 0.04, ay + 0.11]) dot(cx + 0.06, y, 0.01, '#d9c9a8'); break; }
        if (ow > 0) { poly([[-ow, top - 0.04], [ow, top - 0.04], [0, ay]], under, thin);
          if (l.lapel) for (const s of [-1, 1]) poly([[s * ow, top - 0.02], [s * (ow + 0.075), top + 0.09], [s * (ow + 0.03), top + 0.125], [s * 0.012, ay - 0.045], [s * ow * 0.15, top + 0.18]], l.col2 ?? col, 0.006); }
        line([[0, ay], [0, to]], 0.005, 'rgba(36,23,38,.55)');
        if (l.zip) { line([[0.004, ay], [0.004, to]], 0.006, '#d8d8e0'); dot(0.012, ay + 0.015, 0.012, '#d8d8e0'); }
        else for (let i = 0; i < (l.buttons ?? 0); i++) dot(0.016, ay + 0.05 + i * 0.075, 0.011, '#d9c9a8');
        break; }
      case 'trousers': {
        const y = l.from ?? -0.075; rect(y, yEnd, col); g.save(); g.beginPath(); g.rect(-0.5, y, 1, yEnd - y); g.clip();
        if (l.belt) { rect(y, y + 0.024, l.belt); if (!back) dot(cx * 0.9, y + 0.012, 0.014, '#e8c060', 0.004); }
        if (l.stripe) for (const x of side ? [0.0] : [-0.15, 0.15]) line([[x, y + 0.03], [x * 1.1, yEnd]], 0.016, l.stripe);
        if (l.cuff) rect(bot + 0.025, yEnd, l.cuff);
        if (!back && !side) line([[0, y + 0.024], [0, y + 0.08]], 0.005, 'rgba(36,23,38,.5)'); g.restore(); break; }
      case 'skirt': {
        const y = l.from ?? -0.17; rect(y, yEnd, col);
        if (l.pleats) for (const x of [-0.14, -0.07, 0, 0.07, 0.14]) line([[x * 0.7, y + 0.02], [x * 1.3, bot - 0.03]], 0.004, 'rgba(36,23,38,.28)');
        g.beginPath(); for (let x = -0.4; x <= 0.4; x += 0.03) g.lineTo(x, bot - 0.035 + Math.sin(x * 100) * 0.006); g.lineWidth = 0.005; g.strokeStyle = 'rgba(36,23,38,.4)'; g.stroke(); break; }
      case 'tie': {
        if (back) break; const x = cx + (side ? 0.035 : 0), y = n0 - 0.005, st = l.style ?? 'tie';
        if (st === 'bow') { poly([[x, y + 0.02], [x - 0.055, y - 0.012], [x - 0.055, y + 0.05]], col, 0.006); poly([[x, y + 0.02], [x + 0.055, y - 0.012], [x + 0.055, y + 0.05]], col, 0.006); dot(x, y + 0.021, 0.014, col, 0.005); break; }
        const k = st === 'skinny' ? 0.65 : st === 'wide' ? 1.6 : 1;
        poly([[x - 0.02 * k, y], [x + 0.02 * k, y], [x + 0.014 * k, y + 0.03], [x - 0.014 * k, y + 0.03]], col, 0.006);
        poly([[x - 0.014 * k, y + 0.03], [x - 0.027 * k, y + 0.19], [x, y + 0.225], [x + 0.027 * k, y + 0.19], [x + 0.014 * k, y + 0.03]], col, 0.006);
        line([[x - 0.018 * k, y + 0.1], [x + 0.022 * k, y + 0.08]], 0.006, 'rgba(255,255,255,.35)'); break; }
      case 'scarf': {
        g.beginPath(); g.ellipse(cx, n0 - 0.005, side ? 0.06 : 0.105, 0.04, 0, 0, Math.PI * (back ? 1 : 2)); H.fillInk(g, col, 0.006);
        if (!back) poly([[cx + 0.03, n0 + 0.02], [cx + 0.075, n0 + 0.03], [cx + 0.06, n0 + 0.17], [cx + 0.02, n0 + 0.15]], l.col2 ?? col, 0.006); break; }
      case 'apron': {
        const y0 = l.from ?? -0.22;
        if (back) { line([[-0.3, y0], [0.3, y0]], 0.02, col); break; }
        g.beginPath(); if (side) { g.moveTo(-0.02, y0); g.lineTo(0.3, y0); g.lineTo(0.3, bot + 0.02); g.lineTo(0, bot + 0.02); } else { g.moveTo(-0.15, y0); g.lineTo(0.15, y0); g.lineTo(0.17, bot - 0.005); g.quadraticCurveTo(0, bot + 0.02, -0.17, bot - 0.005); }
        g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = thin; g.strokeStyle = INK; g.stroke();
        if (!side) { line([[-0.14, y0], [-0.06, n0 + 0.02]], 0.012, col); line([[0.14, y0], [0.06, n0 + 0.02]], 0.012, col); g.beginPath(); g.rect(-0.07, y0 + 0.07, 0.14, 0.07); g.lineWidth = 0.005; g.strokeStyle = 'rgba(36,23,38,.5)'; g.stroke(); } break; }
      case 'stripes': {
        const y0 = l.from ?? n0 + 0.1, y1 = l.to ?? bot, gap = l.gap ?? 0.07, w = l.w ?? gap * 0.38; g.fillStyle = col;
        if (l.dir === 'v') for (let x = -0.4; x <= 0.4; x += gap) g.fillRect(x, y0, w, y1 - y0); else for (let y = y0; y < y1; y += gap) g.fillRect(-0.5, y, 1, w); break; }
      case 'dots': {
        g.fillStyle = col; let r = 0; const gap = l.gap ?? 0.065, y1 = l.to ?? bot;
        for (let y = l.from ?? top + 0.03; y < y1; y += gap * 0.85, r++) for (let x = -0.4 + (r % 2) * gap / 2; x < 0.4; x += gap) { g.beginPath(); g.arc(x, y, l.r ?? 0.0085, 0, 7); g.fill(); } break; }
      case 'plaid': {
        g.save(); g.globalAlpha = 0.55; for (let x = -0.4; x < 0.4; x += 0.075) line([[x, top], [x, yEnd]], 0.016, col); for (let y = top; y < yEnd; y += 0.075) line([[-0.5, y], [0.5, y]], 0.016, col);
        g.globalAlpha = 0.8; if (l.col2) { for (let x = -0.36; x < 0.4; x += 0.15) line([[x, top], [x, yEnd]], 0.004, l.col2); for (let y = top + 0.04; y < yEnd; y += 0.15) line([[-0.5, y], [0.5, y]], 0.004, l.col2); } g.restore(); break; }
      case 'hood': {
        rect(top - 0.1, yEnd, col, false); under = col; const c2 = l.col2 ?? col;
        g.beginPath(); g.ellipse(cx, n0 - 0.01, side ? 0.07 : 0.13, back ? 0.1 : 0.06, 0, 0, Math.PI); H.fillInk(g, c2, 0.007);
        if (!back) { if (!side) for (const s of [-1, 1]) line([[s * 0.035, n0 + 0.05], [s * 0.04, n0 + 0.2]], 0.007, '#f4ead6');
          g.beginPath(); g.moveTo(cx - (side ? 0.04 : 0.13), -0.2); g.lineTo(cx + (side ? 0.1 : 0.13), -0.2); g.lineTo(cx + (side ? 0.12 : 0.15), -0.06); g.lineTo(cx - (side ? 0.04 : 0.15), -0.06); g.closePath(); H.fillInk(g, c2, 0.006); } break; }
      case 'pocket': { if (back) break; g.beginPath(); g.rect(cx + (side ? 0.0 : 0.075), top + 0.28, 0.06, 0.055); g.fillStyle = col; g.fill(); g.lineWidth = 0.005; g.strokeStyle = 'rgba(36,23,38,.6)'; g.stroke(); break; }
      case 'beads': {
        if (back) break; for (let i = 0; i <= 8; i++) { const u = (i / 8) * 2 - 1, x = cx + u * (side ? 0.045 : 0.085), y = n0 + 0.035 + 0.055 * (1 - u * u); dot(x, y, 0.0105, col, 0.003); } break; }
      case 'belt': { rect(-0.215, -0.183, col); if (!back) { g.beginPath(); g.rect(cx - 0.022, -0.222, 0.044, 0.046); H.fillInk(g, l.buckle ?? '#e8c060', 0.005); } break; }
      case 'braces': {
        const strap = (x0: number, y0: number, x1: number, y1: number) => { line([[x0, y0], [x1, y1]], 0.034, INK); line([[x0, y0], [x1, y1]], 0.022, col); };
        if (back) { strap(-0.1, top + 0.05, 0.08, -0.08); strap(0.1, top + 0.05, -0.08, -0.08); } else if (side) strap(cx - 0.03, top + 0.1, cx - 0.03, -0.08); else { strap(-0.1, top + 0.1, -0.1, -0.08); strap(0.1, top + 0.1, 0.1, -0.08); } break; }
      case 'collar': {
        if (back) break; const st = l.style ?? 'big';
        if (st === 'big') for (const s of side ? [1] : [-1, 1]) poly([[cx + s * 0.012, n0 - 0.045], [cx + s * 0.145, n0 - 0.01], [cx + s * 0.1, n0 + 0.145], [cx + s * 0.012, n0 + 0.08]], col, 0.006);
        else if (st === 'sailor') { poly([[cx - 0.14, n0 - 0.03], [cx + 0.14, n0 - 0.03], [cx + 0.1, n0 + 0.1], [cx, n0 + 0.2], [cx - 0.1, n0 + 0.1]], col, 0.006); line([[cx - 0.1, n0 + 0.03], [cx, n0 + 0.14], [cx + 0.1, n0 + 0.03]], 0.006, '#f4ead6'); }
        else if (st === 'round') for (const s of side ? [1] : [-1, 1]) { g.beginPath(); g.moveTo(cx, n0 - 0.03); g.quadraticCurveTo(cx + s * 0.1, n0 - 0.05, cx + s * 0.11, n0 + 0.02); g.quadraticCurveTo(cx + s * 0.07, n0 + 0.08, cx, n0 + 0.06); g.closePath(); H.fillInk(g, col, 0.006); }
        else { g.beginPath(); g.rect(cx - (side ? 0.045 : 0.075), n0 - 0.07, side ? 0.09 : 0.15, 0.085); H.fillInk(g, col, 0.006);   // high lace collar
          for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(cx - (side ? 0.036 : 0.06) + k * (side ? 0.018 : 0.03), n0 + 0.015, 0.013, 0, Math.PI); g.lineWidth = 0.004; g.strokeStyle = INK; g.stroke(); } }
        break; }
    }
  }
}
