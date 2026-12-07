// CARD gate (hard): the story's graphic cards (render/cards.tsx) follow the motion rules learned from Herk Edit Kit and Bang Motion:
// one idea per card (a short title, at most 3 document lines), 1.0-3.0 s on screen (enter 0.4 s, read, leave 0.3 s), no overlap,
// and no card over a cut (a card covers one beat; the cut belongs to the camera).
import * as TK from '@story/takes';
import {SHOT_REAL} from '@story/timeline';
import type {CardSpec} from '../render/cards';
const KINDS = ['calendar', 'document', 'map', 'counter'];
export function cards(): {kind: 'CARD'; key: string; f: number; msg: string}[] {
  const C = ((TK as any).CARDS ?? []) as CardSpec[], out: {kind: 'CARD'; key: string; f: number; msg: string}[] = [];
  const P = (c: CardSpec, i: number, m: string) => out.push({kind: 'CARD', key: `card${i}`, f: Math.round(c.t0 * 30), msg: `card ${i} (${c.kind} ${c.t0}-${c.t1} s): ${m}`});
  const cuts = Object.values(SHOT_REAL);
  C.forEach((c, i) => {
    if (!KINDS.includes(c.kind)) P(c, i, `unknown kind (${KINDS.join(', ')})`);
    const d = c.t1 - c.t0;
    if (d < 1.0 || d > 3.0) P(c, i, `${d.toFixed(2)} s on screen (one idea per card: 1.0-3.0 s)`);
    if (c.title && c.title.trim().split(/\s+/).length > 5) P(c, i, `title has ${c.title.trim().split(/\s+/).length} words (5 at most: one idea)`);
    if ((c.text ?? []).length > 3) P(c, i, `${c.text!.length} document lines (3 at most)`);
    if (c.kind === 'counter' && c.value === undefined) P(c, i, 'counter with no value');
    if (c.kind === 'map' && !c.places) P(c, i, 'map with no places');
    if (cuts.some((t) => t > c.t0 + 0.2 && t < c.t1 - 0.2)) P(c, i, 'a cut falls inside the card (place the card on one shot)');
    if (i && c.t0 < C[i - 1].t1) P(c, i, `overlaps card ${i - 1}`);
  });
  return out;
}
