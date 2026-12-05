// CLIP SHEET: every body clip drawn at fixed times (rows = clips, columns = time) with the profile named in the label; prints the biggest joint step per frame (pop detector) and foot/ground info.
import { drawStick, HAIR } from '../web/char.js';
import '../web/clips.js';
const LOOK = { outfit: { garment: 'shirt', color: '#c8392b' }, hair: HAIR.side('#3a2a2a') };
const ROWS = (window.CLIPROWS || [['liftHeavy', 2.6, 'neutral'], ['carryWalk', 1.2, 'neutral'], ['hide', 1.4, 'nervous'], ['peek', 2.2, 'nervous'], ['pullHeavy', 1.3, 'neutral'], ['laughBody', 3.0, 'funny'], ['cry', 2.0, 'neutral'], ['nervous', 2.4, 'nervous'], ['startle', 1.0, 'neutral'], ['angry', 1.8, 'angry'], ['stumble', 1.6, 'neutral'], ['lookAround', 3.2, 'neutral']]);
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#dfe3e6;margin:0;width:1500px;font:13px sans-serif';
  for (const [clip, dur, profile] of ROWS) { const row = document.createElement('div'); row.style.cssText = 'display:flex;align-items:flex-end;border-bottom:1px solid #99a;position:relative;padding-top:18px';
    const l = document.createElement('div'); l.style.cssText = 'position:absolute;left:4px;top:2px;font-weight:bold'; l.textContent = `${clip} [${profile}] ${dur}s`; row.appendChild(l); let prev = null, worst = 0;
    const N = 14; for (let i = 0; i < N; i++) { const t = (i / (N - 1)) * dur, c = drawStick(Object.assign({ face: 1, action: clip, t, profile, seed: clip }, LOOK)), A = c.anchors, J = [A.hands[0], A.hands[1], A.head, A.hip];
      const k = document.createElement('canvas'); k.width = 100; k.height = 125; k.getContext('2d').drawImage(c, 0, 0, 800, 1000, 0, 0, 100, 125); row.appendChild(k);
      if (prev) { const dd = Math.max(...J.map((v, q) => Math.hypot(v.x - prev[q].x, v.y - prev[q].y))); worst = Math.max(worst, dd); } prev = J.map(v => ({ x: v.x, y: v.y })); }
    console.error(`CLIP ${clip}: max joint step between sheet columns ${worst.toFixed(0)} px`); document.body.appendChild(row); }
  window.ready = true; window.renderFrame = async () => {};
}
