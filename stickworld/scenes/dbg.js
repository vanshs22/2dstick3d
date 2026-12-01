import { drawStick, HAIR } from '../web/char.js';
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#9aa;margin:0';
  const base = { outfit: { garment: 'overalls', color: '#3a5a9a', shirt: '#e8c040', apron: null }, hair: HAIR.cap(), hairColor: '#6a4028', light: -1 };
  for (const [view, hands, action, o] of [['front', { L: 'hold:book', R: 'hold:book' }, 'stand'], ['back', { L: 'hold:book', R: 'hold:book' }, 'stand'],
    ['front', { L: 'gesture', R: 'free' }, 'talk'], ['back', { L: 'gesture', R: 'free' }, 'talk'], ['back', { L: 'free', R: 'free' }, 'stand', { garment: 'dress', color: '#e8866a', apron: '#f2e0c8' }]]) {
    const c = drawStick(Object.assign({}, base, { view, face: 1, hands, action }, o ? { outfit: o, hair: HAIR.bun() } : {}));
    c.style.cssText = 'width:240px;height:300px;border:1px solid #788'; document.body.appendChild(c); console.error('DBG', view, action, c.issues.join('|') || 'OK');
  }
}
