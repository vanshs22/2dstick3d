// Office recreation using the Stick3D pack's own kit: lib.js (rounded boxes with tinted hull outlines, canvas textures, glow, shafts) + rig/char.js SVG characters on billboards + BokehPass.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { box, rcyl, place, ctex, brickTex, carpetTex, glow, shaft, plane, floor } from "./lib.js";
import { buildCharacter } from "./rig/char.js";
import { CHARS } from "./rig/defs3.js";
const W = 540, H = 960, K = 0.0023;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setSize(W, H); renderer.setPixelRatio(1); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15; document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color("#cfe0f4"); const camera = new THREE.PerspectiveCamera(60, W / H, 0.05, 200);
scene.add(new THREE.HemisphereLight(0xffffff, 0x7a90d0, 1.7)); const sun = new THREE.DirectionalLight(0xfff0d0, 2.0); sun.position.set(4, 9, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14 }); scene.add(sun);
// ---- world (metres)
const add = (o) => (scene.add(o), o);
add(floor(30, 30, carpetTex("#2347d8", "#1b39b8", "#17309a", 8, 8)));
const ceil = floor(30, 30, ctex(64, 64, (g) => { g.fillStyle = "#f4f6fa"; g.fillRect(0, 0, 64, 64); g.strokeStyle = "#d0d6e2"; g.strokeRect(0, 0, 64, 64); }, 12, 12), 3.1); ceil.rotation.x = Math.PI / 2; ceil.material.side = THREE.DoubleSide; ceil.receiveShadow = false; add(ceil);
const wallG = add(plane(30, 3.1, brickTex("#5fc79a", "#52b98c", "#2f8f64", 6, 1))); wallG.position.set(-9, 1.55, 0); wallG.rotation.y = Math.PI / 2;
const winW = add(plane(30, 3.1, ctex(256, 64, (g, w, h) => { g.fillStyle = "#e8eef8"; g.fillRect(0, 0, w, h); for (let i = 0; i < 12; i++) { g.fillStyle = "#4a7ad0"; g.fillRect(i * 21 + 3, 8, 17, 36); } }, 3, 1))); winW.position.set(0, 1.55, -10);
const back = add(plane(30, 3.1, ctex(8, 8, (g) => { g.fillStyle = "#eef2f8"; g.fillRect(0, 0, 8, 8); }))); back.position.set(0, 1.55, 10); back.rotation.y = Math.PI;
const clock = add(rcyl(0.3, 0.3, 0.05, "#f4f0e8")); clock.rotation.z = Math.PI / 2; clock.position.set(-8.9, 2.3, 1.2);
for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { const x = -2 + c * 2.4, z = -2 + r * 3; place(add(box(1.8, 0.07, 0.9, "#e6eaf2")), x, 0.78, z); place(add(box(1.8, 0.74, 0.06, "#d83a2a")), x, 0.37, z + 0.42); place(add(box(0.5, 0.36, 0.05, "#26346a")), x, 1.0, z - 0.15); place(add(rcyl(0.22, 0.2, 0.5, "#555a68")), x, 0.25, z + 1.0); }
place(add(box(1.8, 0.07, 0.9, "#cfd6e4")), -7.4, 0.78, 2.4); place(add(box(1.8, 0.74, 0.06, "#aab4cc")), -7.4, 0.37, 2.82);
const lamp = add(glow("#ffd890", 1.6, 0.8)); lamp.position.set(5, 2.6, 6.2); const lp = new THREE.PointLight(0xffe0a0, 22, 14); lp.position.copy(lamp.position); scene.add(lp);
const sh = shaft("#ffe27a", 2.4, 5, 0.28); sh.position.set(-7.2, 2.2, 3.6); sh.rotation.z = -0.7; add(sh);
// ---- actors: SVG rig -> billboard
async function actor(P, mood, x, y, z, yaw, k = 1) {
  const Wd = P.headW, probe = buildCharacter({ ...P, mood }, "pr"), Bs = Math.max((-probe.top + 0.9 * Wd) * 1.22, 3.6 * Wd), yBot = 0.18 * Wd, px = 1024;
  const cv = document.createElement("canvas"); cv.width = cv.height = px; const cx = cv.getContext("2d"), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const r = buildCharacter({ ...P, mood, noShadow: true }, "a"); const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${px}" height="${px}" viewBox="${-Bs / 2} ${yBot - Bs} ${Bs} ${Bs}"><defs>${r.defs}</defs>${r.body}</svg>`;
  const img = new Image(); img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); await img.decode(); cx.drawImage(img, 0, 0, px, px); tex.needsUpdate = true;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(Bs * K * k, Bs * K * k), new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.02, fog: false })); m.position.y = (Bs / 2 - yBot) * K * k;
  const g = new THREE.Group(); g.add(m); g.position.set(x, y, z); g.rotation.y = yaw; scene.add(g); return g;
}
const [rashid, amara, sam] = CHARS;
const A = [await actor(sam, "smile", -7.4, 0.78, 2.4, 1.2), await actor(amara, "smile", -6.3, 0, 3.4, 0.6), await actor(rashid, "smile", 0.2, 0, 1.9, 0), await actor(amara, "smile", 1.0, 0, 1.9, 0), await actor(sam, "smile", 4.6, 0, 5.6, 0), await actor(rashid, "smile", -1.2, 0, 0.1, 0.3)];
// ---- post
const composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene, camera)); const bokeh = new BokehPass(scene, camera, { focus: 3, aperture: 0.00012, maxblur: 0.012 }); composer.addPass(bokeh); composer.addPass(new OutputPass());
const SH = [ { pos: [-3.4, 1.4, 6.5], look: [-7.0, 1.1, 2.6], fov: 55 }, { pos: [5.4, 1.4, 8], look: [0.5, 0.9, 0.5], fov: 68 }, { pos: [0.4, 1.1, 3.3], look: [0.4, 1.1, 1.9], fov: 46 }, { pos: [4.6, 1.3, 8.8], look: [4.6, 1.3, 5.6], fov: 44 }, { pos: [-3.5, 1.5, 6.0], look: [-1.2, 1.1, 0.6], fov: 60 } ];
const vis = [[0, 1], [5], [2, 3], [4], [0, 1, 5]];
window.__ready = true;
window.shot = async (i) => { const s = SH[i]; A.forEach((a, j) => (a.visible = vis[i].includes(j))); camera.position.set(...s.pos); camera.lookAt(...s.look); camera.fov = s.fov; camera.updateProjectionMatrix(); bokeh.uniforms.focus.value = Math.hypot(...s.pos.map((v, k) => v - s.look[k])); A.forEach((a) => a.lookAt && 0); A.forEach((a) => { if (a.visible) a.rotation.y = Math.atan2(camera.position.x - a.position.x, camera.position.z - a.position.z); }); composer.render(); };
