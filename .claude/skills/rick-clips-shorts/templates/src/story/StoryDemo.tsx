// The example story Short (examples/school-bus in the skill): the clean look (flat cut-out characters in a crisp 3D
// set), a word-anchored plan (src/plan.gen.ts), shots joined by glides, camera beats on words, acting inside each
// held shot, a painted date tag, all-white captions and motion blur (StorySub).
// To make YOUR Short: copy this file and BusStop.tsx, rename them, build your own set and cast, and give every shot
// id of your story plan a base camera in BASES. Nothing here may use Math.random, Date or performance.now.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ACCENT_WORDS, BEATS, DURATION, FPS, SHOTS, TAGS, WORDS } from "../plan.gen";
import { Captions, makeChunks } from "../rc/core/captions";
import { subFrame, useFonts } from "../rc/core/frame";
import { M, boxG } from "../rc/core/kit";
import { cameraAt, shotIndex, wordTime } from "../rc/core/plan";
import type { PlanBeat, PlanShot } from "../rc/core/plan";
import { aim, panned } from "../rc/core/rig";
import type { Cam } from "../rc/core/rig";
import { closeUp, medium } from "../rc/core/shots";
import { View } from "../rc/core/View";
import { cleanMood } from "../rc/flat/cleanLook";
import { FlatChar, flatHandWorld, flatHeadWorld } from "../rc/flat/FlatChar";
import type { FlatLook } from "../rc/flat/FlatChar";
import { STYLE } from "../rc/mat/materials";
import type { V3 } from "../rc/types";
import { clamp, mix, smooth } from "../rc/util";
import { BusStop } from "./BusStop";

const shots = SHOTS as PlanShot[];
const beats = BEATS as PlanBeat[];
const END = DURATION / FPS;
const CHUNKS = makeChunks(WORDS, END);
const LAST = WORDS[WORDS.length - 1][2];
const at = (w: string, n = 1) => wordTime(WORDS, w, n);

// ---- cast (original designs: one family of flat characters)
const PROF: V3 = [0.2, 0.16, 3.4];
const PROF_H = 1.78;
const PROF_LOOK: FlatLook = { body: "#7a5a3e", body2: "#f4efe4", details: ["collar", "tie", "lapels", "buttons"], shape: "tall", hair: "sides", hairColor: "#a0a0aa", mustache: "#8a8a94" };
const KIDS: { p: V3; h: number; look: FlatLook }[] = [
  { p: [3.3, 0.16, 3.7], h: 1.2, look: { body: "#3a8ad8", body2: "#ffffff", details: ["stripes"], shape: "bean", hat: "cap", hatColor: "#d8402e", blush: 0.5 } },
  { p: [4.35, 0.16, 4.0], h: 1.14, look: { body: "#e05a8a", body2: "#ffd84a", details: ["collar"], shape: "pear", hair: "bun", hairColor: "#5a3424", blush: 0.6 } },
  { p: [5.4, 0.16, 3.6], h: 1.24, look: { body: "#4ab06a", body2: "#f4efe4", details: ["buttons"], shape: "bean", hair: "curly", hairColor: "#2a1a14", blush: 0.5 } },
];

// ---- one base lens per shot id of the story plan (examples/school-bus/story.json)
const BASES: Record<string, Cam> = {
  S01: panned(medium({ feet: PROF, height: PROF_H, facing: 0.35, side: 26 }).cam, 3),
  S02: aim([1.9, 0.5, 5.6], [-3.4, 1.9, 0.6], 60, 0.42),
  S03: aim([10.5, 2.5, 10.5], [-2.4, 1.3, 1.4], 54, 0.46),
  S04: closeUp({ feet: PROF, height: PROF_H, facing: -0.25, side: -20 }).cam,
  S05: medium({ feet: KIDS[0].p, height: KIDS[0].h, facing: 0.15, side: 18 }).cam,
  S06: aim([4.5, 1.6, 8.9], [4.3, 1.05, 3.8], 56, 0.44),
};

// ---- the bus colors act the words: "painted any color at all" flips them, "turned yellow" turns them all yellow
const PALETTE = ["#d8402e", "#3a9a52", "#3a6ad0", "#8a4ac0", "#e8782a"];
const YELLOW = "#f5b81c";
const FLIPS = [at("painted"), at("any"), at("color", 2), at("all")];
const busColors = (t: number) => {
  const k = FLIPS.filter((f) => t >= f).length;
  const y = Math.round(smooth(t, at("turned"), at("yellow", 2) + 0.15) * 8) / 8; // quantized: a bounded material cache
  return [0, 1, 2].map((i) => mix(PALETTE[(i * 2 + k) % PALETTE.length], YELLOW, y));
};

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const cam = cameraAt(shots, beats, BASES, t);
  const shot = shots[shotIndex(shots, t)];
  const head = flatHeadWorld(PROF, PROF_H, PROF_LOOK);
  // the professor acts every phrase
  const s1 = shot.id === "S01" || shot.id === "S02";
  const pointing = t >= at("made") - 0.1 && t < at("Back");
  const holding = t >= at("You") + 0.3 && t < at("So");
  const cheer = t >= at("turned");
  const profPose = holding
    ? { armR: [30, 150] as [number, number], armL: [12, 10] as [number, number], tilt: -6 }
    : pointing
      ? { armR: [96 + Math.sin(t * 2.2) * 4, 6] as [number, number], armL: [14, 12] as [number, number], lean: 4 }
      : cheer
        ? { armR: [150, 20] as [number, number], armL: [150, 20] as [number, number], bob: Math.abs(Math.sin(t * 6)) * 18 }
        : { armR: [28 + Math.sin(t * 1.6) * 6, 30] as [number, number], armL: [12, 10] as [number, number], bob: Math.sin(t * 2) * 3 };
  const profFace = holding
    ? { eyes: "happy" as const, mouth: "grin" as const, brows: "raised" as const }
    : t >= at("same") && s1
      ? { eyes: "wide" as const, mouth: "o" as const, brows: "raised" as const }
      : { eyes: "open" as const, mouth: (cheer ? "teeth" : "smile") as "teeth" | "smile", brows: "neutral" as const, look: s1 ? 0.3 : 0 };
  const hand = flatHandWorld({ position: PROF, height: PROF_H, cam: cam.pos, facing: -1, look: PROF_LOOK, pose: profPose, side: "R" });
  const cardYaw = Math.atan2(cam.pos[0] - hand[0], cam.pos[2] - hand[2]);
  const toCam = 0.08; // the card sits in front of the character's flat card, never inside it
  const card = clamp((t - at("You") - 0.3) / 0.3) * (t < at("So") ? 1 : 0);
  return (
    <View mood={cleanMood(shot.mood)} cam={cam} t={t} focus={shot.id === "S04" ? head : cam.look} blur={0}>
      <BusStop busColors={busColors(t)} placard={TAGS[0]?.text ?? ""} />
      <FlatChar position={PROF} height={PROF_H} cam={cam.pos} facing={-1} look={PROF_LOOK} face={profFace} pose={profPose} />
      {card > 0 ? (
        <group position={[hand[0] + Math.sin(cardYaw) * toCam, hand[1] + 0.1, hand[2] + Math.cos(cardYaw) * toCam]} rotation={[0, cardYaw, 0]} scale={card}>
          <M g={boxG(0.34, 0.44, 0.02)} c={YELLOW} />
          <M g={boxG(0.3, 0.08, 0.025)} c="#1e1a22" p={[0, -0.12, 0]} />
        </group>
      ) : null}
      {KIDS.map((k, i) => {
        const puzzled = t >= at("Back") && t < at("So");
        const kp = cheer
          ? { armR: [150, 16] as [number, number], armL: [146, 22] as [number, number], bob: Math.abs(Math.sin(t * 7 + i)) * 26, squash: Math.sin(t * 14 + i) * 0.15 }
          : { armR: [18 + Math.sin(t * 2 + i) * 8, 24] as [number, number], armL: [16, 20] as [number, number], bob: Math.sin(t * 3 + i * 2) * 4 };
        return (
          <FlatChar
            key={i}
            position={k.p}
            height={k.h}
            cam={cam.pos}
            facing={i === 1 ? 1 : -1}
            look={k.look}
            face={cheer ? { eyes: "happy", mouth: "yell", brows: "raised" } : i === 0 && t >= at("corner") - 0.1 ? { eyes: "side", mouth: "o", brows: "raised", look: 0.8 } : puzzled ? { eyes: "open", mouth: "flat", brows: "worried", look: -0.4 } : { eyes: "open", mouth: "smile", brows: "neutral" }}
            pose={kp}
          />
        );
      })}
    </View>
  );
};

export const StoryDemo: React.FC<{ sub?: boolean }> = ({ sub = false }) => {
  STYLE.clean = true; // the clean look for story Shorts (references/look-ricks.md)
  const ready = useFonts();
  const g = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#1a1220" }} />;
  const { n, fp } = sub ? subFrame(g) : { n: g, fp: g };
  const t = fp / FPS; // the picture moves on sub-frames (motion blur)...
  const tc = n / FPS; // ...the captions are keyed to the output frame, so text stays sharp
  return (
    <AbsoluteFill style={{ background: "#1a1220" }}>
      <Scene t={t} />
      <Captions chunks={CHUNKS} t={tc} accent={new Set(ACCENT_WORDS)} until={LAST + 0.35} />
    </AbsoluteFill>
  );
};
