// The example story's set: the starter street (demo/Street.tsx), a road, a near sidewalk for the cast, a row of
// cartoon school buses, one with a date placard in its window (the story's key fact). Bus colors are props, so the story can change them on a word.
import React from "react";
import { boxG, coreMat, cylG, Label, M } from "../rc/core/kit";
import type { V3 } from "../rc/types";
import { Barrel, Crate, LampPost, Planter, Street } from "../demo/Street";

/** a toy-like school bus, 8 m long, nose toward +x, its long side facing +z */
export const Bus: React.FC<{ p: V3; color: string; yaw?: number; sign?: boolean; placard?: string }> = ({ p, color, yaw = 0, sign = true, placard }) => {
  const L = 7.2;
  const W = 2.3;
  const y0 = 0.42; // wheel radius: the body sits on top
  const win = 7;
  return (
    <group position={p} rotation={[0, yaw, 0]}>
      {/* body, roof, hood (they only touch, never overlap on a shared face) */}
      <M g={boxG(L, 2.0, W)} c={color} p={[0, y0 + 1.0, 0]} />
      <M g={boxG(L - 0.1, 0.16, W - 0.12)} c={color} p={[0, y0 + 2.08, 0]} />
      <M g={boxG(1.2, 1.05, W - 0.2)} c={color} p={[L / 2 + 0.6, y0 + 0.52, 0]} />
      <M g={boxG(0.12, 0.22, W)} c="#26222a" p={[L / 2 + 1.26, y0 + 0.2, 0]} />
      {/* black rub rails, 2 cm proud */}
      {[0.55, 1.05].map((y) => (
        <React.Fragment key={y}>
          <M g={boxG(L, 0.07, 0.04)} c="#1e1a22" p={[0, y0 + y, W / 2 + 0.02]} />
          <M g={boxG(L, 0.07, 0.04)} c="#1e1a22" p={[0, y0 + y, -W / 2 - 0.02]} />
        </React.Fragment>
      ))}
      {/* a row of windows on the near side, a windshield, a door */}
      {Array.from({ length: win }, (_, i) => (
        <mesh key={i} geometry={boxG(0.74, 0.66, 0.03)} material={coreMat("#3c5a8c", 0.8)} position={[-L / 2 + 0.75 + i * ((L - 1.9) / (win - 1)), y0 + 1.55, W / 2 + 0.02]} />
      ))}
      <mesh geometry={boxG(0.03, 0.7, W - 0.4)} material={coreMat("#4a6a9c", 0.8)} position={[L / 2 + 0.02, y0 + 1.55, 0]} />
      <M g={boxG(0.7, 1.5, 0.04)} c="#2c3440" p={[L / 2 - 0.55, y0 + 0.85, W / 2 + 0.02]} />
      {/* lights */}
      {[-0.75, 0.75].map((z) => (
        <mesh key={z} geometry={cylG(0.1, 0.1, 0.04, 16)} material={coreMat("#fff2c0", 0.95)} position={[L / 2 + 1.21, y0 + 0.7, z]} rotation={[0, 0, Math.PI / 2]} />
      ))}
      {/* wheels */}
      {[-L / 2 + 1.3, L / 2 - 0.4].map((x) =>
        [W / 2 - 0.05, -W / 2 + 0.05].map((z) => (
          <group key={`${x}|${z}`} position={[x, y0, z]} rotation={[Math.PI / 2, 0, 0]}>
            <M g={cylG(y0, y0, 0.3, 24)} c="#1c1a20" />
            <M g={cylG(0.2, 0.2, 0.32, 16)} c="#b8bcc4" tex="metal" />
          </group>
        )),
      )}
      {placard ? <Label text={placard} p={[0.2, y0 + 1.55, W / 2 + 0.045]} w={1.0} h={0.56} fg="#ffffff" bg="#c8402e" font={0.74} /> : null}
      {sign ? <Label text="SCHOOL BUS" p={[-0.4, y0 + 2.4, W / 2 - 0.4]} w={2.6} h={0.42} fg="#1a1416" bg="#f6e36a" font={0.64} /> : null}
    </group>
  );
};

export const BUS_X = [-12.6, -4.0, 4.6];
export const BUS_Z = 0;

/** the whole set. `busColors` = one color per bus in BUS_X */
export const BusStop: React.FC<{ busColors: string[]; placard: string }> = ({ busColors, placard }) => (
  <group>
    <Street shopSign="BAKERY" lamp={0} />
    {/* road markings + the near sidewalk where the cast stands */}
    {[-16, -10, -4, 2, 8, 14].map((x) => (
      <M key={x} g={boxG(2.2, 0.012, 0.16)} c="#f2eee4" p={[x, 0.006, 1.75]} cast={false} />
    ))}
    <M g={boxG(40, 0.16, 3.0)} c="#c8bcae" tex="stone" p={[0, 0.08, 3.95]} cast={false} />
    <M g={boxG(40, 0.18, 0.2)} c="#9a9088" tex="stone" p={[0, 0.09, 2.35]} cast={false} />
    {BUS_X.map((x, i) => (
      <Bus key={x} p={[x, 0, BUS_Z]} color={busColors[i % busColors.length]} placard={i === 1 ? placard : undefined} />
    ))}
    <LampPost p={[-14.5, 0.16, 3.2]} on={0} />
    <Barrel p={[-11.0, 0.16, 4.2]} />
    <Crate p={[-6.5, 0.16, 4.3]} s={0.5} yaw={0.4} />
    <Crate p={[-6.0, 0.16, 4.5]} s={0.4} yaw={-0.3} />
    <Planter p={[-9.5, 0.16, 4.6]} />
    <M g={boxG(1.8, 0.08, 0.5)} c="#7a5032" tex="planks" p={[4.6, 0.62, 2.95]} />
    {[3.9, 5.3].map((x) => (
      <M key={x} g={boxG(0.08, 0.46, 0.4)} c="#3a3f48" tex="metal" p={[x, 0.39, 2.95]} />
    ))}
  </group>
);
