// CROWD DIRECTOR: a group reacts as individuals, not clones. Each member gets an onset (instigator first, ripple after), a peak action + expression, a recovery,
// a different body orientation toward the point of attention, and its own idle phase.
import { perform } from './motion.js';
const rng = (seed) => { let s = (seed >>> 0) || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
const KINDS = {   // peak actions + expressions per reaction type, in order of how big they are; members take them in a shuffled order
  laugh: { peaks: ['laughBend', 'tearWipe', 'slapKnee', 'stand', 'cheer'], expr: ['laugh', 'laugh', 'laugh', 'laugh', 'delighted'], after: 'smug', base: ['stand', 'idle', 'doubt'] },
  gasp: { peaks: ['gasp', 'doubleTake', 'touch', 'scared', 'point'], expr: ['awe', 'shocked', 'awe', 'worried', 'excited'], after: 'awe', base: ['stand', 'idle'] },
  cheer: { peaks: ['cheer', 'cheer', 'wave', 'point'], expr: ['excited', 'delighted', 'excited', 'happy'], after: 'happy', base: ['stand', 'idle'] },
  doubt: { peaks: ['doubt', 'shrug', 'doubt', 'acepalm'], expr: ['suspicious', 'confused', 'smug', 'annoyed'], after: 'suspicious', base: ['stand', 'idle'] },
  awe: { peaks: ['gasp', 'touch', 'gasp', 'doubleTake'], expr: ['awe', 'awe', 'delighted', 'shocked'], after: 'awe', base: ['stand'] },
};
// members: [{ name, card }] ; opts: { kind, t0, instigator (index), delay: [min,max] seconds per rank, peak: seconds at peak, recover: seconds, target (lookAt), seed, baseExpr, intensity }
export function directCrowd(ctx, members, o) {
  const K = KINDS[o.kind], r = rng(o.seed ?? 5), order = members.map((m, i) => i).sort((a, b) => (a === (o.instigator ?? 0) ? -1 : b === (o.instigator ?? 0) ? 1 : r() - 0.5));
  const plan = members.map((m, i) => { const rank = order.indexOf(i), onset = o.t0 + (rank === 0 ? 0 : (o.delay?.[0] ?? 0.12) * rank + r() * ((o.delay?.[1] ?? 0.4) - (o.delay?.[0] ?? 0.12))), peakAt = (K.peaks.length + rank + Math.floor(r() * 3)) % K.peaks.length;
    const peak = K.peaks[peakAt], expr = K.expr[peakAt], base = K.base[Math.floor(r() * K.base.length)], dur = (o.peak ?? 1.2) * (0.7 + r() * 0.6), rec = o.recover ?? 0.8;
    const track = [{ t: -10, action: base, emotion: o.baseExpr || 'neutral' }, { t: onset, action: peak, emotion: expr, dur: 0.45 + r() * 0.2 }, { t: onset + dur, action: base === 'doubt' ? 'doubt' : 'stand', emotion: K.after, dur: rec }];
    m.card.userData.spec.lookAt = o.target; m.card.userData.spec.lookCheat = 0.15 + r() * 0.35;   // each person turns toward the point of attention by a different amount
    return { m, track, seed: Math.floor(r() * 1000) }; });
  return function update(t) { for (const p of plan) { const sp = p.m.card.userData.spec, st = perform(p.track, t); Object.assign(sp, { action: st.action, emotion: st.emotion, blend: st.blend, emoMix: st.emoMix }); sp.pose = Object.assign({}, sp.pose, st.pose); if (st.blink) sp.blink = true; ctx.life(p.m.card, t, p.seed); if (st.blink) sp.blink = true; } };
}
export const reactionKinds = Object.keys(KINDS);
