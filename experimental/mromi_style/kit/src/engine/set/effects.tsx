// ENGINE set/effects: the effects kit (REFERENCE_QUALITY_PLAN phase C). The references carry an effect in about 3 of 4 shots: glints on metal and glass,
// sparks off a lit fuse, dust puffs, sweat and water drops. Two components cover them; both are plain world.json kit objects (`kit: "Glint"` /
// `kit: "Burst"`, p = where), draw no solid (boxOf returns null: nothing to frame or bump into) and are a PURE FUNCTION OF THE FRAME (render
// chunks run in separate processes and must agree: no Math.random, no state).
// All particles are additive (a point has no per-point alpha: a normal-blended fade would go black, not clear). HDR: colours are multiplied above 1 and drawn with toneMapped={false}, so the bloom pass (threshold 1.0) makes them glow. They are
// sprites / points, additive, depthWrite off.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {RS, type V3} from './kit';

const hs = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };   // deterministic hash 0..1
const fract = (x: number) => x - Math.floor(x);
const star = () => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!, m = 64;
  const ray = (len: number, w: number, a: number) => { g.save(); g.translate(m, m); g.rotate(a); const gr = g.createLinearGradient(-len, 0, len, 0); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(0, 0, len, w, 0, 0, 6.283); g.fill(); g.restore(); };
  ray(62, 3.2, 0); ray(62, 3.2, Math.PI / 2); ray(30, 2.4, Math.PI / 4); ray(30, 2.4, -Math.PI / 4);
  const core = g.createRadialGradient(m, m, 0, m, m, 22); core.addColorStop(0, 'rgba(255,255,255,1)'); core.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = core; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const dot = () => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 30);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.45, 'rgba(255,255,255,0.8)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };

/** a twinkling star glint on a shiny thing (a lens rim, a coin, a blade). p = where (kit units); size = star width (kit units, default 0.09);
 *  period = seconds per twinkle (default 1.4); phase 0..1 offsets it; on = [t0, t1] seconds when it shows (default always); c = colour; gain = HDR multiplier (default 5, bloom wants > 1). */
export const Glint: React.FC<{p: V3; size?: number; period?: number; phase?: number; on?: [number, number]; c?: string; gain?: number}> = ({p, size = 0.09, period = 1.4, phase = 0, on, c = '#fff6df', gain = 5}) => {
  const t = useCurrentFrame() / 30, tex = useMemo(star, []);
  const tw = Math.pow(Math.max(0, Math.sin(6.2832 * (t / period + phase))), 6), win = !on || (t >= on[0] && t < on[1]);
  const k = win ? tw : 0, col = useMemo(() => new THREE.Color(c), [c]);
  if (k < 0.02) return null;
  return (<sprite position={p} scale={[size * (0.55 + 0.6 * k), size * (0.55 + 0.6 * k), 1]}>
    <spriteMaterial map={tex} color={col.clone().multiplyScalar(gain * k)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} rotation={0.26 * Math.sin(t * 0.7 + phase * 6)} />
  </sprite>);
};

const KINDS = {
  //          speed range [m/s kit units], gravity (kit/s^2, + = up), life range s, colour, HDR gain, point size, blending
  spark: {v: [1.4, 3.6], g: -3.2, life: [0.5, 1.0], c: '#ffb04a', gain: 6, size: 0.075, add: true, cone: 1.0},
  puff:  {v: [0.25, 0.7], g: 0.05, life: [1.0, 1.7], c: '#d9cdb4', gain: 0.6, size: 0.42, add: true, cone: 1.4},
  drop:  {v: [0.6, 1.5], g: -3.6, life: [0.5, 0.9], c: '#d6ecff', gain: 2.2, size: 0.06, add: true, cone: 0.8},
} as const;
/** a burst of particles from p: spark (hot, bloomy, falls), puff (soft dust that rises and fades), drop (sweat / water, falls).
 *  at = seconds it fires; every = repeat period (omit = once); n = particle count (default 40); up = bias direction y (default 0.6 sparks/drops, 1 puff); spread = cone half-width 0..2.
 *  Nothing is drawn before `at` or after the longest life. */
export const Burst: React.FC<{p: V3; kind?: 'spark' | 'puff' | 'drop'; at?: number; every?: number; n?: number; up?: number; spread?: number; scale?: number; c?: string}> = ({p, kind = 'spark', at = 0, every, n = 40, up, spread, scale = 1, c}) => {
  const f = useCurrentFrame(), t = f / 30, K = KINDS[kind], tex = useMemo(dot, []);
  let age = t - at; if (every && age >= 0) age = age % every;
  const maxLife = K.life[1];
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const pos = useMemo(() => new Float32Array(n * 3), [n]), col = useMemo(() => new Float32Array(n * 3), [n]);
  const base = useMemo(() => new THREE.Color(c ?? K.c), [c, K.c]);
  if (age < 0 || age > maxLife) return null;
  const cone = (spread ?? K.cone), ub = up ?? (kind === 'puff' ? 1 : 0.6), seed = Math.floor(every ? (t - at) / every : 0) * 17.3;
  for (let i = 0; i < n; i++) {
    const a = hs(i * 3.1 + seed) * 6.2832, e = (hs(i * 5.7 + seed) - 0.3) * cone, sp = (K.v[0] + (K.v[1] - K.v[0]) * hs(i * 7.9 + seed)) * RS * scale, life = K.life[0] + (K.life[1] - K.life[0]) * hs(i * 9.3 + seed);
    const vx = Math.cos(a) * Math.cos(e) * sp, vz = Math.sin(a) * Math.cos(e) * sp, vy = (Math.sin(e) * 0.5 + ub) * sp, g = K.g * RS * scale;
    pos[i * 3] = vx * age; pos[i * 3 + 1] = vy * age + 0.5 * g * age * age; pos[i * 3 + 2] = vz * age;
    const fade = age > life ? 0 : Math.pow(1 - age / life, 1.3), v = fade * K.gain * (K.add ? 1 : 0.5 + 0.5 * fade);
    col[i * 3] = base.r * v; col[i * 3 + 1] = base.g * v; col[i * 3 + 2] = base.b * v;
  }
  geo.setAttribute('position', new THREE.BufferAttribute(pos.slice(), 3)); geo.setAttribute('color', new THREE.BufferAttribute(col.slice(), 3));
  return (<points position={p} geometry={geo} frustumCulled={false}>
    <pointsMaterial map={tex} vertexColors size={K.size * scale} sizeAttenuation transparent depthWrite={false} blending={K.add ? THREE.AdditiveBlending : THREE.NormalBlending} toneMapped={!K.add} opacity={K.add ? 1 : 0.85} alphaTest={0.01} />
  </points>);
};
