// debug: draw character canvases flat onto the page
import { drawStick, HAIR } from '../web/char.js';
export const SPECS = {
  man: { body: '#c8392b', stripes: 'rgba(120,20,20,.35)', buttons: true, mustache: true, eyes: 'lid', brows: [-0.5, 0.5], mouth: 'flat', hair: HAIR.side('#3a2a2a'), sweat: true, look: [0.3, 0], light: 1, arms: { l: [[-60, 150], [-130, 120]], r: [[60, 120], [40, 20]] } },
  woman: { body: '#e48a6a', dress: true, collar: '#3a8a8a', eyes: 'dot', brows: [0.7, -0.4], mouth: 'open', hair: HAIR.bun('#6a4030', '#e8d6b0'), look: [0.4, 0], light: 1, headR: 118, arms: { l: [[-90, 130], [-40, 230]], r: [[90, 140], [60, 250]] } },
  kid: { body: '#8ab0c8', dress: true, eyes: 'dot', brows: [0.3, -0.3], mouth: 'frown', hair: HAIR.beanie('#4a8a5a', '#e0c060'), light: 1 },
};
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none';
  document.body.style.background = '#9aa';
  for (const k in SPECS) { const c = drawStick(SPECS[k]); c.style.width = '230px'; document.body.appendChild(c); }
}
