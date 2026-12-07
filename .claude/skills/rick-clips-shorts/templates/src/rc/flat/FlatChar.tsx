// FlatChar: a flat 2D cartoon character standing in the 3D set (the "cut-out" look measured on Ricks Clips; your own
// designs). The character is drawn on a canvas (round white head, flat clothes, thick ink outline, stick limbs, dot
// hands, crisp face) and shown on an upright plane that always turns to face the camera. Unlit, so it stays as crisp
// and bright as a drawing; it still casts a real shadow (alpha-cut depth material). Pure function of its props:
// textures are cached by a quantized state key (bounded cache), never by object id.
import React from "react";
import * as THREE from "three";
import type { V3 } from "../types";

export type FlatEyes = "open" | "wide" | "happy" | "half" | "closed" | "angry" | "side";
export type FlatMouth = "smile" | "grin" | "open" | "o" | "flat" | "frown" | "yell" | "smirk" | "teeth";
export type FlatBrows = "none" | "neutral" | "raised" | "worried" | "angry";
export type FlatHat = "none" | "toque" | "shako" | "bicorne" | "cap" | "beret" | "tophat";
export type FlatHair = "none" | "tuft" | "side" | "curly" | "sides" | "bun";
export type FlatBody = "bean" | "round" | "tall" | "pear";

export type FlatLook = {
  head?: string; // head fill (white by default)
  body?: string; // main clothing color
  body2?: string; // second color (apron, vest, stripes, collar)
  details?: ("apron" | "buttons" | "collar" | "stripes" | "tie" | "belt" | "lapels" | "sash" | "epaulettes")[];
  shape?: FlatBody;
  hair?: FlatHair;
  hairColor?: string;
  hat?: FlatHat;
  hatColor?: string;
  hatColor2?: string;
  mustache?: string | false;
  blush?: number; // 0..1
  legColor?: string; // stick color (default ink)
  scale?: { head?: number; body?: number; legs?: number; width?: number };
};
export type FlatFace = { eyes?: FlatEyes; mouth?: FlatMouth; brows?: FlatBrows; look?: number; sweat?: boolean; blush?: number };
export type FlatPose = {
  /** shoulder angle from straight down (deg, + = out/up), elbow bend (deg) */
  armL?: [number, number];
  armR?: [number, number];
  walk?: number; // radians
  bob?: number; // px at 1000 px height, + = up
  lean?: number; // deg, + = toward facing side
  tilt?: number; // head tilt deg
  squash?: number; // -1..1 (laugh bounce)
};
export type FlatCharProps = {
  position: V3;
  height?: number; // feet to head top (m), hats extra
  cam: V3; // camera position (the card turns to face it)
  facing?: 1 | -1; // 1 = faces screen-right, -1 = screen-left
  look?: FlatLook;
  face?: FlatFace;
  pose?: FlatPose;
  castShadow?: boolean;
  /** draw the whole character as one flat dark shape (a silhouette): no face, no details */
  silhouette?: string;
};

const INK = "#141016";
const W = 1000;
const H = 2000; // canvas px (sharp even in close-ups); the feet sit at y = FOOT, the head top at y = TOP
const FOOT = 1883;
const TOP = 383; // leaves room above for hats and raised arms
const CH = FOOT - TOP; // character height in px (1500)

const q = (v: number, s = 2) => Math.round(v / s) * s;

/** layout in canvas px for a look */
const layout = (look: FlatLook) => {
  const sc = look.scale ?? {};
  const headR = 0.135 * CH * (sc.head ?? 1);
  const bodyH = 0.3 * CH * (sc.body ?? 1);
  const bodyW = (look.shape === "round" ? 0.27 : look.shape === "tall" ? 0.18 : look.shape === "pear" ? 0.23 : 0.21) * CH * (sc.width ?? 1);
  const headCy = TOP + headR;
  const bodyTop = headCy + headR * 0.82;
  const bodyBot = bodyTop + bodyH;
  const hipY = bodyBot - bodyH * 0.08;
  const shoulderY = bodyTop + bodyH * 0.2;
  return { headR, bodyH, bodyW, headCy, bodyTop, bodyBot, hipY, shoulderY, legLen: FOOT - hipY };
};

const D2R = Math.PI / 180;
/** hand position (canvas px) for an arm pose. side -1 = character's screen-left arm */
const armPts = (L: ReturnType<typeof layout>, side: -1 | 1, a: [number, number]) => {
  const sx = W / 2 + side * L.bodyW * 0.42;
  const sy = L.shoulderY;
  const up = 0.17 * CH;
  const fo = 0.16 * CH;
  const a1 = a[0] * D2R;
  const a2 = (a[0] + a[1]) * D2R;
  const ex = sx + side * Math.sin(a1) * up;
  const ey = sy + Math.cos(a1) * up;
  const hx = ex + side * Math.sin(a2) * fo;
  const hy = ey + Math.cos(a2) * fo;
  return { sx, sy, ex, ey, hx, hy };
};

const shapePath = (g: CanvasRenderingContext2D, cx: number, top: number, bot: number, w: number, shape: FlatBody) => {
  const h = bot - top;
  g.beginPath();
  const tw = shape === "pear" ? w * 0.72 : shape === "round" ? w * 0.86 : w * 0.82;
  const bw = shape === "pear" ? w * 1.08 : w;
  g.moveTo(cx - tw / 2, top + h * 0.12);
  g.quadraticCurveTo(cx - tw / 2, top, cx, top);
  g.quadraticCurveTo(cx + tw / 2, top, cx + tw / 2, top + h * 0.12);
  g.bezierCurveTo(cx + bw / 2 + w * 0.06, top + h * 0.45, cx + bw / 2 + w * 0.02, bot, cx + w * 0.12, bot);
  g.lineTo(cx - w * 0.12, bot);
  g.bezierCurveTo(cx - bw / 2 - w * 0.02, bot, cx - bw / 2 - w * 0.06, top + h * 0.45, cx - tw / 2, top + h * 0.12);
  g.closePath();
};

function draw(g: CanvasRenderingContext2D, look: FlatLook, face: FlatFace, pose: FlatPose, facing: 1 | -1, silhouette?: string) {
  const L = layout(look);
  const lw = 0.0165 * CH; // ink line width (~15 px at 900 px tall): bold, like a marker
  const bob = -(pose.bob ?? 0) * (CH / 1000);
  const squash = pose.squash ?? 0;
  g.clearRect(0, 0, W, H);
  g.lineCap = "round";
  g.lineJoin = "round";
  g.strokeStyle = INK;
  const cx = W / 2;
  // ---- legs (stick legs with small oval shoes), walk swing
  const walk = pose.walk ?? 0;
  const legC = look.legColor ?? INK;
  for (const side of [-1, 1] as const) {
    const hx = cx + side * L.bodyW * 0.18;
    const sw = pose.walk !== undefined ? Math.sin(walk + (side > 0 ? 0 : Math.PI)) * 0.12 * CH : 0;
    const lift = pose.walk !== undefined ? Math.max(0, Math.cos(walk + (side > 0 ? 0 : Math.PI))) * 0.03 * CH : 0;
    const fx = hx + sw * facing;
    const fy = FOOT - lift;
    g.strokeStyle = legC;
    g.lineWidth = lw * 1.05;
    g.beginPath();
    g.moveTo(hx, L.hipY + bob);
    g.lineTo(fx, fy - 0.012 * CH);
    g.stroke();
    g.fillStyle = INK;
    g.beginPath();
    g.ellipse(fx + facing * 0.018 * CH, fy - 0.006 * CH, 0.03 * CH, 0.016 * CH, 0, 0, Math.PI * 2);
    g.fill();
  }
  g.save();
  g.translate(0, bob);
  // lean around the hips
  g.translate(cx, L.hipY);
  g.rotate(((pose.lean ?? 0) * facing) * D2R);
  g.scale(1 + squash * 0.05, 1 - squash * 0.05);
  g.translate(-cx, -L.hipY);
  // ---- arms behind body? draw arms after body so they read; back arm first
  const aL = pose.armL ?? [8, 10];
  const aR = pose.armR ?? [8, 10];
  const drawArm = (side: -1 | 1, a: [number, number]) => {
    const p = armPts(L, side, a);
    g.strokeStyle = INK;
    g.lineWidth = lw * 1.05;
    g.beginPath();
    g.moveTo(p.sx, p.sy);
    g.lineTo(p.ex, p.ey);
    g.lineTo(p.hx, p.hy);
    g.stroke();
    g.fillStyle = INK;
    g.beginPath();
    g.arc(p.hx, p.hy, 0.022 * CH, 0, Math.PI * 2);
    g.fill();
  };
  // ---- body
  const body = look.body ?? "#3d5fbf";
  const body2 = look.body2 ?? "#efe6d2";
  const det = new Set(look.details ?? []);
  shapePath(g, cx, L.bodyTop, L.bodyBot, L.bodyW, look.shape ?? "bean");
  g.fillStyle = body;
  g.fill();
  g.save();
  g.clip();
  // glossy volume: lighter toward the light side, a cool shade on the far side, a soft highlight streak
  {
    const gr = g.createLinearGradient(cx - facing * L.bodyW * 0.6, L.bodyTop, cx + facing * L.bodyW * 0.6, L.bodyBot);
    gr.addColorStop(0, "rgba(255,255,255,0.22)");
    gr.addColorStop(0.55, "rgba(255,255,255,0)");
    gr.addColorStop(1, "rgba(30,30,80,0.22)");
    g.fillStyle = gr;
    g.fillRect(0, L.bodyTop, W, L.bodyH);
  }
  if (det.has("stripes")) {
    g.fillStyle = body2;
    for (let y = L.bodyTop + L.bodyH * 0.18; y < L.bodyBot; y += L.bodyH * 0.16) g.fillRect(0, y, W, L.bodyH * 0.06);
  }
  if (det.has("apron")) {
    g.fillStyle = body2;
    g.beginPath();
    g.moveTo(cx - L.bodyW * 0.26, L.bodyTop + L.bodyH * 0.16);
    g.lineTo(cx + L.bodyW * 0.26, L.bodyTop + L.bodyH * 0.16);
    g.lineTo(cx + L.bodyW * 0.42, L.bodyBot);
    g.lineTo(cx - L.bodyW * 0.42, L.bodyBot);
    g.closePath();
    g.fill();
    g.fillRect(cx - L.bodyW * 0.6, L.bodyTop + L.bodyH * 0.5, L.bodyW * 1.2, L.bodyH * 0.05);
    g.strokeStyle = "rgba(20,16,22,0.35)";
    g.lineWidth = lw * 0.5;
    g.strokeRect(cx - L.bodyW * 0.16, L.bodyTop + L.bodyH * 0.62, L.bodyW * 0.32, L.bodyH * 0.16);
  }
  if (det.has("lapels")) {
    g.fillStyle = body2;
    g.beginPath();
    g.moveTo(cx - L.bodyW * 0.18, L.bodyTop);
    g.lineTo(cx, L.bodyTop + L.bodyH * 0.42);
    g.lineTo(cx + L.bodyW * 0.18, L.bodyTop);
    g.closePath();
    g.fill();
  }
  if (det.has("sash")) {
    g.fillStyle = body2;
    g.save();
    g.translate(cx, L.bodyTop + L.bodyH * 0.45);
    g.rotate(-0.6);
    g.fillRect(-L.bodyW, -L.bodyH * 0.05, L.bodyW * 2, L.bodyH * 0.1);
    g.restore();
  }
  if (det.has("belt")) {
    g.fillStyle = INK;
    g.fillRect(0, L.bodyBot - L.bodyH * 0.26, W, L.bodyH * 0.07);
    g.fillStyle = "#d6a137";
    g.fillRect(cx - L.bodyW * 0.07, L.bodyBot - L.bodyH * 0.27, L.bodyW * 0.14, L.bodyH * 0.09);
  }
  if (det.has("tie")) {
    g.fillStyle = body2;
    g.beginPath();
    g.moveTo(cx - L.bodyW * 0.05, L.bodyTop + L.bodyH * 0.04);
    g.lineTo(cx + L.bodyW * 0.05, L.bodyTop + L.bodyH * 0.04);
    g.lineTo(cx + L.bodyW * 0.07, L.bodyTop + L.bodyH * 0.55);
    g.lineTo(cx, L.bodyTop + L.bodyH * 0.65);
    g.lineTo(cx - L.bodyW * 0.07, L.bodyTop + L.bodyH * 0.55);
    g.closePath();
    g.fill();
  }
  if (det.has("buttons")) {
    g.fillStyle = det.has("apron") ? INK : "#f2e2a0";
    for (let i = 0; i < 3; i++) {
      g.beginPath();
      g.arc(cx, L.bodyTop + L.bodyH * (0.3 + i * 0.18), 0.009 * CH, 0, Math.PI * 2);
      g.fill();
    }
  }
  if (det.has("collar")) {
    g.fillStyle = body2;
    g.beginPath();
    g.moveTo(cx - L.bodyW * 0.22, L.bodyTop + 2);
    g.lineTo(cx, L.bodyTop + L.bodyH * 0.16);
    g.lineTo(cx + L.bodyW * 0.22, L.bodyTop + 2);
    g.lineTo(cx + L.bodyW * 0.1, L.bodyTop - 4);
    g.lineTo(cx - L.bodyW * 0.1, L.bodyTop - 4);
    g.closePath();
    g.fill();
  }
  if (det.has("epaulettes")) {
    g.fillStyle = "#d6a137";
    for (const s of [-1, 1]) g.fillRect(cx + s * L.bodyW * 0.42 - L.bodyW * 0.1, L.bodyTop + L.bodyH * 0.06, L.bodyW * 0.2, L.bodyH * 0.06);
  }
  // gloss streak on the near shoulder
  g.fillStyle = "rgba(255,255,255,0.28)";
  g.beginPath();
  g.ellipse(cx - facing * L.bodyW * 0.22, L.bodyTop + L.bodyH * 0.2, L.bodyW * 0.07, L.bodyH * 0.16, facing * 0.35, 0, Math.PI * 2);
  g.fill();
  g.restore();
  shapePath(g, cx, L.bodyTop, L.bodyBot, L.bodyW, look.shape ?? "bean");
  g.strokeStyle = INK;
  g.lineWidth = lw;
  g.stroke();
  // arms over the body
  drawArm(-1, aL);
  drawArm(1, aR);
  // ---- head
  g.save();
  g.translate(cx, L.headCy);
  g.rotate((pose.tilt ?? 0) * D2R * facing);
  const r = L.headR;
  const lookX = (face.look ?? 0.25) * facing; // features shift toward the facing side (3/4 read)
  // hair behind
  const hc = look.hairColor ?? "#3d2a22";
  if (look.hair === "curly" || look.hair === "bun") {
    g.fillStyle = hc;
    for (let i = 0; i < 7; i++) {
      const a = Math.PI + (i / 6) * Math.PI;
      g.beginPath();
      g.arc(Math.cos(a) * r * 0.92, Math.sin(a) * r * 0.86, r * 0.3, 0, Math.PI * 2);
      g.fill();
    }
    if (look.hair === "bun") {
      g.beginPath();
      g.arc(-facing * r * 0.7, -r * 0.85, r * 0.32, 0, Math.PI * 2);
      g.fill();
    }
  }
  g.fillStyle = look.head ?? "#ffffff";
  g.beginPath();
  g.ellipse(0, 0, r, r * 1.02, 0, 0, Math.PI * 2);
  g.fill();
  // shiny round head: pure white toward the light, a smooth cool gray toward the far lower edge
  g.save();
  g.clip();
  {
    const gr = g.createRadialGradient(facing * r * 0.25, -r * 0.35, r * 0.2, 0, 0, r * 1.15);
    gr.addColorStop(0, "rgba(255,255,255,0)");
    gr.addColorStop(0.62, "rgba(255,255,255,0)");
    gr.addColorStop(1, "rgba(150,160,190,0.55)");
    g.fillStyle = gr;
    g.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4);
  }
  g.restore();
  // hair on top
  if (look.hair === "tuft" || look.hair === "side" || look.hair === "sides") {
    g.fillStyle = hc;
    g.beginPath();
    if (look.hair === "side") {
      g.moveTo(-r * 0.95, -r * 0.15);
      g.quadraticCurveTo(-r * 0.9, -r * 1.12, r * 0.2, -r * 1.02);
      g.quadraticCurveTo(r * 0.95, -r * 0.95, r * 0.98, -r * 0.2);
      g.quadraticCurveTo(r * 0.5, -r * 0.62, -r * 0.1 * facing, -r * 0.58);
      g.quadraticCurveTo(-r * 0.6, -r * 0.55, -r * 0.95, -r * 0.15);
    } else if (look.hair === "sides") {
      for (const s of [-1, 1]) {
        g.moveTo(s * r * 0.98, -r * 0.05);
        g.quadraticCurveTo(s * r * 1.08, -r * 0.55, s * r * 0.62, -r * 0.62);
        g.quadraticCurveTo(s * r * 0.8, -r * 0.25, s * r * 0.98, -r * 0.05);
      }
    } else {
      g.moveTo(-r * 0.3, -r * 0.95);
      g.quadraticCurveTo(-r * 0.05, -r * 1.35, r * 0.1, -r * 0.98);
      g.quadraticCurveTo(r * 0.3, -r * 1.3, r * 0.42, -r * 0.9);
    }
    g.fill();
  }
  g.strokeStyle = INK;
  g.lineWidth = lw;
  g.beginPath();
  g.ellipse(0, 0, r, r * 1.02, 0, 0, Math.PI * 2);
  g.stroke();
  // ---- face
  const fx = lookX * r * 0.32;
  const ey = -r * 0.05;
  const ex = r * 0.3;
  const eyes = face.eyes ?? "open";
  g.fillStyle = INK;
  g.strokeStyle = INK;
  g.lineWidth = lw * 0.75;
  for (const s of [-1, 1]) {
    const x = fx + s * ex;
    if (eyes === "happy" || eyes === "closed") {
      g.beginPath();
      if (eyes === "happy") g.arc(x, ey + r * 0.05, r * 0.1, Math.PI * 1.1, Math.PI * 1.9);
      else {
        g.moveTo(x - r * 0.09, ey);
        g.lineTo(x + r * 0.09, ey);
      }
      g.stroke();
    } else if (eyes === "wide") {
      g.fillStyle = "#ffffff";
      g.beginPath();
      g.ellipse(x, ey, r * 0.12, r * 0.15, 0, 0, Math.PI * 2);
      g.fill();
      g.stroke();
      g.fillStyle = INK;
      g.beginPath();
      g.arc(x + lookX * r * 0.04, ey, r * 0.055, 0, Math.PI * 2);
      g.fill();
    } else if (eyes === "half") {
      g.beginPath();
      g.ellipse(x, ey + r * 0.02, r * 0.055, r * 0.04, 0, 0, Math.PI * 2);
      g.fill();
      g.beginPath();
      g.moveTo(x - r * 0.1, ey - r * 0.02);
      g.lineTo(x + r * 0.1, ey - r * 0.02);
      g.stroke();
    } else {
      g.beginPath();
      g.ellipse(x + (eyes === "side" ? lookX * r * 0.05 : 0), ey, r * 0.075, r * 0.1, 0, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#ffffff";
      g.beginPath();
      g.arc(x + r * 0.02, ey - r * 0.03, r * 0.018, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = INK;
    }
  }
  const brows = face.brows ?? "neutral";
  if (brows !== "none") {
    g.lineWidth = lw * 1.0;
    for (const s of [-1, 1]) {
      const x = fx + s * ex;
      const by = ey - r * (eyes === "wide" ? 0.3 : 0.22);
      const tilt = brows === "angry" ? s * 0.08 : brows === "worried" ? -s * 0.08 : 0; // "angry": inner ends DOWN; "worried": inner ends UP
      const lift = brows === "raised" ? -r * 0.06 : 0;
      g.beginPath();
      g.moveTo(x - r * 0.1, by + lift + tilt * r * 1.2);
      g.quadraticCurveTo(x, by + lift - r * 0.03, x + r * 0.1, by + lift - tilt * r * 1.2);
      g.stroke();
    }
  }
  const blush = face.blush ?? look.blush ?? 0.4;
  if (blush > 0) {
    g.fillStyle = `rgba(240,120,130,${0.35 * blush + 0.1})`;
    for (const s of [-1, 1]) {
      g.beginPath();
      g.ellipse(fx + s * ex * 1.25, ey + r * 0.22, r * 0.11, r * 0.06, 0, 0, Math.PI * 2);
      g.fill();
    }
  }
  if (look.mustache) {
    g.fillStyle = look.mustache;
    g.beginPath();
    g.ellipse(fx - r * 0.1, r * 0.25, r * 0.13, r * 0.06, -0.2, 0, Math.PI * 2);
    g.ellipse(fx + r * 0.1, r * 0.25, r * 0.13, r * 0.06, 0.2, 0, Math.PI * 2);
    g.fill();
  }
  const mouth = face.mouth ?? "smile";
  const my = r * (look.mustache ? 0.42 : 0.34);
  g.lineWidth = lw * 0.9;
  g.strokeStyle = INK;
  g.fillStyle = INK;
  g.beginPath();
  if (mouth === "smile") {
    g.arc(fx, my - r * 0.1, r * 0.13, Math.PI * 0.2, Math.PI * 0.8);
    g.stroke();
  } else if (mouth === "smirk") {
    g.moveTo(fx - r * 0.1, my);
    g.quadraticCurveTo(fx + r * 0.05, my + r * 0.04, fx + r * 0.13, my - r * 0.05);
    g.stroke();
  } else if (mouth === "flat") {
    g.lineWidth = lw * 1.15;
    g.moveTo(fx - r * 0.12, my);
    g.lineTo(fx + r * 0.12, my);
    g.stroke();
  } else if (mouth === "frown") {
    g.arc(fx, my + r * 0.1, r * 0.11, Math.PI * 1.2, Math.PI * 1.8);
    g.stroke();
  } else if (mouth === "o") {
    g.ellipse(fx, my, r * 0.06, r * 0.08, 0, 0, Math.PI * 2);
    g.fill();
  } else {
    // open / grin / yell / teeth: a D-shaped mouth, dark inside, a tongue or teeth
    const w = mouth === "yell" ? 0.17 : mouth === "grin" || mouth === "teeth" ? 0.2 : 0.13;
    const h = mouth === "yell" ? 0.2 : mouth === "grin" ? 0.13 : mouth === "teeth" ? 0.1 : 0.12;
    g.moveTo(fx - r * w, my - r * 0.02);
    g.quadraticCurveTo(fx, my + r * h * 2, fx + r * w, my - r * 0.02);
    g.closePath();
    g.fill();
    g.save();
    g.clip();
    if (mouth === "teeth" || mouth === "grin") {
      g.fillStyle = "#ffffff";
      g.fillRect(fx - r * w, my - r * 0.05, r * w * 2, r * 0.07);
    }
    g.fillStyle = "#e0606a";
    g.beginPath();
    g.ellipse(fx, my + r * h * 1.4, r * w * 0.6, r * h * 0.6, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }
  if (face.sweat) {
    g.fillStyle = "#8ad0f4";
    g.strokeStyle = INK;
    g.lineWidth = lw * 0.5;
    g.beginPath();
    const sx = -facing * r * 0.75;
    g.moveTo(sx, -r * 0.55);
    g.quadraticCurveTo(sx + r * 0.14, -r * 0.25, sx, -r * 0.2);
    g.quadraticCurveTo(sx - r * 0.14, -r * 0.25, sx, -r * 0.55);
    g.fill();
    g.stroke();
  }
  // ---- hats
  const hat = look.hat ?? "none";
  const hcol = look.hatColor ?? "#1a1a22";
  const hcol2 = look.hatColor2 ?? "#d6a137";
  g.lineWidth = lw;
  g.strokeStyle = INK;
  const outline = () => {
    g.fill();
    g.stroke();
  };
  if (hat === "toque") {
    g.fillStyle = "#fbfaf6";
    g.beginPath();
    g.rect(-r * 0.62, -r * 1.38, r * 1.24, r * 0.55);
    outline();
    g.beginPath();
    g.arc(-r * 0.42, -r * 1.48, r * 0.36, 0, Math.PI * 2);
    g.arc(0, -r * 1.62, r * 0.42, 0, Math.PI * 2);
    g.arc(r * 0.42, -r * 1.48, r * 0.36, 0, Math.PI * 2);
    g.fill();
    g.beginPath();
    g.arc(-r * 0.42, -r * 1.48, r * 0.36, Math.PI * 0.75, Math.PI * 1.75);
    g.stroke();
    g.beginPath();
    g.arc(0, -r * 1.62, r * 0.42, Math.PI * 1.1, Math.PI * 1.9);
    g.stroke();
    g.beginPath();
    g.arc(r * 0.42, -r * 1.48, r * 0.36, Math.PI * 1.25, Math.PI * 2.25);
    g.stroke();
  } else if (hat === "shako") {
    g.fillStyle = hcol;
    g.beginPath();
    g.moveTo(-r * 0.66, -r * 0.7);
    g.lineTo(-r * 0.58, -r * 1.55);
    g.lineTo(r * 0.58, -r * 1.55);
    g.lineTo(r * 0.66, -r * 0.7);
    g.closePath();
    outline();
    g.fillStyle = hcol2;
    g.beginPath();
    g.rect(-r * 0.2, -r * 1.25, r * 0.4, r * 0.32);
    outline();
    g.fillStyle = "#c8302a";
    g.beginPath();
    g.ellipse(0, -r * 1.78, r * 0.12, r * 0.24, 0, 0, Math.PI * 2);
    outline();
    g.fillStyle = INK;
    g.beginPath();
    g.ellipse(facing * r * 0.25, -r * 0.7, r * 0.5, r * 0.1, 0, 0, Math.PI * 2);
    g.fill();
  } else if (hat === "bicorne") {
    g.fillStyle = hcol;
    g.beginPath();
    g.moveTo(-r * 1.25, -r * 0.62);
    g.quadraticCurveTo(-r * 0.6, -r * 1.65, 0, -r * 1.55);
    g.quadraticCurveTo(r * 0.6, -r * 1.65, r * 1.25, -r * 0.62);
    g.quadraticCurveTo(0, -r * 0.92, -r * 1.25, -r * 0.62);
    outline();
    g.fillStyle = "#2a4aaa";
    g.beginPath();
    g.arc(facing * r * 0.35, -r * 1.12, r * 0.13, 0, Math.PI * 2);
    outline();
    g.fillStyle = "#c8302a";
    g.beginPath();
    g.arc(facing * r * 0.35, -r * 1.12, r * 0.06, 0, Math.PI * 2);
    g.fill();
  } else if (hat === "cap" || hat === "beret") {
    g.fillStyle = hcol;
    g.beginPath();
    g.ellipse(facing * r * 0.05, -r * 0.82, r * 0.92, r * 0.36, facing * 0.08, Math.PI, Math.PI * 2);
    g.closePath();
    outline();
    if (hat === "cap") {
      g.beginPath();
      g.ellipse(facing * r * 0.65, -r * 0.8, r * 0.42, r * 0.09, 0, 0, Math.PI * 2);
      outline();
    } else {
      g.fillStyle = hcol;
      g.beginPath();
      g.arc(facing * r * -0.05, -r * 1.2, r * 0.08, 0, Math.PI * 2);
      outline();
    }
  } else if (hat === "tophat") {
    g.fillStyle = hcol;
    g.beginPath();
    g.rect(-r * 0.55, -r * 1.75, r * 1.1, r * 0.95);
    outline();
    g.beginPath();
    g.ellipse(0, -r * 0.8, r * 0.95, r * 0.14, 0, 0, Math.PI * 2);
    outline();
  }
  if (hat !== "none") {
    g.strokeStyle = "rgba(255,255,255,0.45)";
    g.lineWidth = lw * 0.55;
    g.beginPath();
    if (hat === "toque") g.arc(-r * 0.2, -r * 1.6, r * 0.25, Math.PI * 1.15, Math.PI * 1.55);
    else if (hat === "shako" || hat === "tophat") {
      g.moveTo(-r * 0.4, -r * 1.45);
      g.lineTo(-r * 0.36, -r * 0.95);
    } else if (hat === "bicorne") {
      g.moveTo(-r * 0.75, -r * 1.05);
      g.quadraticCurveTo(-r * 0.4, -r * 1.42, -r * 0.05, -r * 1.42);
    } else {
      g.moveTo(-r * 0.55, -r * 1.0);
      g.quadraticCurveTo(-r * 0.25, -r * 1.12, r * 0.1, -r * 1.1);
    }
    g.stroke();
  }
  g.restore(); // head
  g.restore(); // body transform
  if (silhouette) {
    g.save();
    g.globalCompositeOperation = "source-atop";
    g.fillStyle = silhouette;
    g.fillRect(0, 0, W, H);
    g.restore();
  }
}

// ---------------------------------------------------------------- texture cache (bounded, keyed by quantized state)
type Tex = { tex: THREE.CanvasTexture; mat: THREE.MeshBasicMaterial; depth: THREE.MeshDepthMaterial };
const cache = new Map<string, Tex>();
const getTex = (look: FlatLook, face: FlatFace, pose: FlatPose, facing: 1 | -1, silhouette?: string): Tex => {
  const p = { ...pose, armL: pose.armL ? ([q(pose.armL[0]), q(pose.armL[1])] as [number, number]) : undefined, armR: pose.armR ? ([q(pose.armR[0]), q(pose.armR[1])] as [number, number]) : undefined, walk: pose.walk === undefined ? undefined : q(((pose.walk % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2), 0.2), bob: q(pose.bob ?? 0, 1), lean: q(pose.lean ?? 0, 1), tilt: q(pose.tilt ?? 0, 1), squash: q(pose.squash ?? 0, 0.1) };
  const f = { ...face, look: q(face.look ?? 0.25, 0.1) };
  const key = JSON.stringify([look, f, p, facing, silhouette ?? ""]);
  let t = cache.get(key);
  if (!t) {
    if (cache.size > 150) {
      for (const v of cache.values()) {
        v.tex.dispose();
        v.mat.dispose();
        v.depth.dispose();
      }
      cache.clear();
    }
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    draw(c.getContext("2d")!, look, f, p, facing, silhouette);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    tex.generateMipmaps = true;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    const mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, toneMapped: false, side: THREE.DoubleSide });
    const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
    t = { tex, mat, depth };
    cache.set(key, t);
  }
  return t;
};

/** world position of a hand (for props held in it) */
export const flatHandWorld = (o: { position: V3; height?: number; cam: V3; facing?: 1 | -1; look?: FlatLook; pose?: FlatPose; side: "L" | "R" }): V3 => {
  const h = o.height ?? 1.7;
  const L = layout(o.look ?? {});
  const a = (o.side === "L" ? o.pose?.armL : o.pose?.armR) ?? [8, 10];
  const p = armPts(L, o.side === "L" ? -1 : 1, a as [number, number]);
  const k = h / CH;
  const lx = (p.hx - W / 2) * k;
  const ly = (FOOT - p.hy) * k;
  const yaw = Math.atan2(o.cam[0] - o.position[0], o.cam[2] - o.position[2]);
  return [o.position[0] + Math.cos(yaw) * lx, o.position[1] + ly, o.position[2] - Math.sin(yaw) * lx];
};
/** world position of the head center */
export const flatHeadWorld = (position: V3, height = 1.7, look: FlatLook = {}): V3 => {
  const L = layout(look);
  return [position[0], position[1] + (FOOT - L.headCy) * (height / CH), position[2]];
};

export const FlatChar: React.FC<FlatCharProps> = ({ position, height = 1.7, cam, facing = 1, look = {}, face = {}, pose = {}, castShadow = true, silhouette }) => {
  const t = getTex(look, face, pose, facing, silhouette);
  const k = height / CH;
  const pw = W * k;
  const ph = H * k;
  const yaw = Math.atan2(cam[0] - position[0], cam[2] - position[2]);
  return (
    <group position={position} rotation={[0, yaw, 0]}>
      <mesh position={[0, ph / 2 - (H - FOOT) * k, 0]} material={t.mat} customDepthMaterial={t.depth} castShadow={castShadow} userData={{ outline: false }}>
        <planeGeometry args={[pw, ph]} />
      </mesh>
    </group>
  );
};
