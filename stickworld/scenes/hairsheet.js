// hair contact sheet: every hair style x 4 views (3/4 right, 3/4 left, side, back), head + shoulders, flat on the page
import { drawStick, HAIR } from '../web/char.js';
const STYLES = [['side', '#3a2a2a', 'shirt', '#c8392b'], ['short', '#7a4a20', 'tee', '#3a7ac8'], ['kid', '#5a3820', 'tee', '#e8b030'],
  ['bun', '#5a3a2a', 'dress', '#c85a4a'], ['long', '#c89040', 'dress', '#2a9a90']];
const VIEWS = [['front', 1, '3/4 R'], ['front', -1, '3/4 L'], ['side', 1, 'side'], ['back', 1, 'back']];
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#c9d3d6;margin:0;width:1080px;font:16px sans-serif';
  const rep = [];
  for (const [h, col, garment, color] of STYLES) { const row = document.createElement('div'); row.style.cssText = 'display:flex';
    for (const [view, face, lab] of VIEWS) { const c = drawStick({ action: 'stand', view, face, outfit: { garment, color }, hair: HAIR[h](col), hairColor: col, emotion: 'happy', seed: h });
      const o = document.createElement('canvas'); o.width = 270; o.height = 230; o.getContext('2d').drawImage(c, 150, 60, 500, 425, 0, 0, 270, 230);
      const d = document.createElement('div'); d.style.cssText = 'position:relative;border:1px solid #9aa'; const l = document.createElement('div'); l.textContent = `${h} · ${lab}`; l.style.cssText = 'position:absolute;left:6px;top:4px';
      d.append(o, l); row.appendChild(d); if (c.issues.length) rep.push(`${h}/${lab}: ${c.issues.join(', ')}`); }
    document.body.appendChild(row); }
  console.error('ISSUES ' + (rep.join(' | ') || 'none'));
}
