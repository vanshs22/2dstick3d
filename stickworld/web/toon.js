// Reference look for rigged characters: toon-ramp cloth + black inverted-hull ink outline (skinned, so it follows the animation) + inked face parts.
import * as THREE from 'three';
const ramp = (() => { const t = new THREE.DataTexture(new Uint8Array([70, 70, 70, 255, 140, 140, 140, 255, 205, 205, 205, 255, 255, 255, 255, 255]), 4, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const inkMat = (w) => { const m = new THREE.MeshBasicMaterial({ color: 0x0c0a0a, side: THREE.BackSide }); m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = vec3(position) + normalize(normal) * ${w.toFixed(5)};`); }; return m; };
export function toon(ch, { ink = 0.013, hand = '#1a1716' } = {}) {
  const add = [];
  ch.skinned.forEach(m => { const o = m.material, col = o.color.clone(); if (/^hand_/.test(m.name)) col.set(hand);
    const t = new THREE.MeshToonMaterial({ color: col, gradientMap: ramp }); t.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <dithering_fragment>', 'gl_FragColor.rgb *= 0.82 + 0.18 * smoothstep(0.0, 1.0, vNormal.y * 0.5 + 0.5);\n#include <dithering_fragment>'); };   // cloth: slight top-lit gradient on top of the toon ramp
    m.material = t; m.castShadow = true; m.receiveShadow = true;
    const h = new THREE.SkinnedMesh(m.geometry, inkMat(/^(shoe_|hand_)/.test(m.name) ? ink * 0.8 : ink)); h.bind(m.skeleton, m.bindMatrix); h.frustumCulled = false; h.castShadow = false; h.name = 'ink_' + m.name; add.push([m.parent, h]); });
  add.forEach(([p, h]) => p.add(h)); ch.inked = true;
  if (ch.face) { const f = ch.face; for (const g of f.eyes) { const hull = new THREE.Mesh(new THREE.SphereGeometry(f.R * 0.2, 16, 12), new THREE.MeshBasicMaterial({ color: 0x0c0a0a, side: THREE.BackSide })); hull.scale.setScalar(1.2); g.userData.white.add(hull); } }   // ring around the eye white (hidden together with it in dot style)
}
