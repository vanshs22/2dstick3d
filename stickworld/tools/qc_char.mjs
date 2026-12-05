// Character ground-contact + pose QC (node, no browser). node tools/qc_char.mjs  -> JSON report + exit 1 on any hard failure.
import fs from 'fs'; import * as THREE from 'three'; import { loadGlb, Char3D, qcClip } from '../web/char3d.js'; import { ACTIONS } from '../web/actions.js';
const root = new URL('..', import.meta.url).pathname, cast = JSON.parse(fs.readFileSync(root + 'assets/char3d/cast.json')), rep = { chars: {}, hard: [], warn: [] };
const lowestAll = (ch) => { let lo = Infinity; const v = new THREE.Vector3(); for (const m of ch.skinned) { m.skeleton.update(); const n = m.geometry.attributes.position.count; for (let i = 0; i < n; i += 3) { m.getVertexPosition(i, v); v.applyMatrix4(m.matrixWorld); if (v.y < lo) lo = v.y; } } return lo; };
for (const [name, c] of Object.entries(cast)) {
  const b = fs.readFileSync(root + c.glb.slice(1)); const g = await loadGlb(null, b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); const R = rep.chars[name] = { clips: {}, actions: {} };
  for (const ground of [() => 0, (x, z) => 0.1 * Math.sin(x * 0.7) + 0.06 * z]) { const ch = new Char3D(g, { ground }); ch.initIK(c.spec, c.bones); ch.place(1.3, 0.7, 0.4);   // sloped/bumpy ground variant too
    const tag = ch.ground(1.3, 0.7) === 0 ? 'flat' : 'slope';
    for (const clip of Object.keys(ch.clips)) { const q = qcClip(ch, clip); R.clips[clip + ':' + tag] = { minY: +q.minY.toFixed(4), maxLowest: +q.maxLowest.toFixed(4), slide: +q.slideMean.toFixed(4), fails: q.fails }; q.fails.forEach(f => rep.hard.push(`${name} ${clip}/${tag}: ${f}`)); }
    for (const a of ACTIONS) { let worstFoot = 0, worstHand = 0, minBody = Infinity, floatMax = 0, n = 0; const air = a === 'jump';
      for (let i = 0; i <= 10; i++) { const t = i / 10 * 0.7; ch.place(1.3, 0.7, 0.4); const r = ch.doPose(a, { t, w: i / 10 }); ch.model.updateMatrixWorld(true);
        worstFoot = Math.max(worstFoot, r.footErr.L, r.footErr.R);
        for (const s in r.hands) worstHand = Math.max(worstHand, r.hands[s].err);
        const lo = lowestAll(ch) - ch.ground(ch.pos.x, ch.pos.z); minBody = Math.min(minBody, lo); if (!air) floatMax = Math.max(floatMax, Math.min(...ch.soleSamples().map(s => s.y)) - ch.ground(ch.pos.x, ch.pos.z)); n++; }
      const e = R.actions[a + ':' + tag] = { footErr: +worstFoot.toFixed(3), handErr: +worstHand.toFixed(3), minBody: +minBody.toFixed(3), float: +floatMax.toFixed(3) };
      if (e.footErr > 0.04 && !air) rep.warn.push(`${name} ${a}/${tag}: foot cannot reach plant point by ${e.footErr} m`);
      if (e.minBody < -0.04) rep.hard.push(`${name} ${a}/${tag}: body penetrates ground by ${-e.minBody} m`);
      if (e.float > 0.04) rep.hard.push(`${name} ${a}/${tag}: feet float ${e.float} m`); } } }
fs.writeFileSync(root + 'out/qc_char.json', JSON.stringify(rep, null, 1)); console.log('hard failures:', rep.hard.length, '\nwarnings:', rep.warn.length); rep.hard.slice(0, 25).forEach(x => console.log(' HARD', x)); rep.warn.slice(0, 25).forEach(x => console.log(' warn', x)); process.exit(rep.hard.length ? 1 : 0);
