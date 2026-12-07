import {SHOT_REAL} from '@story/timeline';
import {camAt} from '../camera/camera';
const st = Object.entries(SHOT_REAL).sort((a, b) => a[1] - b[1]);
st.forEach(([n, t0], i) => { const t1 = i + 1 < st.length ? st[i + 1][1] : 30; const a = camAt(t0 + 0.05), b = camAt(t1 - 0.05);
  const fa = a.l.clone().sub(a.p).normalize(), fb = b.l.clone().sub(b.p).normalize();
  console.log(n, a.key, (t1 - t0).toFixed(2), 'dist', a.p.distanceTo(a.anchor).toFixed(2), 'travel', a.p.distanceTo(b.p).toFixed(3), 'turn', (fa.angleTo(fb) * 57.3).toFixed(2), 'cam', a.p.toArray().map((v) => v.toFixed(1)).join(',')); });
