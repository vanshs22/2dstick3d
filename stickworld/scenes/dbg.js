import { drawStick, HAIR } from '../web/char.js';
export async function build({ renderer }) {
  renderer.domElement.style.display = 'none'; document.body.style.cssText = 'background:#e8d8c8;margin:0';
  const C = [
    { action: 'stand', face: -1, outfit: { garment: 'shirt', color: '#2a9a90' , buttons: 0, pants: '#7a5030' }, hair: HAIR.fedora('#d8c090', '#6a4a2a'), mustache: true, emotion: 'annoyed', seed: 'cowboy' },
    { action: 'stand', face: 1, outfit: { garment: 'dress', color: '#8a2a4a', buttons: 6 }, hair: HAIR.bun('#3a2a2a', null), emotion: 'smug', seed: 'wife', hands: { R: 'hold:paper', L: 'free' } },
    { action: 'sit', face: 1, outfit: { garment: 'tee', color: '#6a7a9a' }, hair: HAIR.short('#a0502a'), emotion: 'smug', seed: 'prisoner' },
    { action: 'stand', face: 1, outfit: { garment: 'overalls', color: '#3a5a9a', shirt: '#e8c040' }, hair: HAIR.cap(), emotion: 'smug', seed: 'inventor' },
  ];
  for (const sp of C) { const c = drawStick(sp); c.style.cssText = 'width:240px;height:300px'; document.body.appendChild(c); }
}
