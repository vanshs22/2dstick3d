// TOONWORLD: restyle a built 3D set to the reference look (flat saturated colour per object, 3-step toon ramp, constant-width dark ink outline).
// Photo textures -> their average colour, then saturation/value boost. Call AFTER the set is built: toonWorld(ctx, { sat, val, ink, tint }).
import * as THREE from 'three';
const ramp = (() => { const t = new THREE.DataTexture(new Uint8Array([150, 150, 150, 255, 205, 205, 205, 255, 255, 255, 255, 255]), 3, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const cv = document.createElement('canvas'); cv.width = cv.height = 1; const g = cv.getContext('2d', { willReadFrequently: true });
function avg(tex) { try { const im = tex.image; if (!im) return null; g.clearRect(0, 0, 1, 1); g.drawImage(im, 0, 0, 1, 1); const d = g.getImageData(0, 0, 1, 1).data; return new THREE.Color().setRGB(d[0] / 255, d[1] / 255, d[2] / 255, THREE.SRGBColorSpace); } catch (e) { return null; } }
const hullMat = (w, col) => { const m = new THREE.MeshBasicMaterial({ color: col, side: THREE.BackSide, toneMapped: false });
  m.onBeforeCompile = (sh) => { sh.uniforms.w = { value: w }; sh.vertexShader = 'uniform float w;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n float dd = -(modelViewMatrix * vec4(transformed, 1.0)).z; transformed += normalize(normal) * w * max(dd, 0.5);'); }; return m; };
export function toonWorld(ctx, { sat = 1.5, val = 1.08, ink = 0.0035, inkCol = 0x14100e, hull = true, skip = (m) => false } = {}) {
  const hsl = {}, cache = new Map(), meshes = []; let n = 0;
  ctx.scene.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && !o.userData.card && !o.userData.ink && o.material && !o.material.isShaderMaterial && !o.material.isMeshBasicMaterial && !skip(o)) meshes.push(o); });
  for (const m of meshes) {
    const mat = Array.isArray(m.material) ? m.material[0] : m.material; let t = cache.get(mat);
    if (!t) { const c = mat.color ? mat.color.clone() : new THREE.Color(0.7, 0.7, 0.7), a = mat.map && avg(mat.map); if (a) c.multiply(a);
      c.getHSL(hsl); c.setHSL(hsl.h, Math.min(1, hsl.s * sat), Math.min(0.92, hsl.l * val));
      t = new THREE.MeshToonMaterial({ color: c, gradientMap: ramp, transparent: mat.transparent, opacity: mat.opacity, side: mat.side, alphaTest: mat.alphaTest || 0 }); if (mat.emissive && mat.emissive.getHex()) { t.emissive = mat.emissive.clone(); t.emissiveIntensity = mat.emissiveIntensity; } cache.set(mat, t); }
    m.material = t; n++;
    if (hull && !(mat.transparent && mat.opacity < 0.9)) { const h = new THREE.Mesh(m.geometry, hullMat(ink, inkCol)); h.userData.ink = true; h.castShadow = false; h.receiveShadow = false; m.add(h); }
  }
  return n;
}
