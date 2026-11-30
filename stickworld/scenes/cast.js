// cast sheet: every action x a rotation of outfits/hair/emotions, flat on the page; prints validator issues
import { drawStick, HAIR, ACTIONS } from '../web/char.js';
const OUT = [
  { garment: 'shirt', color: '#c8392b', pattern: 'pinstripe', buttons: 5 }, { garment: 'dress', color: '#e48a6a', top: '#3a8a8a', collar: '#3a8a8a' },
  { garment: 'tee', color: '#2a9a90', pocket: '#c8302a' }, { garment: 'overalls', color: '#3a5a9a', shirt: '#e8c040' },
  { garment: 'suit', color: '#3a3a48', tie: '#a02020' }, { garment: 'robe', color: '#2a4a8a', sash: '#e0b040' },
  { garment: 'armor', color: '#8a9098' }, { garment: 'coat', color: '#7a5a3a', pants: '#3a3a48' },
];
const HAIRS = [HAIR.side('#3a2a2a'), HAIR.bun('#6a4030'), HAIR.cap(), HAIR.short('#7a4a20'), HAIR.fedora(), HAIR.chef(), HAIR.helmet(), HAIR.beanie()];
const HOLD = { lantern: 'holdLow', shovel: 'dig', sapling: 'plant', hammer: 'hammer', book: 'read', cup: 'drink', box: 'carry', sword: 'holdUp' };
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#9aa;margin:0;width:1600px';
  const names = Object.keys(ACTIONS); const rep = [];
  names.forEach((a, i) => { const prop = Object.keys(HOLD).find(k => HOLD[k] === a);
    const c = drawStick({ action: a, outfit: OUT[i % OUT.length], hair: HAIRS[i % HAIRS.length], face: i % 2 ? -1 : 1, mustache: i % 5 === 0, hold: prop ? { [i % 2 ? 0 : 1]: prop } : null });
    c.style.cssText = 'width:200px;height:250px;border:1px solid #788'; const d = document.createElement('div'); d.style.cssText = 'display:inline-block;position:relative';
    const l = document.createElement('div'); l.textContent = a + (c.issues.length ? ' !' : ''); l.style.cssText = 'position:absolute;left:4px;top:2px;font:12px sans-serif'; d.append(c, l); document.body.appendChild(d);
    if (c.issues.length) rep.push(a + ': ' + c.issues.join(', ')); });
  console.error('ISSUES ' + (rep.join(' | ') || 'none'));
}
