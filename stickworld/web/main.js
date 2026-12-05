// stickworld: our own renderer. Scene modules build the world; main does cards, ink, DOF, bloom, grade, captions.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import './clips.js';
import { drawStick, HAIR } from './char.js';
import { life as lifeAt, camAt, applyCam, camMoves, lintMoves } from './motion.js';
import { makeActivity } from './activity.js';
import { makeRig, lintShotRig, heightClass } from './cinema.js';
import { walker } from './walker.js';
import * as STAGING from './staging.js';
import { preset, chain } from './choreo.js';
import { directCrowd } from './crowd.js';
import { lightRig, shaft } from './lightrig.js';
let MUST_SEE = [];   // module-level state lives at the TOP: scenes run during import, before later declarations exist

const P = new URLSearchParams(location.search);
const W = +(P.get('w') || 1080), H = +(P.get('h') || 1920);   // native delivery size: never render small and upscale (blur)
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(P.get('exp') || 1.25);
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 2000);

// ---------- cards (2D stickmen in 3D) ----------
import { CW, CH, GROUND } from './char.js';
const CARD_H = 2.1; // metres for the 1000px design canvas (adult ~1.75 m tall)
function softTex(inner, outer) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, inner); gr.addColorStop(1, outer); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const shadowTex = softTex('rgba(10,5,15,.55)', 'rgba(10,5,15,0)');
const dustTex = softTex('rgba(150,120,90,.75)', 'rgba(150,120,90,0)');
const dummyN = (() => { const c = document.createElement('canvas'); c.width = c.height = 2; const g = c.getContext('2d'); g.fillStyle = '#8080ff'; g.fillRect(0, 0, 2, 2); const t = new THREE.CanvasTexture(c); return t; })();
export function card(spec, x, z, { y = 0, scale = 1 } = {}) {
  if (Array.isArray(spec.hair)) spec = Object.assign({}, spec, { hair: HAIR[spec.hair[0]](...spec.hair.slice(1)) }); // film JSON form // film JSON form
  const cv = drawStick(spec);
  if (cv.issues.length) console.error('CARD ISSUES', spec.action, cv.issues.join(', '));
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const glowTex = new THREE.CanvasTexture(cv.glow); glowTex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.5, roughness: 0.92, metalness: 0,
    emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: spec.selfLight ?? 0.34, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -60 });   // a flat card standing against a counter/wall must not be sliced by it
  // a card can NEVER bloom: its lit colour is clamped below the bloom threshold; only the glow map (lantern glass…) adds HDR light
  // 3D form for a flat drawing: the normal bulges toward the middle of the silhouette (gradient of a blurred alpha), so key/rim/fill lights wrap the body like a rounded costume
  mat.normalMap = dummyN; mat.normalScale.set(1, 1); const bulge = spec.bulge ?? 1.0;
  mat.onBeforeCompile = (sh) => { sh.uniforms.glowMap = { value: glowTex }; sh.uniforms.bulge = { value: bulge };
    sh.fragmentShader = 'uniform sampler2D glowMap; uniform float bulge;\n' + sh.fragmentShader.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;',
      `float hx = 0., hy = 0.; for (int i = 0; i < 8; i++) { float a = float(i) * 0.785398; vec2 d = vec2(cos(a), sin(a)); float s1 = texture2D(map, vMapUv + d * 0.022).a, s2 = texture2D(map, vMapUv + d * 0.05).a; hx += d.x * (s1 + s2); hy += d.y * (s1 + s2); }
       vec3 mapN = normalize(vec3(-hx * 0.55 * bulge, hy * 0.55 * bulge, 1.0));`).replace('#include <dithering_fragment>',
      'gl_FragColor.rgb = min(gl_FragColor.rgb, vec3(0.9)) + texture2D(glowMap, vMapUv).rgb * 1.6;\n#include <dithering_fragment>'); };
  const h = CARD_H * scale, w = h * CW / CH, m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  const g0 = (1 - GROUND / CH) * h;                       // canvas ground line sits on y
  m.position.set(x, y + h / 2 - g0, z); m.userData.card = true;
  m.castShadow = true; m.receiveShadow = spec.receive ?? true; m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
  m.userData.spec = spec; m.userData.vkey = `${spec.view || 'front'}${spec.face}`; m.userData.scale = scale;
  scene.add(m);
  // canvas px -> card-local metres (cards are children-friendly: attach lights/fx to the mesh so they turn with it)
  const local = (P) => new THREE.Vector3((P.x / CW - 0.5) * w, (0.5 - P.y / CH) * h, 0.02);
  m.userData.cv = cv;
  m.userData.anchor = (name, k = 0) => { const A = m.userData.cv.anchors; return local(Array.isArray(A[name]) ? A[name][k] : A[name]); };
  m.userData.redraw = (extra = {}) => { const c2 = drawStick(Object.assign({}, m.userData.spec, extra)); if (c2.issues.length) console.error('CARD ISSUES', m.userData.spec.action, c2.issues.join(', '));
    m.userData.cv = c2; mat.map.image = c2; mat.map.needsUpdate = true; m.userData.glowTex.image = c2.glow; m.userData.glowTex.needsUpdate = true; m.userData.placeLights(c2.anchors.glows); return c2; };
  // contact shadow under the feet (grounds the card in 3D)
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.55, w * 0.22), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
  sh.rotation.x = -Math.PI / 2; sh.position.set(x, y + 0.01, z); sh.userData.noInk = true; scene.add(sh); m.userData.shadow = sh;
  // fx requested by the action/emotion
  for (const fx of cv.anchors.fx || []) {
    if (fx === 'dust') for (let i = 0; i < 7; i++) { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, transparent: true, depthWrite: false }));
      const a = local(cv.anchors.hands[1]); p.position.set(a.x + (Math.random() - 0.5) * 0.5, -h / 2 + g0 + 0.08 + Math.random() * 0.25, (Math.random() - 0.5) * 0.3);
      p.scale.setScalar(0.25 + Math.random() * 0.35); m.add(p); }
  }
  // every glow point (light-emitting prop) is a real light that moves with the card's current view
  m.userData.glowTex = glowTex; m.userData.lights = []; m.userData.local = local;
  const placeLights = (pts) => { for (const L of m.userData.lights) m.remove(L); m.userData.lights = pts.map(P => { const L = new THREE.PointLight(0xffa850, 0.9 * scale, 3, 1.6); L.position.copy(local(P)).setZ(0.25); m.add(L); return L; }); };
  placeLights(cv.anchors.glows); m.userData.placeLights = placeLights;
  return m;
}

// ---------- normal/depth prepass for ink + DOF ----------
const nd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
nd.depthTexture = new THREE.DepthTexture(W, H); nd.depthTexture.type = THREE.FloatType;
const normMat = new THREE.MeshNormalMaterial();
const cardMats = new Map();
function cardMask(m) { // cards: depth only, flagged with normal=(0,0,0)
  if (!cardMats.has(m)) cardMats.set(m, new THREE.ShaderMaterial({ uniforms: { map: { value: m.material.map } },
    vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform sampler2D map; varying vec2 vUv; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.5,0.5,1.0,0.5);}', side: THREE.DoubleSide }));
  return cardMats.get(m);
}
function renderND() {
  const saved = [], bg = scene.background, fog = scene.fog; scene.background = null; scene.fog = null;
  scene.traverse(o => { if (!o.isMesh && !o.isPoints && !o.isSprite) return; saved.push([o, o.material, o.visible]);
    if (o.userData.card) o.material = cardMask(o); else if (o.userData.noInk || o.isPoints || o.isSprite) o.visible = false; else o.material = normMat; });
  renderer.setRenderTarget(nd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); renderer.setRenderTarget(null);
  for (const [o, m, v] of saved) { o.material = m; o.visible = v; } scene.background = bg; scene.fog = fog;
}
const LIN = `float lin(float d){ float z=d*2.-1.; return 2.*near*far/(far+near-z*(far-near)); }`;
const inkPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, tN: { value: nd.texture }, tD: { value: nd.depthTexture }, res: { value: new THREE.Vector2(W, H) },
    near: { value: 0.1 }, far: { value: 2000 }, width: { value: 1.6 }, color: { value: new THREE.Color(0x120c10) }, strength: { value: 0.85 }, fadeFar: { value: 120 } },
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse,tN,tD; uniform vec2 res; uniform float near,far,width,strength,fadeFar; uniform vec3 color; varying vec2 vUv; ${LIN}
  void main(){ vec4 c=texture2D(tDiffuse,vUv); vec2 px=width/res; float d0=lin(texture2D(tD,vUv).r); vec3 n0=texture2D(tN,vUv).rgb;
    float e=0.; bool card0=texture2D(tN,vUv).a>0.25 && texture2D(tN,vUv).a<0.75;
    for(int i=0;i<4;i++){ vec2 o=i==0?vec2(px.x,0):i==1?vec2(-px.x,0):i==2?vec2(0,px.y):vec2(0,-px.y);
      float d=lin(texture2D(tD,vUv+o).r); vec3 n=texture2D(tN,vUv+o).rgb; float an=texture2D(tN,vUv+o).a; bool cardN=an>0.25 && an<0.75;
      if(card0||cardN) continue;                       // cards carry their own ink
      if(d0 < d - max(0.04, d0*0.03)) e=1.;              // near side of a depth jump only
      if(length(n0-n)>0.55 && abs(d-d0)<d0*0.05) e=max(e,0.8); }
    e*=1.-smoothstep(fadeFar*0.4,fadeFar,d0)*0.85;
    gl_FragColor=vec4(mix(c.rgb,color,e*strength),c.a); }` });
const dofPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, tD: { value: nd.depthTexture }, res: { value: new THREE.Vector2(W, H) }, near: { value: 0.1 }, far: { value: 2000 },
    focus: { value: 5 }, range: { value: 1.5 }, maxR: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse,tD; uniform vec2 res; uniform float near,far,focus,range,maxR; varying vec2 vUv; ${LIN}
  float coc(vec2 uv){ float d=lin(texture2D(tD,uv).r); return clamp(abs(d-focus)/(range*max(d,focus)*0.35+range),0.,1.)*maxR; }
  void main(){ float c0=coc(vUv); vec3 acc=texture2D(tDiffuse,vUv).rgb; float wsum=1.;
    if(maxR>0.){ for(int i=0;i<64;i++){ float a=float(i)*2.39996; float r=sqrt(float(i)+.5)/8.*maxR;
      vec2 uv=vUv+vec2(cos(a),sin(a))*r/res; float cs=coc(uv); float w=step(r, max(cs, min(c0,cs)+0.5)); // no sharp-fg bleed
      acc+=texture2D(tDiffuse,uv).rgb*w; wsum+=w; } }
    gl_FragColor=vec4(acc/wsum,1.); }` });
const gradePass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, px: { value: new THREE.Vector2(1 / W, 1 / H) }, sharp: { value: 0.45 }, sat: { value: 1.1 }, con: { value: 1.0 }, lift: { value: new THREE.Vector3(0, 0, 0) }, gain: { value: new THREE.Vector3(1, 1, 1) }, vig: { value: 0.25 } },
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float sat,vig,sharp,con; uniform vec2 px; uniform vec3 lift,gain; varying vec2 vUv;
  void main(){ vec3 c=texture2D(tDiffuse,vUv).rgb; vec3 bl=(texture2D(tDiffuse,vUv+vec2(px.x,0.)).rgb+texture2D(tDiffuse,vUv-vec2(px.x,0.)).rgb+texture2D(tDiffuse,vUv+vec2(0.,px.y)).rgb+texture2D(tDiffuse,vUv-vec2(0.,px.y)).rgb)*.25; c=clamp(c+(c-bl)*sharp,0.,1.5); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,sat); c=c*gain+lift*(1.-c); c=clamp((c-.5)*con+.5,0.,1.5);
    float v=1.-vig*smoothstep(.45,.95,length((vUv-.5)*vec2(1.,1.4))); gl_FragColor=vec4(c*v,1.); }` });
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
// contact/corner darkness (the references' sets are full of soft occlusion where things meet)
const gtao = new GTAOPass(scene, camera, W, H); gtao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.2, thickness: 1.5, scale: 1.0, samples: 12 });
gtao.blendIntensity = 0.85; composer.addPass(gtao);
gtao.setGBuffer(nd.depthTexture, nd.texture);   // our prepass: cards are cut to their real outline, so AO darkens the world around the silhouette, never a rectangle
composer.addPass(inkPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.6, 0.5, 0.9); composer.addPass(bloom);
composer.addPass(new OutputPass());       // tone map + sRGB, then lens + grade in display space
// MOTION BLUR (camera): a fast push/whip without blur strobes. Blur along the screen motion of the focus point between this
// frame and the previous one, 180-degree shutter (half the frame-to-frame motion), only when the shift is > 0.4 % of the frame.
const blurPass = new ShaderPass({ uniforms: { tDiffuse: { value: null }, vel: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: 'uniform sampler2D tDiffuse; uniform vec2 vel; varying vec2 vUv; void main(){ if (length(vel) < 0.004) { gl_FragColor = texture2D(tDiffuse, vUv); return; } vec4 c = vec4(0.); for (int i = 0; i < 11; i++) { c += texture2D(tDiffuse, vUv + vel * (float(i) / 10. - 0.5)); } gl_FragColor = c / 11.; }' });
composer.addPass(dofPass); composer.addPass(blurPass); composer.addPass(gradePass);
window.__PASSES = { gtao, inkPass, bloom, dofPass, blurPass, gradePass };
if (P.get('fast')) { gtao.enabled = false; bloom.enabled = false; dofPass.enabled = false; blurPass.enabled = false; }   // ANIMATIC mode: timing and framing only, ~5-10x faster
let prevVP = null, prevFrame = -9;
function cameraBlur(f) { camera.updateMatrixWorld(); const dir = new THREE.Vector3(); camera.getWorldDirection(dir);
  const P = camera.position.clone().add(dir.multiplyScalar(Math.max(0.5, dofPass.uniforms.focus.value || 3))), VP = new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  if (prevVP && prevFrame === f - 1 && !(window.ctx && window.ctx.isCut)) { const a = P.clone().applyMatrix4(prevVP), b = P.clone().applyMatrix4(VP); blurPass.uniforms.vel.value.set((b.x - a.x) * 0.25, (b.y - a.y) * 0.25); } else blurPass.uniforms.vel.value.set(0, 0);
  prevVP = VP; prevFrame = f; }

// ---------- captions (word captions like the refs) ----------
function caption(text) {
  const el = document.getElementById('cap'); el.textContent = text || ''; el.style.display = text ? 'block' : 'none';
}

// stage(card, sx, headW): put a card on the ground so its head sits at screen x = sx (-1..1) with head width = headW
// (fraction of frame width). Feet stay on the ground; prints where the head ended up vertically so the camera can be tuned.
function stage(m, sx, headW) {
  camera.updateMatrixWorld(); camera.updateProjectionMatrix();
  const hl = m.userData.anchor('head'), hwM = m.geometry.parameters.width * (2 * 1.08 * 116 / CW); // head width in metres
  const hfov = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) * camera.aspect);
  const d = hwM / (2 * Math.tan(hfov / 2) * headW);
  for (let it = 0; it < 4; it++) {                      // aim the ray at head height, then drop the card to the ground
    const ray = new THREE.Vector3(sx, 0, 0.5).unproject(camera).sub(camera.position).normalize();
    const p = camera.position.clone().addScaledVector(ray, d);
    m.position.x = p.x; m.position.z = p.z;
  }
  const hw = m.localToWorld(hl.clone()).project(camera);
  console.error(`STAGE head at screen y=${(-hw.y * 0.5 + 0.5).toFixed(2)} (0 top..1 bottom), x=${(hw.x * 0.5 + 0.5).toFixed(2)}`);
  return m;
}
// placeCast(resolved): create the cards of a blocked shot. Facing and gaze are decided on SCREEN (camera space), so a
// character always turns toward the one it looks at, whichever side the camera is on.
function placeCast(res) {
  camera.updateMatrixWorld();
  const scr = (x, z, y = 1.5) => new THREE.Vector3(x, y, z).project(camera);
  const byName = Object.fromEntries(res.cards.map(c => [c.name, c])), out = {};
  for (const c of res.cards) {
    const me = scr(c.at[0], c.at[1]); let face = c.face, gz = null;
    const t = byName[c.gaze]?.at || (Array.isArray(c.gaze) ? [c.gaze[0], c.gaze[2]] : null);
    if (t) { const o = scr(t[0], t[1]); face = Math.sign(o.x - me.x) || 1; gz = [face * 0.8, 0]; }
    if (c.gaze === 'cam') gz = [0, 0];
    const tw = byName[c.gaze]?.at || (Array.isArray(c.gaze) ? [c.gaze[0], c.gaze[2]] : null);
    // film convention (refs): people facing each other CHEAT 55 % toward the camera so faces stay readable; 'facing' in the film overrides
    const toCam = Math.atan2(camera.position.x - c.at[0], camera.position.z - c.at[1]);
    let yaw = c.yaw !== undefined ? c.yaw : toCam;
    if (c.yaw === undefined && tw) { const tg = Math.atan2(tw[0] - c.at[0], tw[1] - c.at[1]); const d = ((toCam - tg + Math.PI * 3) % (Math.PI * 2)) - Math.PI; yaw = tg + d * 0.55; }
    let key = null; scene.traverse(o => { if (o.isDirectionalLight && (!key || o.intensity > key.intensity)) key = o; });
    const light = key ? (Math.sign(new THREE.Vector3().copy(key.position).project(camera).x - me.x) || -1) : -1;   // lit side = side of the key light on screen
    const spec = Object.assign({}, c.spec, { face, yaw, light, pose: Object.assign({}, c.spec.pose || {}, gz ? { gaze: gz } : {}) });
    out[c.name] = card(spec, c.at[0], c.at[1], { scale: c.spec.height || 1 });
  }
  for (const m of res.issues) console.error('BLOCKING', m);
  return out;
}
const ctx = { THREE, scene, camera, renderer, card, stage, autoCamera, seat, placeCast, life, camAt, camMoves, lintMoves, applyCam, makeRig, lintShotRig, heightClass, walker, STAGING, preset, chain, directCrowd, lightRig, shaft, fps: 30, mustSee: (l = []) => { MUST_SEE = l; }, autoLook, ink: inkPass.uniforms, dof: dofPass.uniforms, bloom, grade: gradePass.uniforms, caption };
// soft studio environment light on every material unless the scene sets its own (shapes surfaces, gives edges a sheen)
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.35;
window.ctx = ctx;
const mod = await import(`../scenes/${P.get('scene')}.js`);
ctx.activity = makeActivity(ctx);
await mod.build(ctx);
inkPass.uniforms.width.value *= H / 1280;   // ink widths are authored for 1280 px tall frames: keep the same look at any resolution
// shot-level character checks (run every frame): intersections, standing inside geometry, faces cut by the frame or covered by
// the caption. Printed as SHOT ISSUE lines; a shot with any SHOT ISSUE is not finished.
// MUST-SEE: the objects a shot exists to show (the cook's stove and pot, the shell being picked up). visibleFrac samples the
// object's box (centre + 8 inner corners): a sample counts if it is in frame and neither world geometry nor a character's body
// (the middle third of the card) is in front of it.
function nameOf(o) { return o.userData.model || o.parent?.userData?.model || o.name || o.type; }   // hoisted: scenes call autoCamera during import
function visibleFrac(obj, solids, cards) {
  const b = new THREE.Box3().setFromObject(obj), c = b.getCenter(new THREE.Vector3()), pts = [c, new THREE.Vector3(c.x, b.max.y - 0.01, c.z)];   // + top centre: a hob shows its top even when the counter hides its body
  for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) pts.push(new THREE.Vector3(x, y, z).lerp(c, 0.3));
  const own = new Set(); obj.traverse(o => own.add(o)); const others = solids.filter(m => !own.has(m)), rc = new THREE.Raycaster();
  let vis = 0;
  for (const p of pts) { const q = p.clone().project(camera); if (q.z > 1 || Math.abs(q.x) > 0.95 || Math.abs(q.y) > 0.95) continue;
    const d = p.distanceTo(camera.position); rc.set(camera.position, p.clone().sub(camera.position).normalize()); rc.far = d - 0.03;
    if (rc.intersectObjects(others, false).length) continue;
    const hidden = cards.some(cd => { const cdist = cd.position.distanceTo(camera.position); if (cdist > d) return false;
      const w = cd.geometry.parameters.width * 0.17, hh = cd.geometry.parameters.height, l = cd.worldToLocal(rc.ray.at(cdist, new THREE.Vector3()));
      return Math.abs(l.x) < w && l.y > -hh / 2 && l.y < hh * 0.3; });
    if (!hidden) vis++; }
  return vis / pts.length;
}
// a flat card turned to the camera must not cut through nearby geometry (camera looking along a counter slices the cook in half)
function cardSliced(card, solids) {
  card.lookAt(camera.position.x, card.position.y, camera.position.z); card.updateMatrixWorld();
  const own = new Set(); if (card.userData.seatObj) card.userData.seatObj.traverse(o => own.add(o));   // a seated card overlaps its own chair by design
  const hits = new Set(), boxes = solids.filter(m => !own.has(m)).map(m => [m, new THREE.Box3().setFromObject(m)]);
  for (const x of [-0.22, 0, 0.22]) for (const yw of [0.35, 0.8, 1.25]) { const p = card.localToWorld(new THREE.Vector3(x, yw * card.userData.scale - card.position.y + (card.position.y - (card.geometry.parameters.height / 2 - (1 - GROUND / CH) * card.geometry.parameters.height)) , 0));
    for (const [m, b] of boxes) if (b.containsPoint(p)) { hits.add(nameOf(m)); break; } }
  return [...hits];
}
function checkShot() {
  scene.updateMatrixWorld(true); camera.updateMatrixWorld();
  const cards = [], solids = [], out = new Set();
  scene.traverse(o => { if (o.userData.card) cards.push(o); else if (o.isMesh && !o.userData.noInk && o.geometry) solids.push(o); });
  for (let i = 0; i < cards.length; i++) for (let j = i + 1; j < cards.length; j++) {
    const a = cards[i].position, b = cards[j].position; if (Math.hypot(a.x - b.x, a.z - b.z) < 0.4) out.add(`two characters stand inside each other (${Math.hypot(a.x - b.x, a.z - b.z).toFixed(2)} m apart)`); }
  const box = new THREE.Box3();
  for (const c of cards) {
    const torso = new THREE.Vector3(c.position.x, c.position.y, c.position.z);   // card centre ~ chest height
    for (const m of solids) { box.setFromObject(m); const sz = box.getSize(new THREE.Vector3()); if (Math.max(sz.x, sz.z) > 12 || sz.y < 0.15) continue;   // ground/floors/flat decals
      if (!box.containsPoint(torso)) continue;
      // bounding boxes lie for hollow shapes (loops, arches): inside only if rays in >=5 of 6 directions hit this object
      const rc = new THREE.Raycaster(); let hits = 0; const side0 = m.material.side; m.material.side = THREE.DoubleSide;   // inside faces count
      for (const d of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { rc.set(torso, new THREE.Vector3(...d)); if (rc.intersectObject(m, false).length) hits++; }
      m.material.side = side0;
      if (hits >= 5) { out.add(`a character stands inside an object (${m.name || m.geometry.type} at ${box.getCenter(new THREE.Vector3()).toArray().map(v => v.toFixed(1))})`); break; } }
    const head = c.localToWorld(c.userData.anchor('head').clone()).project(camera), sx = head.x * 0.5 + 0.5, sy = -head.y * 0.5 + 0.5;
    const tall = Math.abs(c.localToWorld(new THREE.Vector3(0, 1, 0)).project(camera).y - c.localToWorld(new THREE.Vector3(0, -1, 0)).project(camera).y) * 0.5;   // card height on screen
    if (head.z < 1 && (sx < 0.03 || sx > 0.97 || sy < 0.02 || sy > 0.98) && sx > -0.2 && sx < 1.2) out.add(`a face is cut by the frame edge (screen ${sx.toFixed(2)}, ${sy.toFixed(2)})`);
    const cap = document.getElementById('cap'); if (cap && cap.style.display === 'block' && tall > 0.12 && sy > 0.6 && sy < 0.75 && Math.abs(sx - 0.5) < 0.3) out.add(`the caption covers a face (head at y=${sy.toFixed(2)}); move the camera or the character`);
  }
  // faces hidden behind world geometry (a ray from the lens to each readable face must reach it first)
  const rc = new THREE.Raycaster();
  for (const c of cards) { const hw = c.localToWorld(c.userData.anchor('head').clone()), dist = hw.distanceTo(camera.position);
    rc.set(camera.position, hw.clone().sub(camera.position).normalize()); rc.far = dist - 0.12;
    const hit = rc.intersectObjects(solids, false)[0]; if (hit) out.add(`a face is hidden behind ${hit.object.parent?.userData?.model || hit.object.geometry.type} (${hit.distance.toFixed(1)} m from the lens)`); }
  // something filling the frame right at the lens (more than 12 % of a 9x15 ray grid hits within 1 m)
  let near = 0; for (let i = 0; i < 9; i++) for (let j = 0; j < 15; j++) { rc.setFromCamera(new THREE.Vector2(-0.9 + i * 0.225, -0.93 + j * 0.133), camera); rc.far = 1.0; if (rc.intersectObjects(solids, false).length) near++; }
  if (near / 135 > 0.12) out.add(`an object fills ${Math.round(near / 1.35)} % of the frame within 1 m of the lens (move the camera or the object)`);
  for (const c of cards.filter(c => { const p = c.position.clone().project(camera); return p.z < 1 && Math.abs(p.x) < 1.1 && Math.abs(p.y) < 1.1; })) { /* only characters in this shot */ const sl = cardSliced(c, solids); if (sl.length) out.add(`a character's card cuts through ${sl.join(', ')} (camera angle too flat to it: turn the camera)`); }
  for (const o of MUST_SEE) { const v = visibleFrac(o, solids, cards); if (v < 0.3) out.add(`MUST-SEE ${nameOf(o)} is only ${Math.round(v * 100)} % visible (the shot exists to show it)`); }
  for (const m of out) console.error('SHOT ISSUE', m);
}
// seat(card, chair, opts): sit a character ON a real seat. Uses the seat's real height (by kind), faces where the chair faces,
// and puts the card at the front edge of the seat so the seat never covers the thighs. opts.flip turns a scan that faces backwards.
function seat(card, chair, { flip = false, front = 0.18 } = {}) {
  const SEAT_RATIO = [['stool', 1.0], ['bench', 0.98], ['sofa', 0.5], ['armchair', 0.5], ['chair', 0.48]];   // seat height / object height
  const id = (chair.userData.model || 'chair').toLowerCase(), ratio = (SEAT_RATIO.find(([k]) => id.includes(k)) || [0, 0.48])[1];
  const seatH = chair.userData.size.y * chair.scale.y * ratio, yaw = chair.rotation.y + (flip ? Math.PI : 0);
  card.position.x = chair.position.x + Math.sin(yaw) * front; card.position.z = chair.position.z + Math.cos(yaw) * front;
  const sp = card.userData.spec; sp.yaw = yaw; sp.action = 'sit'; sp.pose = Object.assign({}, sp.pose, { sit: Math.round(seatH / (CARD_H * card.userData.scale) * CH) });
  card.userData.seatObj = chair; card.userData.vkey = ''; card.userData.redraw();   // redraw NOW so autoCamera and the shot checks see the seated body
  console.error(`SEAT ${id}: seat ${seatH.toFixed(2)} m -> hips at ${sp.pose.sit} px, facing ${(yaw * 57.3).toFixed(0)}°`);
  return card;
}
// autoCamera(cards, opts): find a camera that SEES the characters. Tries angles around the group (preferred azimuth first) and
// two heights; a candidate passes when every face is in frame (with margins), no world geometry hides a face, and nothing
// fills the frame within 1 m of the lens. shot: 'close' (head+shoulders) | 'medium' (waist up) | 'wide' (full body + room).
function autoCamera(cards, { shot = 'medium', prefer = 0, height = 1.45, fov = 50, look = 0, bounds = null, mustSee = [], allowBack = false } = {}) {   // bounds = {x0,x1,z0,z1}: interiors keep the camera inside the room
  scene.updateMatrixWorld(true); camera.fov = fov; camera.aspect = W / H; camera.updateProjectionMatrix();
  const solids = []; scene.traverse(o => { if (o.isMesh && !o.userData.card && !o.userData.noInk) solids.push(o); });
  MUST_SEE = mustSee;
  const heads = cards.map(c => c.localToWorld(c.userData.anchor('head').clone())), feet = cards.map(c => new THREE.Vector3(c.position.x, 0, c.position.z));
  const keyPts = [...heads, ...mustSee.map(o => new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()))];   // frame people AND the kit
  const cx = keyPts.reduce((a, h) => a + h.x, 0) / keyPts.length, cz = keyPts.reduce((a, h) => a + h.z, 0) / keyPts.length;
  const hy = Math.max(...heads.map(h => h.y)), span = Math.max(0.8, ...keyPts.map(a => Math.max(...keyPts.map(b => Math.hypot(a.x - b.x, a.z - b.z)))));
  const vext = { close: 0.7, medium: 1.3, wide: hy + 0.6 }[shot], vf = THREE.MathUtils.degToRad(fov), hf = 2 * Math.atan(Math.tan(vf / 2) * camera.aspect);
  let dist = Math.max(vext / 2 / Math.tan(vf / 2) / 0.8, (span + 0.8) / 2 / Math.tan(hf / 2) / 0.85);
  const target = new THREE.Vector3(cx, shot === 'wide' ? hy * 0.55 : hy - (shot === 'close' ? 0.15 : 0.45) + look, cz), rc = new THREE.Raycaster();
  let best = null;
  if (bounds) for (let tries = 0; tries < 6; tries++) {   // inside a room: widen the lens until the group fits from a point inside the walls
    const vf2 = THREE.MathUtils.degToRad(camera.fov), hf2 = 2 * Math.atan(Math.tan(vf2 / 2) * camera.aspect);
    const d2 = Math.max(vext / 2 / Math.tan(vf2 / 2) / 0.8, (span + 0.8) / 2 / Math.tan(hf2 / 2) / 0.85);
    const room = Math.max(Math.abs(cz - bounds.z0), Math.abs(cx - bounds.x0), Math.abs(cx - bounds.x1));
    if (d2 <= room || camera.fov >= 75) { dist = Math.min(d2, room); break; } camera.fov += 5; camera.updateProjectionMatrix(); }
  for (const da of [0, 15, -15, 30, -30, 45, -45, 60, -60, 80, -80]) for (const dh of [0, 0.4, -0.25]) {
    const az = prefer + THREE.MathUtils.degToRad(da);
    camera.position.set(cx + Math.sin(az) * dist, height + dh, cz + Math.cos(az) * dist);
    if (bounds) { camera.position.x = Math.min(bounds.x1, Math.max(bounds.x0, camera.position.x)); camera.position.z = Math.min(bounds.z1, Math.max(bounds.z0, camera.position.z)); }
    camera.lookAt(target); camera.updateMatrixWorld();
    let score = 0;
    const why = [];
    heads.forEach((h, i) => { const p = h.clone().project(camera); if (Math.abs(p.x) > 0.72 || p.y > 0.85 || p.y < -0.5) { score += 10; why.push(`face ${i} out of frame`); }
      rc.set(camera.position, h.clone().sub(camera.position).normalize()); rc.far = h.distanceTo(camera.position) - 0.12; const hit = rc.intersectObjects(solids, false)[0];
      if (hit) { score += 10; why.push(`face ${i} hidden by ${hit.object.parent?.parent?.userData?.model || hit.object.parent?.userData?.model || hit.object.geometry.type}`); } });
    // prefer seeing faces: a character shown from behind costs 3, in profile 1 (unless the story wants it: opts.allowBack)
    cards.forEach(c => { const sl = cardSliced(c, solids); if (sl.length) { score += 10; why.push(`card sliced by ${sl[0]}`); } });
    cards.forEach(c => { const y = c.userData.spec.yaw; if (y === undefined || allowBack) return;
      const d = Math.abs(((y - Math.atan2(camera.position.x - c.position.x, camera.position.z - c.position.z) + Math.PI * 3) % (Math.PI * 2)) - Math.PI);
      const seated = c.userData.spec.action === 'sit';
      score += d > 2.1 ? (seated ? 8 : 3) : d > 1.05 ? (seated ? 4 : 1) : 0; });   // a seated person seen from behind/side = chair back hides the body
    // faces must stay out of the caption band (64-74 % of frame height)
    heads.forEach(h => { const p = h.clone().project(camera), sy = -p.y * 0.5 + 0.5; if (sy > 0.6 && sy < 0.76 && Math.abs(p.x) < 0.6) score += 4; });
    for (const o of mustSee) { const v = visibleFrac(o, solids, cards); if (v < 0.3) { score += 10; why.push(`${nameOf(o)} only ${Math.round(v * 100)} % visible`); } }
    rc.far = 1.0; let near = 0; for (let i = 0; i < 5; i++) for (let j = 0; j < 7; j++) { rc.setFromCamera(new THREE.Vector2(-0.8 + i * 0.4, -0.85 + j * 0.28), camera); if (rc.intersectObjects(solids, false).length) near++; }
    score += near > 3 ? 10 : 0; score += Math.abs(da) / 30 + Math.abs(dh);
    for (const o of solids) { const b = new THREE.Box3().setFromObject(o); if (b.containsPoint(camera.position)) { score += 20; break; } }   // camera inside furniture/walls
    if (!best || score < best.score) best = { score, pos: camera.position.clone(), da, dh, why };
    if (score < 1) break;
  }
  camera.position.copy(best.pos); camera.lookAt(target);
  console.error(`AUTOCAM ${shot}: angle ${best.da}° height ${(best.pos.y).toFixed(2)} m dist ${dist.toFixed(1)} m score ${best.score.toFixed(1)}${best.score >= 10 ? '  <- no clean view (' + best.why.join('; ') + '): move characters/props or allow a wider shot' : ''}`);
  best.look = target.clone(); best.fov = camera.fov; return best;   // pose usable as a camera key (films)
}
// film life for one character at time t (s): bob + blink. Call for every visible card in frame(ctx, f).
function life(card, t, seed = 1) { const L = lifeAt(t, seed); card.userData.bob = L.bob * card.scale.y; card.userData.spec.blink = L.blink; }
// LOOK MATCH (gate L): measure the graded frame like tools/analyze_ref.py (grey mean, HSV S mean, 0-255) and steer
// exposure + grade saturation until both sit within +-6 % of the reference medians (lum 111, sat 123). Call once per place
// with the camera on a representative view. Prints LOOK before/after; LOOK ISSUE if it cannot get there.
function measure() { renderND(); composer.render(); const c = document.createElement('canvas'); c.width = 108; c.height = 192; const g = c.getContext('2d');
  g.drawImage(renderer.domElement, 0, 0, 108, 192); const d = g.getImageData(0, 0, 108, 192).data; let L = 0, S = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gg = d[i + 1], b = d[i + 2], mx = Math.max(r, gg, b), mn = Math.min(r, gg, b); L += 0.299 * r + 0.587 * gg + 0.114 * b; S += mx ? (mx - mn) / mx * 255 : 0; n++; }
  return { lum: L / n, sat: S / n }; }
function autoLook({ lum = 111, sat = 123 } = {}) { let m = measure(); const m0 = m;
  for (let k = 0; k < 6 && (Math.abs(m.lum / lum - 1) > 0.06 || Math.abs(m.sat / sat - 1) > 0.06); k++) {
    renderer.toneMappingExposure = Math.min(2.2, Math.max(0.45, renderer.toneMappingExposure * Math.pow(lum / m.lum, 0.9)));
    gradePass.uniforms.sat.value = Math.min(1.9, Math.max(0.7, gradePass.uniforms.sat.value * Math.pow(sat / Math.max(1, m.sat), 0.8))); m = measure(); }
  const ok = Math.abs(m.lum / lum - 1) <= 0.08 && Math.abs(m.sat / sat - 1) <= 0.1;
  console.error(`LOOK ${ok ? 'OK' : 'ISSUE'} lum ${m0.lum.toFixed(0)}->${m.lum.toFixed(0)} (target ${lum}), sat ${m0.sat.toFixed(0)}->${m.sat.toFixed(0)} (target ${sat}); exposure ${renderer.toneMappingExposure.toFixed(2)}, grade sat ${gradePass.uniforms.sat.value.toFixed(2)}${ok ? '' : ' -> the PLACE needs richer colours (walls, floor, props), the grade cannot fake it'}`);
  return m; }
// MOTION GATE: compare every character's joints with the previous frame (canvas px, 1000 = card height ~2.1 m).
// POP = a joint jumps > 55 px in one frame (> ~3.5 m/s: no human hand moves like that outside a whip/fall: mark spec.fast);
// SLIDE = a planted foot moves while the body is not walking; FROZEN = nothing moved for 1.5 s (refs: something moves in ~90 %).
function motionGate(f) { if (blurPass.uniforms.vel.value.length() > 0.012) { scene.traverse(o => { if (o.userData.card) o.userData.prevJ = null; }); return; }   /* fast camera move: motion blur hides a view switch, do not flag it */ scene.traverse(o => { const cv = o.userData.cv; if (!o.userData.card || !cv || !cv.anchors) return; const A = cv.anchors, sp = o.userData.spec, name = sp.seed || sp.action;
  const J = { 'R hand': A.hands?.[0], 'L hand': A.hands?.[1], head: A.head, hip: A.hip, 'foot 0': A.feet?.[0], 'foot 1': A.feet?.[1] }, P = o.userData.prevJ;
  if (o.userData.xf && o.userData.xf.n === 1) { console.error(`MOTION view change ${name} -> ${cv.anchors.view}: crossfaded over 5 frames (frame ${f})`); o.userData.prevJ = null; }
  if (P && o.userData.prevF === f - 1 && o.userData.prevJ) { let moved = 0;
    for (const [k, v] of Object.entries(J)) { if (!v || !P[k]) continue; const d = Math.hypot(v.x - P[k].x, v.y - P[k].y); moved = Math.max(moved, d);
      if (d > 55 && !sp.fast) console.error(`MOTION ISSUE POP ${name} ${k} jumped ${d.toFixed(0)} px between frames ${f - 1} and ${f}: blend the pose change (perform() track) instead of switching`);
      if (k.startsWith('foot') && d > 8 && !/walk|run|jump|fall/.test(sp.action) && !(sp.blend && sp.blend.k < 1)) console.error(`MOTION ISSUE SLIDE ${name} ${k} slid ${d.toFixed(0)} px while planted (frame ${f})`); }
    o.userData.still = moved < 0.5 && !o.userData.bob ? (o.userData.still || 0) + 1 : 0;
    if (o.userData.still === 45) console.error(`MOTION ISSUE FROZEN ${name} has not moved for 1.5 s (frame ${f}): add life(), a gesture or a gaze change`); }
  o.userData.prevJ = Object.fromEntries(Object.entries(J).filter(([, v]) => v).map(([k, v]) => [k, { x: v.x, y: v.y }])); o.userData.prevF = f; }); }
let looked = false;
function lookTarget(t, time) { if (!t) return null; if (t.isVector3) return t.clone(); if (Array.isArray(t)) return new THREE.Vector3(...t); if (typeof t === 'function') return new THREE.Vector3(...t(time));
  const o = ctx.cast && ctx.cast[t]; if (o) return o.userData.card ? o.localToWorld(o.userData.anchor('head').clone()) : new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); const n = ctx.named && ctx.named[t]; return n ? new THREE.Vector3().setFromMatrixPosition(n.matrixWorld) : null; }
window.renderFrame = async (f) => {
  ctx.time = f / ctx.fps;
  if (mod.LOOK && mod.LOOK.fixed && !looked) { looked = true; renderer.toneMappingExposure = mod.LOOK.fixed.exposure; gradePass.uniforms.sat.value = mod.LOOK.fixed.sat; gradePass.uniforms.con.value = mod.LOOK.fixed.con ?? 1; }   // A/B tests: identical grade, no per-scene calibration
  else if (mod.LOOK && !looked) { looked = true; await window.renderFrame(mod.LOOK.frame); autoLook(mod.LOOK); }   // calibrate the look once per take on a fixed frame (same result whatever frame range is rendered)
  ctx.time = f / ctx.fps;   // the calibration frame above overwrote ctx.time: restore it (first frame of every render chunk was drawn/QC'd with t = LOOK.frame)
  if (mod.frame) await mod.frame(ctx, f);
  camera.aspect = W / H; camera.updateProjectionMatrix();
  for (const u of [inkPass.uniforms, dofPass.uniforms]) { u.near.value = camera.near; u.far.value = camera.far; }
  scene.traverse(o => { if (!o.userData.card) return;
    if (o.userData.shadow) o.userData.shadow.position.set(o.position.x, o.userData.shadow.position.y, o.position.z);
    const cp = camera.position, dx = cp.x - o.position.x, dz = cp.z - o.position.z, dy = cp.y - (o.position.y + 0.3);
    // high camera: tilt the card toward the lens so it never goes edge-on; otherwise yaw-only billboard
    if (Math.atan2(dy, Math.hypot(dx, dz)) > 0.6) o.lookAt(cp); else o.lookAt(cp.x, o.position.y, cp.z);
    const sp = o.userData.spec; if (sp.yaw === undefined) return;
    // EYELINES: spec.lookAt = card name | [x,y,z] | (t)=>[x,y,z]. The body turns toward the point (cheated spec.lookCheat of the way toward the lens so the face stays readable)
    // and the pupils aim at it as seen from the camera. Characters look at the story, not at the lens (unless lookAt is absent / address:true).
    if (sp.lookAt && !sp.address) { const T = lookTarget(sp.lookAt, ctx.time || 0);
      if (T) { const want = Math.atan2(T.x - o.position.x, T.z - o.position.z), toC = Math.atan2(dx, dz), da = Math.atan2(Math.sin(toC - want), Math.cos(toC - want)); sp.yaw = want + da * (sp.lookCheat ?? 0.3);
        const hd = o.localToWorld(o.userData.anchor('head').clone()), a2 = hd.clone().project(camera), b2 = T.clone().project(camera), gx = (b2.x - a2.x) * camera.aspect, gy = (b2.y - a2.y), gl = Math.hypot(gx, gy) || 1, gk = Math.min(1, gl / 0.25);
        sp.pose = Object.assign({}, sp.pose, { gaze: [Math.round(gx / gl * gk * 5) / 5, Math.round(gy / gl * gk * 5) / 5] }); } }
    // view from the angle between the character's world facing (yaw) and the direction to the camera
    const toCam = Math.atan2(dx, dz); let d = Math.abs(((sp.yaw - toCam + Math.PI * 3) % (Math.PI * 2)) - Math.PI);
    let view = d < 1.05 ? 'front' : d < 2.1 ? 'side' : 'back';
    const pv = o.userData.lastView; if (pv && pv !== view && (Math.abs(d - 1.05) < 0.12 || Math.abs(d - 2.1) < 0.12)) view = pv;   // hysteresis: no flicker at a threshold
    const a = new THREE.Vector3(o.position.x, o.position.y, o.position.z).project(camera), b = new THREE.Vector3(o.position.x + Math.sin(sp.yaw), o.position.y, o.position.z + Math.cos(sp.yaw)).project(camera);
    let face = Math.sign(b.x - a.x) || 1;
    if (o.userData.lastFace && face !== o.userData.lastFace && Math.abs(b.x - a.x) < 0.03) face = o.userData.lastFace;   // facing straight at the lens: keep the old side (no mirror flicker)
    // hands that touch real 3D objects: project each world point onto the card through the camera ray -> canvas px
    const extra = {};
    if (sp.reachWorld) {   // undo last frame's slide (see below) before projecting
      if (o.userData.base) { o.position.copy(o.userData.base.p); o.scale.copy(o.userData.base.s); } o.userData.base = { p: o.position.clone(), s: o.scale.clone() }; o.userData.reachPts = [];
      o.updateMatrixWorld(); const n = new THREE.Vector3(0, 0, 1).applyQuaternion(o.quaternion), pl = new THREE.Plane().setFromNormalAndCoplanarPoint(n, o.position);
      const objects = [], reach = {};
      for (const [h, r] of Object.entries(sp.reachWorld)) { const P = new THREE.Vector3(...r.world), ray = new THREE.Ray(camera.position, P.clone().sub(camera.position).normalize()), hit = ray.intersectPlane(pl, new THREE.Vector3());
        if (!hit) continue; const l = o.worldToLocal(hit), w = o.geometry.parameters.width, hh = o.geometry.parameters.height, xy = [Math.round((l.x / w + 0.5) * CW), Math.round((0.5 - l.y / hh) * CH)];
        { const hw = o.localToWorld(l.clone()); (o.userData.reachPts = o.userData.reachPts || []).push(hw); }
        if (r.item) objects.push({ item: r.item, hands: { [h]: 'main' }, tipTo: { abs: xy } }); else reach[h] = xy; }
      if (objects.length) extra.objects = [...(sp.objects || []), ...objects]; if (Object.keys(reach).length) extra.reach = reach; }
    const key = view + face + JSON.stringify(extra) + JSON.stringify([sp.blink, sp.emotion, sp.action, sp.hands, sp.blend && [sp.blend.action, Math.round(sp.blend.k * 50)], sp.pose, Math.round((sp.t || 0) * 60)]);
    if (key !== o.userData.vkey) { o.userData.vkey = key; const cv = drawStick(Object.assign({}, sp, { view, face }, extra));
      if (cv.issues.length) console.error('CARD ISSUES', sp.action, view, cv.issues.join(', '));
      // ROOT CAUSE of ghosted/translucent characters (Phase 2 audit): a 5-frame canvas crossfade between two VIEWS (front/side) of the same card blended two different poses at partial alpha. Removed: views hard-switch.
      o.userData.lastView = view; o.userData.lastFace = face;
      o.userData.cv = cv; o.material.map.image = cv; o.material.map.needsUpdate = true; o.userData.glowTex.image = cv.glow; o.userData.glowTex.needsUpdate = true; o.userData.placeLights(cv.anchors.glows); } }); // yaw-only billboards
  // a card is flat: a hand reaching INTO a counter/stove/table goes behind that object's front face and vanishes.
  // Slide such a card toward the lens and shrink it by the same ratio: the picture is identical, the reaching hand stays in front.
  scene.traverse(o => { const pts = o.userData.reachPts; if (!o.userData.card || !pts || !pts.length) return;
    const ms = []; scene.traverse(m => { if (m.isMesh && !m.userData.card && !m.userData.noInk && m.visible) ms.push(m); });
    let need = 0; for (const hw of pts) { const sp = hw.clone().project(camera); if (sp.z > 1 || Math.abs(sp.x) > 1 || Math.abs(sp.y) > 1) continue; /* only a hand we can SEE needs saving */ const dc = hw.distanceTo(camera.position), rr = new THREE.Raycaster(camera.position, hw.clone().sub(camera.position).normalize(), 0.1, dc);
      const hit = rr.intersectObjects(ms, false)[0]; if (hit) need = Math.max(need, dc - hit.distance + 0.06); }
    if (!need) return; const dc = o.position.distanceTo(camera.position), k = Math.max(1 - 0.3 / dc, 1 - need / dc);   // never more than 0.3 m: a bigger slide visibly changes who stands in front
    o.position.copy(camera.position.clone().add(o.position.clone().sub(camera.position).multiplyScalar(k))); o.scale.multiplyScalar(k); o.updateMatrixWorld();
    console.error(`REACH SLIDE card moved ${(dc * (1 - k)).toFixed(2)} m toward the lens so its reaching hand stays in front of the object`); });
  scene.traverse(o => { const X = o.userData.xf; if (!X) return; X.n++; const a = Math.min(1, X.n / 5);
    if (a >= 1) { o.material.map.image = o.userData.cv; o.material.map.needsUpdate = true; delete o.userData.xf; return; }
    const c = X.c || (X.c = document.createElement('canvas')); c.width = CW; c.height = CH; const g = c.getContext('2d');
    g.globalAlpha = 1 - a; g.drawImage(X.old, 0, 0); g.globalAlpha = a; g.drawImage(o.userData.cv, 0, 0); o.material.map.image = c; o.material.map.needsUpdate = true; o.userData.viewFade = true; });
  if (ctx.activity) ctx.activity.run(f / ctx.fps);   /* world activity: boats rock, water travels, smoke rises, snow falls */
  if (ctx.post) for (const h of ctx.post) h(f / ctx.fps, f);   // after redraw: hand/foot anchors of THIS frame are valid (grips, contact QC)
  motionGate(f);
  checkShot();
  const bobbed = []; scene.traverse(o => { if (o.userData.card && o.userData.bob) { o.position.y += o.userData.bob; bobbed.push(o); } });   // breathing bob (life), applied only for this render
  cameraBlur(f); renderND(); composer.render();
  for (const o of bobbed) o.position.y -= o.userData.bob;
};
import('./qc.js').then(m => { window.qc = () => m.compositionQC(ctx); window.qcOverlay = () => m.drawOverlay(ctx); window.animState = () => m.animState(ctx); });
import('./qcx.js').then(m => { window.qcx = () => m.qcx(ctx); });
window.ready = true;
