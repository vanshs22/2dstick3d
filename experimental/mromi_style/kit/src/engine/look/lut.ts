// PER-SCENE-KIND COLOUR LUT (REALISM_PLAN 1.8) + deterministic film grain.
// One 33^3 .cube per LUT family (assets/lut/<family>.cube, built by tools/make_lut.py from the reference frames; public/lut is a symlink to it).
// The LUT runs AFTER tone mapping in the post chain (LUT3DEffect, sRGB input). Across a scene-kind change the two LUTs are blended on the CPU
// into ONE texture (same timing as sceneAt: 0.5 s centred on the cut), so the chain keeps a single LUT3DEffect.
import {Effect, BlendFunction, LUTCubeLoader, LookupTexture} from 'postprocessing';
import {Uniform} from 'three';
import {delayRender, continueRender, cancelRender, staticFile} from 'remotion';

export const LUT_SIZE = 33;
/** scene kind (look/scene.ts SCENE_KINDS) -> LUT family. A new kind must be listed here (lutAt throws otherwise). */
export const LUT_OF: Record<string, string> = {
  sunny_day: 'day', harsh_noon: 'day', overcast: 'overcast', golden_hour: 'golden', forest_lantern: 'golden',
  office_day: 'interior', warm_interior: 'interior', kitchen_morning: 'interior', dusk_window: 'dusk', dusk_outdoor: 'dusk', forest_dusk: 'dusk', night_city: 'night', tense_dark: 'night',
};
const fam = (k: string) => { const f = LUT_OF[k]; if (!f) throw new Error(`lut: scene kind ${k} has no LUT family (look/lut.ts LUT_OF)`); return f; };

const RAW: Record<string, Float32Array> = {};
let started = false;
/** start loading the LUTs the story uses (module level, like the HDRIs); a missing file stops the render */
export function initLuts(cues: [number, string][] | undefined) {
  if (started || !cues || typeof document === 'undefined') return; started = true;
  const hold = delayRender('luts');
  Promise.all([...new Set(cues.map((c) => fam(c[1])))].map((n) => fetch(staticFile(`lut/${n}.cube`)).then((r) => { if (!r.ok) throw new Error(`missing LUT public/lut/${n}.cube (tools/make_lut.py)`); return r.text(); })
    .then((txt) => { RAW[n] = (new LUTCubeLoader().parse(txt).image as any).data as Float32Array; })))
    .then(() => continueRender(hold), (e) => cancelRender(e));
}

/** families to blend at frame f (old-clock frame, as sceneAt): t = 0..1 from a to b; a === b outside a cut */
export function lutAt(f: number, cues: [number, string][], fps = 30, blend = 0.5): {a: string; b: string; t: number} {
  const t = f / fps; let i = 0;
  while (i + 1 < cues.length && t >= cues[i + 1][0] - blend / 2) i++;
  const cur = fam(cues[i][1]);
  if (i > 0) { const s = cues[i][0] - blend / 2; if (t < s + blend) return {a: fam(cues[i - 1][1]), b: cur, t: (t - s) / blend}; }
  return {a: cur, b: cur, t: 1};
}

export const newLutTexture = () => new LookupTexture(new Float32Array(LUT_SIZE ** 3 * 4).fill(1), LUT_SIZE);
const _key = new WeakMap<object, string>();
/** write the blend of two families into `tex` (cached per texture on a, b, t) */
export function fillLut(tex: LookupTexture, a: string, b: string, t: number) {
  const A = RAW[a], B = RAW[b]; if (!A || !B) throw new Error('lut: LUTs not loaded yet (initLuts)');
  const key = a === b ? a : `${a}|${b}|${t.toFixed(4)}`; if (_key.get(tex) === key) return;
  const d = (tex.image as any).data as Float32Array;
  if (a === b) d.set(A); else for (let i = 0; i < d.length; i++) d[i] = A[i] + (B[i] - A[i]) * t;
  _key.set(tex, key); tex.needsUpdate = true;
}

// ---- grain: pmndrs NoiseEffect hashes uv with a wall-clock `time` uniform, so two renders of one frame differ. This one is seeded by the frame.
const grainFrag = /* glsl */ `
uniform float grainAmount;   // peak amplitude in display (sRGB) units
uniform float grainSeed;
float grainHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
  vec2 px = floor(uv * resolution);
  float n = grainHash(px + vec2(grainSeed * 37.0, grainSeed * 17.0)) + grainHash(px.yx + vec2(grainSeed * 11.0, 5.0)) - 1.0;   // triangular -1..1
  vec3 c = pow(max(inputColor.rgb, 0.0), vec3(1.0 / 2.2));
  float y = dot(c, vec3(0.2126, 0.7152, 0.0722));
  c += n * grainAmount * (0.4 + 1.2 * y * (1.0 - y) * 2.0);   // strongest in the mids, weak in clipped whites and crushed blacks
  outputColor = vec4(pow(max(c, 0.0), vec3(2.2)), inputColor.a);
}`;
export class GrainEffect extends Effect {
  constructor(amount = 0.03) { super('GrainEffect', grainFrag, {blendFunction: BlendFunction.SRC, uniforms: new Map([['grainAmount', new Uniform(amount)], ['grainSeed', new Uniform(0)]])}); }
  set amount(v: number) { this.uniforms.get('grainAmount')!.value = v; }
  set seed(v: number) { this.uniforms.get('grainSeed')!.value = v; }
}
