// ENGINE set/world: the world bible (plan/world.json) as the set. Every object of a place is drawn from the plan with the existing kit
// helpers, so the same place looks the same from every angle and in every shot (continuity is structural: the set never reads the
// shot or the camera). A story's set.tsx = <World> + only its animated extras (foot grass, flames, rain ...).
// Units: p in kit units (the rig is about 1 m); h in REAL metres (scaled by RS here), like PH_H.
import React from 'react';
import {Mdl, Pl, Bx, Scatter, Building, SeaReal, RS, type V3} from './kit';
import {Pouch, Teacup, Sign, Shelves, ShopFront, Chair, CafeTable, Dust, Practical} from './props';
export type WObj = {id: string; kind: 'model' | 'kit' | 'ground'; model?: string; kit?: 'Building' | 'SeaReal' | 'Bx' | 'Pl' | 'Scatter' | 'Cyl' | 'Pouch' | 'Teacup' | 'Sign' | 'Shelves' | 'ShopFront' | 'Chair' | 'CafeTable' | 'Dust' | 'Practical';
  props?: Record<string, any>; pbr?: string; rep?: number; s?: [number, number]; p: V3; ry?: number; h?: number; tint?: string;
  shade?: number; wind?: number; seat?: number; why?: string; text?: string; on?: string};
export type WPlace = {origin: [number, number]; kind: string; landmark: string; objects: WObj[]};
export type WorldPlan = {places: Record<string, WPlace>};
/** a plain cylinder standing on p (cups, posts): r radius, h height, c colour */
const Cyl: React.FC<{p: V3; r: number; h: number; c: string}> = ({p, r, h, c}) => (
  <mesh position={[p[0], p[1] + h / 2, p[2]]} castShadow receiveShadow><cylinderGeometry args={[r, r * 0.9, h, 32]} /><meshStandardMaterial color={c} roughness={0.45} /></mesh>);
const KIT: Record<string, React.FC<any>> = {Building, SeaReal, Bx, Pl, Scatter, Cyl, Pouch, Teacup, Sign, Shelves, ShopFront, Chair, CafeTable, Dust, Practical};
/** every model a plan uses (for loadModels) */
export const worldModels = (w: WorldPlan) => [...new Set(Object.values(w.places).flatMap((pl) => pl.objects.flatMap((o) =>
  o.kind === 'model' ? [o.model!] : o.kit === 'Building' ? [o.props!.kit] : [])))];   // a Building's facade kit is a model too: unloaded, it drew a bare black core box
const Obj: React.FC<{o: WObj; f: number}> = ({o, f}) => {
  if (o.kind === 'model') return <Mdl src={o.model!} p={o.p} ry={o.ry ?? 0} h={o.h !== undefined ? o.h * RS : undefined} tint={o.tint} shade={o.shade ?? 0.5} wind={o.wind ?? 0} />;
  if (o.kind === 'ground') return <Pl p={o.p} rx={-Math.PI / 2} ry={o.ry ?? 0} s={o.s!} pbr={[o.pbr!, o.rep ?? 1, ...(o.tint ? [o.tint] : [])] as any} />;
  const C = KIT[o.kit!]; if (!C) throw new Error(`world: object ${o.id}: unknown kit "${o.kit}"`);
  return o.kit === 'SeaReal' ? <C {...o.props} f={f} /> : <C {...o.props} p={o.p} {...(o.ry !== undefined ? {ry: o.ry} : {})} />;
};
/** one place of the world (or every place, each at its origin, when place is omitted) */
/** moved: place-local positions that replace an object's p this frame (carried objects) */
export const World: React.FC<{plan: WorldPlan; place?: string; f: number; moved?: Record<string, V3>}> = ({plan, place, f, moved}) => {
  const ids = place ? [place] : Object.keys(plan.places);
  return (<group>{ids.map((id) => { const pl = plan.places[id]; if (!pl) throw new Error(`world: no place "${id}"`);
    return <group key={id} position={[pl.origin[0], 0, pl.origin[1]]}>{pl.objects.map((o) => <Obj key={o.id} o={moved?.[o.id] ? {...o, p: moved[o.id]} : o} f={f} />)}</group>; })}</group>);
};
