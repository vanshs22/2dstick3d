// Builds the named cast; writes assets/char3d/cast.json {name:{glb(url),spec}}. node char3d/cast.mjs
import fs from 'fs'; import { buildCharacter, bonesYUp } from './gen.mjs';
// Reference look ("stickman"): big round cream head (~1/3 of height), small tapered torso with real clothes, thin black stick limbs, tiny black hands, brown shoes.
const INK = '#141012', STICK = { h: 1.62, headR: 0.3, headTall: 1.05, chestR: 0.125, hipR: 0.105, waist: 0.095, legR: 0.02, armR: 0.019, handR: 0.036, shoeL: 0.19, shoeH: 0.07, neck: 0.03, sleeve: INK, pants: INK, shoes: '#6a4424', skin: '#f6efe3', eyeStyle: 'dot' };
const S = (o) => ({ ...STICK, ...o });
export const CAST = {
  milo: S({ name: 'milo', h: 1.45, shirt: '#2f9a8a', hair: { style: 'short', color: '#4a2e1c' }, hat: { style: 'beanie', color: '#2a6ab0', color2: '#f0e0b0' } }),
  zara: S({ name: 'zara', h: 1.6, shirt: '#e8a82a', coat: true, coatLen: 0.5, hair: { style: 'bun', color: '#3a2218' }, headSq: 0.95 }),
  baker: S({ name: 'baker', h: 1.72, headR: 0.32, chestR: 0.16, hipR: 0.14, waist: 0.14, shirt: '#f2eee6', tie: '#c23a3a', hat: { style: 'chef', color: '#fbf7ee' }, hair: { style: 'short', color: '#4a3020' } }),
  boss: S({ name: 'boss', h: 1.78, headR: 0.29, shirt: '#1f2a4a', tie: '#c8202a', hair: { style: 'short', color: '#8a8a8a' } }),
};
const out = {}; for (const [k, s] of Object.entries(CAST)) { const r = buildCharacter(s); out[k] = { glb: '/assets/char3d/' + r.glb.split('/').pop(), spec: r.spec, bones: bonesYUp(r.spec) }; }
fs.writeFileSync(new URL('../assets/char3d/cast.json', import.meta.url), JSON.stringify(out, null, 1)); console.log(Object.entries(out).map(([k, v]) => k + ' ' + v.glb).join('\n'));
