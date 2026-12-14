// ENGINE set/world: the world bible (plan/world.json) as the set. Every object of a place is drawn from the plan with the existing kit
// helpers, so the same place looks the same from every angle and in every shot (continuity is structural: the set never reads the
// shot or the camera). A story's set.tsx = <World> + only its animated extras (foot grass, flames, rain ...).
// Units: p in kit units (the rig is about 1 m); h in REAL metres (scaled by RS here), like PH_H.
import React from 'react';
import * as SLOOK from '@story/look';
import {sceneAt} from '../look/scene';
import {NEWRIG} from '../look/look';
import {heroH} from './hero';
import {Glint, Burst, Fire} from './effects';
import {Land} from './sky';
import {Mdl, Pl, Bx, Scatter, Building, SeaReal, RS, type V3} from './kit';
import {Pouch, Teacup, Sign, Shelves, ShopFront, Chair, CafeTable, Dust, Practical, Car, Stove, Pot, Plate, Tin, CoffeePot, Monitor, Spuds, Shaker, Ticket, Cam} from './props';
export type WObj = {id: string; kind: 'model' | 'kit' | 'ground'; model?: string; kit?: 'Building' | 'SeaReal' | 'Bx' | 'Pl' | 'Scatter' | 'Cyl' | 'Pouch' | 'Teacup' | 'Sign' | 'Shelves' | 'ShopFront' | 'Chair' | 'CafeTable' | 'Dust' | 'Practical' | 'Car' | 'Stove' | 'Pot' | 'Plate' | 'Tin' | 'CoffeePot' | 'Monitor' | 'Spuds' | 'Shaker' | 'Ticket' | 'Cam' | 'Glint' | 'Burst' | 'Fire' | 'Land';
  props?: Record<string, any>; pbr?: string; rep?: number; s?: [number, number]; p: V3; ry?: number; h?: number; hero?: number; vis?: [number, number][]; tint?: string;
  shade?: number; wind?: number; seat?: number; why?: string; text?: string; on?: string; path?: [number, number, number][]; rya?: number};
export type WPlace = {origin: [number, number]; kind: string; landmark: string; objects: WObj[]};
export type WorldPlan = {places: Record<string, WPlace>};
/** a plain cylinder standing on p (cups, posts): r radius, h height, c colour */
const Cyl: React.FC<{p: V3; r: number; h: number; c: string}> = ({p, r, h, c}) => (
  <mesh position={[p[0], p[1] + h / 2, p[2]]} castShadow receiveShadow><cylinderGeometry args={[r, r * 0.9, h, 32]} /><meshStandardMaterial color={c} roughness={0.45} /></mesh>);
const KIT: Record<string, React.FC<any>> = {Building, SeaReal, Bx, Pl, Scatter, Cyl, Pouch, Teacup, Sign, Shelves, ShopFront, Chair, CafeTable, Dust, Practical, Car, Stove, Pot, Plate, Tin, CoffeePot, Monitor, Spuds, Shaker, Ticket, Cam, Glint, Burst, Fire, Land};
/** every model a plan uses (for loadModels) */
export const worldModels = (w: WorldPlan) => [...new Set(Object.values(w.places).flatMap((pl) => pl.objects.flatMap((o) =>
  o.kind === 'model' ? [o.model!] : o.kit === 'Building' ? [o.props!.kit] : [])))];   // a Building's facade kit is a model too: unloaded, it drew a bare black core box
/** a moving object (a car): place-local [x, z] at time t s from o.path keys [t, x, z] (linear between keys, still before the first and after the last)
 *  and the heading ry that points its nose (+z at ry 0) along the way. */
export function pathAt(o: WObj, t: number): {x: number; z: number; ry: number} {
  const P = o.path!; let i = 0; while (i < P.length - 2 && t >= P[i + 1][0]) i++;
  const a = P[i], b = P[Math.min(i + 1, P.length - 1)], k = b[0] > a[0] ? Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))) : 1;
  return {x: a[1] + (b[1] - a[1]) * k, z: a[2] + (b[2] - a[2]) * k, ry: Math.atan2(b[1] - a[1], b[2] - a[2])};
}
const Obj: React.FC<{o: WObj; f: number}> = ({o, f}) => {
  if (o.path) { const q = pathAt(o, f / 30); o = {...o, p: [q.x, o.p[1], q.z], ry: q.ry + (o.rya ?? 0)}; }
  if (o.vis && !o.vis.some(([a, b]) => f / 30 >= a && f / 30 < b)) return null;   // a model shown only in these windows (seconds), as the kit props' `vis`
  if (o.kind === 'model') return <Mdl src={o.model!} p={o.p} ry={o.ry ?? 0} h={o.hero !== undefined ? heroH(o.model!, o.hero) : o.h !== undefined ? o.h * RS : undefined} tint={o.tint} shade={o.shade ?? 0.5} wind={o.wind ?? 0} />;
  if (o.kind === 'ground') return <Pl p={o.p} rx={-Math.PI / 2} ry={o.ry ?? 0} s={o.s!} pbr={[o.pbr!, o.rep ?? 1, ...(o.tint ? [o.tint] : [])] as any} />;
  // LIGHT RIG v6: a `*window*` Practical is a glow parked outside the pane. With the new rig an interior gets a window RectAreaLight instead (Lights in render/Video.tsx), so the
  // glow is dropped there; elsewhere it stays but casts no shadow (the wall it sits behind would swallow it).
  if (o.kit === 'Practical' && /window/i.test(o.id)) { if (NEWRIG && sceneAt(f, (SLOOK as any).SCENES)?.interior) return null; o = {...o, props: {...o.props, sh: false}}; }
  const C = KIT[o.kit!]; if (!C) throw new Error(`world: object ${o.id}: unknown kit "${o.kit}"`);
  return o.kit === 'SeaReal' ? <C {...o.props} f={f} /> : <C {...o.props} p={o.p} {...(o.ry !== undefined ? {ry: o.ry} : {})} />;
};
/** one place of the world (or every place, each at its origin, when place is omitted) */
/** moved: place-local positions that replace an object's p this frame (carried objects); a 4th value is its yaw (two-hand carries) */
export const World: React.FC<{plan: WorldPlan; place?: string; f: number; moved?: Record<string, V3>}> = ({plan, place, f, moved}) => {
  const ids = place ? [place] : Object.keys(plan.places);
  return (<group>{ids.map((id) => { const pl = plan.places[id]; if (!pl) throw new Error(`world: no place "${id}"`);
    return <group key={id} position={[pl.origin[0], 0, pl.origin[1]]}>{pl.objects.map((o) => <Obj key={o.id} o={moved?.[o.id] ? {...o, p: (moved[o.id] as number[]).slice(0, 3) as V3, ry: (moved[o.id] as number[])[3] ?? o.ry} : o} f={f} />)}</group>; })}</group>);
};
