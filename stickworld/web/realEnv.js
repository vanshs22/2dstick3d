// Real-world environment: HDRI sky + image-based light + sun from the HDRI, and scanned (Poly Haven CC0) glTF models. Assets come from tools/fetch_real.py.
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
// realSky(ctx, name, {intensity, rotate, sunI}): background + scene.environment from the HDRI; the shadow-casting sun is aligned to the brightest HDRI pixel. Returns the sun direction (unit, world).
export async function realSky(ctx, name = 'kloofendal_48d_partly_cloudy_puresky', { intensity = 1, rotate = 0, sunI = 3.2, fog = true } = {}) {
  const { scene, renderer } = ctx, tex = await new RGBELoader().setDataType(THREE.FloatType).loadAsync(`/assets/real/hdri/${name}.hdr`);
  const { data, width: w, height: h } = tex.image; let best = 0, bi = 0; for (let i = 0; i < w * h; i++) { const l = data[i * 4] + data[i * 4 + 1] + data[i * 4 + 2]; if (l > best) { best = l; bi = i; } }
  const px = bi % w, py = Math.floor(bi / w); tex.mapping = THREE.EquirectangularReflectionMapping; tex.colorSpace = THREE.LinearSRGBColorSpace;
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(tex).texture; scene.environmentIntensity = intensity;
  scene.background = tex; scene.backgroundRotation = new THREE.Euler(0, rotate, 0); scene.environmentRotation = new THREE.Euler(0, rotate, 0); scene.backgroundIntensity = intensity;
  const az = (px / w - 0.5) * Math.PI * 2, el = (0.5 - py / h) * Math.PI;   // RGBELoader rows run top-first: py=0 is the zenith
  const dir = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)); dir.applyEuler(new THREE.Euler(0, rotate, 0));
  let ave = new THREE.Color(); { let r = 0, g = 0, b = 0, n = 0; for (let x = 0; x < w; x += 8) { const i = (Math.floor(h * 0.5) * w + x) * 4; r += data[i]; g += data[i + 1]; b += data[i + 2]; n++; } ave.setRGB(r / n, g / n, b / n); }
  if (fog && scene.fog) { scene.fog.color.copy(ave).multiplyScalar(intensity).convertLinearToSRGB?.(); }
  for (const l of [...scene.children]) { if (l.isDirectionalLight && l.castShadow) { scene.remove(l); scene.remove(l.target); } else if (l.isHemisphereLight || l.isAmbientLight) l.intensity *= 0.25; else if (l.isDirectionalLight) l.intensity *= 0.5; }   // the HDRI replaces the stylised sun + sky fill; keep the rim/fill kicks for the cards
  const sun = new THREE.DirectionalLight('#fff4e0', sunI); sun.position.copy(dir).multiplyScalar(60).add(new THREE.Vector3(0, 0, 6)); sun.target.position.set(0, 0, 6); sun.castShadow = true; scene.add(sun, sun.target);
  const sc = sun.shadow.camera; sc.left = sc.bottom = -34; sc.right = sc.top = 34; sc.near = 1; sc.far = 160; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2.5;
  ctx.sunDir = dir; return dir; }
const cache = {}, gl = new GLTFLoader();
// realModel(name, {h, w, yaw, x, z, y}): scaled so its height = h (metres) (or width w), base on y; castShadow/receiveShadow; clone per call.
export async function realModel(name, { h, w, yaw = 0, x = 0, z = 0, y = 0, scene } = {}) {
  const g = (cache[name] = cache[name] || gl.loadAsync(`/assets/real/model/${name}/${name}.gltf`)), src = (await g).scene.clone(true), box = new THREE.Box3().setFromObject(src), sz = box.getSize(new THREE.Vector3());
  const k = h ? h / sz.y : w ? w / Math.max(sz.x, sz.z) : 1, root = new THREE.Group(); src.scale.setScalar(k); src.position.set(-(box.min.x + sz.x / 2) * k, -box.min.y * k, -(box.min.z + sz.z / 2) * k); root.add(src);
  src.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; if (m.material) { m.material = m.material.clone(); if (m.material.transparent) { m.material.alphaTest = 0.5; m.material.transparent = false; m.material.depthWrite = true; m.material.side = THREE.DoubleSide; } } } });
  root.rotation.y = yaw; root.position.set(x, y, z); root.userData.size = sz.multiplyScalar(k); scene && scene.add(root); return root; }
// big photo-grass ground under everything (real surroundings instead of a bare horizon); y just under the street slab
export async function realGround(ctx, { y = -0.03, size = 600, tile = 3 } = {}) { const L = new THREE.TextureLoader(), b = '/assets/real/tex/leafy_grass/', ld = async (f, srgb) => { const t = await L.loadAsync(b + f + '.jpg'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(size / tile, size / tile); t.anisotropy = 8; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; return t; };
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ map: await ld('diff', true), normalMap: await ld('nor'), roughnessMap: await ld('rough'), roughness: 1 })); m.rotation.x = -Math.PI / 2; m.position.set(0, y, 40); m.receiveShadow = true; m.userData.noInk = true; return m; }
