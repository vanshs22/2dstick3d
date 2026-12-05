// Builds the named cast; writes assets/char3d/cast.json {name:{glb(url),spec}}. node char3d/cast.mjs
import fs from 'fs'; import { buildCharacter, bonesYUp } from './gen.mjs';
export const CAST = {
  milo: { name: 'milo', shirt: '#d8452f', hair: { style: 'short', color: '#3a2a20' }, hat: { style: 'beanie', color: '#2a6ab0', color2: '#f0e0b0' } },
  zara: { name: 'zara', h: 1.5, shirt: '#f0b82a', coat: true, coatLen: 0.55, pants: '#3a3a52', hair: { style: 'bun', color: '#3a2218' }, skin: '#c68a5e', headSq: 0.95 },
  baker: { name: 'baker', h: 1.78, headR: 0.22, chestR: 0.19, hipR: 0.18, waist: 0.16, shirt: '#d9d0bd', pants: '#3a3a42', skin: '#e8b896', hat: { style: 'chef', color: '#fbf7ee' }, hair: { style: 'short', color: '#4a3020' } },
  tiny: { name: 'tiny', h: 1.2, headR: 0.21, headTall: 1.0, shirt: '#4aa86a', pants: '#6a4a8a', skin: '#8a5a3a', hair: { style: 'bun', color: '#1a1210' }, skirt: true },
};
const out = {}; for (const [k, s] of Object.entries(CAST)) { const r = buildCharacter(s); out[k] = { glb: '/assets/char3d/' + r.glb.split('/').pop(), spec: r.spec, bones: bonesYUp(r.spec) }; }
fs.writeFileSync(new URL('../assets/char3d/cast.json', import.meta.url), JSON.stringify(out, null, 1)); console.log(Object.entries(out).map(([k, v]) => k + ' ' + v.glb).join('\n'));
