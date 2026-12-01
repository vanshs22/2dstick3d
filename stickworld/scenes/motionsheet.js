// motion sheet: each pose change frame by frame (4 frames before it starts .. 4 after it settles) + an onion-skin overlay of
// all of them. Prints the biggest joint step per frame (px of a 1000 px card): smooth human motion stays < 55 and has no spikes.
import { drawStick, HAIR } from '../web/char.js';
import { perform } from '../web/motion.js';
const CASES = [
  ['point at something', { outfit: { garment: 'shirt', color: '#c8392b' }, hair: HAIR.side('#3a2a2a') }, [{ t: 0, action: 'stand', emotion: 'neutral' }, { t: 0.3, action: 'point', emotion: 'happy', gaze: [1, 0.2], dur: 0.6 }]],
  ['laugh at the table', { outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.kid('#7a4a20') }, [{ t: 0, action: 'sit', emotion: 'happy' }, { t: 0.3, action: 'sitLaugh', emotion: 'laugh', dur: 0.55 }]],
  ['wave hello', { outfit: { garment: 'dress', color: '#c85a4a' }, hair: HAIR.bun('#5a3a2a') }, [{ t: 0, action: 'stand', emotion: 'neutral' }, { t: 0.3, action: 'wave', emotion: 'happy', dur: 0.65 }]],
  ['shrug', { outfit: { garment: 'suit', color: '#3a3a48' }, hair: HAIR.short('#4a3020') }, [{ t: 0, action: 'stand', emotion: 'neutral' }, { t: 0.3, action: 'shrug', emotion: 'confused', dur: 0.5 }]],
];
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#d8dde0;margin:0;width:1080px;font:14px sans-serif';
  for (const [name, look, track] of CASES) {
    const t0 = track[1].t, t1 = t0 + track[1].dur, frames = []; for (let fr = Math.round(t0 * 30) - 4; fr <= Math.round(t1 * 30) + 4; fr++) frames.push(fr);
    const row = document.createElement('div'); row.style.cssText = 'position:relative;display:flex;align-items:flex-end;border-bottom:1px solid #9aa';
    const onion = document.createElement('canvas'); onion.width = 200; onion.height = 250; const og = onion.getContext('2d');
    let prev = null, worst = 0, steps = [];
    frames.forEach((fr, i) => { const p = perform(track, fr / 30), c = drawStick(Object.assign({ face: 1, seed: name, blink: p.blink, emotion: p.emotion, action: p.action, blend: p.blend, pose: p.pose }, look));
      const A = c.anchors, J = [A.hands[0], A.hands[1], A.head, A.hip];
      if (prev) { const d = Math.max(...J.map((v, k) => Math.hypot(v.x - prev[k].x, v.y - prev[k].y))); steps.push(d.toFixed(0)); worst = Math.max(worst, d); } prev = J.map(v => ({ x: v.x, y: v.y }));
      og.globalAlpha = i === frames.length - 1 ? 1 : 0.18; og.drawImage(c, 0, 0, 800, 1000, 0, 0, 200, 250);
      const k = document.createElement('canvas'); k.width = 34; k.height = 58; k.getContext('2d').drawImage(c, 150, 150, 500, 850, 0, 0, 34, 58);
      const d = document.createElement('div'); d.style.cssText = 'position:relative;text-align:center;font-size:10px'; d.append(k, Object.assign(document.createElement('div'), { textContent: (fr >= Math.round(t0 * 30) && fr <= Math.round(t1 * 30)) ? 'f' + fr : '·' + fr }));
      row.appendChild(d); });
    row.prepend(onion); const l = document.createElement('div'); l.style.cssText = 'position:absolute;left:6px;top:4px;font-weight:bold'; l.textContent = `${name}  (max step ${worst.toFixed(0)} px)`; row.appendChild(l);
    document.body.appendChild(row); console.error(`MOTION ${name}: per-frame joint steps ${steps.join(' ')} -> ${worst > 55 ? 'POP' : 'smooth'}`); }
}
