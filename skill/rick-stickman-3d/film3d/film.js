// The film renderer. Each picture is n quick drawings added up: every drawing moves the eye on the lens disc, the sun inside its disc and the frame by part of a pixel,
// so blur, soft shadows and smooth edges are the real thing and not a filter. Bounced light comes from bake.py (_BAKE). Same time in, same picture out.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';

const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 540), H = +(Q.get('h') || 960), V = (a) => new THREE.Vector3(...a), M = await (await fetch('/data/manifest.json')).json();
const R = new THREE.WebGLRenderer({preserveDrawingBuffer: true, antialias: false, stencil: true}); R.setSize(W, H); R.toneMapping = THREE.NoToneMapping; R.outputColorSpace = THREE.LinearSRGBColorSpace; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false; document.body.append(R.domElement);
const gl = R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.GPU = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?';
const target = (w, h, depth, type = THREE.HalfFloatType) => new THREE.WebGLRenderTarget(w, h, {type, depthBuffer: depth, stencilBuffer: depth, generateMipmaps: false}), one = target(W, H, true), sum = target(W, H, false, THREE.FloatType), g1 = target(W >> 2, H >> 2, false), g2 = target(W >> 2, H >> 2, false), g3 = target(W >> 4, H >> 4, false), g4 = target(W >> 4, H >> 4, false), g5 = target(W >> 6, H >> 6, false), g6 = target(W >> 6, H >> 6, false);
// world ink: a second, plain drawing of the set alone gives each sample its depth and normals; edges are inked while the sample is added up, so depth of field blurs the line with the thing
const nrt = target(W, H, true), normals = new THREE.MeshNormalMaterial({side: THREE.DoubleSide});
nrt.depthTexture = new THREE.DepthTexture(W, H); one.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedInt248Type); one.depthTexture.format = THREE.DepthStencilFormat;
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }, ease = (x, curve) => curve === 'ramp' ? x ** 3 : .7 * x + .3 * x * x * (3 - 2 * x);   // the camera is already moving when the shot opens and still moving when it ends: a stop at every cut reads as stutter. ramp: slow into the hit

// ---- surfaces
const air = {uAir: {value: 0}, uAirCol: {value: new THREE.Color()}, uBeam: {value: new THREE.Color()}, uSunM: {value: new THREE.Matrix4()}, uK: {value: 0}, uProbe: {value: 1}, uSunK: {value: 1}, uLook: {value: 1}};
const AIR = {pars: 'varying vec3 vW; uniform float uAir, uK; uniform vec3 uAirCol, uBeam; uniform mat4 uSunM;\nfloat hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }\n',
  // one random point along the view ray per drawing: does the sun reach it? n drawings make the beam
  main: `{ vec3 r = vW - cameraPosition; float L = length(r), f = 1. - exp(-L * uAir); float beam = 1.;
    #if NUM_DIR_LIGHT_SHADOWS > 0
      vec3 p = cameraPosition + r * fract(hash2(gl_FragCoord.xy) + uK); vec4 c = uSunM * vec4(p, 1.); beam = getShadow(directionalShadowMap[0], vec2(2048.), 1., 0., 1., c);
    #endif
    gl_FragColor.rgb = mix(gl_FragColor.rgb, uAirCol, f) + uBeam * beam * f; }`};
const WEAR = `float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); vec4 a = vec4(0., 1., 0., 1.); #define Z(q) rand(q.xy + q.z * 37.)
  return mix(mix(mix(Z(i), Z((i + a.yxx)), f.x), mix(Z((i + a.xyx)), Z((i + a.yyx)), f.x), f.y), mix(mix(Z((i + a.xxy)), Z((i + a.yxy)), f.x), mix(Z((i + a.xyy)), Z((i + a.yyy)), f.x), f.y), f.z); }`.replace(' #define', '\n#define');
function surface(m, lm) {
  const leaf = /leaf|leaves|foliage|frond/i.test(m.name), glass = m.transparent && !m.map; if (glass) Object.assign(m, {depthWrite: false, roughness: Math.min(m.roughness, .06), blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor});
  m.side = THREE.DoubleSide; for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) m[k].anisotropy = 8; const cloth = /fabric|carpet|hessian|curtain|velvet/i.test(m.name); if (m.normalMap) m.normalScale.setScalar(cloth ? .7 : 1.3); if (cloth) { m.roughness = 1; m.roughnessMap = null; }   // wool does not glint
  if (lm) m.defines = {...m.defines, LIGHTMAPPED: ''};
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, air, lm ? {uLm: {value: lm}} : {});
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 bake; varying vec3 vBake, vW, vO;\n#ifdef LIGHTMAPPED\nattribute vec2 lmUv; varying vec2 vLm;\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\nvBake = bake; vO = position;\n#ifdef LIGHTMAPPED\nvLm = lmUv;\n#endif').replace('#include <morphtarget_vertex>', '#include <morphtarget_vertex>\nvW = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + AIR.pars + 'varying vec3 vBake, vO; uniform float uProbe, uLook;\n#ifdef LIGHTMAPPED\nvarying vec2 vLm; uniform sampler2D uLm;\n#endif\n' + WEAR)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (leaf ? `#if NUM_DIR_LIGHTS > 0
        { diffuseColor.rgb *= .72 + .7 * n3(vO * 1.7) + .25 * (n3(vO * 9.) - .5); float b = dot(normal, directionalLights[0].direction); if (b < 0.) { normal = normalize(normal - 2. * b * directionalLights[0].direction); diffuseColor.rgb *= vec3(1.05, .95, .45) * .8; } }   // light comes through a leaf, yellower
      #endif` : ''))
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${glass ? '' : `{ float a = n3(vO * 5.3), b = n3(vO * 23.), c = n3(vO * vec3(210., 210., 14.)); roughnessFactor = clamp(roughnessFactor + ${m.metalness > .5 ? '.07' : '.22'} * (a * .6 + b * .4 - .5) + ${(m.metalness > .5 ? .16 : .05).toFixed(2)} * (c - .5), .05, 1.); ${m.map ? '' : 'diffuseColor.rgb *= 1. + .16 * (a - .5) + .09 * (b - .5);'} diffuseColor.rgb *= 1. - .42 * uLook * smoothstep(.5, .02, vW.y) * smoothstep(.35, .75, n3(vO * 8.)); }`}`)
      .replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>')
      .replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '') + `
        #ifdef LIGHTMAPPED
        vec3 baked = texture2D(uLm, vLm).rgb * PI;   // Cycles keeps light as irradiance / pi
        #else
        vec3 baked = vBake;
        #endif
        irradiance += baked; ${m.metalness > .5 && !/pane|curtain|lobby/.test(m.name) ? 'radiance = mix(vec3(dot(radiance, vec3(.2126, .7152, .0722))), radiance, .45);' : ''} radiance *= clamp(dot(baked, vec3(.333)) / uProbe, .05, 1.4);`)   // a corner no light reaches must not mirror the bright room
      .replace('#include <opaque_fragment>', (glass ? `vec3 sp = reflectedLight.directSpecular + reflectedLight.indirectSpecular; float body = diffuseColor.a * (.28 + .22 * uLook * smoothstep(.55, .85, n3(vO * 31.))), fr = .04 + .96 * pow(1. - abs(dot(normal, normalize(vViewPosition))), 5.), cover = clamp(body + fr, 0., 1.);
        gl_FragColor = vec4(reflectedLight.indirectDiffuse * body + reflectedLight.directDiffuse * body + sp, cover);` : '#include <opaque_fragment>') + '\n' + (glass ? '' : AIR.main + '\n#if NUM_CLIPPING_PLANES > 0\nif (!gl_FrontFacing) gl_FragColor.rgb = vec3(.05, .028, .02);\n#endif')); };
  return m;
}
const FORM = {head: 1, hat: 1, limb: 1, hand: 1, fingers: 1, foot2: 1, body: 1, sec: 1};   // how much of the light's shaping a drawn part takes: heads are balls, not paper discs
const cards = [], SPEC = {head: 0, hat: 0, limb: .22, hand: .2, fingers: .2, foot2: .3, body: .05, sec: .04}, FAR = {hat: .055, head: .06, body: .035, limb: .022, hand: .022, fingers: .018, sec: .014, acc2: .01, foot2: .012};
// People: the skill's drawn art with the form relief.py read out of it. Lit by the shot's own key light and the light where they stand. Alpha 0 tells the grade to leave their colours alone
const lamp = {uL: {value: new THREE.Vector3(0, 1, 0)}, uWarm: {value: new THREE.Color(1, 1, 1)}};
const PLANE = `vec3 ax = dFdx(vP), ay = dFdy(vP); vec2 ux = dFdx(vMapUv), uy = dFdy(vMapUv); float det = ux.x * uy.y - ux.y * uy.x; vec3 T = normalize((ax * uy.y - ay * ux.y) * sign(det)), B = normalize((ay * ux.x - ax * uy.x) * sign(det)), N0 = normalize(cross(ax, ay)); if (dot(N0, cameraPosition - vP) < 0.) N0 = -N0;`;
function card(p, mesh) {
  const b = mesh.geometry.getAttribute('_bake'), E = b ? [b.getX(0), b.getY(0), b.getZ(0)] : [3, 3, 3], kind = p.name.split('_').length > 2 ? p.name.split('_')[1] : 'body', x = mesh.userData, id = (x.who ?? 0) % 255 + 1, m = new THREE.MeshBasicMaterial({map: p.map, alphaTest: .5, side: THREE.DoubleSide, stencilWrite: true, stencilRef: id, stencilZPass: THREE.ReplaceStencilOp});
  const u = {uE: {value: V(E)}, uVis: {value: 0}, uRel: {value: p.normalMap}, uSpec: {value: SPEC[kind] ?? 0}, uCloth: {value: kind === 'body' || kind === 'sec' ? 1 : kind === 'hat' ? .5 : 0}, uForm: {value: p.normalMap ? FORM[kind] ?? 0 : 0}, uKey: lamp.uL, uWarm: lamp.uWarm}; for (const t of [p.map, p.normalMap]) if (t) t.anisotropy = 8; if (p.normalMap) p.normalMap.colorSpace = THREE.NoColorSpace;
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = (modelMatrix * vec4(position, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vP; uniform vec3 uE, uKey, uWarm; uniform sampler2D uRel; uniform float uSpec, uCloth, uForm, uVis;
      float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(rand(i), rand(i + vec2(1., 0.)), f.x), mix(rand(i + vec2(0., 1.)), rand(i + 1.), f.x), f.y); }`).replace('#include <opaque_fragment>', `
      vec3 c = outgoingLight;
      if (uForm > 0.) { ${PLANE} vec4 r = texture2D(uRel, vMapUv); vec2 q = r.rg * 2. - 1.; float nz = sqrt(max(.02, 1. - dot(q, q)));
        vec2 m = vec2(dot(vP, T), dot(vP, B)); float w = fwidth(m.x) + fwidth(m.y);   // metres on the cloth
        if (uCloth > 0.) { float weave = sin(m.x * 1500.) * sin(m.y * 1500.), twill = sin((m.x + m.y) * 620.), k = uCloth; q += k * .10 * vec2(vn(m * 260.) - .5, vn(m * 260. + 9.) - .5) * smoothstep(.006, .0015, w); c *= 1. + k * (.07 * weave * smoothstep(.0022, .0006, w) + .06 * twill * smoothstep(.006, .0016, w) + .10 * (vn(m * 34.) - .5)); }
        vec3 n = normalize(T * q.x + B * q.y + N0 * nz), L = normalize(uKey + N0 * max(0., .42 - dot(uKey, N0))), E = normalize(cameraPosition - vP);
        L = normalize(L + B * .45 + T * (dot(L, T) < 0. ? -.8 : .8));   // the key sits up and to its own side of every figure, so there is always a lit side and a shadow side
        float s = .26 + .5 * uVis, flat0 = .22 + .78 * max(0., dot(N0, L)), lit = (.22 + .78 * max(0., dot(n, L))) / flat0, sky = (.86 + .26 * n.y) * r.a, k = (1. - s) * sky + s * lit * mix(1., r.a, .5);
        c *= 1.13 * k * mix(vec3(.93, .95, 1.05), mix(vec3(1.), uWarm, .35), clamp(k * 1.15 - .2, 0., 1.)); float shade = smoothstep(.10, -.30, dot(n, L) - dot(N0, L)) * r.a; c *= mix(vec3(1.), vec3(.64, .61, .77), shade); c += (uSpec * pow(max(0., dot(n, normalize(L + E))), 26.) * (.35 + uVis) + .20 * pow(1. - nz, 2.) * max(0., dot(n, L) + .2)) * mix(vec3(1.), c * 3. + .25, .5); }
      gl_FragColor = vec4(max(c, 0.) * uE, 0.);`); };
  if (p.normalMap && FAR[kind]) {   // its shadow on whatever part of the same person lies behind it
    const f = FAR[kind], sm = new THREE.MeshBasicMaterial({map: p.normalMap, side: THREE.DoubleSide, transparent: true, depthWrite: false, stencilWrite: true, stencilRef: id, stencilFunc: THREE.EqualStencilFunc, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor}), su = {uKey: lamp.uL, uVis: u.uVis, uFar: {value: f}};
    sm.onBeforeCompile = (s) => { Object.assign(s.uniforms, su); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 uKey; uniform float uFar;').replace('#include <project_vertex>', `vec4 wp = modelMatrix * vec4(transformed, 1.); vec3 n0 = normalize(mat3(modelMatrix) * normal); if (dot(n0, cameraPosition - wp.xyz) < 0.) n0 = -n0; vec3 l = uKey - n0 * dot(uKey, n0); l.y = max(l.y, .55); wp.xyz -= normalize(l) * uFar + n0 * .0008; vec4 mvPosition = viewMatrix * wp; gl_Position = projectionMatrix * mvPosition;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uVis;').replace('#include <opaque_fragment>', 'float k = smoothstep(.12, .8, texture2D(map, vMapUv).b) * (.34 + .24 * uVis); gl_FragColor = vec4(mix(vec3(1.), vec3(.30, .28, .40), k), 1.);'); };
    const q = new THREE.Mesh(mesh.geometry, sm); q.renderOrder = 5; mesh.add(q); }
  cards.push({mesh, u, sun: x.sun ?? 0, E: V(E), face: kind === 'head'}); return m;
}
const load = async (url, lm) => { const g = (await new GLTFLoader().loadAsync(url)).scene, made = new Map(); const L = []; g.traverse((o) => { if (o.isMesh) L.push(o); });
  for (const o of L) { const p = o.material, isCard = p.name.startsWith('card_'); if (isCard) o.material = card(p, o); else { o.geometry.setAttribute('bake', o.geometry.getAttribute('_bake')); if (lm && o.geometry.getAttribute('uv1')) o.geometry.setAttribute('lmUv', o.geometry.getAttribute('uv1')); const lit = lm && o.geometry.getAttribute('uv1') ? lm : null; const key = p.uuid + (lit ? 'L' : ''); if (!made.has(key)) made.set(key, surface(p.clone(), lit)); o.material = made.get(key); } o.castShadow = !p.transparent && !isCard; o.receiveShadow = !isCard; }
  return g; };
const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,.95)'); g.addColorStop(.35, 'rgba(0,0,0,.7)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const blob = () => { const b = new THREE.Mesh(new THREE.PlaneGeometry(1.3, .8), new THREE.MeshBasicMaterial({map: blobTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor})); b.rotation.x = -Math.PI / 2; return b; };
function feet(g, mv) {   // the dark patch where a body meets the floor. Somebody who moves takes it along (pose)
  const seen = []; g.blobs = {}; g.traverse((o) => { if (!o.isMesh || o.userData.feet === undefined) return; const id = /^KC_(.+)_s\d+$/.exec(o.userData.slot ?? '')?.[1]; if (mv?.feet[id]) { g.blobs[id] ??= {y: o.userData.feet, b: null}; return; } const c = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()); if (seen.some((s) => Math.hypot(s.x - c.x, s.z - c.z) < .5)) return; c.y = o.userData.feet; seen.push(c); });
  g.noink = [];
  for (const c of seen) { const b = blob(); b.position.copy(c); b.position.y += .03; g.add(b); g.noink.push(b); } for (const q of Object.values(g.blobs)) { q.b = blob(); g.add(q.b); g.noink.push(q.b); }
}
// ---- motion: where every part is t seconds into the shot. export_shots.py wrote the frames, between two frames a part goes straight; nothing here decides anything
async function track(g, s) {
  if (s.move) s.bin ??= new Float32Array(await (await fetch(`/data/${s.id}.move.bin`)).arrayBuffer()); const at = new Map(); g.traverse((o) => { const k = o.userData.slot ?? o.userData.mover; if (o.isMesh && k) { at.has(k) || at.set(k, []); at.get(k).push(o); o.geometry.computeBoundingSphere(); o.matrixAutoUpdate = false; } }); g.rows = (s.move?.names ?? []).map((n) => at.get(n) ?? []);
  g.see = []; g.morph = []; if (s.states) g.traverse((o) => { if (!o.isMesh) return; if (o.userData.see) g.see.push(o); if (o.morphTargetInfluences) g.morph.push(o); });
}
const pa = new THREE.Vector3(), pb = new THREE.Vector3(), ma = new THREE.Matrix4(), mb = new THREE.Matrix4(), put = (m, a, i) => m.set(a[i], a[i + 3], a[i + 6], a[i + 9], a[i + 1], a[i + 4], a[i + 7], a[i + 10], a[i + 2], a[i + 5], a[i + 8], a[i + 11], 0, 0, 0, 1);
// people are drawn cards: while the camera travels each keeps his front to it, turning about his own feet. A hand on a thing stays on it, so who touches turns a third as far
function face(s, t, eye) {
  const n = s.move?.frames; if (!n) return null; const i = Math.min(n - 1, Math.max(0, Math.round(t * 30))), m = Math.min(n - 1, Math.round(s.still * s.duration * 30)), T = {};
  for (const [id, F] of Object.entries(s.move.feet)) { const [x, , z] = F[i], [x0, , z0] = F[m], d = Math.atan2(Math.sin(Math.atan2(eye.x - x, eye.z - z) - Math.atan2(s.ref[0] - x0, s.ref[2] - z0)), Math.cos(Math.atan2(eye.x - x, eye.z - z) - Math.atan2(s.ref[0] - x0, s.ref[2] - z0))), a = THREE.MathUtils.clamp(d, -.7, .7) * (s.move.flat?.includes(id) ? 0 : s.move.touch?.includes(id) ? .35 : 1); T[id] = new THREE.Matrix4().makeTranslation(x, 0, z).multiply(new THREE.Matrix4().makeRotationY(a)).multiply(new THREE.Matrix4().makeTranslation(-x, 0, -z)); }
  return (s.move.who ?? []).map((id) => T[id]);
}
const easy = {in: (k) => k * k, out: (k) => 1 - (1 - k) ** 3, line: (k) => k};
function pose(g, s, t, eye) {
  const turn = s.ref && eye ? face(s, t, eye) : null;
  if (s.move) { const n = s.move.frames, x = THREE.MathUtils.clamp(t * 30, 0, n - 1), i = Math.min(n - 2, Math.floor(x)), k = x - i, a = s.bin;
    g.rows.forEach((L, r) => { const u = (r * n + i) * 12, v = u + 12, A = a[u] === a[u], B = a[v] === a[v], on = k < .5 ? A : B; for (const o of L) { o.visible = on; if (!on) continue; put(ma, a, A ? u : v); if (A && B) { put(mb, a, v); const c = o.geometry.boundingSphere.center; if (pa.copy(c).applyMatrix4(ma).distanceTo(pb.copy(c).applyMatrix4(mb)) < .45) for (let j = 0; j < 16; j++) ma.elements[j] += (mb.elements[j] - ma.elements[j]) * k; else if (k >= .5) ma.copy(mb); } o.matrix.copy(ma); if (turn?.[r]) o.matrix.premultiply(turn[r]); o.matrixWorldNeedsUpdate = true; } });
    for (const [id, q] of Object.entries(g.blobs ?? {})) { const F = s.move.feet[id], [x0, y0, z0, d0] = F[i], [x1, y1, z1, d1] = F[i + 1], m = Math.min(n - 1, Math.round(s.still * s.duration * 30)); q.b.position.set(x0 + (x1 - x0) * k, q.y + .03 + y0 + (y1 - y0) * k - F[m][1], z0 + (z1 - z0) * k); q.b.material.opacity = THREE.MathUtils.clamp(1 - (d0 + (d1 - d0) * k) * 3, .15, 1); } }
  if (s.states) { const R_ = s.states.rows, x = t / s.duration, w = R_.map(() => 0); w[0] = 1; let on = 0; for (let j = 1; j < R_.length; j++) { const [at, dur, e] = R_[j], q = THREE.MathUtils.clamp(dur ? (x - at) / dur : +(x >= at), 0, 1), k = (easy[e] ?? ((k) => k * k * (3 - 2 * k)))(q); for (let i = 0; i < j; i++) w[i] *= 1 - k; w[j] = k; if (x >= at) on = j; }
    for (const o of g.morph) o.morphTargetInfluences.splice(0, w.length, ...w); for (const o of g.see) o.visible = o.userData.see[on + 1]; }
}

// ---- place and shot
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(); let place = null, shot = null, set = null, props = null, sun = null, env = null; const pm = new THREE.PMREMGenerator(R);
async function goPlace(id) {
  if (place === id) return; place = id; const P = M.places[id]; for (const o of [set, sun, sun?.target]) if (o) S.remove(o);
  const sky = await new HDRLoader().loadAsync(`/data/sky_${id}.hdr`); sky.mapping = THREE.EquirectangularReflectionMapping; S.background = sky; S.backgroundIntensity = 1.2; let lm = null; if (P.lightmap && !window.NOLM) { lm = await new HDRLoader().loadAsync(`/data/set_${id}.lm.hdr`); lm.flipY = false; lm.colorSpace = THREE.LinearSRGBColorSpace; lm.minFilter = lm.magFilter = THREE.LinearFilter; lm.needsUpdate = true; }
  set = await load(`/data/set_${id}.lit.glb`, lm); S.add(set);
  const top = (k) => P.lamps.filter((x) => x.type === k).sort((a, b) => b.intensity - a.intensity)[0], l = top('SUN') ?? (P.interior ? top('AREA') : null); sun = null;   // the same key light bake.py left out
  if (l) { sun = l.type === 'SUN' ? new THREE.DirectionalLight(new THREE.Color(...l.color), l.intensity) : new THREE.SpotLight(new THREE.Color(...l.color), l.intensity, 0, 1.15, 1, 2); sun.lamp = l; sun.dir = V(l.dir); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; if (l.type !== 'SUN') { sun.shadow.camera.near = .2; sun.shadow.camera.far = 60; } S.add(sun, sun.target); }
}
async function goShot(id) {
  if (shot?.id === id) return; const s = M.shots.find((x) => x.id === id); await goPlace(s.place); shot = s; if (props) S.remove(props); cards.length = 0; const src = M.shots.find((x) => x.id === (s.glb ?? id)) ?? s; src.still ??= .5; props = await load(`/data/${s.glb ?? id}.lit.glb`); if (s.people === false) { cards.forEach((c) => c.mesh.removeFromParent()); cards.length = 0; } else feet(props, src.move); await track(props, src); stageFx(s); pose(props, src, src.still * src.duration); props.src = src; S.add(props); const P = M.places[s.place];
  // what shiny things mirror: the real room, seen from between the eye and the subject
  S.environment = null; air.uAir.value = 0; const cube = new THREE.WebGLCubeRenderTarget(128, {type: THREE.HalfFloatType}), cc = new THREE.CubeCamera(.1, 400, cube), eye = V(s.a.eye), aim = V(s.a.aim).sub(eye).setLength(s.focus); cc.position.copy(eye).addScaledVector(aim, .6); props.visible = false; if (sun) { aimSun(eye.clone().add(aim), s.focus, 0, 1); R.shadowMap.needsUpdate = true; } cc.update(R, S); props.visible = true; env?.dispose(); env = pm.fromCubemap(cube.texture); S.environment = env.texture;
  const px = new Uint16Array(128 * 128 * 4), mean = new THREE.Color(0, 0, 0); let n = 0; for (let f = 0; f < 6; f++) { R.readRenderTargetPixels(cube, 0, 0, 128, 128, px, f); for (let i = 0; i < px.length; i += 28) { mean.r += Math.min(8, THREE.DataUtils.fromHalfFloat(px[i])); mean.g += Math.min(8, THREE.DataUtils.fromHalfFloat(px[i + 1])); mean.b += Math.min(8, THREE.DataUtils.fromHalfFloat(px[i + 2])); n++; } } mean.multiplyScalar(1 / n); air.uProbe.value = Math.PI * (mean.r + mean.g + mean.b) / 3; cube.dispose();
  air.uAirCol.value.copy(mean); air.air = (P.air ?? (P.interior ? .0025 : .0012)) * (s.haze ?? 1); air.uBeam.value.set(...(sun ? [sun.color.r, sun.color.g, sun.color.b] : [0, 0, 0])).multiplyScalar(sun?.isDirectionalLight ? sun.intensity * (P.beam ?? .1) : 0);
  S.updateMatrixWorld(true); meter(s);
}
function meter(s) {   // the camera's light meter: a dark place (deep forest, cellar) is exposed until its middle tone can be read; one reading per shot, so it never flickers
  const w = 45, h = 80, rt = new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType}), px = new Uint16Array(w * h * 4), l = [], L = lens(s, 0, 0, 1); if (sun) { aimSun(L.eye.clone().lerp(L.aim, Math.min(1, L.F / L.eye.distanceTo(L.aim)) * .8), L.F, 0, 1); R.shadowMap.needsUpdate = true; sun.shadow.updateMatrices(sun); air.uSunM.value = sun.shadow.matrix; }
  R.setRenderTarget(rt); R.setClearColor(0, 1); R.clear(); R.render(S, cam); R.readRenderTargetPixels(rt, 0, 0, w, h, px); R.setRenderTarget(null); rt.dispose(); for (let i = 0; i < px.length; i += 4) l.push(THREE.DataUtils.fromHalfFloat(px[i]) * .2126 + THREE.DataUtils.fromHalfFloat(px[i + 1]) * .7152 + THREE.DataUtils.fromHalfFloat(px[i + 2]) * .0722); l.sort((a, b) => a - b);
  s.mid = l[l.length >> 1] * M.places[s.place].exposure * 1.6 * (s.key ?? 1); s.lift = ['night', 'dramatic_interior', 'candle'].includes(M.places[s.place].theme) ? THREE.MathUtils.clamp((METER * (M.places[s.place].theme === 'night' ? .6 : .38) / Math.max(1e-4, s.mid)) ** .7, 1, 2.4) : THREE.MathUtils.clamp((METER / Math.max(1e-4, s.mid)) ** .7, 1, 2.4);
}
const METER = .1;
function aimSun(at, reach, k, n) {   // the map covers what this lens can see and no more
  if (sun.isSpotLight) { const w = sun.lamp.size; sun.position.set(...sun.lamp.pos).add(new THREE.Vector3(halton(k + 1, 2) - .5, halton(k + 1, 3) - .5, halton(k + 1, 5) - .5).multiplyScalar(w * .8)); sun.target.position.copy(sun.position).add(sun.dir); sun.updateMatrixWorld(); sun.target.updateMatrixWorld(); return; }
  const r = THREE.MathUtils.clamp(reach * 2.2, 5, 26), d = sun.dir.clone(), a = new THREE.Vector3(0, 1, 0).cross(d).normalize(), b = d.clone().cross(a), q = Math.sqrt((k + .5) / n) * .0079, f = k * 2.39996; d.addScaledVector(a, Math.cos(f) * q).addScaledVector(b, Math.sin(f) * q).normalize();
  sun.target.position.copy(at); sun.position.copy(at).addScaledVector(d, -60); Object.assign(sun.shadow.camera, {left: -r, right: r, top: r, bottom: -r, near: 1, far: 120}); sun.shadow.camera.updateProjectionMatrix(); sun.updateMatrixWorld(); sun.target.updateMatrixWorld();
}

// ---- effects: small drawn things in the space of the set. Each is a function of its own second and number, so the quick drawings that make one picture agree
const inkTex = (draw, k = 128) => { const c = document.createElement('canvas'); c.width = c.height = k; const x = c.getContext('2d'); x.translate(k / 2, k / 2); x.scale(k / 128, k / 128); draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const path = (x, P) => { x.beginPath(); P.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.closePath(); }, FXT = {
  puff: inkTex((x) => { for (const [a, b, r] of [[0, 0, 40], [-22, 10, 26], [22, 8, 28], [-8, -20, 26], [12, -16, 24]]) { const g = x.createRadialGradient(a, b, 1, a, b, r); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(.6, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(-64, -64, 128, 128); } }),
  star: inkTex((x) => { const P = []; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? 9 : 58; P.push([Math.sin(a) * r, Math.cos(a) * r]); } path(x, P); x.shadowColor = '#fff'; x.shadowBlur = 10; x.fillStyle = '#fff'; x.fill(); }),
  drop: inkTex((x) => { x.beginPath(); x.moveTo(0, -50); x.bezierCurveTo(10, -20, 34, 0, 34, 22); x.arc(0, 22, 34, 0, Math.PI); x.bezierCurveTo(-34, 0, -10, -20, 0, -50); x.fillStyle = '#8fd0f5'; x.fill(); x.lineWidth = 9; x.strokeStyle = '#17212b'; x.stroke(); x.beginPath(); x.arc(-12, 24, 8, 0, 7); x.fillStyle = '#fff'; x.fill(); }),
  chip: inkTex((x) => { path(x, [[-40, -18], [22, -34], [46, -4], [20, 28], [-34, 22]]); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 9; x.strokeStyle = '#1c140e'; x.stroke(); }),
  streak: inkTex((x) => { const g = x.createLinearGradient(0, -60, 0, 60); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.75, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.beginPath(); x.ellipse(0, 0, 7, 60, 0, 0, 7); x.fill(); }),
  line: inkTex((x) => { path(x, [[-6, 50], [6, 50], [2, -54], [-2, -54]]); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 5; x.strokeStyle = '#1a1a1a'; x.stroke(); }),
  ray: inkTex((x) => { for (let i = -20; i <= 20; i++) { const g = x.createLinearGradient(0, -62, 0, 62), k = Math.min(1, 2.2 * (1 - Math.abs(i) / 20)); g.addColorStop(0, `rgba(255,255,255,${k})`); g.addColorStop(.5, `rgba(255,255,255,${k * .6})`); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(i * .42 - .25, -62, .5, 124); } }),
  halo: inkTex((x) => { x.strokeStyle = '#2a1a20'; x.lineWidth = 17; x.beginPath(); x.arc(0, 0, 50, 0, 6.3); x.stroke(); x.strokeStyle = '#fff'; x.lineWidth = 9; x.stroke(); }, 256),
  clear: inkTex((x) => { const g = x.createRadialGradient(0, 0, 20, 0, 0, 62); g.addColorStop(0, 'rgba(255,255,255,.55)'); g.addColorStop(.85, 'rgba(255,255,255,.6)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, 62, 0, 6.3); x.fill(); }, 256),
  web: inkTex((x) => { x.strokeStyle = '#fff'; x.lineWidth = 2.2; const A = [0, .5, 1.05, 1.6].map((a) => a - .2), at = (a, r) => [-58 + Math.cos(a) * r, -58 + Math.sin(a) * r]; for (const a of A) { x.beginPath(); x.moveTo(-58, -58); x.lineTo(...at(a, 150)); x.stroke(); } for (const r of [34, 62, 92, 124]) for (let i = 0; i + 1 < A.length; i++) { x.beginPath(); x.moveTo(...at(A[i], r)); x.quadraticCurveTo(...at((A[i] + A[i + 1]) / 2, r * .86), ...at(A[i + 1], r)); x.stroke(); } }, 256),
  loop: inkTex((x) => { x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 7; x.beginPath(); x.ellipse(0, 0, 52, 20, 0, 0, 6.3); x.stroke(); }),
  germ: inkTex((x) => { const line = (a, w = 6) => { x.lineWidth = w; x.beginPath(); a.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.stroke(); }; x.fillStyle = 'rgba(60,35,20,.38)'; x.beginPath(); x.ellipse(0, 55, 34, 8, 0, 0, 6.3); x.fill(); x.strokeStyle = '#241726'; x.lineCap = x.lineJoin = 'round';
    line([[-12, 24], [-19, 42], [-24, 54], [-34, 55]]); line([[12, 24], [20, 40], [22, 54], [32, 55]]); line([[-30, 2], [-48, 10], [-54, -4]]); line([[30, 2], [50, -8], [52, -24]]);
    x.fillStyle = '#fff'; x.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * 6.283, r = 30 + (i % 2 ? 10 : -1); x.lineTo(Math.cos(a) * r, -6 + Math.sin(a) * r); } x.closePath(); x.fill(); x.stroke();
    for (const s of [-1, 1]) { x.fillStyle = '#fff'; x.beginPath(); x.arc(s * 11, -10, 9, 0, 6.3); x.fill(); x.lineWidth = 3.5; x.stroke(); x.fillStyle = '#241726'; x.beginPath(); x.arc(s * 9, -8, 4, 0, 6.3); x.fill(); line([[s * 21, -26], [s * 3, -19]], 5); } x.lineWidth = 5; x.beginPath(); x.arc(0, 14, 9, 3.5, 5.9); x.stroke(); }),
  wave: inkTex((x) => { x.strokeStyle = '#fff'; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); for (let i = 0; i <= 20; i++) x.lineTo(14 * Math.sin(i / 20 * 9.4), 50 - i * 5); x.stroke(); }),
  dot: inkTex((x) => { const g = x.createRadialGradient(0, 0, 2, 0, 0, 60); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.4, 'rgba(255,255,255,.7)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(-64, -64, 128, 128); }, 64)};
const rnd = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7 + 1.3) * 43758.5453; return x - Math.floor(x); }, fxG = new THREE.Group(); S.add(fxG);
// kind: [texture, how many, seconds, colour, glows, (i, u 0..1, second, power, q) => [x, y, z, size, turn, see]]     metres round the place of the effect
const FX = {
  dust: ['puff', 16, 1.5, [.80, .73, .62], 0, (i, u, t, p, q) => { const a = q(1) * 6.28, r = (.12 + .75 * q(2)) * p * (1 - Math.exp(-4 * u)); return [Math.cos(a) * r, (.05 + .5 * q(3) * p) * (1 - Math.exp(-3 * u)), Math.sin(a) * r * .6, (.16 + .5 * u) * p * (.6 + .7 * q(4)), q(5) * 6 + u, .62 * (1 - u) ** 1.4]; }],
  steam: ['puff', 12, 1e9, [.93, .94, .96], 0, (i, u, t, p, q) => { const v = (t * .42 + q(1)) % 1; return [(q(2) - .5) * .12 + Math.sin(t * 1.3 + i) * .05 * v, v * .8 * p, (q(3) - .5) * .1, (.08 + .3 * v) * p, q(4) * 6 + t * .3, .42 * Math.sin(Math.PI * v)]; }],
  debris: ['chip', 14, 1.1, [.62, .42, .24], 0, (i, u, t, p, q) => { const a = q(1) * 6.28, v = (1 + 2.2 * q(2)) * p, y = (1.6 + 2.4 * q(3)) * p * t - 4.9 * t * t; return [Math.cos(a) * v * t, Math.max(-.02, y), Math.sin(a) * v * t * .6, .05 + .08 * q(4), q(5) * 6 + t * 9 * (q(6) - .5), u < .8 ? 1 : 5 * (1 - u)]; }],
  sparks: ['streak', 22, .55, [3.2, 1.9, .7], 1, (i, u, t, p, q) => { const a = q(1) * 6.28, v = (1.2 + 3 * q(2)) * p, vy = (1 + 2.6 * q(3)) * p, x = Math.cos(a) * v; return [x * t, vy * t - 4.9 * t * t, Math.sin(a) * v * t * .5, .14 * (1 - .5 * u), Math.atan2(-x, vy - 9.8 * t), 1 - u * u]; }],
  glint: ['star', 1, .7, [2.2, 2.1, 1.8], 1, (i, u, t, p) => [0, 0, 0, .34 * p * Math.sin(Math.PI * Math.min(1, u * 1.05)) ** .7, u * .9, 1]],
  sweat: ['drop', 3, .95, [1, 1, 1], 0, (i, u, t, p, q) => { const s = i - 1 || .35; return [s * (.27 + .3 * u), .22 + .5 * u - .9 * u * u + .06 * i, .05, .085 * Math.min(1, u * 8), -s * .7, u < .75 ? 1 : 4 * (1 - u)]; }],
  shock: ['line', 9, .5, [.03, .02, .02], 0, (i, u, t, p) => { const a = (i - 4) * .33, r = .5 + .2 * (1 - Math.exp(-7 * u)); return [Math.sin(a) * r * p, Math.cos(a) * r * p, .03, .27 * p * (1 - .4 * u), -a, u < .6 ? 1 : 2.5 * (1 - u)]; }],
  drip: ['drop', 1, 1e9, [.75, .86, .95], 0, (i, u, t, p, q) => { const c = (t % 1.1) / 1.1; return [0, c < .2 ? 0 : -p * Math.min(1, ((c - .2) / .22) ** 2), 0, .014 + .012 * Math.min(1, c / .2), 0, c < .42 ? .95 : 0]; }],   // swells at the spout, falls p metres
  ring: ['loop', 1, 1e9, [.9, .95, 1.0], 0, (i, u, t, p) => { const c = (t % 1.1) / 1.1 - .42; return [0, -p, 0, .02 + .2 * Math.max(0, c), 0, c < 0 || c > .3 ? 0 : .8 * (1 - c / .3)]; }],
  wall: ['halo', 1, 1e9, [1.4, 1.4, 1.3], 0, (i, u, t, p) => [0, 0, 0, p * (1 + .035 * Math.sin(t * 6)), 0, .92 * Math.min(1, t * 6)]],   // the ring round a germ, or round a clear patch
  web: ['web', 1, 1e9, [1.25, 1.25, 1.3], 0, (i, u, t, p) => [0, 0, 0, p, 0, .9]],   // a cobweb: nobody has been here for years
  clear: ['clear', 1, 1e9, [1.0, .9, .62], 0, (i, u, t, p) => [0, 0, 0, p, 0, Math.min(1, t * 3)]],   // the bare patch round a mould: soft and pale, not a painted target
  shards: ['chip', 18, 1e9, [.55, .85, 1.5], 0, (i, u, t, p, q) => { const a = i / 18 * 6.28 + q(1), r = p * (.22 + .2 * q(2)) * (1 - Math.exp(-7 * t)); return [Math.cos(a) * r, Math.abs(Math.sin(a)) * r * .8 - p * .08, 0, p * (.07 + .06 * q(3)), a + 1.57 + q(4), 1]; }],   // what is left of something that burst: flies apart and stays
  burst: ['chip', 26, .9, [.45, .85, .3], 0, (i, u, t, p, q) => { const a = q(1) * 6.28, v = (.25 + .55 * q(2)) * p; return [Math.cos(a) * v * (1 - Math.exp(-5 * u)), Math.sin(a) * v * (1 - Math.exp(-5 * u)) - .25 * u * u, 0, (.05 + .08 * q(3)) * p, a + u * 6 * (q(4) - .5), 1 - u * u]; }],
  hero: ['germ', 1, 1e9, [.45, .85, .3], 0, (i, u, t, p) => [0, p * .5, 0, p * (1 + .04 * Math.sin(t * 7)), .07 * Math.sin(t * 5), 1, .95]],   // one germ exactly here
  germs: ['germ', 9, 1e9, [.45, .85, .3], 0, (i, u, t, p, q) => { const s = Math.floor(t * 12) / 12, a = q(1) * 6.28 + s * (q(2) - .5) * 1.2, r = p * (.2 + .9 * q(3)), h = Math.abs(Math.sin(s * 7 + i * 2)), k = p * (.42 + .16 * q(4)); return [Math.cos(a) * r, k * .42 + k * .18 * h, Math.sin(a) * r * .6, k, .1 * Math.sin(s * 9 + i), 1, .9 + .2 * h]; }],   // the seventh number: how tall for its width
  germs2: ['germ', 4, 1e9, [.72, .45, .85], 0, (i, u, t, p, q) => { const s = Math.floor(t * 12) / 12, a = q(5) * 6.28 - s * (q(6) - .5) * 1.2, r = p * (.3 + .8 * q(7)), h = Math.abs(Math.sin(s * 8 + i)), k = p * (.46 + .14 * q(8)); return [Math.cos(a) * r, k * .42 + k * .2 * h, Math.sin(a) * r * .6, k, .1 * Math.sin(s * 10 + i), 1, .9 + .2 * h]; }],
  rise: ['dot', 34, 1e9, [1.6, 1.1, .4], 1, (i, u, t, p, q) => { const c = (t * (.18 + .12 * q(1)) + q(2)) % 1; return [(q(3) - .5) * p * (1 + c), c * p * 2.6, (q(4) - .5) * p, .014 + .022 * q(5), 0, .95 * Math.sin(Math.PI * c)]; }],   // warm light climbing off a thing
  stink: ['wave', 5, 1e9, [.5, .72, .2], 0, (i, u, t, p, q) => { const c = (t * .7 + q(1)) % 1; return [(q(2) - .5) * 2 * p + .012 * Math.sin(t * 7 + i), .03 + c * p * 2.2, (q(3) - .5) * p, p * (.6 + .5 * c), 0, .9 * Math.sin(Math.PI * c)]; }],
  splash: ['drop', 12, .55, [.8, .9, 1.0], 0, (i, u, t, p, q) => { const a = q(1) * 6.28, v = (.25 + .5 * q(2)) * p, y = (1.0 + .9 * q(3)) * p; return [Math.cos(a) * v * t, y * t - 4.9 * t * t, Math.sin(a) * v * t, .03 * p, Math.PI, 1 - u * u]; }],
  arc: ['dot', 14, 1e9, [1.6, 1.6, 1.6], 0, (i, u, t, p, q, f) => { const k = (t - i * .016) / f.lasts; if (k < 0 || k > 1 || t > f.lasts + .1) return [0, 0, 0, 0, 0, 0]; return [(f.b[0] - f.a[0]) * k, (f.b[1] - f.a[1]) * k + f.h * 4 * k * (1 - k), (f.b[2] - f.a[2]) * k, .13 * (1 - i / 15), 0, i < 2 ? 0 : .85 * (1 - i / 14)]; }],   // the white streak behind a thrown thing: the eye finds it
  motes: ['dot', 70, 1e9, [1.0, .93, .78], 0, (i, u, t, p, q) => [(q(1) - .5) * 5 + .15 * Math.sin(t * .5 + i), (q(2) - .5) * 4 + .1 * Math.sin(t * .4 + 2 * i), (q(3) - .5) * 7, i < 6 ? .07 + .05 * q(4) : .008 + .016 * q(4), 0, (i < 6 ? .16 : .55) * (.55 + .45 * Math.sin(t * .9 + i))]],
  beam: ['ray', 3, 1e9, [1.0, .9, .7], 1, (i, u, t, p, q) => [-.34 + .24 * i + .05 * q(1), .22 + .05 * q(2), 0, 1.15 + .3 * q(4), -.5 - .04 * i, (.34 + .16 * q(5)) * (1 + .12 * Math.sin(t * .6 + 2 * i)) * p]],   // in heights of the picture, from its middle: a beam reads the same near and far
  snow: ['dot', 130, 1e9, [1.1, 1.12, 1.2], 0, (i, u, t, p, q) => [(q(1) - .5) * 7 + .25 * Math.sin(t * .8 + i), 2.6 - (q(2) * 5.2 + t * (.5 + .4 * q(5))) % 5.2, (q(3) - .5) * 9, .025 + .035 * q(4), 0, .85]]};
// Which lens and film effects a shot gets. 1 on, 0 off; a film says look={...} on a shot, render.mjs --look overrules both
function look(s) {
  const P = M.places[s.place], close = s.a.lens >= 45;
  return {ink: 0, weather: 1, glass: 1, bloom: 1, halation: 1, flare: 1, radial: close ? 0 : 1, dust: P.interior ? 1 : 0, grade: 1, grain: 1, ...(s.look ?? {}), ...(window.LOOK ?? {})};
}
function stageFx(s) {
  const L = look(s), own = (s.fx ?? []).some((f) => f.kind === 'motes'), air_ = L.dust && !own ? [{kind: 'motes', t: 0, pos: [(s.a.eye[0] + s.a.aim[0]) / 2, (s.a.eye[1] + s.a.aim[1]) / 2, (s.a.eye[2] + s.a.aim[2]) / 2], n: 34}] : [];
  fxG.clear(); fxG.list = [...(s.fx ?? []), ...air_].filter((f) => L.dust || f.kind !== 'motes').filter((f) => FX[f.kind]).map((f, j) => { const [tex, n, , col, glow] = FX[f.kind], A = [];
    for (let i = 0; i < (f.n ?? n); i++) { const m = new THREE.SpriteMaterial({map: FXT[tex], transparent: true, depthWrite: tex === 'germ', alphaTest: tex === 'germ' ? .4 : 0, depthTest: f.kind !== 'beam' && f.kind !== 'glint', blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: glow ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor}), o = new THREE.Sprite(m); o.renderOrder = 8; fxG.add(o); A.push(o); }
    return {f, A, col: f.col ?? col, seed: j * 17 + s.start}; });
}
function effects(s, t, e) {
  const dark = M.places[s.place].theme === 'night' ? .4 : 1;
  for (const {f, A, col, seed} of fxG.list ?? []) { const [, , life, , glow, go] = FX[f.kind], d = t - f.t, u = d / life; A.forEach((o, i) => { o.visible = d >= 0 && u < 1 && !(f.until && t >= f.until); if (!o.visible) return; let [x, y, z, k, r, a, tall] = go(i, u, d, f.power ?? 1, (c) => rnd(i + seed, c), f); o.visible = a > .003; o.position.set(f.pos[0], f.pos[1], f.pos[2]); if (f.kind === 'shock' || f.kind === 'sweat' || f.kind === 'glint') { const c = cam.matrixWorld.elements; o.position.x += c[0] * x + c[8] * .12; o.position.z += c[2] * x + c[10] * .12; o.position.y += y; if (f.kind === 'glint') k = Math.min(k, .2 * (f.power ?? 1) * 2 * o.position.distanceTo(cam.position) * Math.tan(cam.fov * Math.PI / 360)); } else if (f.kind === 'beam') { const c = cam.matrixWorld.elements, D = 2, h = 2 * D * Math.tan(cam.fov * Math.PI / 360); o.position.set(c[12] - c[8] * D + (c[0] * x + c[4] * y) * h, c[13] - c[9] * D + (c[1] * x + c[5] * y) * h, c[14] - c[10] * D + (c[2] * x + c[6] * y) * h); o.scale.setScalar(k * h); } else { o.position.x += x; o.position.y += y; o.position.z += z; } f.kind !== 'beam' && o.scale.setScalar(k); if (tall) o.scale.y *= tall; o.material.rotation = r; o.material.opacity = Math.min(1, a); o.material.color.setRGB(...col).multiplyScalar((glow ? 1 : dark * .8) / e); }); }
}

// ---- lens and film
const vs = 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0., 1.); }', quad = (fragmentShader, u, o = {}) => { const m = new THREE.ShaderMaterial({uniforms: Object.fromEntries(Object.entries(u).map(([k, x]) => [k, {value: x}])), vertexShader: vs, fragmentShader: 'varying vec2 v;\n' + fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, ...o}), q = new FullScreenQuad(m); q.u = m.uniforms; return q; };
const add = quad(`uniform sampler2D t, zc, zw, nw; uniform float w, ink, near, far, px; uniform vec2 texel;
  float vz(sampler2D s, vec2 u) { return near * far / (far - texture2D(s, u).r * (far - near)); }
  void main() { vec4 c = texture2D(t, v); if (!(c.r >= 0. && c.g >= 0. && c.b >= 0. && c.a >= 0. && c.r + c.g + c.b < 1e5)) c = vec4(.3, .3, .3, 1.);
    if (ink > 0. && c.a > .999) { float z = vz(zw, v); if (vz(zc, v) > z - .02) {   // nothing drawn stands in front here
      float r = px * mix(1., .65, clamp((z - 6.) / 60., 0., 1.)), e = 0.; vec3 n0 = texture2D(nw, v).xyz * 2. - 1.;
      for (int i = 0; i < 4; i++) { vec2 d = (i == 0 ? vec2(1., 0.) : i == 1 ? vec2(0., 1.) : i == 2 ? vec2(.71, .71) : vec2(.71, -.71)) * texel;
        float s = (1. / vz(zw, v + d * r) + 1. / vz(zw, v - d * r) - 2. / z) * z;   // zero on any flat surface however steep
        e = max(e, smoothstep(.02, .05, -s));   // the near side of a step: an outline
        for (float q = -1.; q < 2.; q += 2.) { vec2 u = v + d * r * .7 * q; if (-s > .0004 && abs(vz(zw, u) - z) < .1 * z) e = max(e, .75 * (1. - smoothstep(.42, .64, dot(n0, texture2D(nw, u).xyz * 2. - 1.)))); } }   // a corner that points out; room corners stay clean
      c.rgb = mix(c.rgb, vec3(.0015), e * .92 * ink); } }
    gl_FragColor = vec4(min(c.rgb, vec3(24.)), c.a) * w; }`, {t: null, zc: null, zw: null, nw: null, w: 1, ink: 1, near: .08, far: 600, px: 1.5 * H / 960, texel: new THREE.Vector2(1 / W, 1 / H)}, {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor});
function worldPass() {   // the set and its things only: no drawn people, effects or floor shadows
  const hide = [fxG, ...cards.map((c) => c.mesh), ...(props.noink ?? [])].filter((o) => o.visible); hide.forEach((o) => { o.visible = false; });
  const bg = S.background; S.background = null; S.overrideMaterial = normals; R.shadowMap.needsUpdate = false; R.setRenderTarget(nrt); R.setClearColor(0x8080ff, 1); R.clear(); R.render(S, cam); R.setClearColor(0, 1); S.overrideMaterial = null; S.background = bg; hide.forEach((o) => { o.visible = true; });
}
const blur = quad('uniform sampler2D t; uniform vec2 d; uniform float cut, e; void main() { vec3 s = vec3(0.); float n = 0.; for (int i = -6; i <= 6; i++) { float w = exp(-float(i * i) / 14.); vec3 c = texture2D(t, v + d * float(i)).rgb; if (cut > 0.) c = max(c * e - cut, 0.); s += c * w; n += w; } gl_FragColor = vec4(s / n, 1.); }', {t: null, d: new THREE.Vector2(), cut: 0, e: 1});
const grade = quad(`#define saturate2(a) clamp(a, 0., 1.)
  uniform sampler2D t, b1, b2, b3; uniform float e, sat, con, seed, wash, bloom, halo, flare, radial, split, grain, tm; uniform vec3 tint; uniform vec2 sunP;
  // AgX as three ships it (Rec.2020 inside, as Blender does), with Blender's stronger contrast look added where the curve is applied
  const mat3 toW = mat3(.6274, .0691, .0164, .3293, .9195, .0880, .0433, .0113, .8956), toS = mat3(1.6605, -.1246, -.0182, -.5876, 1.1329, -.1006, -.0728, -.0083, 1.1187);
  const mat3 I = mat3(.856627153315983, .137318972929847, .11189821299995, .0951212405381588, .761241990602591, .0767994186031903, .0482516061458583, .101439036467562, .811302368396859), O = mat3(1.1271005818144368, -.1413297634984383, -.14132976349843826, -.11060664309660323, 1.157823702216272, -.11060664309660294, -.016493938717834573, -.016493938717834257, 1.2519364065950405);
  vec3 agx(vec3 c) { c *= tint; c = I * (toW * max(c, 0.)); c = clamp((log2(max(c, 1e-10)) + 12.47393) / 16.5, 0., 1.); vec3 a = c * c, b = a * a; c = 15.5 * b * a - 40.14 * b * c + 31.96 * b - 6.868 * a * c + .4298 * a + .1191 * c - .00232;
    float l = dot(c, vec3(.2126, .7152, .0722)); c = l + sat * mix(.7, 1., smoothstep(.05, .4, l)) * (pow(max(c, 0.), vec3(con)) - l); c = toS * pow(max(O * c, 0.), vec3(2.2)); l = max(dot(c, vec3(.2126, .7152, .0722)), 0.); float lo = min(c.r, min(c.g, c.b)), keep = .1 * l; if (lo < keep) c = l + (c - l) * (l - keep) / max(l - lo, 1e-6);   // a colour the screen cannot show loses purity, not a channel: dark red stays cloth, never glows
    return pow(clamp(c, 0., 1.), vec3(1. / 2.2)); }
  vec3 neutral(vec3 c) { c *= tint; float x = min(c.r, min(c.g, c.b)), off = x < .08 ? x - 6.25 * x * x : .04; c -= off; float pk = max(c.r, max(c.g, c.b));
    if (pk >= .76) { float np = 1. - .0576 / (pk - .52); c *= np / pk; c = mix(c, vec3(np), 1. - 1. / (.15 * (pk - np) + 1.)); }
    float l = dot(c, vec3(.2126, .7152, .0722)); c = max(l + sat / 1.5 * (c - l), 0.); return mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
  vec3 tone(vec3 c) { return tm > .5 ? neutral(c * .6) : agx(c); }
  float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  void main() { vec2 c = v - .5; vec4 a = texture2D(t, v);
    // 14 soft edges: blurred along the way to the middle, never a drawn person
    float rr = radial * smoothstep(.4, .75, length(c * vec2(1., .9))); if (rr > 0. && a.a > .999) { vec3 s = a.rgb; float m_ = 1.; for (int i = 1; i <= 7; i++) { vec4 q = texture2D(t, v - c * float(i) * .0026 * rr); if (q.a > .999) { s += q.rgb; m_ += 1.; } } a.rgb = s / m_; }
    vec3 wide = texture2D(b2, v).rgb, glow = texture2D(b1, v).rgb * .1 + wide * .08 + texture2D(b3, v).rgb * .06 * bloom;
    glow += wide * vec3(1., .28, .08) * .07 * halo;   // 12 the red-orange edge film gives a bright thing
    if (flare > 0.) { vec2 d = v - sunP; float g = exp(-abs(d.y) * 260.) * exp(-abs(d.x) * 2.6) * .5; for (int i = 1; i <= 4; i++) { float r = length((v - (sunP + (vec2(.5) - sunP) * (.45 * float(i)))) * vec2(1., 1.78)); g += .06 / float(i) * smoothstep(.035 + .012 * float(i), .02, r); } glow += g * flare * vec3(1., .8, .55) / max(e, .2) * .6; }  // 13
    vec3 x = a.rgb * e + glow, scene = tone(x), y = a.rgb * e; vec3 art = mix(y * 12.92, 1.055 * pow(max(y, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, y));
    float m = 1. - a.a; vec3 o = m > .999 ? art : tone((a.rgb * e) / max(a.a, .35) * min(1., a.a / .35) + glow) * (1. - m) + art * step(.001, m) * m; if (m > .001 && m <= .999) o = mix(scene, art, m);
    o = mix(vec3(dot(o, vec3(.2126, .7152, .0722))), o, wash); o *= 1. - .34 * smoothstep(.25, .85, length(c * vec2(.8, 1.))) ; float lum = dot(o, vec3(.2126, .7152, .0722)); o += split * step(.999, a.a) * (vec3(.022, .006, -.016) * smoothstep(.5, .95, lum) + vec3(-.012, .001, .018) * (1. - smoothstep(0., .4, lum)));   // 16 warm light, cool shade
    o += (h(gl_FragCoord.xy + 17.3 * seed * grain) - .5) * mix(.004, .017, grain);   // 17 grain under 1 %, new on every frame
    gl_FragColor = vec4(o, 1.); }`, {tm: 0, t: sum.texture, b1: g1.texture, b2: g3.texture, b3: g5.texture, bloom: 1, halo: 1, flare: 0, radial: 0, split: 1, grain: 1, sunP: new THREE.Vector2(), e: 1, wash: 1, sat: 1.2, con: 1.25, seed: 0, tint: new THREE.Vector3(1, 1, 1)});
const run = (q, to) => { R.setRenderTarget(to); q.render(R); };

function lens(s, p, k, n, t = 0) {
  const C = s.cam, x_ = C && THREE.MathUtils.clamp(t * 30, 0, C.length - 1.001), i_ = C && Math.floor(x_), at = (j) => C[i_][j] + (C[i_ + 1][j] - C[i_][j]) * (x_ - i_);   // s.cam: studio/camera_path.py wrote one row a frame
  const eye = C ? new THREE.Vector3(at(0), at(1), at(2)) : V(s.a.eye).lerp(V(s.b.eye), p), aim = C ? new THREE.Vector3(at(3), at(4), at(5)) : V(s.a.aim).lerp(V(s.b.aim), p), f = C ? at(6) : s.a.lens + (s.b.lens - s.a.lens) * p; cam.position.copy(eye); cam.up.set(0, 1, 0); cam.fov = 2 * Math.atan(12.45 / f) * 180 / Math.PI; cam.aspect = W / H; cam.near = .08; cam.far = 600; cam.lookAt(aim); cam.rotateZ((s.a.roll + (s.b.roll - s.a.roll) * p) * Math.PI / 180); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  { const d = eye.distanceTo(aim);   // no hand-held drift: the camera moves only the way its beat says
    if (s.shake != null) { const u = (t - s.shake * s.duration) * 30; if (u >= 0 && u < 7) { const h = .012 * d * Math.exp(-u / 30 * 9) * (Math.floor(u) % 2 ? 1 : -1); eye.y += h; aim.y += h * .6; } }   // a slam: seven frames that change sides and die away
    cam.position.copy(eye); cam.lookAt(aim); cam.updateMatrixWorld(); }
  const F = C ? at(7) : s.focus * eye.distanceTo(aim) / V(s.a.eye).distanceTo(V(s.a.aim)), vh = F * 24.9 / f, dofPx = M.places[s.place].dof ?? 24 * THREE.MathUtils.clamp((2.9 - vh) / 1.3, 0, 1),   // width of the blur of the far background, pixels on a 1080 frame: none on a wide, creamy on a close one
    wide = dofPx / 2 / 540 * F / cam.projectionMatrix.elements[0], ap = M.places[s.place].dof != null ? wide : Math.min(f / 1000 / s.fstop / 2 * 1.6, wide), r =   // a miniature world asks for its own blur, past what the lens would give
     Math.sqrt((k + .5) / n) * ap, a = k * 2.39996, x = Math.cos(a) * r, y = Math.sin(a) * r, e = cam.projectionMatrix.elements;
  cam.position.addScaledVector(new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), x).addScaledVector(new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1), y); cam.updateMatrixWorld(); e[8] += -e[0] * x / F + 2 * (halton(k + 1, 2) - .5) / W; e[9] += -e[5] * y / F + 2 * (halton(k + 1, 3) - .5) / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); return {eye, aim, F};
}
// where the drawn people are in the picture, white on black, the set still covering them: what another renderer's room needs to take them in
function matte(s, t) {
  const L = lens({...s, fstop: 1e3}, ease(Math.min(1, Math.max(0, t / s.duration)), s.curve), 0, 1, t); if (props.src === s) pose(props, s, t, L.eye); effects(s, t, 1);
  const story = new Set((fxG.list ?? []).filter((q) => ['germs', 'germs2', 'hero', 'stink', 'shock'].includes(q.f.kind)).flatMap((q) => q.A));   // drawn story things another renderer does not have
  const paint = (m) => { m.onBeforeCompile = (q) => { q.fragmentShader = q.fragmentShader.replace('#include <opaque_fragment>', 'gl_FragColor = vec4(1.);'); }; m.alphaTest = .4; m.needsUpdate = true; return m; };
  const black = new THREE.MeshBasicMaterial({side: THREE.DoubleSide}); black.color.set(0); const own = new Set(cards.map((c) => c.mesh)), undo = [], white = (map) => { const m = new THREE.MeshBasicMaterial({map, alphaTest: .5, side: THREE.DoubleSide}); m.onBeforeCompile = (q) => { q.fragmentShader = q.fragmentShader.replace('#include <opaque_fragment>', 'gl_FragColor = vec4(1.);'); }; return m; };
  S.traverse((o) => { if (!(o.isMesh || o.isSprite) || !o.visible) return; const was = o.material, m = own.has(o) ? white(was.map) : story.has(o) ? paint(was.clone()) : o.isSprite || was.transparent || own.has(o.parent) ? null : black; undo.push([o, was]); if (m) o.material = m; else o.visible = false; });
  const bg = S.background; S.background = null; R.setRenderTarget(null); R.setClearColor(0, 1); R.clear(); R.render(S, cam); S.background = bg; for (const [o, m] of undo) { o.material = m; o.visible = true; }
}
window.shoot = async (id, t, n, fps = 30) => {   // t: seconds inside the shot
  await goShot(id); if (window.MATTE) return matte(shot, t);
  const s = shot, P = M.places[s.place], night = s.dark != null && t / s.duration >= s.dark, e = P.exposure * 1.6 * (s.key ?? 1) * s.lift * (night ? s.dim ?? .42 : 1); R.clippingPlanes = s.clip ? [new THREE.Plane(V(s.clip.slice(0, 3)), s.clip[3])] : []; air.uAir.value = air.air; air.uLook.value = look(s).weather; R.setRenderTarget(sum); R.setClearColor(0, 0); R.clear(); R.setClearColor(0, 1); const T0 = performance.now();
  if (sun) { lamp.uL.value.copy(sun.dir).negate().normalize(); lamp.uWarm.value.copy(sun.color); }
  for (const c of cards) { c.u.uVis.value = Math.min(1, sun?.isSpotLight ? c.sun * sun.intensity / Math.PI : c.sun);   // drawn people keep readable faces: light moves them between .78 and 1 and lends a third of its colour
    const E = c.E.clone().multiplyScalar(1 / Math.PI); if (sun) E.add(new THREE.Vector3(sun.color.r, sun.color.g, sun.color.b).multiplyScalar(sun.intensity * .5 / Math.PI * c.sun)); const l = Math.max(1e-4, E.x * .2126 + E.y * .7152 + E.z * .0722); c.u.uE.value.copy(E).multiplyScalar(1 / l).lerp(new THREE.Vector3(1, 1, 1), P.tall && c.face ? .70 : .62).multiplyScalar(THREE.MathUtils.clamp(.6 + .5 * l * e, P.tall && c.face ? .88 : .76, P.tall && c.face ? 1.06 : 1) / e); }   // faces stay readable and still belong to the room's light
  // a half-open shutter for the camera and effects: each sample is its own instant, and a fast camera gets more of them so a whip smears. Drawn people stay on their frame: between two poses they would double
  const at_ = (x) => { const C = s.cam, r = C?.[Math.min(C.length - 1, Math.max(0, Math.round(x * 30)))]; return r ? new THREE.Vector3(r[3] - r[0], r[4] - r[1], r[5] - r[2]).normalize() : null; }, a0 = at_(t - 1 / fps), a1 = at_(t + 1 / fps); if (a0 && a0.angleTo(a1) > .03) n *= 3;
  for (let k = 0; k < n; k++) { const tk = t + (halton(k + 1, 5) - .5) * .5 / fps, L = lens(s, ease(Math.min(1, Math.max(0, tk / s.duration)), s.curve), k, n, tk); if (props.src === s) pose(props, s, t, L.eye); effects(s, tk, e); air.uK.value = (k * .61803398875) % 1;
    if (sun) { aimSun(L.eye.clone().lerp(L.aim, Math.min(1, L.F / L.eye.distanceTo(L.aim)) * .8), L.F, k, n); R.shadowMap.needsUpdate = true; }
    if (sun) { sun.shadow.updateMatrices(sun); air.uSunM.value = sun.shadow.matrix; } R.setRenderTarget(one); R.render(S, cam); const ink = look(s).ink; if (ink) worldPass(); Object.assign(add.u.t, {value: one.texture}); add.u.zc.value = one.depthTexture; add.u.zw.value = nrt.depthTexture; add.u.nw.value = nrt.texture; add.u.ink.value = ink; add.u.near.value = cam.near; add.u.far.value = cam.far; add.u.w.value = 1 / n; R.autoClear = false; run(add, sum); R.autoClear = true; }
  const step = (q, from, to, dx, dy, cut) => { q.u.t.value = from.texture; q.u.d.value.set(dx, dy); q.u.cut.value = cut; q.u.e.value = e; run(q, to); }; step(blur, sum, g2, 1.5 / g1.width, 0, 1.1); step(blur, g2, g1, 0, 1.5 / g1.height, 0); step(blur, g1, g4, 1.2 / g3.width, 0, 0); step(blur, g4, g3, 0, 1.2 / g3.height, 0); step(blur, g3, g6, 1.2 / g5.width, 0, 0); step(blur, g6, g5, 0, 1.2 / g5.height, 0);
  const K = look(s), U = grade.u; U.bloom.value = K.bloom; U.halo.value = K.halation; U.radial.value = K.radial; U.split.value = K.grade; U.grain.value = K.grain; U.flare.value = 0;
  if (K.flare && sun && !sun.isSpotLight) { const q = cam.position.clone().addScaledVector(sun.dir, -500).project(cam); if (q.z < 1 && Math.abs(q.x) < 1.4 && Math.abs(q.y) < 1.3) { U.sunP.value.set(q.x / 2 + .5, q.y / 2 + .5); U.flare.value = K.flare; } }
  grade.u.tm.value = +((s.tone ?? P.tone) === 'neutral'); grade.u.e.value = e; grade.u.sat.value = 1.5 * (P.sat ?? 1); grade.u.wash.value = s.sat ?? 1; grade.u.con.value = 1.42; grade.u.tint.value.set(...(P.tint ?? [1, 1, 1]).map((x, i) => x ** 3 * (night ? [.5, .68, 1.25][i] : 1))); grade.u.seed.value = Math.round((s.start + t) * fps) % 97; run(grade, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return {ms: Math.round(performance.now() - T0), gain: +e.toFixed(3), mid: +s.mid.toFixed(3), probe: +air.uProbe.value.toFixed(2)};
};
window.MANIFEST = M; window.READY = true;
