import { drawStick, HAIR } from '../web/char.js';
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#9aa;margin:0';
  for (const [f, hands, action] of [[1, { L: 'rest:chest', R: 'free' }, 'crossed'], [-1, { L: 'rest:chest', R: 'free' }, 'crossed'], [1, { L: 'rest:chest', R: 'free' }, 'stand']]) {
    const c = drawStick({ action, face: f, hands, outfit: { garment: 'shirt', color: '#c8392b', buttons: 6 }, hair: HAIR.side() });
    c.style.cssText = 'width:240px;height:300px;border:1px solid #788'; document.body.appendChild(c);
    console.error('DBG', action, f, JSON.stringify(c.anchors.hands.map(p => [Math.round(p.x), Math.round(p.y)])), c.issues.join('|'));
  }
}
