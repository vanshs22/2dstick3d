// SCENE LIGHT KINDS: one preset per kind of scene (lighting colour, contrast, depth, saturation, bloom, ambience).
// A video lists [[seconds, kind], ...] as SCENES in its look.ts; the engine blends between kinds over `blend` seconds.
// Without SCENES the engine behaves exactly as before. Intensities are multipliers on the base rig; colours replace it.
import * as THREE from 'three';
import {RectAreaLightUniformsLib} from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';

export type SceneKind = {
  key: string; keyI: number;        // key light colour / intensity multiplier
  rim: string; rimI: number;        // rim (back) light
  sky: string; ground: string; hemi: number;   // hemisphere fill colours + multiplier
  amb: number;                      // ambient multiplier
  env: number;                      // image-based light intensity (scene.environmentIntensity) of the NEW rig (final tier): it is the only fill there, so it also pays for the removed ambient + hemisphere light
  env0: number;                     // the same for the previous rig (preview tier, X('oldrig')): kept so the old look stays exactly as it was
  accent: string; accentI: number;  // one practical / colour-contrast light near the subject (candela, 0 = none)
  sat: number; contrast: number;    // grade: saturation and tone-curve contrast multipliers
  bloom: number;                    // bloom multiplier
  depth: number;                    // lens-blur multiplier: >1 = shallower focus, <1 = deeper
  shadow: number;                   // shadow-blur radius multiplier: >1 softer shadows
  hdri: string; bg: boolean;        // real HDRI (public/pbr/hdri_<name>.hdr): light + reflections, and the sky when bg
  room: string;                     // ambience bed used by the audio script (office, street, night, wind, interior, ...)
  /** AERIAL PERSPECTIVE (optional): scene fog colour / start / end in m. Outdoors with a tree line 15-40 m away, the default look fog
   *  (starts at 22-30 m) leaves every row at the same contrast and the trees read as pasted cut-outs. Haze from ~12 m, colour = the
   *  sky at the horizon, so each row back is lighter, bluer and flatter. */
  fog?: string; fogNear?: number; fogFar?: number;
  /** SKY DOME (optional, outdoor kinds): the picture of the sky (set/sky.tsx SkyDome): zenith / mid / horizon colours + cloud cover 0..1. The horizon colour must equal `fog`, so haze, hills and sky meet without a seam.
   *  The HDRI still lights the scene; with a dome set `bg:false` (the HDRI picture is not shown). */
  dome?: {top: string; mid: string; hor: string; cloud?: number; cloudCol?: string};
  /** REAL LOOK (optional): the world renders as photographed, the cards stay drawn. Turns off every toon device on the WORLD:
   *  world ink, flattened textures, painted macro variation, sun cookies, the subject light pool; lens blur is fixed per scene,
   *  so a wide and a medium of the same place show the same colours and shapes (engine/look/real.ts). */
  real?: boolean;
  /** LIGHT RIG (final tier, look.ts NEWRIG): interior = lit by window RectAreaLights from the place's `*window*` objects + practicals + a baked LightProbe
   *  (no sun); exterior = key from the HDRI sun. win = window luminance (nits-like units of RectAreaLight.intensity), only for interiors. */
  interior?: boolean; win?: number;
};

export const SCENE_KINDS: Record<string, SceneKind> = {
  office_day:    {real: true, env0: 0.55, interior: true, win: 40, hdri: 'inside', bg: false, key: '#fff1dc', keyI: 1.0, rim: '#cfe0ff', rimI: 0.8, sky: '#bcd0f0', ground: '#d8c4a8', hemi: 0.9, amb: 0.75, env: 1.0, accent: '#ffe2b0', accentI: 0,  sat: 0.92, contrast: 1.0,  bloom: 1.0, depth: 1.0, shadow: 1.0, room: 'office'},
  overcast:      {real: true, env0: 0.85, hdri: 'day', bg: true, key: '#e4ecff', keyI: 0.55, rim: '#ffffff', rimI: 0.5, sky: '#c8d2e8', ground: '#a8a8b0', hemi: 1.3, amb: 1.1, env: 1.78, accent: '#ffffff', accentI: 0,  sat: 0.8,  contrast: 0.92, bloom: 0.8, depth: 0.8, shadow: 2.0, room: 'wind'},
  harsh_noon:    {real: true, env0: 0.3, hdri: 'day', bg: true, key: '#fff4e4', keyI: 0.85, rim: '#dfe8ff', rimI: 0.4, sky: '#a8c4f0', ground: '#a09080', hemi: 1.0, amb: 0.7, env: 0.97,  accent: '#ffffff', accentI: 0,  sat: 1.0,  contrast: 1.18, bloom: 1.0, depth: 0.9, shadow: 0.6, room: 'street'},
  sunny_day:     {real: true, env0: 0.6, hdri: 'day', bg: false, fog: '#bcd3ee', fogNear: 14, fogFar: 230, dome: {top: '#2a64cf', mid: '#5f9be6', hor: '#bcd3ee', cloud: 1, cloudCol: '#ffffff'}, key: '#fff1d8', keyI: 1.9, rim: '#ffffff', rimI: 0.6, sky: '#9cc4f4', ground: '#b0a080', hemi: 0.9, amb: 0.55, env: 1.05, accent: '#ffffff', accentI: 0, sat: 1.14, contrast: 1.14, bloom: 0.6, depth: 0.8, shadow: 0.7, room: 'wind'},   // bright reference look: high-key day, crisp shadows; sky dome (not the HDRI picture) so the horizon is ours
  golden_hour:   {real: true, env0: 0.4, hdri: 'sunset', bg: true, key: '#ffc890', keyI: 0.85, rim: '#ffa880', rimI: 1.0, sky: '#f0b890', ground: '#a07860', hemi: 0.8, amb: 0.6, env: 0.95,  accent: '#ffa860', accentI: 0,  sat: 0.85, contrast: 1.08, bloom: 1.0, depth: 1.1, shadow: 1.3, room: 'street'},
  warm_interior: {real: true, env0: 0.3, interior: true, win: 40, hdri: 'day', bg: false, key: '#fff0dc', keyI: 0.6, rim: '#7fa0ff', rimI: 1.2, sky: '#b8b0a8', ground: '#605850', hemi: 0.7, amb: 0.55, env: 0.65, accent: '#ffe0b0', accentI: 6, sat: 0.9, contrast: 1.08,  bloom: 0.9, depth: 1.2, shadow: 1.5, room: 'interior'},
  kitchen_morning: {real: true, env0: 0.3, interior: true, win: 70, hdri: 'day', bg: false, key: '#fff3e0', keyI: 0.7, rim: '#ffe6c4', rimI: 0.5, sky: '#d6cdbc', ground: '#8a7a68', hemi: 0.8, amb: 0.6, env: 0.75, accent: '#ffe0b0', accentI: 4, sat: 1.05, contrast: 1.08, bloom: 0.9, depth: 1.0, shadow: 1.5, room: 'interior'},   // a bright warm morning kitchen: warm rim (warm_interior's blue rim turned the floor blue)
  dusk_window:   {real: true, env0: 0.35, interior: true, win: 60, hdri: 'sunset', bg: false, key: '#9c90e0', keyI: 0.75, rim: '#ffa070', rimI: 1.0, sky: '#8a78c8', ground: '#403048', hemi: 0.8, amb: 0.6, env: 0.95, accent: '#ffcf8a', accentI: 14, sat: 1.0,  contrast: 1.12, bloom: 1.35, depth: 1.1, shadow: 1.2, room: 'interior'},
  night_city:    {real: true, env0: 0.25, hdri: 'night', bg: false, key: '#6d86e8', keyI: 0.45, rim: '#7fa0ff', rimI: 1.6, sky: '#4a62c0', ground: '#141c40', hemi: 0.9, amb: 0.6, env: 1.2, accent: '#ffb35e', accentI: 30, sat: 1.1,  contrast: 1.2,  bloom: 1.5, depth: 1.15, shadow: 1.0, room: 'night'},
  dusk_outdoor:  {real: true, env0: 0.45, hdri: 'sunset', bg: true, key: '#ffb070', keyI: 0.55, rim: '#6f90ff', rimI: 1.1, sky: '#7a6ab8', ground: '#2a2a20', hemi: 0.8, amb: 0.55, env: 1.1, accent: '#ff9a4a', accentI: 0, sat: 1.0, contrast: 1.12, bloom: 1.2, depth: 1.0, shadow: 1.2, room: 'wind'},
  // forest / countryside at dusk: a PURE-SKY HDRI (venice_sunset has a city in it - never behind a forest)
  forest_dusk:   {real: true, env0: 0.35, hdri: 'dusksky', bg: true, fog: '#9c8fb8', fogNear: 12, fogFar: 75, key: '#ffb070', keyI: 1.0, rim: '#6f90ff', rimI: 1.1, sky: '#7a6ab8', ground: '#2a2a20', hemi: 0.5, amb: 0.28, env: 0.69, accent: '#ff9a4a', accentI: 0, sat: 1.0, contrast: 1.12, bloom: 1.2, depth: 1.0, shadow: 1.2, room: 'wind'},
  forest_lantern: {real: true, env0: 0.32, hdri: 'dusksky', bg: true, fog: '#b49aa8', fogNear: 12, fogFar: 80, key: '#ffc890', keyI: 1.15, rim: '#ffa880', rimI: 1.0, sky: '#f0b890', ground: '#a07860', hemi: 0.5, amb: 0.32, env: 0.66,  accent: '#ffa860', accentI: 8,  sat: 0.85, contrast: 1.08, bloom: 1.0, depth: 1.1, shadow: 1.3, room: 'wind'},
  tense_dark:    {real: true, env0: 0.18, hdri: 'night', bg: false, key: '#9ab0ff', keyI: 0.4, rim: '#ff5a50', rimI: 1.2, sky: '#303860', ground: '#101018', hemi: 0.5, amb: 0.3, env: 1.3, accent: '#ff7060', accentI: 18, sat: 0.85, contrast: 1.3,  bloom: 1.1, depth: 1.3, shadow: 0.8, room: 'night'},
};

const NUM: (keyof SceneKind)[] = ['keyI', 'rimI', 'hemi', 'amb', 'env', 'env0', 'accentI', 'sat', 'contrast', 'bloom', 'depth', 'shadow'];
const COL: (keyof SceneKind)[] = ['key', 'rim', 'sky', 'ground', 'accent'];
const _c = new THREE.Color();

/** blend two kinds (t = 0..1) */
export function mixKinds(a: SceneKind, b: SceneKind, t: number): SceneKind {
  if (t <= 0) return a; if (t >= 1) return b;
  const o: any = {room: t < 0.5 ? a.room : b.room, hdri: t < 0.5 ? a.hdri : b.hdri, bg: t < 0.5 ? a.bg : b.bg, interior: t < 0.5 ? a.interior : b.interior, win: (a.win ?? 0) + ((b.win ?? 0) - (a.win ?? 0)) * t};
  o.dome = t < 0.5 ? a.dome : b.dome;
  if (a.fog && b.fog) { o.fog = '#' + _c.set(a.fog).lerp(new THREE.Color(b.fog), t).getHexString(); o.fogNear = a.fogNear! + (b.fogNear! - a.fogNear!) * t; o.fogFar = a.fogFar! + (b.fogFar! - a.fogFar!) * t; }
  else { const k = t < 0.5 ? a : b; o.fog = k.fog; o.fogNear = k.fogNear; o.fogFar = k.fogFar; }
  for (const n of NUM) o[n] = (a[n] as number) + ((b[n] as number) - (a[n] as number)) * t;
  for (const n of COL) o[n] = '#' + _c.set(a[n] as string).lerp(new THREE.Color(b[n] as string), t).getHexString();
  return o;
}

/** HDRI SUN: direction (unit, towards the sun) of the brightest pixel of an equirect HDR texture (RGBA half/float, flipY), cached per HDRI name.
 *  The elevation is clamped to >= minElev degrees (a sun at the horizon or a flat dusk sky has no usable shadow). Used as the key light direction. */
const _sun: Record<string, THREE.Vector3> = {};
export function hdriSun(name: string, tex: THREE.Texture, minElev = 10): THREE.Vector3 {
  if (_sun[name]) return _sun[name];
  const {data, width: W, height: H} = tex.image as any, rd = data instanceof Uint16Array ? THREE.DataUtils.fromHalfFloat : (x: number) => x;
  let best = -1, bi = 0;
  for (let i = 0, n = W * H; i < n; i++) { const l = 0.2126 * rd(data[4 * i]) + 0.7152 * rd(data[4 * i + 1]) + 0.0722 * rd(data[4 * i + 2]); if (l > best) { best = l; bi = i; } }
  const r = Math.floor(bi / W), c = bi % W, az = ((c + 0.5) / W - 0.5) * 2 * Math.PI, el = Math.max(minElev * Math.PI / 180, (0.5 - (r + 0.5) / H) * Math.PI);   // row 0 = zenith (flipY)
  return (_sun[name] = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)));
}

/** WINDOW RECT LIGHTS of a place (interiors): one RectAreaLight per world object `Bx` whose id contains "window", sized and placed on the pane, facing into the room
 *  (the thin axis of the pane is the wall normal; the room side is where the place's objects are centred). No shadows (three has none for RectAreaLight). */
let _rinit = false;
export function windowRects(pl: {origin: [number, number]; objects: any[]}, push = 0.06): THREE.RectAreaLight[] {
  if (!_rinit) { RectAreaLightUniformsLib.init(); _rinit = true; }
  const o = pl.objects.filter((q) => q.kind !== 'ground'), cen = [o.reduce((a, q) => a + q.p[0], 0) / o.length, 0, o.reduce((a, q) => a + q.p[2], 0) / o.length];
  return pl.objects.filter((q) => q.kit === 'Bx' && /window/i.test(q.id)).map((q) => {
    const s = q.props.s as [number, number, number], ax = s[0] < s[2] ? 0 : 2, sg = Math.sign(cen[ax] - q.p[ax]) || 1;
    const l = new THREE.RectAreaLight('#ffffff', 1, ax === 0 ? s[2] : s[0], s[1]), p = new THREE.Vector3(pl.origin[0] + q.p[0], q.p[1], pl.origin[1] + q.p[2]);
    p.setComponent(ax, p.getComponent(ax) + sg * push); l.position.copy(p); l.lookAt(p.clone().setComponent(ax, p.getComponent(ax) + sg)); l.name = q.id; return l;
  });
}

/** NAME of the cue's kind at frame f, never blended (the baked LightProbe must not depend on where a render chunk starts) */
export function kindAt(f: number, cues: [number, string][] | undefined, fps = 30, blend = 0.5): string | null {
  if (!cues || !cues.length) return null;
  const t = f / fps; let i = 0; while (i + 1 < cues.length && t >= cues[i + 1][0]) i++;
  return cues[i][1];
}

/** scene light kind at frame f; `cues` = [[seconds, kind], ...] sorted by time; blends over `blend` seconds before each change */
export function sceneAt(f: number, cues: [number, string][] | undefined, fps = 30, blend = 0.5): SceneKind | null {
  if (!cues || !cues.length) return null;
  const t = f / fps; let i = 0;
  while (i + 1 < cues.length && t >= cues[i + 1][0] - blend / 2) i++;
  const cur = SCENE_KINDS[cues[i][1]]; if (!cur) throw new Error('unknown scene kind ' + cues[i][1]);
  if (i > 0) { const prev = SCENE_KINDS[cues[i - 1][1]], s = cues[i][0] - blend / 2; if (t < s + blend) return mixKinds(prev, cur, (t - s) / blend); }
  return cur;
}
