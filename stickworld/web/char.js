// Stickman card drawer (our own design, matched to the reference refs by eye + measurement).
// Design canvas 600x1000, soles at y=980. Head ~ torso width, figure ~3.4 head heights.
export const INK = '#241a1e';

function ell(g, x, y, rx, ry, fill, lw = 0, stroke = INK) {
  g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (lw) { g.lineWidth = lw; g.strokeStyle = stroke; g.stroke(); }
}
function pill(g, x, y, w, h, r, fill, lw) {
  g.beginPath(); g.roundRect(x - w / 2, y, w, h, r); if (fill) { g.fillStyle = fill; g.fill(); }
  if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); }
}
function limb(g, pts, w) {
  g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p);
  g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = INK; g.stroke();
}
// soft form shading: light from `light` side (-1 left, 1 right)
function shade(g, x, y, w, h, light, k = 0.28) {
  const gr = g.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
  const a = `rgba(255,240,220,${k * 0.6})`, b = `rgba(20,10,40,${k})`;
  gr.addColorStop(0, light < 0 ? a : b); gr.addColorStop(0.55, 'rgba(0,0,0,0)'); gr.addColorStop(1, light < 0 ? b : a);
  g.save(); g.globalCompositeOperation = 'source-atop'; g.fillStyle = gr; g.fillRect(x - w / 2, y, w, h); g.restore();
}

export function drawStick(spec) {
  const c = document.createElement('canvas'); c.width = 600; c.height = 1000;
  const g = c.getContext('2d');
  const s = Object.assign({ skin: '#f6e0cf', body: '#c8402f', light: -1, headR: 125, torsoH: 300, dress: false,
    eyes: 'dot', brows: [0, 0], mouth: 'flat', look: [0, 0], arms: { l: [[-150, 110], [-120, 230]], r: [[150, 110], [120, 230]] } }, spec);
  const HX = 300, HY = 980 - 330 - s.torsoH - s.headR * 0.78;
  const TY = HY + s.headR * 0.72, TW = s.headR * 1.95;
  const LW = s.headR * 0.085;                    // limb thickness ~0.085 head radius
  // body layer (separate canvas so shading stays inside)
  const b = document.createElement('canvas'); b.width = 600; b.height = 1000; const bg = b.getContext('2d');
  const legTop = TY + s.torsoH - 20;
  if (!s.dress) {
    limb(g, [[HX - TW * 0.18, legTop], [HX - TW * 0.2 + (s.legL || 0), 975]], LW);
    limb(g, [[HX + TW * 0.18, legTop], [HX + TW * 0.2 + (s.legR || 0), 975]], LW);
    ell(g, HX - TW * 0.2 + (s.legL || 0) - 8, 975, 24, 10, INK); ell(g, HX + TW * 0.2 + (s.legR || 0) + 8, 975, 24, 10, INK);
  }
  g.save(); g.translate(HX, legTop); g.rotate(s.lean || 0); g.translate(-HX, -legTop); // torso lean pivots at the hips
  const th = s.dress ? 980 - TY : s.torsoH;
  pill(bg, HX, TY, TW, th, s.dress ? [TW * 0.45, TW * 0.45, 30, 30] : TW * 0.45, s.body, 0);
  if (s.stripes) { bg.save(); bg.globalCompositeOperation = 'source-atop'; bg.strokeStyle = s.stripes; bg.lineWidth = 3;
    for (let x = HX - TW / 2; x < HX + TW / 2; x += 11) { bg.beginPath(); bg.moveTo(x, TY); bg.lineTo(x, TY + th); bg.stroke(); } bg.restore(); }
  if (s.top) { bg.save(); bg.globalCompositeOperation = 'source-atop'; bg.fillStyle = s.top; bg.fillRect(0, TY, 600, s.torsoH * 0.45); bg.restore(); }
  if (s.buttons) for (let i = 0; i < 5; i++) ell(bg, HX + 6, TY + 50 + i * 42, 6, 6, '#f1e3c8', 2);
  if (s.collar) { bg.fillStyle = s.collar; bg.beginPath(); bg.moveTo(HX - 55, TY); bg.lineTo(HX, TY + 55); bg.lineTo(HX + 55, TY); bg.fill(); }
  shade(bg, HX, TY, TW, th, s.light, 0.32);
  g.drawImage(b, 0, 0);
  pill(g, HX, TY, TW, th, s.dress ? [TW * 0.45, TW * 0.45, 30, 30] : TW * 0.45, null, 0);
  g.lineWidth = s.headR * 0.085; g.strokeStyle = INK; g.stroke();
  // arms: shoulder -> elbow -> hand (offsets from shoulder)
  for (const side of ['l', 'r']) {
    const sx = HX + (side === 'l' ? -1 : 1) * TW * 0.36, sy = TY + 55;
    const [e, h] = s.arms[side];
    limb(g, [[sx, sy], [sx + e[0] * 0.6, sy + e[1] * 0.6], [sx + h[0] * 0.6, sy + h[1] * 0.6]], LW);
    ell(g, sx + h[0] * 0.6, sy + h[1] * 0.6, LW * 1.35, LW * 1.35, INK);
  }
  if (s.prop) s.prop(g, HX, TY);
  // head
  const hc = document.createElement('canvas'); hc.width = 600; hc.height = 1000; const hg = hc.getContext('2d');
  ell(hg, HX, HY, s.headR, s.headR * 0.95, s.skin);
  shade(hg, HX, HY - s.headR, s.headR * 2, s.headR * 2, s.light, 0.16);
  g.drawImage(hc, 0, 0);
  ell(g, HX, HY, s.headR, s.headR * 0.95, null, s.headR * 0.09);
  if (s.hair) s.hair(g, HX, HY, s.headR);
  // face (lx, ly = gaze offset)
  const [lx, ly] = s.look, ex = s.headR * 0.33, ey = HY - s.headR * 0.05;
  for (const k of [-1, 1]) {
    const x = HX + k * ex + lx * 10, y = ey + ly * 8;
    if (s.eyes === 'dot') ell(g, x, y, 9, 12, INK);
    else if (s.eyes === 'lid') { ell(g, x, y + 4, 22, 16, '#fff', 4); g.save(); g.beginPath(); g.ellipse(x, y + 4, 22, 16, 0, 0, Math.PI * 2); g.clip(); ell(g, x + lx * 6, y + 8, 8, 8, INK); g.fillStyle = s.skin; g.fillRect(x - 24, y - 14, 48, 15); g.restore(); limb(g, [[x - 22, y + 1], [x + 22, y + 1]], 5); }
    const a = s.brows[k < 0 ? 0 : 1];
    limb(g, [[x - 26, y - 34 - a * k * 8], [x + 26, y - 34 + a * k * 8]], 9);
  }
  const my = HY + s.headR * 0.42;
  if (s.mouth === 'flat') limb(g, [[HX - 22, my], [HX + 22, my]], 6);
  if (s.mouth === 'frown') { g.beginPath(); g.arc(HX, my + 16, 22, Math.PI * 1.15, Math.PI * 1.85); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); }
  if (s.mouth === 'open') { ell(g, HX + 4, my, 16, 20, '#3a1418', 5); ell(g, HX + 4, my + 9, 9, 6, '#d9636b'); }
  if (s.mustache) { g.fillStyle = INK; g.beginPath(); g.ellipse(HX - 20, my - 18, 30, 14, -0.25, 0, Math.PI * 2); g.ellipse(HX + 20, my - 18, 30, 14, 0.25, 0, Math.PI * 2); g.fill(); }
  if (s.sweat) { g.fillStyle = '#7fc6f0'; g.beginPath(); g.moveTo(HX + s.headR * 0.78, HY - s.headR * 0.62); g.quadraticCurveTo(HX + s.headR * 0.95, HY - s.headR * 0.3, HX + s.headR * 0.78, HY - s.headR * 0.28); g.quadraticCurveTo(HX + s.headR * 0.62, HY - s.headR * 0.3, HX + s.headR * 0.78, HY - s.headR * 0.62); g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); }
  g.restore();
  return c;
}

// hair / hat helpers
export const HAIR = {
  side: (col) => (g, x, y, r) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r * 1.02, Math.PI * 1.02, Math.PI * 1.75); g.quadraticCurveTo(x - r * 0.2, y - r * 0.55, x - r * 0.75, y - r * 0.1); g.closePath(); g.fill(); g.lineWidth = r * 0.06; g.strokeStyle = INK; g.stroke(); },
  bun: (col, band) => (g, x, y, r) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r * 1.03, Math.PI * 1.08, Math.PI * 1.92); g.quadraticCurveTo(x, y - r * 0.45, x - r, y - r * 0.2); g.closePath(); g.fill(); g.lineWidth = r * 0.06; g.strokeStyle = INK; g.stroke();
    if (band) { g.lineWidth = r * 0.12; g.strokeStyle = band; g.beginPath(); g.arc(x, y + r * 0.1, r * 0.92, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); } },
  beanie: (col, stripe) => (g, x, y, r) => { g.fillStyle = col; g.beginPath(); g.arc(x, y - r * 0.15, r * 0.98, Math.PI, 0); g.closePath(); g.fill(); g.lineWidth = r * 0.06; g.strokeStyle = INK; g.stroke();
    g.strokeStyle = stripe; g.lineWidth = r * 0.08; for (const k of [0.45, 0.7]) { g.beginPath(); g.arc(x, y - r * 0.15, r * 0.98 * k + r * 0.25, Math.PI * 1.05, Math.PI * 1.95); g.stroke(); }
    ell(g, x, y - r * 1.13, r * 0.2, r * 0.18, stripe, r * 0.05); },
};
