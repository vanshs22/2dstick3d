// "The shopping cart nobody would touch" - Ricks-Clips-style short (formula C). v1: no voice, estimated word timings.
import '@fontsource/archivo-black/400.css';
import React, {useEffect, useLayoutEffect, useMemo, useRef, useState} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, Audio, staticFile, delayRender, continueRender, cancelRender, getInputProps} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useFrame} from '@react-three/fiber';
import {EffectComposer, N8AO} from '@react-three/postprocessing';
import {BlendFunction, BloomEffect, NoiseEffect, ToneMappingEffect, ToneMappingMode, LUT3DEffect, ChromaticAberrationEffect} from 'postprocessing';
import * as THREE from 'three';
import {RGBELoader} from 'three/examples/jsm/loaders/RGBELoader.js';
import {SCENE_KINDS} from '../look/scene';
const HDR_RAW: Record<string, THREE.Texture> = {};
const HDR_HOLD = delayRender('hdri');
const HDR_READY: Promise<void> = Promise.all([...new Set(Object.values(SCENE_KINDS).map((q) => q.hdri))].map((n) => new Promise<void>((res) => new RGBELoader().load(staticFile(`pbr/hdri_${n}.hdr`), (t) => { t.mapping = THREE.EquirectangularReflectionMapping; HDR_RAW[n] = t; res(); }, undefined, () => cancelRender(new Error(`missing HDRI public/pbr/hdri_${n}.hdr (run fetch_pbr.py)`)))))).then(() => { setTimeout(() => continueRender(HDR_HOLD), 1500); });
import {InkPass, GradeEffect, GradeParams, LensBlur} from '../look/ink';
import {newLutTexture, fillLut, lutAt, initLuts, GrainEffect} from '../look/lut';
import {focalOf} from '../camera/direct';
import {LOOK_REAL, LOOK_LIGHT, LOOK_FOG, LOOK_CHAR_TINT, LOOK_HALO, LOOK_GRADE, LOOK_BLACK, LOOK_BLOOM, LOOK_NOISE, LOOK_DOF, LOOK_BG, LOOK_PREM, LOOK_COLOUR, todAt, X, XV, TIER} from '../look/look';
import {AOPass, PREM, ColourEffect} from '../look/premium';
import {setCardLight} from '../chars/cardLight';
import {SkyDome} from '../set/sky';
import {TOTAL, shotAt, type V3, warp} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, applyCam, flashAt, Cam} from '../camera/camera';
import {Character, setCharTint} from '../chars/rig';
import {setFaceLight, sunOffset} from '../chars/faceLight';   // engine v2: face light (no-op in the lite tier)
import {WORDS} from '@story/timeline';
import {chunkCaps} from '../look/captions';
import * as TK from '@story/takes';
import {Cards, type CardSpec} from './cards';
const CARDS = ((TK as any).CARDS ?? []) as CardSpec[];   // optional: a story without cards exports none
const CAPS = chunkCaps(WORDS);   // 1-2 words, a function word rides with the next (look/captions.ts)
import {INTERIOR} from '@story/look';
import * as SLOOK from '@story/look';
import {sceneAt} from '../look/scene';
import {REAL} from '../look/real';
const SCENES: [number, string][] | undefined = (SLOOK as any).SCENES;   // per-scene light kinds (optional)
initLuts(X("nolut") || X("oldgrade") ? undefined : SCENES);   // per-kind colour LUTs (look/lut.ts), loaded before the first frame
import {AUDIO, SetBefore, SetAfter, useSetData} from '@story/set';
import {moodAt} from '../kits/grocery/store';
export {TOTAL};
const plane = new THREE.PlaneGeometry(1, 1);

// <CAM>  camera v3 lives in ./camera.ts (subject-driven framing solver, real-time clock, shot list in SHOTLIST.md)
const Rig: React.FC<{c: Cam}> = ({c}) => {
  const {camera} = useThree(); applyCam(camera as THREE.PerspectiveCamera, c);
  return null;
};
// </CAM>

// ---------- mood: 0 = warm store, 1 = blue night (day 3 + dust) ----------

// ---------- lights ----------
const col = (h: string) => new THREE.Color(h);
const mix = (a: string, b: string, k: number) => col(a).lerp(col(b), k);
const glowTex = (() => { if (typeof document === 'undefined') return null as any; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,0.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const shaftTex = (() => { if (typeof document === 'undefined') return null as any; const c = document.createElement('canvas'); c.width = 64; c.height = 256; const g = c.getContext('2d')!;
  const v = g.createLinearGradient(0, 0, 0, 256); v.addColorStop(0, 'rgba(255,255,255,0.9)'); v.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = v; g.fillRect(0, 0, 64, 256);
  g.globalCompositeOperation = 'destination-in'; const h = g.createLinearGradient(0, 0, 64, 0); h.addColorStop(0, 'rgba(0,0,0,0)'); h.addColorStop(0.5, 'rgba(0,0,0,1)'); h.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = h; g.fillRect(0, 0, 64, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const LAMPS: V3[] = [[0, 2.95, -10], [0, 2.95, -6], [0, 2.95, -2], [0, 2.95, 1.5]];

import * as ST from '@story/stage';
import {NEWRIG, LOOK_RIG} from '../look/look';
import {hdriSun, kindAt, windowRects, SCENE_KINDS as KINDS} from '../look/scene';
import {bakeProbe, probeOf, probePose} from '../look/probe';
const PLACE_AT = (ST as any).PLACE_AT as ((f: number) => string) | undefined, WORLD_P = (ST as any).WORLD as {places: Record<string, {origin: [number, number]; objects: any[]}>} | undefined;
const Lights: React.FC<{f: number; extra: string[]; at: THREE.Vector3}> = ({f, extra, at}) => {
  // LIGHT RIG v6 (look.ts NEWRIG: final tier, scene kinds only): `NR`. A new rig in an interior first bakes its LightProbe: until it exists the unblended kind is lit (deterministic bake)
  const S0 = sceneAt(f, SCENES), NR = NEWRIG && !!S0, place = NR ? PLACE_AT?.(f) : undefined, kName = kindAt(f, SCENES);
  const pKey = NR && S0!.interior && !X('noprobe') && place && WORLD_P?.places[place] ? `${place}|${kName}` : null, probe = probeOf(pKey), pend = !!pKey && !probe;
  const S = pend ? KINDS[kName!] : S0, k = S ? 0 : moodAt(f), spotT = useMemo(() => new THREE.Object3D(), []), keyT = useMemo(() => new THREE.Object3D(), []), poolT = useMemo(() => new THREE.Object3D(), []);
  const sh = shotAt(f), wk = !!INTERIOR && INTERIOR.shots.includes(sh.name), ox = wk ? INTERIOR.centre[0] : Math.max(-40, Math.min(40, at.x)), oz = wk ? INTERIOR.centre[1] : Math.max(2, Math.min(16, at.z));
  const sw = extra.includes('sunsweep') ? (sh.t - 0.5) * 2 : 0;   // time-lapse: the sun swings across the street
  const P = LOOK_PREM, IN = wk ? P.interior : null;   // PREMIUM: the workshop is an interior lit by its practical lamp
  keyT.position.set(ox, 0, oz); poolT.position.set(...(IN ? INTERIOR.pool : [2.6, 0, 2.7]) as V3);
  const L0 = LOOK_LIGHT[todAt(f)];   // LOOK rig
  const L = {...L0, hemiI: L0.hemiI * XV('fill', 1), ambI: L0.ambI * XV('fill', 1), sunI: L0.sunI * XV('sun', 1)};   // XV: A/B overrides only
  { const ev = XV('ev', 1); L.sunI *= ev; L.hemiI *= ev; L.ambI *= ev; L.rimI *= ev; L.bounceI *= ev; }
  if (IN) { L.sunI *= IN.sun; L.hemiI *= IN.sky; L.ambI *= IN.amb; L.rimI *= IN.rim; }
  // PREMIUM shadows: the light sits P.shadow.dist m away along the sun direction and its shadow camera covers +-extent m, so
  // off-screen buildings / awnings / cars throw their shadows into the frame (v4: dist 0 = 13 m, +-11 m)
  const SH = P.shadow.extent, SM = XV('shm', P.shadow.mapSize);
  const sunD = sunOffset(L.sunOff, sw); PREM.premSunDir.value.copy(sunD).normalize();
  const sd = PREM.premSunDir.value, sunP: V3 = P.shadow.dist > 0 ? [ox + sd.x * P.shadow.dist, sd.y * P.shadow.dist, oz + sd.z * P.shadow.dist] : [ox + sunD.x, sunD.y, oz + sunD.z];
  // SCENE kind (optional): overrides light colours, scales intensities; replaces the mood blend
  if (S) { L.sunI *= S.keyI; L.rimI *= S.rimI; L.hemiI *= S.hemi; L.ambI *= S.amb; L.shadowRadius *= S.shadow; L.sun = S.key; L.rim = S.rim; L.skyFill = S.sky; L.groundFill = S.ground; }
  const {gl, scene: scn, advance} = useThree();
  const [envs, setEnvs] = useState<Record<string, THREE.Texture>>({});
  useEffect(() => {   // real HDRIs: raw maps loaded at module level, prefiltered here once
    if (!S) return; HDR_READY.then(() => { const pm = new THREE.PMREMGenerator(gl), out: Record<string, THREE.Texture> = {}; for (const n in HDR_RAW) out[n] = pm.fromEquirectangular(HDR_RAW[n]).texture; pm.dispose(); setEnvs(out); setTimeout(() => advance(performance.now() / 1000, true), 300); });
  }, []);
  if (S) { const e = envs[S.hdri]; if (e) { scn.environment = e; scn.background = S.bg ? (HDR_RAW[S.hdri] || e) : null; } scn.environmentIntensity = NR ? S.env * XV('envx', 1) : S.env0; scn.backgroundIntensity = 1; }
  // Video re-creates <color attach="background"> every frame (a new THREE.Color each render) and R3F re-attaches it in the commit,
  // after this render-phase assignment: the first frame of each render chunk showed the HDRI sky and every later frame the pale colour
  // (frames 100, 200, 300 flashed in the first teabag animatic). Layout effects run after that attach, on every commit.
  useLayoutEffect(() => { if (S) { const e = envs[S.hdri]; if (e) scn.background = S.bg ? (HDR_RAW[S.hdri] || e) : null; } });
  // NEW RIG values: key direction = the HDRI sun (cached per HDRI), rim opposite it, window rects of the place (interiors), probe bake
  const hs = NR && envs[S!.hdri] ? hdriSun(S!.hdri, HDR_RAW[S!.hdri], LOOK_RIG.sunMinElev) : null, kd = hs ?? sd;
  if (hs) PREM.premSunDir.value.copy(hs);
  const keyP: V3 = [ox + kd.x * P.shadow.dist, kd.y * P.shadow.dist, oz + kd.z * P.shadow.dist], rimP: V3 = [-kd.x * LOOK_RIG.rimDist, LOOK_RIG.rimElev * LOOK_RIG.rimDist, -kd.z * LOOK_RIG.rimDist];
  const rects = useMemo(() => (NR && S0!.interior && place && WORLD_P ? windowRects(WORLD_P.places[place], LOOK_RIG.winDist) : []), [NR && S0!.interior, place]);
  for (const r of rects) { r.color.set(S!.key); r.intensity = S!.interior ? (S!.win ?? 0) * XV('win', 1) : 0; }
  const [, tick] = useState(0), hold = useRef<number | null>(null), baking = useRef(false);
  if (pend && hold.current === null) hold.current = delayRender('probe ' + pKey);   // the frame must not be captured before the probe is in the scene
  useFrame(() => {
    if (!pend || baking.current || !envs[S!.hdri]) return;
    const pl = WORLD_P!.places[place!], dyn = scn.children.filter((c) => c.name === 'dyn');
    if (!scn.children.some((c) => c.type === 'Group' && c.children.some((g) => g.type === 'Group' && g.children.length >= pl.objects.length / 2))) return;   // the place is not on screen yet
    baking.current = true;
    bakeProbe(pKey!, gl, scn, probePose(pl.origin, pl.objects), dyn).then(() => { tick((n) => n + 1); setTimeout(() => { advance(performance.now() / 1000, true); const h = hold.current; hold.current = null; baking.current = false; if (h !== null) continueRender(h); }, 200); },
      (e) => cancelRender(e));
  });
  const sun = mix(L.sun, '#6d86e8', k * (S ? 0 : 1)), amb = mix(L.amb, '#4a62c8', k * (S ? 0 : 1));
  const spot = extra.includes('spot') || extra.includes('spot2');
  spotT.position.set(...(extra.includes('spot2') ? [1.2, 0, 1.2] as V3 : [0, 0, 1.2] as V3));
  return (<>
    <primitive object={spotT} /><primitive object={keyT} /><primitive object={poolT} />
    {!NR && <>
    <ambientLight intensity={L.ambI + 0.3 * k} color={amb} />
    {/* sky = warm, floor bounce = teal tile / blue at night */}
    <hemisphereLight args={[mix(L.skyFill, '#4a62c0', k * (S ? 0 : 1)), mix(L.groundFill, '#141c40', k * (S ? 0 : 1)), L.hemiI + 0.1 * k * (S ? 0 : 1)]} />
    {/* key: high warm sun (open roof, so the facade only shades the front strip) */}
    <directionalLight position={sunP} target={keyT} intensity={L.sunI - 1.8 * k} color={sun} castShadow shadow-mapSize={[SM, SM]}
      shadow-camera-left={-SH} shadow-camera-right={SH} shadow-camera-top={SH} shadow-camera-bottom={-SH} shadow-camera-near={1} shadow-camera-far={P.shadow.far} shadow-bias={-0.0004} shadow-normalBias={0.03} shadow-radius={L.shadowRadius} />
    {/* rim / back light: cool in the day, ice-blue at night */}
    <directionalLight position={[ox - 4, 4, oz - 9]} intensity={L.rimI + 0.35 * k} color={mix(L.rim, '#7fa0ff', k * (S ? 0 : 1))} />
    {/* warm bounce from the floor side facing the camera */}
    <directionalLight position={[0, -2, 6]} intensity={L.bounceI * (1 - k)} color={L.bounce} />
    {S && S.accentI > 0 && <pointLight position={[ox + 1.4, 2.5, oz + 1.8]} intensity={S.accentI} distance={9} decay={1.6} color={S.accent} />}
    {spot && <spotLight position={[0.3, 3.4, 1.6]} target={spotT} angle={0.38} penumbra={0.9} intensity={70} color={'#fff0d4'} castShadow shadow-bias={-0.0004} />}
    {/* practical lamp pool for the blue evening */}
    {k > 0.02 && <spotLight position={[2.6, 3.0, 2.3]} target={poolT} angle={0.62} penumbra={1} decay={1.6} distance={9} intensity={22 * k} color={'#ffb35e'} />}
    {k > 0.02 && <pointLight position={[2.6, 2.6, 4.6]} intensity={4 * k} distance={7} color={'#7f9cff'} />}
    {k < 0.98 && <pointLight position={[0, 2.8, 1.5]} intensity={5 * (1 - k)} distance={9} color={'#ffcf8a'} />}
    {wk && !IN && <pointLight position={INTERIOR.warm} intensity={14} distance={9} decay={1.4} color={'#ffd9a0'} />}
    </>}
    {/* LIGHT RIG v6: key = HDRI sun (exteriors) or window rect lights (interiors); fill = the environment only (no ambient / hemisphere); rim opposite the key; world Practicals cast 1024 shadows;
        interiors add the baked LightProbe as diffuse GI */}
    {NR && !S!.interior && <>
      <directionalLight position={keyP} target={keyT} intensity={L.sunI} color={sun} castShadow shadow-mapSize={[SM, SM]}
        shadow-camera-left={-SH} shadow-camera-right={SH} shadow-camera-top={SH} shadow-camera-bottom={-SH} shadow-camera-near={1} shadow-camera-far={P.shadow.far} shadow-bias={-0.0004} shadow-normalBias={0.03} shadow-radius={L.shadowRadius} />
      <directionalLight position={rimP} intensity={L.rimI} color={L.rim} />
      {S!.accentI > 0 && <pointLight position={[ox + 1.4, 2.5, oz + 1.8]} intensity={S!.accentI} distance={9} decay={1.6} color={S!.accent} />}
    </>}
    {rects.map((r) => <primitive key={r.name} object={r} />)}
    {probe && <primitive object={probe} />}
    {IN && <spotLight position={INTERIOR.lamp} target={poolT} angle={0.95} penumbra={0.85} intensity={IN.lamp} distance={8} decay={1.5} color={'#ffcf8a'} castShadow shadow-bias={-0.0004} shadow-radius={4} />}
    {IN && <pointLight position={INTERIOR.lampPt} intensity={4} distance={5} decay={1.6} color={'#ffcf8a'} />}
    {/* COLOUR v2: cool daylight from the street side of the workshop (complementary to the warm lamp pool) */}
    {IN && IN.cool > 0 && <pointLight position={INTERIOR.cool} intensity={IN.cool} distance={8} decay={1.4} color={'#8eaaf0'} />}
  </>);
};

// ---------- fx: contact shadows, character halos, lamp glows, light shafts ----------
const addMat = (c: string, o: number, map: THREE.Texture) => new THREE.MeshBasicMaterial({color: c, map, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false});
const FX: React.FC<{f: number; people: {p: V3}[]; carts: {p: V3}[]; cam: THREE.Vector3}> = ({f, people, carts, cam}) => {
  const k = moodAt(f);
  const mats = useMemo(() => ({
    contact: new THREE.MeshBasicMaterial({color: '#0a0818', map: glowTex, transparent: true, opacity: 0.6, depthWrite: false, fog: false}),
    halo: addMat('#ffffff', 0.2, glowTex), lamp: addMat('#ffffff', 0.8, glowTex), shaft: addMat('#ffffff', 0.1, shaftTex),
  }), []);
  const H = LOOK_HALO[todAt(f)]; mats.halo.color.set(mix(H.color, '#7f9cff', k)); mats.halo.opacity = H.opacity + 0.1 * k;   // LOOK
  mats.lamp.color.set(mix('#ffd490', '#ffb060', k)); mats.lamp.opacity = 0.5 + 0.2 * k;
  mats.shaft.color.set(mix('#ffe0a8', '#6f8cff', k)); mats.shaft.opacity = 0.11 * (1 - k);
  mats.contact.opacity = 0.55 + 0.1 * k;
  const ry = (p: V3) => Math.atan2(cam.x - p[0], cam.z - p[2]);
  return (<>
    {carts.map((c, i) => <mesh key={'c' + i} geometry={plane} material={mats.contact} rotation={[-Math.PI / 2, 0, 0]} position={[c.p[0], 0.008, c.p[2]]} scale={[1.0, 0.7, 1]} renderOrder={1} />)}
    {people.map((p, i) => <group key={'p' + i}>
      <mesh geometry={plane} material={mats.contact} rotation={[-Math.PI / 2, 0, 0]} position={[p.p[0], 0.009, p.p[2]]} scale={[0.95, 0.55, 1]} renderOrder={1} />
      {!REAL && <mesh geometry={plane} material={mats.halo} rotation={[0, ry(p.p), 0]} position={[p.p[0] - Math.sin(ry(p.p)) * 0.12, 0.95, p.p[2] - Math.cos(ry(p.p)) * 0.12]} scale={[1.7, 2.3, 1]} renderOrder={-1} />}
    </group>)}
    {!REAL && LAMPS.map((l, i) => <mesh key={'l' + i} geometry={plane} material={mats.lamp} position={[l[0], l[1] - 0.12, l[2] + 0.2]} rotation={[0, ry(l), 0]} scale={1.3} />)}
    {!REAL && [[-0.9, -3], [0.7, -7], [0.2, 0]].map(([x, z], i) => <mesh key={'s' + i} geometry={plane} material={mats.shaft} position={[x, 1.8, z]} rotation={[0, 0.5, 0.28]} scale={[0.9, 4, 1]} />)}
  </>);
};

// ---------- post ----------
const GRADE_DAY: GradeParams = {ky: [0.02, 0.11, 0.25, 0.52, 0.8, 0.94, 1], sat: [1.05, 1.16, 1.0], tintS: [0.022, -0.012], tintM: [0.0, 0.006], tintH: [-0.012, 0.014], vig: [0.3, 0.42]};
const GRADE_NIGHT: GradeParams = {ky: [0.02, 0.1, 0.25, 0.5, 0.78, 0.93, 1], sat: [1.1, 1.0, 0.85], tintS: [0.05, -0.02], tintM: [0.045, -0.02], tintH: [0.015, 0.0], vig: [0.42, 0.36]};
const GRADE = GRADE_DAY;
// DOF: LensBlur after the ink pass; focus = the lens focus distance (cc.fd), cInf = thin-lens blur radius at infinity from the shot's
// focal length, f-stop and focus (camera/LENS.md), so subjects are sharp and the background softens as a real lens would.
const _sv = new THREE.Vector3();
const Post: React.FC<{k: number; focus: number; cInf: number; tod: ReturnType<typeof todAt>; anchor: THREE.Vector3; sc?: ReturnType<typeof sceneAt>; f: number; rf: number; focal: number}> = ({k, focus, cInf, tod, anchor, sc, f, rf, focal}) => {
  const {camera, scene} = useThree();
  const RP = !!sc && !X('oldgrade'), useLut = RP && !!SCENES && !X('nolut');   // REAL post (look.ts LOOK_REAL): HDR bloom, LUT per scene kind, vignette-only grade, frame-seeded grain, CA on long lenses
  const fx = useMemo(() => {
    const BL = RP ? LOOK_REAL.bloom : {...LOOK_BLOOM, levels: 6};   // the composer buffer is HalfFloat (@react-three/postprocessing default), bloom runs before tone mapping: threshold is in scene-linear HDR
    const b = new BloomEffect({blendFunction: BlendFunction.ADD, intensity: BL.intensity, luminanceThreshold: BL.threshold, luminanceSmoothing: BL.smoothing, mipmapBlur: true, levels: BL.levels, radius: BL.radius});   // LOOK
    const g = new GradeEffect(RP ? LOOK_REAL.grade : LOOK_GRADE.day, 1); g.black = RP ? [0, 0, 0] : LOOK_BLACK;
    const n = new NoiseEffect({blendFunction: BlendFunction.OVERLAY, premultiply: true}); n.blendMode.opacity.value = LOOK_NOISE;
    const tm = X('agx') || (REAL && !X('neutral') && !X('aces')) ? ToneMappingMode.AGX : X('aces') ? ToneMappingMode.ACES_FILMIC : X('reinhard') ? ToneMappingMode.REINHARD2 : ToneMappingMode.NEUTRAL;
    const A = LOOK_PREM.ao, ao = new AOPass(camera as THREE.PerspectiveCamera, {radius: XV('aor', A.radius), strength: XV('ao', A.strength), bias: 0.004, color: REAL ? '#000000' : A.color, scale: A.scale, gain: XV('aog', A.gain)});
    const cv = LOOK_COLOUR ? new ColourEffect(LOOK_COLOUR.day) : null;   // COLOUR v2 hue-aware vibrance (null = v5)
    const lutTex = newLutTexture(), lut = new LUT3DEffect(lutTex, {inputColorSpace: THREE.SRGBColorSpace}), ca = new ChromaticAberrationEffect({offset: new THREE.Vector2(0, 0), radialModulation: true, modulationOffset: 0.3}), grain = new GrainEffect(LOOK_REAL.grain);
    return {ao, ink: new InkPass(scene, camera as THREE.PerspectiveCamera), bloom: b, tone: new ToneMappingEffect({mode: tm}), grade: g, noise: n, lens: new LensBlur({maxCoC: 18, nearScale: 1.1}), cv, lut, lutTex, ca, grain};
  }, [camera, scene]);
  fx.lens.focus = Math.max(0.3, focus); fx.lens.cInf = cInf * LOOK_DOF.cInfScale * (sc ? sc.depth : 1);   // cInf = thin lens of the shot (camera.ts camAt: focal, fstop, focus distance)
  { const G0 = LOOK_GRADE[tod], sv = sc ? sc.sat : 1, cn = sc ? sc.contrast : 1;
    const G = sc ? {...G0, ky: G0.ky.map((y) => Math.min(1, Math.max(0, 0.5 + (y - 0.5) * cn))), sat: G0.sat.map((x) => x * sv) as [number, number, number]} : G0;
    fx.grade.set(RP ? LOOK_REAL.grade : {...G, sat: [G.sat[0], G.sat[1], XV('hsat', G.sat[2])]}, GRADE_NIGHT, sc ? 0 : k); } fx.bloom.intensity = ((RP ? LOOK_REAL.bloom.intensity : LOOK_BLOOM.intensity) + 0.25 * k) * (sc ? sc.bloom : 1);   // LOOK
  if (useLut) { const L = lutAt(f, SCENES!); fillLut(fx.lutTex, L.a, L.b, L.t); }
  fx.grain.amount = LOOK_REAL.grain; fx.grain.seed = rf % 4096;   // deterministic: a pure function of the render frame (all 4 motion-blur sub-frames share it)
  { const C = LOOK_REAL.ca, a = C.max * Math.min(1, Math.max(0, (focal - C.minFocal) / (C.maxFocal - C.minFocal))); fx.ca.offset.set(a, a); }   // lenses under 85 mm: exactly 0
  // PREMIUM experiments (values move to look.ts once chosen)
  const P = LOOK_PREM;
  PREM.premCookie.value.x = XV('cookie', P.cookie.strength); PREM.premCookie.value.y = XV('ck', P.cookie.tile); PREM.premMacro.value.x = XV('macro', P.macro); PREM.premMacro.value.w = XV('macroh', P.macroGround); PREM.premGround.value.x = XV('ground', P.ground);
  if (REAL) { PREM.premCookie.value.x = 0; PREM.premMacro.value.x = 0; }   // REAL: no painted sun blobs or albedo wobble on photo textures
  fx.ao.enabledAO = XV('ao', P.ao.strength) > 0; fx.ao.debug = XV('aodbg', 0);
  { camera.updateMatrixWorld(); _sv.copy(anchor).project(camera); }   // subject light pool follows the camera subject on screen
  fx.ao.set({subj: new THREE.Vector2(_sv.x * 0.5 + 0.5, _sv.y * 0.5 + 0.5), pool: [REAL ? 0 : XV('pool', P.pool.gain), REAL ? 0 : XV('edge', P.pool.edge), XV('poolr', P.pool.radius)], fg: [XV('fg', 0), 0.35, 0.85], focus, radius: Math.min(LOOK_PREM.ao.radius, 0.12 * focus)});   // AO radius follows the subject distance: a fixed 0.9 u blacked the lower half of a 3 cm bag filmed from 0.5 u
  fx.bloom.luminanceMaterial.threshold = XV('bt', RP ? LOOK_REAL.bloom.threshold : LOOK_BLOOM.threshold); fx.bloom.intensity *= XV('bi', 1);
  fx.ink.set(P.ink);
  if (fx.cv && LOOK_COLOUR) fx.cv.set(LOOK_COLOUR[tod]);
  if (X('nograde')) fx.grade.amount = 0; if (X('nolens')) fx.lens.cInf = 0; if (X('nonoise')) fx.noise.blendMode.opacity.value = 0; if (X('nobloom')) fx.bloom.intensity = 0;
  useEffect(() => () => { fx.ink.dispose(); fx.lens.dispose(); fx.ao.dispose(); }, [fx]);
  return useMemo(() => (
    <EffectComposer multisampling={XV("msaa", 4)}>
      {!X('noaopass') && (REAL && !X('oldao') ? <N8AO aoRadius={XV('n8r', 0.3)} distanceFalloff={1} intensity={XV('n8i', 2.5)} color="black" quality={TIER === 'preview' ? 'low' : 'high'} /> : <primitive object={fx.ao} dispose={null} />)}{!X('nobloom') && <primitive object={fx.bloom} dispose={null} />}{!X('noink') && !REAL && <primitive object={fx.ink} dispose={null} />}
      {!X('nolens') && <><primitive object={fx.lens.pre} dispose={null} /><primitive object={fx.lens.main} dispose={null} /></>}
      {!X('notone') && <primitive object={fx.tone} dispose={null} />}{!RP && fx.cv && !X('nocolour') && <primitive object={fx.cv} dispose={null} />}{useLut && <primitive object={fx.lut} dispose={null} />}{!X('nograde') && <primitive object={fx.grade} dispose={null} />}{RP && !X('noca') && <primitive object={fx.ca} dispose={null} />}{!X('nonoise') && (RP ? <primitive object={fx.grain} dispose={null} /> : <primitive object={fx.noise} dispose={null} />)}
    </EffectComposer>), [fx]);
};

// BLACK-FRAME GUARD: a frame whose canvas is all black passes every gate and shows only the HTML caption (21_microwave s16, 20_millends s10).
// After the composer has drawn, three 1-px rows of the canvas are read back; all of them black (<= 2/255) or a lost WebGL context ends the
// render with the shot, key and frame instead of a silent black still. Cost: three row reads. exp=noguard switches it off.
const Guard: React.FC<{tag: string}> = ({tag}) => {
  const gl = useThree((s) => s.gl);
  useEffect(() => { const c = gl.domElement, h = () => cancelRender(new Error(`render: WebGL context lost at ${tag}: the frame would be black (too many parallel renders / out of GPU memory?)`)); c.addEventListener('webglcontextlost', h); return () => c.removeEventListener('webglcontextlost', h); }, [gl]);
  useFrame(() => {
    if (X('noguard')) return; const g = gl.getContext(), w = g.drawingBufferWidth, h = g.drawingBufferHeight, px = new Uint8Array(w * 4); let m = 0;
    for (const y of [0.25, 0.5, 0.75]) { g.readPixels(0, Math.floor(h * y), w, 1, g.RGBA, g.UNSIGNED_BYTE, px); for (let i = 0; i < px.length; i++) if (i % 4 < 3 && px[i] > m) m = px[i]; }
    if (m <= 2) cancelRender(new Error(`render: black frame at ${tag}: the canvas has nothing drawn (camera inside geometry, NaN, lost context or a failed pass)`));
  }, 2);
  return null;
};

// ---------- captions (matched to Ricks Clips: 1-2 words (look/captions.ts), lowercase, white heavy + black outline, ~74px@1080 ascender 54px, centre 70 % height, hard swap) ----------
const Caption: React.FC<{f: number; width: number; height: number}> = ({f, width, height}) => {
  const t = f / 30; let ci = -1;
  for (let i = 0; i < CAPS.length; i++) if (WORDS[CAPS[i][0]][1] <= t) ci = i;
  if (ci < 0) return null;
  const [a, b] = CAPS[ci], end = WORDS[b][2] + 0.6, next = CAPS[ci + 1] ? WORDS[CAPS[ci + 1][0]][1] : 1e9;
  if (t > Math.min(end, next)) return null;
  const txt = WORDS.slice(a, b + 1).map((w) => w[0]).join(' ').replace(/["\u201d\u201c]/g, '').toLowerCase();
  const k = width / 1080;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: height * 0.703, transform: 'translateY(-50%)', textAlign: 'center',
      fontFamily: '"Archivo Black", Impact, sans-serif', fontSize: 74 * k, lineHeight: 1.1, color: '#fff', letterSpacing: 0.5 * k,
      WebkitTextStroke: `${11 * k}px #000`, paintOrder: 'stroke fill', textShadow: `0 ${4 * k}px 0 rgba(0,0,0,.5)`, padding: `0 ${50 * k}px`}}>{txt}</div>
  );
};

// ---------- main ----------
const fontsReady = typeof document !== 'undefined' ? document.fonts.load('400 80px "Archivo Black"').then(() => document.fonts.ready) : Promise.resolve();
/** the composition every video renders (story = @story) */
export const Video: React.FC = () => {
  const f = useCurrentFrame(), {width, height} = useVideoConfig();
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => { fontsReady.then(() => { setReady(true); continueRender(h); }); }, [h]);
  if (!ready) return null;
  // MOTION BLUR (REALISM_PLAN 1.9): composition prop `subframe` 0..3 renders the frame at time f + (k - 1.5) / 4 frames (180 deg shutter: -0.375 .. +0.375 frame);
  // tools/render.sh MB=1 renders the 4 passes, tools/motion_blur.py averages them. Everything timed (camera, staging, light, tod) takes this shifted time;
  // captions, cards and the grain seed keep the unshifted frame so they do not smear. Absent prop = the frame itself.
  const sf = (getInputProps() as any).subframe, rtf = sf === undefined ? f / 30 : (f + (+sf - 1.5) / 4) / 30;
  return <Inner f={warp(rtf) * 30} rt={rtf} fc={warp(f / 30) * 30} rf={f} width={width} height={height} />;
};
const Inner: React.FC<{f: number; rt: number; fc: number; rf: number; width: number; height: number}> = ({f, rt, fc, rf, width, height}) => {
  const d = useSetData(), st = stage(f), cc = camAt(rt), cam = cc.p, k = moodAt(f), fl = flashAt(rt), vel = velocities(f, st);
  const tod = todAt(f), SK = sceneAt(f, SCENES), FG = SK?.fog ? {color: SK.fog, near: SK.fogNear!, far: SK.fogFar!} : LOOK_FOG[tod];   // LOOK; a scene kind may set its own aerial-perspective fog
  setCharTint(new THREE.Color(LOOK_CHAR_TINT[tod]).lerp(new THREE.Color('#a3aedb'), k)); setCardLight(SK);   // cards take the scene's sky / ground / key colours and the sun shadow map
  { const sh = shotAt(f), sw = st.extra.includes('sunsweep') ? (sh.t - 0.5) * 2 : 0; setFaceLight(tod, k, sunOffset(LOOK_LIGHT[tod].sunOff, sw)); }   // engine v2
  const bg = new THREE.Color(LOOK_BG[tod]).lerp(new THREE.Color('#1a2350'), k), fogC = new THREE.Color(FG.color).lerp(new THREE.Color('#1a2350'), k);
  const voice = (getInputProps() as any).voice !== false, ots = (cc.setup as any).lx?.ots?.fg as string | undefined;   // the near person of an over-the-shoulder shot shows her back unless staging sets view
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {voice && AUDIO.voice && <Audio src={staticFile(AUDIO.voice)} />}
      {AUDIO.bed && <Audio src={staticFile(AUDIO.bed)} />}
      {/* light drift (a cloud passing): the references' brightness moves 6-13 Y' inside a shot, ours 3. exp=nodrift switches it off */}
      <div style={{position: 'absolute', inset: 0, filter: [cc.blur > 0.5 ? `blur(${cc.blur}px)` : '', X('nodrift') ? '' : `brightness(${(1 + 0.05 * Math.sin(2 * Math.PI * f / 30 / 3.1 + 0.7) + 0.03 * Math.sin(2 * Math.PI * f / 30 / 1.7)).toFixed(4)})`].filter(Boolean).join(' ') || undefined, transform: cc.blur > 0.5 ? `scale(${1 + cc.blur * 0.004})` : undefined}}>
      <ThreeCanvas width={width} height={height} shadows="percentage" gl={{antialias: false}} camera={{fov: 38, near: 0.05, far: 450}}>
        <color attach="background" args={[bg]} />
        {!X('nofog') && <fog attach="fog" args={[fogC, FG.near, FG.far]} />}
        <Rig c={cc} />
        {SK?.dome && <SkyDome dome={SK.dome} pos={cam} t={f / 30} />}
        <Lights f={f} extra={st.extra} at={cc.anchor} />
        <SetBefore d={d} f={f} st={st} cam={cam} vel={vel} tod={tod} />
        <group name="dyn">{st.people.map((p, i) => (!p.bg || Math.abs(p.p[0] - cam.x) < 32) && <Character key={i} c={ots === p.who && (!p.view || p.view === 'auto') ? {...p, view: 'back'} : p} f={f} cam={cam} vel={vel[i]} />)}</group>
        <SetAfter d={d} f={f} st={st} cam={cam} vel={vel} tod={tod} />
        <group name="dyn"><FX f={f} people={st.people} carts={st.carts} cam={cam} /></group>
        <Guard tag={`shot ${cc.shot} key ${cc.key} frame ${Math.round(rt * 30)}`} />
        <Post k={k} focus={cc.fd} cInf={cc.cInf} tod={tod} anchor={cc.anchor} sc={sceneAt(f, SCENES)} f={f} rf={rf} focal={focalOf(cc.fov)} />
      </ThreeCanvas>
      </div>
      {fl > 0 && <AbsoluteFill style={{backgroundColor: '#fff', opacity: fl}} />}
      <Cards cards={CARDS} />
      <Caption f={fc} width={width} height={height} />
    </AbsoluteFill>
  );
};

