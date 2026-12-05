// QCX: per-frame measured state for the production QC (tools/qcreport.mjs reads it). Everything is MEASURED from the live scene (world surfaces, drawn anchors, camera), never from the intended plan.
import * as THREE from 'three';
export function qcx(ctx) {
  const W = ctx.W, cam = ctx.camera, V = (p) => [+p.x.toFixed(3), +p.y.toFixed(3), +p.z.toFixed(3)], proj = (p) => { const q = p.clone().project(cam); return [+q.x.toFixed(3), +q.y.toFixed(3), q.z]; };
  cam.updateMatrixWorld(); const camP = cam.position, dir = cam.getWorldDirection(new THREE.Vector3()), out = { f: Math.round(ctx.time * ctx.fps), t: +ctx.time.toFixed(3), cam: V(camP), dir: V(dir), isCut: !!ctx.isCut, actors: {}, objects: {}, shot: (ctx.shots || []).find(s => ctx.time >= s.t0 && ctx.time < s.t1)?.id };
  const threats = (ctx.threats || []).map(n => ctx.cast[n]).filter(Boolean).map(c => c.localToWorld(c.userData.anchor('head').clone()));
  for (const [n, c] of Object.entries(ctx.cast || {})) { const sp = c.userData.spec, A = c.userData.cv && c.userData.cv.anchors, root = W ? W.root(c) : { x: c.position.x, y: c.position.y, z: c.position.z, air: 0 };
    const head = c.localToWorld(c.userData.anchor('head').clone()), hands = (A && A.hands ? A.hands : []).map((_, k) => c.localToWorld(c.userData.anchor('hands', k).clone())), feet = (A && A.feet ? A.feet : []).map((F, k) => c.localToWorld(c.userData.anchor('feet', k).clone()));
    const hs = proj(head), top = proj(head.clone().add(new THREE.Vector3(0, 0.245 * (c.userData.scale || 1), 0)));   // head radius ~0.245 m x scale
    const a = { root: V(new THREE.Vector3(root.x, root.y, root.z)), air: +(root.air || 0).toFixed(3), ground: W ? +W.height(root.x, root.z).toFixed(3) : null, walkable: W ? W.walkable(root.x, root.z, 0.05) : null,
      feet: feet.map((p, k) => ({ y: +p.y.toFixed(3), d: W ? +(p.y - W.height(p.x, p.z, p.y + 0.3)).toFixed(3) : null, lifted: A.feet[k].y < 972 })), hands: hands.map(V), head: V(head), headScr: hs, headH: Math.abs(hs[1] - top[1]),   /* head diameter as a fraction of frame height (ndc is 2 units tall) */ inFrame: Math.abs(hs[0]) < 0.95 && Math.abs(hs[1]) < 0.95 && hs[2] < 1,
      action: sp.blend && sp.blend.k < 0.5 ? sp.blend.action : sp.action, emotion: sp.emotion, yaw: +(sp.yaw || 0).toFixed(2), drop: sp.pose && sp.pose.drop, occludedFromCam: W ? W.occluded([camP.x, camP.y, camP.z], [head.x, head.y, head.z]) : false,
      hiddenFromThreat: threats.length && W ? threats.every(e => W.occluded([e.x, e.y, e.z], [head.x, head.y, head.z])) : null, inObstacle: W ? W.obstacles.some(o => o.blocks && root.x > o.box.min.x && root.x < o.box.max.x && root.z > o.box.min.z && root.z < o.box.max.z && root.y < o.box.max.y - 0.05) : false };
    out.actors[n] = a; }
  for (const [n, o] of Object.entries(ctx.named || {})) { const p = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); const g = ctx.grips && ctx.grips.find(x => x.obj === o); out.objects[n] = { pos: V(p), ground: W ? +W.height(p.x, p.z).toFixed(3) : null, held: g ? g.state : null, gripErr: g && g.err != null ? +g.err.toFixed(3) : null, inCam: Math.abs(proj(p)[0]) < 1 && Math.abs(proj(p)[1]) < 1 }; }
  if (true) out.plan = (ctx.plan || []).map(p => ({ id: p.id, kind: p.kind, subject: p.subject, object: p.object, t0: +p.t0.toFixed(2), t1: +p.t1.toFixed(2), clip: p.beat?.micro?.clip, agents: p.beat?.micro?.agents }));
  return out; }
