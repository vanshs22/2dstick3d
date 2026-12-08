// ENGINE set/props: built story props for the world plan (kit names Pouch, Teacup, Sign, Shelves, ShopFront). Each stands on p
// (bottom centre) except Sign (p = centre, hung on a wall). Sizes in kit units. A story noun must be one of these or a model: a bare
// Bx/Cyl read as a white cube and a pink cylinder in the first tea-bag animatic (plan_lint bare_prop).
// boxOf() gives each one's bounding box for the camera (PROPS) and the SUPPORT gate.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {cv, RS, type V3} from './kit';

const M = (c: string, r = 0.6, e?: string, ei = 0) => <meshStandardMaterial color={c} roughness={r} emissive={e ?? '#000000'} emissiveIntensity={ei} />;

/** a small silk tea sachet: a drawstring-bag outline (flat bottom, round belly, narrow neck, gathered frill) with a string and a small
 *  paper tag. h = height (kit units, default 0.05). A ball with a cone neck read as a garlic bulb, and its round bottom looked
 *  like it floated over the crate (tea-bag reviews 1 and 2). */
const BAG = [[0, 0], [0.26, 0.01], [0.36, 0.08], [0.4, 0.24], [0.36, 0.44], [0.24, 0.6], [0.1, 0.71], [0.085, 0.76], [0.16, 0.86], [0.24, 0.97], [0.22, 1.0]];
export const Pouch: React.FC<{p: V3; h?: number; c?: string; ry?: number; tag?: boolean}> = ({p, h = 0.05, c = '#efe4cc', ry = 0, tag = true}) => {
  const g = useMemo(() => new THREE.LatheGeometry(BAG.map(([x, y]) => new THREE.Vector2(x * h, y * h)), 28), [h]);
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh scale={[1, 1, 0.7]} castShadow receiveShadow><primitive object={g} attach="geometry" /><meshStandardMaterial color={c} roughness={0.5} side={THREE.DoubleSide} /></mesh>
    <mesh position={[0, h * 0.735, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 0.7, 1]}><torusGeometry args={[h * 0.1, h * 0.022, 8, 20]} />{M('#b0452c', 0.7)}</mesh>
    {tag && <>
      <mesh position={[h * 0.28, h * 0.55, 0]} rotation={[0, 0, -0.7]}><cylinderGeometry args={[h * 0.008, h * 0.008, h * 0.45, 6]} />{M('#d8cfbf', 0.9)}</mesh>
      <mesh position={[h * 0.48, h * 0.34, h * 0.02]} castShadow><boxGeometry args={[h * 0.16, h * 0.2, h * 0.01]} />{M('#f2ead8', 0.8)}</mesh>
      <mesh position={[h * 0.48, h * 0.39, h * 0.026]}><boxGeometry args={[h * 0.16, h * 0.05, h * 0.002]} />{M('#c8402e', 0.6)}</mesh></>}
  </group>);
};

/** a porcelain cup of dark tea on a saucer, with a handle. r = cup radius, h = cup height (kit units). bagAt = seconds from which
 *  a Pouch sits in the tea (its tag hangs over the rim), or omitted for none */
export const Teacup: React.FC<{p: V3; r?: number; h?: number; ry?: number; bagAt?: number}> = ({p, r = 0.035, h = 0.055, ry = 0, bagAt}) => {
  const t = useCurrentFrame() / 30, sink = bagAt === undefined ? -1 : Math.min(1, Math.max(0, (t - bagAt) / 0.4));
  const wall = useMemo(() => new THREE.LatheGeometry([0.55, 0.62, 0.8, 0.95, 1.0, 1.0].map((x, i) => new THREE.Vector2(x * r, (i / 5) * h)), 32), [r, h]);
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, h * 0.04, 0]} castShadow receiveShadow><cylinderGeometry args={[r * 1.6, r * 1.3, h * 0.08, 32]} />{M('#f4f1ea', 0.25)}</mesh>
    <mesh position={[0, h * 0.08, 0]} castShadow receiveShadow><primitive object={wall} attach="geometry" /><meshStandardMaterial color="#f7f4ee" roughness={0.25} side={THREE.DoubleSide} /></mesh>
    <mesh position={[0, h * 0.08 + h * 0.97, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[r * 1.0, r * 0.06, 6, 32]} />{M('#3e5fa8', 0.4)}</mesh>
    <mesh position={[0, h * 0.08 + h * 0.8, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[r * 0.93, 32]} />{M('#5a2e14', 0.15)}</mesh>
    <mesh position={[r * 0.98, h * 0.08 + h * 0.55, 0]} rotation={[0, 0, -Math.PI / 2]}><torusGeometry args={[h * 0.22, r * 0.12, 8, 16, Math.PI]} />{M('#f7f4ee', 0.25)}</mesh>
    {sink >= 0 && <group position={[0, h * 0.08 + h * (0.95 - 0.35 * sink), 0]}><Pouch p={[0, 0, 0]} h={h * 0.7} tag={false} />
      <mesh position={[-r * 0.5, h * 0.5, 0]} rotation={[0, 0, 0.7]}><cylinderGeometry args={[h * 0.01, h * 0.01, h * 0.8, 6]} />{M('#d8cfbf', 0.9)}</mesh>
      <mesh position={[-r * 1.25, -h * 0.05, 0]} castShadow><boxGeometry args={[h * 0.25, h * 0.3, h * 0.02]} />{M('#c8402e', 0.6)}</mesh></group>}
  </group>);
};

/** a wooden side chair, built so it reads at any size: seat board, four legs, a back with two slats. It faces local +z (ry turns
 *  it). seat = seat-top height in real m (default 0.45), back = back-top height in real m (default 0.9). The Poly Haven chair,
 *  scaled from a 2.27 m mesh, drew as a thin dark frame nobody could see behind the sitter (tea-bag review 3). */
export const Chair: React.FC<{p: V3; ry?: number; seat?: number; back?: number; c?: string}> = ({p, ry = 0, seat = 0.45, back = 0.9, c = '#8a5a34'}) => {
  const st = seat * RS, bt = back * RS, w = 0.42 * RS, d = 0.4 * RS, th = 0.035 * RS, lg = 0.035 * RS;
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, st - th / 2, 0]} castShadow receiveShadow><boxGeometry args={[w, th, d]} />{M(c, 0.55)}</mesh>
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <mesh key={i} position={[a * (w / 2 - lg), (st - th) / 2, b * (d / 2 - lg)]} castShadow><boxGeometry args={[lg, st - th, lg]} />{M(c, 0.6)}</mesh>)}
    {[-1, 1].map((a, i) => <mesh key={'b' + i} position={[a * (w / 2 - lg), (st + bt) / 2, -d / 2 + lg / 2]} castShadow><boxGeometry args={[lg, bt - st, lg]} />{M(c, 0.6)}</mesh>)}
    {[0.55, 0.85].map((k, i) => <mesh key={'s' + i} position={[0, st + (bt - st) * k, -d / 2 + lg / 2]} castShadow><boxGeometry args={[w, (bt - st) * 0.14, lg * 0.8]} />{M(c, 0.55)}</mesh>)}
  </group>);
};

/** a small square cafe table: top slab and four legs. s = [w, d] real m (default 0.7 x 0.7), h = top height real m (default 0.75) */
export const CafeTable: React.FC<{p: V3; ry?: number; s?: [number, number]; h?: number; c?: string}> = ({p, ry = 0, s = [0.7, 0.7], h = 0.75, c = '#7a4a2c'}) => {
  const W = s[0] * RS, D = s[1] * RS, H = h * RS, th = 0.04 * RS, lg = 0.045 * RS;
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, H - th / 2, 0]} castShadow receiveShadow><boxGeometry args={[W, th, D]} />{M(c, 0.45)}</mesh>
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <mesh key={i} position={[a * (W / 2 - lg), (H - th) / 2, b * (D / 2 - lg)]} castShadow><boxGeometry args={[lg, H - th, lg]} />{M(c, 0.55)}</mesh>)}
  </group>);
};

/** deterministic 0..1 noise (no Math.random: every frame is a pure function of the frame number) */
const hs = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/** dust in the air of a lit room: n motes in a box (p = centre, s = [w, h, d] kit units), drifting 12-40 mm/s (a third sinking),
 *  each swaying on its own phase; additive and brighter near the light. A pure function of the frame. Idea from the 3d-animator
 *  skill (light.md): at 2-6 mm/s motes looked frozen at phone size; keep them off the lens. */
export const Dust: React.FC<{p: V3; s: [number, number, number]; n?: number; c?: string; size?: number; o?: number}> = ({p, s, n = 260, c = '#ffd9a0', size = 0.012, o = 0.55}) => {
  const t = useCurrentFrame() / 30, geo = useMemo(() => new THREE.BufferGeometry(), []);
  const pos = useMemo(() => new Float32Array(n * 3), [n]);
  for (let i = 0; i < n; i++) {
    const v = (0.012 + 0.028 * hs(i * 3.1)) * RS * (hs(i * 7.7) < 0.33 ? -1 : 1), ph = hs(i * 5.3) * 6.283;
    const y = ((hs(i * 1.9) * s[1] + v * t) % s[1] + s[1]) % s[1];
    pos[i * 3] = (hs(i * 2.3) - 0.5) * s[0] + 0.02 * Math.sin(t * 0.5 + ph);
    pos[i * 3 + 1] = y - s[1] / 2;
    pos[i * 3 + 2] = (hs(i * 4.1) - 0.5) * s[2] + 0.02 * Math.cos(t * 0.4 + ph);
  }
  geo.setAttribute('position', new THREE.BufferAttribute(pos.slice(), 3));
  return (<points position={p} geometry={geo}><pointsMaterial color={c} size={size} sizeAttenuation transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} /></points>);
};

/** a practical light you can see: a small bulb or flame that blooms (colour above 1) and a real warm point light that pools on
 *  what is near it. p = the flame or bulb position. i = light intensity, d = reach (kit units) */
export const Practical: React.FC<{p: V3; c?: string; i?: number; d?: number; r?: number}> = ({p, c = '#ffb36b', i = 3, d = 2.4, r = 0.018}) => (
  <group position={p}>
    <mesh><sphereGeometry args={[r, 12, 8]} /><meshBasicMaterial color={new THREE.Color(c).multiplyScalar(3)} toneMapped={false} /></mesh>
    <pointLight intensity={i} distance={d} decay={1.6} color={c} castShadow={false} />
  </group>);

/** a painted sign board (shop name) hung on a wall: p = centre, s = [w, h] (kit units). glow lights it from within at night */
export const Sign: React.FC<{p: V3; s: [number, number]; text: string; ry?: number; bg?: string; fg?: string; glow?: number}> = ({p, s, text, ry = 0, bg = '#1f3b2c', fg = '#f2d58a', glow = 0}) => {
  const tex = useMemo(() => cv(1024, Math.round(1024 * s[1] / s[0]), (g) => {
    const W = 1024, H = g.canvas.height; g.fillStyle = bg; g.fillRect(0, 0, W, H); g.strokeStyle = fg; g.lineWidth = H * 0.05; g.strokeRect(H * 0.08, H * 0.08, W - H * 0.16, H - H * 0.16);
    let px = H * 0.5; g.font = `bold ${px}px Georgia, serif`; while (g.measureText(text).width > W * 0.86 && px > 8) { px -= 2; g.font = `bold ${px}px Georgia, serif`; }   // fit the board
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, W / 2, H * 0.53); }), [text, s[0], s[1], bg, fg]);
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh castShadow><boxGeometry args={[s[0], s[1], 0.03]} />{M('#3a2a1c', 0.7)}</mesh>
    <mesh position={[0, 0, 0.016]}><planeGeometry args={s} /><meshStandardMaterial map={tex} roughness={0.6} emissive="#ffffff" emissiveMap={tex} emissiveIntensity={glow} /></mesh>
  </group>);
};

const TIN = ['#b0452c', '#2f5d8a', '#d4a43a', '#3f7a4f', '#7a3f6a', '#c8702e'];
/** a wooden shelf unit full of tea tins and boxes: p = bottom centre, s = [w, h, d] (kit units), n = shelf boards */
export const Shelves: React.FC<{p: V3; s: [number, number, number]; n?: number; ry?: number}> = ({p, s: [w, h, d], n = 4, ry = 0}) => {
  const wood = '#6b4429', boards = Array.from({length: n}, (_, i) => 0.06 + (i * (h - 0.1)) / n);
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, h / 2, -d / 2 + 0.01]} receiveShadow><boxGeometry args={[w, h, 0.02]} />{M('#4e3220', 0.8)}</mesh>
    {[-1, 1].map((k) => <mesh key={k} position={[k * (w / 2 - 0.015), h / 2, 0]} castShadow><boxGeometry args={[0.03, h, d]} />{M(wood, 0.7)}</mesh>)}
    {boards.map((y, i) => <group key={i}>
      <mesh position={[0, y, 0]} castShadow receiveShadow><boxGeometry args={[w, 0.025, d]} />{M(wood, 0.7)}</mesh>
      {Array.from({length: Math.floor((w - 0.06) / 0.075)}, (_, j) => { const x = -w / 2 + 0.06 + j * 0.075, c = TIN[(i * 3 + j * 5) % TIN.length], tall = (i + j) % 3 === 0;
        return tall ? <mesh key={j} position={[x, y + 0.0125 + 0.06, 0]} castShadow><boxGeometry args={[0.055, 0.12, d * 0.6]} />{M(c, 0.5)}</mesh>
          : <mesh key={j} position={[x, y + 0.0125 + 0.045, 0]} castShadow><cylinderGeometry args={[0.028, 0.028, 0.09, 16]} />{M(c, 0.35)}</mesh>; })}
    </group>)}
  </group>);
};

/** a shop front set into a street wall: a lit display window with tins, a door with a warm glass panel, an awning and a name board.
 *  p = bottom centre of the front, s = [w, h] (kit units); the front faces +z. lit = night (the window and door glow) */
export const ShopFront: React.FC<{p: V3; s: [number, number]; name: string; ry?: number; lit?: boolean; wall?: string}> = ({p, s: [w, h], name, ry = 0, lit = false, wall = '#6d4a3a'}) => {
  const win = w * 0.5, dw = w * 0.22, gl = lit ? '#ffcf8a' : '#3a4a5a';
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, h / 2, -0.06]} receiveShadow castShadow><boxGeometry args={[w, h, 0.12]} />{M(wall, 0.85)}</mesh>
    <mesh position={[-w / 2 + 0.08 + win / 2, 0.15 + h * 0.22, 0.005]}><boxGeometry args={[win, h * 0.42, 0.02]} />{M(gl, 0.2, gl, lit ? 0.9 : 0)}</mesh>
    {Array.from({length: 7}, (_, j) => <mesh key={j} position={[-w / 2 + 0.14 + j * (win - 0.1) / 6, 0.2, 0.03]} castShadow><cylinderGeometry args={[0.03, 0.03, 0.09, 12]} />{M(TIN[j % TIN.length], 0.4)}</mesh>)}
    <mesh position={[-w / 2 + 0.08 + win / 2, 0.15, 0.04]} castShadow><boxGeometry args={[win + 0.04, 0.03, 0.1]} />{M('#3a2a1c', 0.7)}</mesh>
    <mesh position={[w / 2 - 0.1 - dw / 2, h * 0.33, 0.01]} castShadow><boxGeometry args={[dw, h * 0.66, 0.04]} />{M('#2c4a36', 0.6)}</mesh>
    <mesh position={[w / 2 - 0.1 - dw / 2, h * 0.45, 0.035]}><boxGeometry args={[dw * 0.6, h * 0.25, 0.01]} />{M(gl, 0.2, gl, lit ? 1.0 : 0)}</mesh>
    <mesh position={[w / 2 - 0.1 - dw * 0.2, h * 0.3, 0.05]}><sphereGeometry args={[0.012, 8, 8]} />{M('#d4a43a', 0.3)}</mesh>
    <mesh position={[0, h * 0.74, 0.16]} rotation={[0.5, 0, 0]} castShadow><boxGeometry args={[w * 0.96, 0.02, 0.36]} />{M('#a8322a', 0.7)}</mesh>
    <Sign p={[0, h * 0.86, 0.02]} s={[w * 0.7, h * 0.12]} text={name} glow={lit ? 0.5 : 0} />
    {lit && <pointLight position={[-w / 4, h * 0.3, 0.4]} intensity={4} distance={2.2} decay={1.6} color="#ffbf70" />}
  </group>);
};

/** bounding box [centre, size] of a built prop (kit units), for the camera's PROPS and the SUPPORT gate */
export function boxOf(kit: string, p: V3, P: Record<string, any>): [V3, V3] | null {
  if (kit === 'Pouch') { const h = P.h ?? 0.05; return [[p[0], p[1] + h / 2, p[2]], [h * 0.8, h, h * 0.56]]; }
  if (kit === 'Teacup') { const r = P.r ?? 0.035, h = (P.h ?? 0.055) * 1.08; return [[p[0], p[1] + h / 2, p[2]], [r * 3.2, h, r * 3.2]]; }
  if (kit === 'Sign') return [p, [P.s[0], P.s[1], 0.03]];
  if (kit === 'Dust' || kit === 'Practical') return null;   // air and light: nothing to frame, stand on or bump into
  if (kit === 'Chair') { const h = (P.back ?? 0.9) * RS; return [[p[0], p[1] + h / 2, p[2]], [0.42 * RS, h, 0.4 * RS]]; }
  if (kit === 'CafeTable') { const s = P.s ?? [0.7, 0.7], h = (P.h ?? 0.75) * RS; return [[p[0], p[1] + h / 2, p[2]], [s[0] * RS, h, s[1] * RS]]; }
  if (kit === 'Shelves') return [[p[0], p[1] + P.s[1] / 2, p[2]], P.s];
  if (kit === 'ShopFront') return [[p[0], p[1] + P.s[1] / 2, p[2]], [P.s[0], P.s[1], 0.4]];
  return null;
}
