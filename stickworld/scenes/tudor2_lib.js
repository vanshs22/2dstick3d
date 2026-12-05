// Shared helpers for the Tudor remake: shot document access, directed cameras (cinema rigs), character making, staggered reactions.
import { LOOK as CAST, words } from './tudor_lib.js';
import { makeRig, lintShotRig } from '../web/cinema.js';
export { CAST, words };
export const mk = (ctx, key, x, z, yaw, extra = {}, scale = 1, y = 0) => ctx.card(Object.assign({ action: 'stand', yaw, emotion: 'neutral' }, CAST[key], extra), x, z, { scale, y: ctx.W ? ctx.W.height(x, z) : y });   // ctx.W (web/world.js) = the measured surface; the y argument is only a fallback for scenes without a World
export async function shotDoc() { return (await (await fetch('/films/tudor2/shots.json')).json()).shots; }
// rigs: { S01: { rig:'crane', from, to, look, look1, fov, move, fg:[objects] }, ... } -> registers cameras for those shots + lints them
export async function directed(ctx, rigs, doc0) {
  const doc = doc0 === 'inline' ? null : await shotDoc(); ctx.directed = [];
  for (const [id, r] of Object.entries(rigs)) { const sd = doc ? doc.find(x => x.id === id) : { t0: r.t0, t1: r.t1 }; if (!sd) throw new Error('no such shot ' + id); const shot = Object.assign({ id, t0: sd.t0, t1: sd.t1 }, r), fg = r.fg;
    // autoFg: place real objects between the camera path and the subject so the move has parallax BY CONSTRUCTION (not by luck)
    const fgl = [...(fg || [])]; if (r.autoFg) { ctx.scene.updateMatrixWorld(true); const cam = makeRig(ctx, shot);
      for (const o of r.autoFg) { const t = shot.t0 + (shot.t1 - shot.t0) * (o.q ?? 0.2), c = cam(t), pos = new ctx.THREE.Vector3(...c.pos), look = new ctx.THREE.Vector3(...c.look), dir = look.clone().sub(pos).setY(0).normalize(), right = new ctx.THREE.Vector3(-dir.z, 0, dir.x);
        const obj = o.make(ctx.THREE); const p = pos.clone().addScaledVector(dir, o.along ?? 1.4).addScaledVector(right, o.lateral ?? 0.5); obj.position.set(p.x, o.y ?? 0, p.z); obj.rotation.y = o.rot ?? 0; ctx.scene.add(obj); obj.updateMatrixWorld(true); fgl.push(obj); } }
    for (const m of lintShotRig(ctx, shot, fgl.length ? { fg: fgl } : {})) console.error('CAMERA ISSUE ' + m);
    ctx.directed.push({ shot, run: makeRig(ctx, shot) }); }
}
export function runDirected(ctx, t) { const shotAt = (x) => ctx.directed.find(q => x >= q.shot.t0 - 1e-6 && x < q.shot.t1 + 1e-6); ctx.isCut = !!shotAt(t) && shotAt(t - 1 / ctx.fps) !== shotAt(t);   // a hard cut is not camera motion: main.js zeroes the motion blur on it
  const d = ctx.directed.find(x => t >= x.shot.t0 - 1e-6 && t < x.shot.t1 + 1e-6) || ctx.directed[ctx.directed.length - 1], c = d.run(t);
  ctx.applyCam(ctx.camera, c); ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]); return d.shot; }
// staggered group reaction: person i starts `delay * i` after t0
export function react(card, t, t0, dur, emotion, base = 'neutral', shake = 0.012) { const sp = card.userData.spec, on = t >= t0 && t < t0 + dur; sp.emotion = on ? emotion : base; if (on && emotion === 'laugh') card.userData.bob = (card.userData.bob || 0) + shake * Math.abs(Math.sin((t - t0) * 12 + card.position.x * 3)); }
export const look = (ctx, o = {}) => { const { dof, ink, bloom, grade } = ctx; dof.range.value = o.dofRange ?? 1.4; dof.maxR.value = o.dofMax ?? 2.6; ink.width.value = 1.5; ink.strength.value = 0.85; bloom.strength = o.bloom ?? 0.3; bloom.threshold = 1.05; grade.sat.value = o.sat ?? 1.1; ctx.caption(''); };
