// character-logic test sheet: object-first tasks in both facings + one deliberately broken spec
import { drawStick, HAIR } from '../web/char.js';
const T = [
  ['read book', { action: 'stand', hands: { L: 'hold:book', R: 'hold:book' } }, 1],
  ['read book', { action: 'stand', hands: { L: 'hold:book', R: 'hold:book' } }, -1],
  ['write: pad own-L (pic-right)', { action: 'stand', hands: { L: 'hold:notepad', R: 'write:notepad' } }, 1],
  ['write: pad own-L (pic-right)', { action: 'stand', hands: { L: 'hold:notepad', R: 'write:notepad' } }, -1],
  ['newspaper', { action: 'stand', hands: { L: 'hold:newspaper', R: 'hold:newspaper' } }, 1],
  ['carry box', { action: 'carry', hands: { L: 'hold:box', R: 'hold:box' } }, 1],
  ['tray', { action: 'stand', hands: { L: 'hold:tray', R: 'hold:tray' } }, -1],
  ['map', { action: 'stand', hands: { L: 'hold:map', R: 'hold:map' } }, 1],
  ['write at table', { action: 'stand', objects: [{ item: 'notepad', at: 'table', angle: -1.45 }], hands: { L: 'free', R: 'write:notepad' } }, 1],
  ['BROKEN: write, no pad', { action: 'stand', hands: { L: 'free', R: 'write:notepad' } }, 1],
];
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#9aa;margin:0;width:1250px';
  T.forEach(([name, sp, f], i) => {
    const c = drawStick(Object.assign({ face: f, seed: i, outfit: { garment: i % 2 ? 'shirt' : 'tee', color: ['#2a9a90', '#c8392b', '#3a5a9a', '#8a5a8a'][i % 4], buttons: i % 2 ? 5 : 0 }, hair: [HAIR.short(), HAIR.cap(), HAIR.bun(), HAIR.side()][i % 4] }, sp));
    if (name.includes('table')) { const g = c.getContext('2d'); g.fillStyle = '#8a5a3a'; g.fillRect(470, 976 - 357, 330, 16); g.fillRect(760, 976 - 357, 14, 357); }
    const d = document.createElement('div'); d.style.cssText = 'display:inline-block;position:relative'; c.style.cssText = 'width:240px;height:300px;border:1px solid #788';
    const l = document.createElement('div'); l.style.cssText = 'position:absolute;left:3px;top:2px;font:12px sans-serif'; l.textContent = name + (c.issues.length ? ' !' : ' ✓'); d.append(c, l); document.body.appendChild(d);
    console.error('LOGIC', name, f, c.issues.join(' | ') || 'OK');
  });
}
