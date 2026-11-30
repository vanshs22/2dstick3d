import { drawStick, HAIR } from '../web/char.js';
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#9aa;margin:0';
  for (const [a, f, hands] of [['wave', -1], ['wave', 1], ['stand', 1], ['talk', -1], ['holdLow', 1, { R: 'hold:lantern', L: 'hold:shovel' }], ['talk', 1, { R: 'free', L: 'gesture' }]]) {
    const c = drawStick({ action: a, face: f, hands, outfit: { garment: 'tee', color: '#2a9a90' }, hair: HAIR.short() });
    c.style.cssText = 'width:240px;height:300px;border:1px solid #788'; document.body.appendChild(c);
    console.error('DBG', a, f, JSON.stringify(c.anchors.hands.map(p => [Math.round(p.x), Math.round(p.y)])));
  }
}
