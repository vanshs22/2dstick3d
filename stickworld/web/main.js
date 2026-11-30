// stickworld: our own renderer. Scene modules build the world; main does cards, ink, DOF, bloom, grade, captions.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { drawStick } from './char.js';

const P = new URLSearchParams(location.search);
const W = +(P.get('w') || 720), H = +(P.get('h') || 1280);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(P.get('exp') || 1.25);
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 2000);

// ---------- cards (2D stickmen in 3D) ----------
const CARD_H = 2.0; // metres for the 1000px design canvas
export function card(spec, x, z, { y = 0, yaw = 0, scale = 1 } = {}) {
  const tex = new THREE.CanvasTexture(drawStick(spec)); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.5, roughness: 1, metalness: 0,
    emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: spec.selfLight ?? 0.55, side: THREE.DoubleSide });
  const h = CARD_H * scale, m = new THREE.Mesh(new THREE.PlaneGeometry(h * 0.6, h), mat);
  m.position.set(x, y + h / 2 - h * 0.02, z); m.rotation.y = yaw; m.userData.card = true;
  m.castShadow = true; m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
  scene.add(m); return m;
}

// ---------- normal/depth prepass for ink + DOF ----------
const nd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
nd.depthTexture = new THREE.DepthTexture(W, H); nd.depthTexture.type = THREE.FloatType;
const normMat = new THREE.MeshNormalMaterial();
const cardMats = new Map();
function cardMask(m) { // cards: depth only, flagged with normal=(0,0,0)
  if (!cardMats.has(m)) cardMats.set(m, new THREE.ShaderMaterial({ uniforms: { map: { value: m.material.map } },
    vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform sampler2D map; varying vec2 vUv; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,1.);}', side: THREE.DoubleSide }));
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
    float e=0.; bool card0=length(n0)<0.01 && d0<far*.99;
    for(int i=0;i<4;i++){ vec2 o=i==0?vec2(px.x,0):i==1?vec2(-px.x,0):i==2?vec2(0,px.y):vec2(0,-px.y);
      float d=lin(texture2D(tD,vUv+o).r); vec3 n=texture2D(tN,vUv+o).rgb; bool cardN=length(n)<0.01 && d<far*.99;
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
  uniforms: { tDiffuse: { value: null }, sat: { value: 1.1 }, lift: { value: new THREE.Vector3(0, 0, 0) }, gain: { value: new THREE.Vector3(1, 1, 1) }, vig: { value: 0.25 } },
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float sat,vig; uniform vec3 lift,gain; varying vec2 vUv;
  void main(){ vec3 c=texture2D(tDiffuse,vUv).rgb; float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,sat); c=c*gain+lift*(1.-c);
    float v=1.-vig*smoothstep(.45,.95,length((vUv-.5)*vec2(1.,1.4))); gl_FragColor=vec4(c*v,1.); }` });
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(inkPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.6, 0.5, 0.9); composer.addPass(bloom);
composer.addPass(new OutputPass());       // tone map + sRGB, then lens + grade in display space
composer.addPass(dofPass); composer.addPass(gradePass);

// ---------- captions (word captions like the refs) ----------
function caption(text) {
  const el = document.getElementById('cap'); el.textContent = text || ''; el.style.display = text ? 'block' : 'none';
}

const ctx = { THREE, scene, camera, renderer, card, ink: inkPass.uniforms, dof: dofPass.uniforms, bloom, grade: gradePass.uniforms, caption };
const mod = await import(`../scenes/${P.get('scene')}.js`);
await mod.build(ctx);
window.renderFrame = async (f) => {
  if (mod.frame) await mod.frame(ctx, f);
  camera.aspect = W / H; camera.updateProjectionMatrix();
  for (const u of [inkPass.uniforms, dofPass.uniforms]) { u.near.value = camera.near; u.far.value = camera.far; }
  scene.traverse(o => { if (o.userData.card) o.lookAt(camera.position.x, o.position.y, camera.position.z); }); // yaw-only billboards
  renderND(); composer.render();
};
window.ready = true;
