// ENGINE set/props: built story props for the world plan (kit names Pouch, Teacup, Sign, Shelves, ShopFront). Each stands on p
// (bottom centre) except Sign (p = centre, hung on a wall). Sizes in kit units. A story noun must be one of these or a model: a bare
// Bx/Cyl read as a white cube and a pink cylinder in the first tea-bag animatic (plan_lint bare_prop).
// boxOf() gives each one's bounding box for the camera (PROPS) and the SUPPORT gate.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {cv, RS, Bx, type V3} from './kit';
import {NEWRIG, LOOK_RIG, X} from '../look/look';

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
 *  a Pouch sinks into the tea, below the rim (its string and tag hang over it), or omitted for none */
export const Teacup: React.FC<{p: V3; r?: number; h?: number; ry?: number; bagAt?: number}> = ({p, r = 0.035, h = 0.055, ry = 0, bagAt}) => {
  const t = useCurrentFrame() / 30, sink = bagAt === undefined ? -1 : Math.min(1, Math.max(0, (t - bagAt) / 0.4));
  const wall = useMemo(() => new THREE.LatheGeometry([0.55, 0.62, 0.8, 0.95, 1.0, 1.0].map((x, i) => new THREE.Vector2(x * r, (i / 5) * h)), 32), [r, h]);
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, h * 0.04, 0]} castShadow receiveShadow><cylinderGeometry args={[r * 1.6, r * 1.3, h * 0.08, 32]} />{M('#f4f1ea', 0.25)}</mesh>
    <mesh position={[0, h * 0.08, 0]} castShadow receiveShadow><primitive object={wall} attach="geometry" /><meshStandardMaterial color="#f7f4ee" roughness={0.25} side={THREE.DoubleSide} /></mesh>
    <mesh position={[0, h * 0.08 + h * 0.97, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[r * 1.0, r * 0.06, 6, 32]} />{M('#3e5fa8', 0.4)}</mesh>
    <mesh position={[0, h * 0.08 + h * 0.8, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[r * 0.93, 32]} />{M('#5a2e14', 0.15)}</mesh>
    <mesh position={[r * 0.98, h * 0.08 + h * 0.55, 0]} rotation={[0, 0, -Math.PI / 2]}><torusGeometry args={[h * 0.22, r * 0.12, 8, 16, Math.PI]} />{M('#f7f4ee', 0.25)}</mesh>
    {sink >= 0 && <group position={[0, h * 0.08 + h * (0.95 - 0.6 * sink), 0]}><Pouch p={[0, 0, 0]} h={h * 0.7} tag={false} />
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
    <Bx p={[0, st - th / 2, 0]} s={[w, th, d]} c={c} pbr={['wood', 0.5]} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <mesh key={i} position={[a * (w / 2 - lg), (st - th) / 2, b * (d / 2 - lg)]} castShadow><boxGeometry args={[lg, st - th, lg]} />{M(c, 0.6)}</mesh>)}
    {[-1, 1].map((a, i) => <mesh key={'b' + i} position={[a * (w / 2 - lg), (st + bt) / 2, -d / 2 + lg / 2]} castShadow><boxGeometry args={[lg, bt - st, lg]} />{M(c, 0.6)}</mesh>)}
    {[0.55, 0.85].map((k, i) => <mesh key={'s' + i} position={[0, st + (bt - st) * k, -d / 2 + lg / 2]} castShadow><boxGeometry args={[w, (bt - st) * 0.14, lg * 0.8]} />{M(c, 0.55)}</mesh>)}
  </group>);
};

/** a small square cafe table: top slab and four legs. s = [w, d] real m (default 0.7 x 0.7), h = top height real m (default 0.75) */
export const CafeTable: React.FC<{p: V3; ry?: number; s?: [number, number]; h?: number; c?: string}> = ({p, ry = 0, s = [0.7, 0.7], h = 0.75, c = '#7a4a2c'}) => {
  const W = s[0] * RS, D = s[1] * RS, H = h * RS, th = 0.04 * RS, lg = 0.045 * RS;
  return (<group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, H - th / 2, 0]} s={[W, th, D]} c={c} pbr={['wood', 0.5]} />   {/* wood grain: a flat colour read as an orange slab in the cup close-ups */}
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <Bx key={i} p={[a * (W / 2 - lg), (H - th) / 2, b * (D / 2 - lg)]} s={[lg, H - th, lg]} c={c} pbr={['wood', 0.5]} />)}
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
/** every Practical casts a 1024 shadow map in the final tier (REALISM_PLAN 1.3; none in preview, X('nopshadow') / X('oldrig') switch it off); sh=false for a light that sits
 *  behind a wall on purpose (a window glow outside the pane) */
export const Practical: React.FC<{p: V3; c?: string; i?: number; d?: number; r?: number; sh?: boolean}> = ({p, c = '#ffb36b', i = 3, d = 2.4, r = 0.018, sh = true}) => {
  const MS = LOOK_RIG.practicalMap, on = NEWRIG && sh && !X('nopshadow');
  return (<group position={p}>
    <mesh><sphereGeometry args={[r, 12, 8]} /><meshBasicMaterial color={new THREE.Color(c).multiplyScalar(3)} toneMapped={false} /></mesh>
    <pointLight intensity={i} distance={d} decay={1.6} color={c} castShadow={on} shadow-mapSize={[MS, MS]} shadow-bias={-0.0006} shadow-normalBias={0.02} shadow-camera-near={0.08} />
  </group>);
};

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


/** ---- second kit of built props (real metres in, kit units out). Every one stands on p (bottom centre) and faces local +z unless
 *  noted. Built from the shapes of the real thing so a close-up reads: a Car has wheels, glass and lamps, a Stove has burners, knobs and
 *  an oven door, a Plate has a rim, a CoffeePot has glass and a handle (first batch of new stories: potato chip, speeding ticket,
 *  frisbee, coffee-pot webcam). */
const ring = (r: number, w: number, a = 24) => <torusGeometry args={[r, w, 8, a]} />;

/** a car, nose along local +x. style 'old' = an open 1890s horseless carriage (tall thin wheels, bench seat, brass lamp);
 *  'modern' = a sedan (low body, cabin with glass, bumpers). c = body colour. Real size: old 2.6 x 1.3 m, modern 4.2 x 1.8 m. */
export const Car: React.FC<{p: V3; ry?: number; style?: 'old' | 'modern'; c?: string}> = ({p, ry = 0, style = 'modern', c}) => {
  const k = RS, old = style === 'old', col = c ?? (old ? '#2a2a30' : '#b02a2a');
  const L = (old ? 2.6 : 4.2) * k, W = (old ? 1.3 : 1.8) * k, wr = (old ? 0.4 : 0.33) * k, ww = (old ? 0.06 : 0.22) * k;
  const wheel = (x: number, z: number, i: number) => (<group key={i} position={[x, wr, z]}>
    <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>{<cylinderGeometry args={[wr, wr, ww, 28]} />}{M(old ? '#6a4a2a' : '#151515', 0.85)}</mesh>
    <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[wr * 0.55, wr * 0.55, ww * 1.04, 20]} />{M(old ? '#b8b0a0' : '#aab0b8', 0.35)}</mesh>
    {old && [0, 1, 2, 3].map((j) => <mesh key={j} rotation={[0, 0, (j * Math.PI) / 4]}><boxGeometry args={[wr * 1.9, 0.012 * k, 0.014 * k]} />{M('#6a4a2a', 0.8)}</mesh>)}</group>);
  const wx = L * 0.32, wz = W / 2 - ww / 2;
  if (old) return (<group position={p} rotation={[0, ry, 0]}><group rotation={[0, -Math.PI / 2, 0]} position={[0, 0, 0]}><group position={[L * 0.12, 0, 0]}>   {/* nose +z at ry 0 (as Chair); the bench centre is the origin, so a seat contact and a path put the driver in the seat */}
    {[[-wx, -wz], [-wx, wz], [wx, -wz], [wx, wz]].map(([x, z], i) => wheel(x, z, i))}
    <Bx p={[0, 0.3 * k, 0]} s={[L * 0.92, 0.06 * k, W * 0.78]} c={col} pbr={['cab', 1]} />   {/* open cockpit: a floor board and two low rails, so a driver's legs show */}
    {[-1, 1].map((a) => <Bx key={a} p={[0, 0.42 * k, a * W * 0.37]} s={[L * 0.92, 0.2 * k, 0.05 * k]} c={col} pbr={['cab', 1]} />)}
    <Bx p={[L * 0.3, 0.55 * k, 0]} s={[L * 0.34, 0.5 * k, W * 0.72]} c={col} pbr={['cab', 1]} />
    <Bx p={[-L * 0.12, 0.4 * k, 0]} s={[L * 0.4, 0.1 * k, W * 0.7]} c="#5a3a22" />
    <Bx p={[-L * 0.34, 1.12 * k, 0]} s={[0.1 * k, 0.5 * k, W * 0.7]} c="#5a3a22" />
    <mesh position={[L * 0.12, 1.12 * k, 0]} rotation={[0, 0, -0.3]}><cylinderGeometry args={[0.012 * k, 0.012 * k, 0.55 * k, 8]} />{M('#9a9a9a', 0.4)}</mesh>
    {[-1, 1].map((a) => <mesh key={a} position={[L * 0.49, 0.86 * k, a * W * 0.28]} castShadow><sphereGeometry args={[0.07 * k, 14, 10]} />{M('#d9b24a', 0.25, '#ffd070', 0.8)}</mesh>)}
  </group></group></group>);
  return (<group position={p} rotation={[0, ry, 0]}><group rotation={[0, -Math.PI / 2, 0]}>
    {[[-wx * 1.15, -wz], [-wx * 1.15, wz], [wx * 1.15, -wz], [wx * 1.15, wz]].map(([x, z], i) => wheel(x, z, i))}
    <Bx p={[0, 0.55 * k, 0]} s={[L, 0.55 * k, W * 0.96]} c={col} pbr={['cab', 1]} />
    <Bx p={[-L * 0.05, 1.05 * k, 0]} s={[L * 0.52, 0.5 * k, W * 0.86]} c={col} pbr={['cab', 1]} />
    {[-1, 1].map((a) => <mesh key={a} position={[-L * 0.05, 1.07 * k, a * (W * 0.431 + 0.002)]}><boxGeometry args={[L * 0.44, 0.34 * k, 0.004]} />{M('#1c2b3c', 0.1)}</mesh>)}
    <mesh position={[L * 0.2, 1.07 * k, 0]}><boxGeometry args={[0.004, 0.34 * k, W * 0.78]} />{M('#1c2b3c', 0.1)}</mesh>
    {[-1, 1].map((a) => <mesh key={'h' + a} position={[L * 0.5, 0.62 * k, a * W * 0.33]}><boxGeometry args={[0.02 * k, 0.12 * k, 0.26 * k]} />{M('#fff4cc', 0.2, '#fff4cc', 0.9)}</mesh>)}
    {[-1, 1].map((a) => <mesh key={'t' + a} position={[-L * 0.5, 0.62 * k, a * W * 0.33]}><boxGeometry args={[0.02 * k, 0.1 * k, 0.24 * k]} />{M('#c01818', 0.3, '#c01818', 0.5)}</mesh>)}
    <Bx p={[L * 0.5, 0.35 * k, 0]} s={[0.08 * k, 0.1 * k, W * 0.95]} c="#b8bcc2" />
    <Bx p={[-L * 0.5, 0.35 * k, 0]} s={[0.08 * k, 0.1 * k, W * 0.95]} c="#b8bcc2" />
  </group></group>);
};

/** a kitchen range: white enamel body, hob with four burner rings, front knobs and an oven door with a handle. s = [w, d] real m, h = hob height */
export const Stove: React.FC<{p: V3; ry?: number; s?: [number, number]; h?: number; lit?: boolean}> = ({p, ry = 0, s = [0.8, 0.62], h = 0.9, lit = false}) => {
  const W = s[0] * RS, D = s[1] * RS, H = h * RS, t = 0.03 * RS;
  return (<group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, H / 2 - t / 2, 0]} s={[W, H - t, D]} c="#e8e6e0" />
    <Bx p={[0, H - t / 2, 0]} s={[W * 1.02, t, D * 1.02]} c="#2a2a2e" />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <group key={i} position={[a * W * 0.24, H + 0.004, b * D * 0.2]}>
      <mesh rotation={[Math.PI / 2, 0, 0]}>{ring(0.075 * RS, 0.01 * RS)}{M(lit && i === 3 ? '#ff6a28' : '#111', 0.5, lit && i === 3 ? '#ff5a10' : '#000', lit && i === 3 ? 1.4 : 0)}</mesh></group>)}
    <Bx p={[0, H * 0.4, D / 2 + 0.006]} s={[W * 0.8, H * 0.5, 0.012]} c="#34343a" />
    <Bx p={[0, H * 0.62, D / 2 + 0.03]} s={[W * 0.7, 0.025 * RS, 0.03]} c="#b8bcc2" />
    {[-0.3, -0.1, 0.1, 0.3].map((a, i) => <mesh key={'k' + i} position={[a * W, H * 0.86, D / 2 + 0.012]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.022 * RS, 0.022 * RS, 0.03, 12]} />{M('#222', 0.4)}</mesh>)}
  </group>);
};

/** a cooking pot (or a frying pan with pan=true: shallow, long handle along +x). r = radius, h = height, real m. oil = a lit yellow surface */
export const Pot: React.FC<{p: V3; ry?: number; r?: number; h?: number; pan?: boolean; oil?: boolean; c?: string}> = ({p, ry = 0, r, h, pan = false, oil = false, c = '#7c8088'}) => {
  const R = (r ?? (pan ? 0.15 : 0.13)) * RS, H = (h ?? (pan ? 0.05 : 0.15)) * RS;
  return (<group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, H / 2, 0]} castShadow receiveShadow><cylinderGeometry args={[R, R * 0.92, H, 32, 1, true]} />{M(c, 0.35)}</mesh>
    <mesh position={[0, 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R * 0.92, 32]} />{M('#2a2a2e', 0.5)}</mesh>
    {oil && <mesh position={[0, H * 0.7, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R * 0.97, 32]} />{M('#d8a83a', 0.12, '#d8a83a', 0.25)}</mesh>}
    <mesh position={[0, H, 0]} rotation={[Math.PI / 2, 0, 0]}>{ring(R, 0.006 * RS, 40)}{M(c, 0.3)}</mesh>
    {pan ? <mesh position={[R + 0.12 * RS, H * 0.9, 0]} castShadow><boxGeometry args={[0.24 * RS, 0.018 * RS, 0.03 * RS]} />{M('#1a1a1a', 0.6)}</mesh>
      : [-1, 1].map((a) => <mesh key={a} position={[a * (R + 0.02 * RS), H * 0.8, 0]}><boxGeometry args={[0.045 * RS, 0.015 * RS, 0.02 * RS]} />{M('#1a1a1a', 0.6)}</mesh>)}
  </group>);
};

/** a dinner plate with a rim. n = potato chips heaped on it (thin golden crisps, deterministic), r = plate radius real m */
export const Plate: React.FC<{p: V3; r?: number; n?: number; fries?: number; c?: string; vis?: [number, number][]}> = ({p, r = 0.13, n = 0, fries = 0, c = '#f2efe8', vis}) => {
  const R = r * RS, t = useCurrentFrame() / 30;
  if (vis && !vis.some(([a, b]) => t >= a && t < b)) return null;   // vis = the seconds the plate exists (a dish that is served later, or taken away)
  return (<group position={p}>
    <mesh position={[0, 0.004, 0]} castShadow receiveShadow><cylinderGeometry args={[R, R * 0.7, 0.008, 36]} />{M(c, 0.2)}</mesh>
    <mesh position={[0, 0.011, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R * 0.68, 32]} />{M('#e6e2d8', 0.2)}</mesh>
    {Array.from({length: fries}, (_, i) => { const a = hs(i * 5 + 3) * 6.28, d = hs(i * 5 + 4) * R * 0.4, y = 0.016 + (i % 4) * 0.011;
      return <mesh key={'f' + i} position={[Math.cos(a) * d, y, Math.sin(a) * d]} rotation={[0, hs(i + 5) * 3.14, 0]} castShadow><boxGeometry args={[R * 0.7, R * 0.1, R * 0.1]} />{M(i % 3 ? '#e2b44a' : '#cc9a34', 0.55)}</mesh>; })}
    {Array.from({length: n}, (_, i) => { const a = hs(i * 3 + 1) * 6.28, d = hs(i * 3 + 2) * R * 0.5, y = 0.012 + (i % 5) * 0.004;
      return <mesh key={i} position={[Math.cos(a) * d, y, Math.sin(a) * d]} rotation={[hs(i) * 0.7, a, hs(i + 9) * 0.7]} castShadow><cylinderGeometry args={[R * 0.2, R * 0.2, 0.002, 14]} />{M(i % 3 ? '#e0a830' : '#c88a22', 0.5)}</mesh>; })}
  </group>);
};

/** a round metal pie tin or a flying disc: shallow dish, raised rim. r real m, c colour. Lies flat; rx/rz tilt it */
export const Tin: React.FC<{p: V3; r?: number; c?: string; rx?: number; rz?: number; ry?: number; pie?: boolean; vis?: [number, number][]}> = ({p, r = 0.12, c = '#b8bcc2', rx = 0, rz = 0, ry = 0, pie = false, vis}) => {
  const t = useCurrentFrame() / 30, R = r * RS, g = useMemo(() => new THREE.LatheGeometry([[0, 0], [0.8, 0], [0.9, 0.05], [1.0, 0.16], [1.04, 0.2], [1.0, 0.2]].map(([x, y]) => new THREE.Vector2(x * R, y * R * 0.5)), 32), [R]);
  if (vis && !vis.some(([a, b]) => t >= a && t < b)) return null;   // vis = the seconds the tin exists
  return (<group position={p} rotation={[rx, ry, rz]}>
    <mesh castShadow receiveShadow><primitive object={g} attach="geometry" /><meshStandardMaterial color={c} roughness={0.3} metalness={0.5} side={THREE.DoubleSide} /></mesh>
    {pie && <mesh position={[0, R * 0.07, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R * 0.82, 32]} />{M('#c89a52', 0.8)}</mesh>}
  </group>);
};

/** a small video camera on top of its stand, lens toward +z (turn with ry). w real m of the body (default 0.12 m). */
export const Cam: React.FC<{p: V3; ry?: number; w?: number; c?: string}> = ({p, ry = 0, w = 0.12, c = '#2a2a2e'}) => {
  const W = w * RS;
  return (<group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, W * 0.4, 0]} s={[W, W * 0.8, W * 1.2]} c={c} />
    <mesh position={[0, W * 0.4, W * 0.75]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[W * 0.3, W * 0.34, W * 0.45, 20]} />{M('#111114', 0.3)}</mesh>
    <mesh position={[0, W * 0.4, W * 0.99]}><circleGeometry args={[W * 0.22, 20]} />{M('#2a4a78', 0.1, '#3a6ab0', 0.6)}</mesh>
    <mesh position={[W * 0.3, W * 0.85, -W * 0.3]}><sphereGeometry args={[W * 0.05, 8, 6]} />{M('#ff3a2a', 0.3, '#ff2a10', 1.5)}</mesh>
  </group>);
};

/** a drip coffee maker's glass pot on a hotplate: carafe (glass lathe), coffee level fill 0..1, black handle and lid, plate with an
 *  indicator lamp. r = carafe radius real m (default 0.06 m: bigger than life so the level reads, scale with a why) */
export const CoffeePot: React.FC<{p: V3; ry?: number; r?: number; fill?: number}> = ({p, ry = 0, r = 0.06, fill = 0.7}) => {
  const R = r * RS, H = R * 2.6, g = useMemo(() => new THREE.LatheGeometry([[0.8, 0], [1.0, 0.1], [1.0, 0.55], [0.82, 0.8], [0.78, 1.0]].map(([x, y]) => new THREE.Vector2(x * R, y * H)), 28), [R, H]);
  return (<group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, 0.012 * RS, 0]} s={[R * 2.7, 0.024 * RS, R * 2.7]} c="#1a1a1c" />
    <mesh position={[R * 0.9, 0.024 * RS, R * 1.2]}><sphereGeometry args={[0.008 * RS, 8, 6]} />{M('#ff3a2a', 0.3, '#ff2a10', 1.2)}</mesh>
    <group position={[0, 0.024 * RS, 0]}>
      <mesh castShadow><primitive object={g} attach="geometry" /><meshStandardMaterial color="#cfe4ee" roughness={0.05} transparent opacity={0.35} side={THREE.DoubleSide} /></mesh>
      <mesh position={[0, H * 0.28 * fill, 0]}><cylinderGeometry args={[R * 0.97, R * 0.98, H * 0.56 * fill, 28]} />{M('#2a160a', 0.12)}</mesh>
      <mesh position={[0, H * 1.015, 0]}><cylinderGeometry args={[R * 0.8, R * 0.82, H * 0.05, 24]} />{M('#141414', 0.5)}</mesh>
      <mesh position={[R * 1.05, H * 0.55, 0]}><boxGeometry args={[R * 0.35, H * 0.6, R * 0.22]} />{M('#141414', 0.5)}</mesh></group>
  </group>);
};

/** an old beige computer monitor on a desk, screen toward +z. s = [w, h] real m of the screen. 'pot' draws a tiny grey coffee pot on
 *  the screen (full or empty, with fill 0..1): the Trojan Room pot picture. */
export const Monitor: React.FC<{p: V3; ry?: number; s?: [number, number]; fill?: number}> = ({p, ry = 0, s = [0.32, 0.24], fill = 0.7}) => {
  const W = s[0] * RS, H = s[1] * RS, tex = useMemo(() => cv(128, 96, (g) => {
    g.fillStyle = '#9aa89a'; g.fillRect(0, 0, 128, 96); g.fillStyle = '#2c3a2c'; g.fillRect(40, 70, 48, 6);
    g.strokeStyle = '#2c3a2c'; g.lineWidth = 4; g.strokeRect(48, 22, 32, 48); g.fillRect(48, 22 + 48 * (1 - fill), 32, 48 * fill); g.strokeRect(80, 34, 10, 20);
    for (let y = 0; y < 96; y += 3) { g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(0, y, 128, 1); } }), [fill]);
  return (<group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, 0.03 * RS, 0]} s={[W * 0.6, 0.06 * RS, W * 0.5]} c="#cfc8b4" />
    <Bx p={[0, H * 0.6 + 0.06 * RS, -0.1 * RS]} s={[W * 1.15, H * 1.2, 0.32 * RS]} c="#d6cfba" />
    <mesh position={[0, H * 0.6 + 0.06 * RS, 0.062 * RS]}><planeGeometry args={[W, H]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
  </group>);
};


/** potatoes lying in a heap: n lumpy brown tubers (deterministic), each about 0.1 m long. p = bottom centre of the heap. */
export const Spuds: React.FC<{p: V3; n?: number; spread?: number; k?: number}> = ({p, n = 5, spread = 0.18, k: K = 1}) => (<group position={p}>
  {Array.from({length: n}, (_, i) => { const a = hs(i * 7 + 1) * 6.28, d = hs(i * 7 + 2) * spread * RS * K, k = 0.05 * RS * K * (0.85 + hs(i * 7 + 3) * 0.4);
    return <mesh key={i} position={[Math.cos(a) * d, k * 0.8 + (i > 3 ? k : 0), Math.sin(a) * d]} rotation={[hs(i) * 0.6, hs(i + 4) * 6.28, hs(i + 8) * 0.6]} scale={[1.35, 0.95, 1]} castShadow receiveShadow><sphereGeometry args={[k, 14, 10]} />{M(i % 2 ? '#b08a56' : '#9c7646', 0.85)}</mesh>; })}
</group>);

/** a salt shaker: glass body, silver cap with holes. h real m (default 0.1) */
export const Shaker: React.FC<{p: V3; h?: number}> = ({p, h = 0.1}) => {
  const H = h * RS, R = H * 0.28;
  return (<group position={p}>
    <mesh position={[0, H * 0.4, 0]} castShadow><cylinderGeometry args={[R, R * 1.05, H * 0.8, 20]} />{M('#eef3f6', 0.1)}</mesh>
    <mesh position={[0, H * 0.34, 0]}><cylinderGeometry args={[R * 0.9, R * 0.95, H * 0.62, 20]} />{M('#ffffff', 0.9)}</mesh>
    <mesh position={[0, H * 0.87, 0]} castShadow><cylinderGeometry args={[R * 0.92, R * 1.0, H * 0.26, 20]} />{M('#b8bcc2', 0.25)}</mesh>
    {[0, 1, 2, 3, 4].map((i) => <mesh key={i} position={[Math.cos(i * 1.26) * R * 0.35, H * 1.0 + 0.001, Math.sin(i * 1.26) * R * 0.35]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R * 0.08, 6]} />{M('#222', 0.5)}</mesh>)}
  </group>);
};


/** a paper ticket / slip standing upright facing +z (held by a carry contact): cream paper, red header, big text. w, h real m. text = [header, big, small]. vis = seconds it exists. */
export const Ticket: React.FC<{p: V3; w?: number; h?: number; text?: [string, string, string]; vis?: [number, number][]}> = ({p, w = 0.3, h = 0.2, text = ['FINE', '8 MPH', 'LIMIT 2'], vis}) => {
  const t = useCurrentFrame() / 30, W = w * RS, H = h * RS;
  const tex = useMemo(() => cv(256, 176, (g) => { g.fillStyle = '#f3ead2'; g.fillRect(0, 0, 256, 176); g.fillStyle = '#b8402e'; g.fillRect(0, 0, 256, 42);
    g.fillStyle = '#f3ead2'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.fillText(text[0], 128, 32); g.fillStyle = '#1a1a1a'; g.font = 'bold 64px sans-serif'; g.fillText(text[1], 128, 112); g.font = 'bold 26px sans-serif'; g.fillText(text[2], 128, 156); }), []);
  if (vis && !vis.some(([a, b]) => t >= a && t < b)) return null;
  return (<group position={[p[0], p[1] + H / 2, p[2] + 0.06 * RS]}><mesh castShadow><boxGeometry args={[W, H, 0.004]} /><meshStandardMaterial map={tex} roughness={0.8} /></mesh></group>);
};

/** bounding box [centre, size] of a built prop (kit units), for the camera's PROPS and the SUPPORT gate */
export function boxOf(kit: string, p: V3, P: Record<string, any>): [V3, V3] | null {
  if (kit === 'Pouch') { const h = P.h ?? 0.05; return [[p[0], p[1] + h / 2, p[2]], [h * 0.8, h, h * 0.56]]; }
  if (kit === 'Teacup') { const r = P.r ?? 0.035, h = (P.h ?? 0.055) * 1.08; return [[p[0], p[1] + h / 2, p[2]], [r * 3.2, h, r * 3.2]]; }
  if (kit === 'Sign') return [p, [P.s[0], P.s[1], 0.03]];
  if (kit === 'Dust' || kit === 'Practical' || kit === 'Glint' || kit === 'Burst' || kit === 'Fire' || kit === 'Land') return null;   // air and light: nothing to frame, stand on or bump into
  if (kit === 'Chair') { const h = (P.back ?? 0.9) * RS; return [[p[0], p[1] + h / 2, p[2]], [0.42 * RS, h, 0.4 * RS]]; }
  if (kit === 'CafeTable') { const s = P.s ?? [0.7, 0.7], h = (P.h ?? 0.75) * RS; return [[p[0], p[1] + h / 2, p[2]], [s[0] * RS, h, s[1] * RS]]; }
  if (kit === 'Car') { const o = P.style === 'old', L = (o ? 2.6 : 4.2) * RS, W = (o ? 1.3 : 1.8) * RS, side = Math.abs(Math.sin(P.ry ?? 0)) > 0.5; return [[p[0], p[1] + 0.7 * RS, p[2]], side ? [L, 1.4 * RS, W] : [W, 1.4 * RS, L]]; }
  if (kit === 'Stove') { const s = P.s ?? [0.8, 0.62], h = (P.h ?? 0.9) * RS; return [[p[0], p[1] + h / 2, p[2]], [s[0] * RS, h, s[1] * RS]]; }
  if (kit === 'Pot') { const r = (P.r ?? (P.pan ? 0.15 : 0.13)) * RS, h = (P.h ?? (P.pan ? 0.05 : 0.15)) * RS; return [[p[0], p[1] + h / 2, p[2]], [r * 2, h, r * 2]]; }
  if (kit === 'Plate') { const r = (P.r ?? 0.13) * RS, h = 0.024 + (P.n || P.fries ? 0.02 : 0); return [[p[0], p[1] + h / 2, p[2]], [r * 2, h, r * 2]]; }
  if (kit === 'Tin') { const r = (P.r ?? 0.12) * RS; return [[p[0], p[1] + r * 0.12, p[2]], [r * 2.1, r * 0.24, r * 2.1]]; }
  if (kit === 'CoffeePot') { const r = (P.r ?? 0.06) * RS; return [[p[0], p[1] + r * 1.5, p[2]], [r * 2.7, r * 3.2, r * 2.7]]; }
  if (kit === 'Monitor') { const s = P.s ?? [0.32, 0.24]; return [[p[0], p[1] + s[1] * RS * 0.65, p[2]], [s[0] * 1.15 * RS, s[1] * 1.3 * RS, 0.35 * RS]]; }
  if (kit === 'Spuds') { const K = P.k ?? 1, d = ((P.spread ?? 0.18) * 2 + 0.06) * RS * K, h = (0.1 + (P.n > 4 ? 0.05 : 0)) * RS * K; return [[p[0], p[1] + h / 2, p[2]], [d, h, d]]; }
  if (kit === 'Cam') { const w = (P.w ?? 0.12) * RS; return [[p[0], p[1] + w * 0.4, p[2]], [w, w * 0.8, w * 1.4]]; }
  if (kit === 'Ticket') { const w = (P.w ?? 0.3) * RS, h = (P.h ?? 0.2) * RS; return [[p[0], p[1] + h / 2, p[2]], [w, h, 0.02]]; }
  if (kit === 'Shaker') { const h = (P.h ?? 0.1) * RS; return [[p[0], p[1] + h / 2, p[2]], [h * 0.6, h, h * 0.6]]; }
  if (kit === 'Shelves') return [[p[0], p[1] + P.s[1] / 2, p[2]], P.s];
  if (kit === 'ShopFront') return [[p[0], p[1] + P.s[1] / 2, p[2]], [P.s[0], P.s[1], 0.4]];
  return null;
}
