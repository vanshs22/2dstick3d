import { plan, qcShot, fitDistance } from '../web/camdir.js';
import { makeRig } from '../web/cinema.js';
const subj = [[0, 1.5, 0], [1.2, 1.4, 0.3]];
const shots = plan([{ t0: 0, t1: 4, subjects: [subj[0]], kind: 'hook' }, { t0: 4, t1: 12, subjects: subj, kind: 'talk', newPlace: true }, { t0: 12, t1: 16, subjects: subj, kind: 'payoff' }]);
let fail = 0;
for (const s of shots) { const cam = makeRig({}, s); const bad = qcShot(s, cam, undefined, () => (s.t0 < 4 ? [subj[0]] : subj)); console.log(s.id, s.rig, s.t0.toFixed(1) + '-' + s.t1.toFixed(1), 'd=' + s.framing.dist.toFixed(1), s.dissolve ? 'DISSOLVE' : '', bad.join('; ') || 'ok'); fail += bad.length; }
const lens = shots.map(s => s.t1 - s.t0); console.assert(Math.min(...lens) >= 3 && Math.max(...lens) <= 5.2, 'take length'); console.log('takes', lens.map(x => x.toFixed(1)).join(','), 'fail', fail); process.exit(fail ? 1 : 0);
