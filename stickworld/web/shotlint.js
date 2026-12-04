// Shot document lint. usage: node web/shotlint.js films/<film>/shots.json
// A shot document is production data, not camera numbers. Every shot has the 15 fields below; the lint rejects weak shots.
import fs from 'node:fs';
export const FIELDS = ['id', 'dur', 'narration', 'purpose', 'visual_action', 'location', 'characters', 'character_actions', 'environment_activity', 'composition', 'camera', 'lighting', 'transition', 'sfx', 'assets'];
const SCALES = ['wide', 'medium', 'close', 'insert', 'diagram'], PURPOSES = ['establish', 'action', 'reaction', 'insert', 'reveal', 'payoff', 'explain', 'button', 'transition'];
export function lint(doc) {
  const bad = [], S = doc.shots; let prevScale = '', prevLoc = '', sameScaleRun = 0; const heights = new Set(), locs = new Set(), rigs = {};
  S.forEach((s, i) => {
    for (const f of FIELDS) if (s[f] === undefined || s[f] === '' || (Array.isArray(s[f]) && !s[f].length && !['characters', 'character_actions', 'sfx'].includes(f))) bad.push(`${s.id || '#' + i}: missing '${f}'`);
    if (!PURPOSES.includes(s.purpose)) bad.push(`${s.id}: purpose '${s.purpose}' must be one of ${PURPOSES.join('/')}`);
    const c = s.camera || {}; if (!SCALES.includes(c.scale)) bad.push(`${s.id}: camera.scale must be ${SCALES.join('/')}`);
    if (!c.rig || !c.height || c.angle === undefined || !c.fov) bad.push(`${s.id}: camera needs rig, height (m), angle, fov`);
    const L = s.composition || {}; for (const k of ['fg', 'mg', 'bg']) if (!L[k]) bad.push(`${s.id}: composition.${k} empty: every shot needs foreground, middle ground and background`);
    if ((s.purpose === 'action' || s.purpose === 'reaction' || s.purpose === 'payoff') && !(s.character_actions || []).length && !s.object_action) bad.push(`${s.id}: ${s.purpose} shot with no character or object action: a shot needs meaningful activity, not a camera move on a still scene`);
    if (!(s.environment_activity || []).length) bad.push(`${s.id}: no environment activity (water, smoke, flags, crowd, birds, steam...)`);
    if ((s.characters || []).length >= 2 && (s.character_actions || []).length < 2 && s.camera.scale !== 'insert') bad.push(`${s.id}: ${(s.characters || []).length} characters but ${(s.character_actions || []).length} action(s): group shots need staggered reactions`);
    if (c.scale === prevScale && s.location === prevLoc && c.scale !== 'insert') { sameScaleRun++; if (sameScaleRun >= 1) bad.push(`${s.id}: same shot scale (${c.scale}) as the previous shot in the same place: change the scale`); } else sameScaleRun = 0;
    if (c.rig === 'zoom') bad.push(`${s.id}: rig 'zoom' is banned (use dolly/track/orbit/crane/static)`);
    heights.add(c.height < 0.9 ? 'low' : c.height < 2.2 ? 'eye' : c.height < 6 ? 'high' : 'aerial'); locs.add(s.location); rigs[c.rig] = (rigs[c.rig] || 0) + 1; prevScale = c.scale; prevLoc = s.location;
    if (s.dur < 0.8 || s.dur > 7) bad.push(`${s.id}: duration ${s.dur} s outside 0.8-7 s`);
  });
  const tot = S.reduce((a, s) => a + s.dur, 0);
  if (heights.size < 3) bad.push(`film: only ${heights.size} camera-height class(es) (${[...heights]}): the references use low, eye, high and aerial/top-down`);
  if (locs.size < Math.ceil(tot / 6)) bad.push(`film: ${locs.size} locations in ${tot.toFixed(0)} s (the references average one new place per ~5 s): add distinct sets`);
  if (!S.some(s => s.camera.scale === 'insert')) bad.push('film: no insert/macro shot (the references have one every ~8 s)');
  if (!S.some(s => s.camera.scale === 'diagram')) bad.push('film: no cutaway/diagram shot explaining the mechanism');
  const nz = S.filter(s => ['dolly', 'track', 'orbit', 'crane'].includes(s.camera.rig)).length; if (nz < S.length * 0.5) bad.push(`film: only ${nz}/${S.length} shots use a spatial camera move`);
  const reason = S.find(s => s.purpose === 'explain'); if (!reason) bad.push('film: no explain shot: show the mechanism, do not just narrate it');
  return bad;
}
if (process.argv[1] && process.argv[1].endsWith('shotlint.js') && process.argv[2]) { const doc = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), bad = lint(doc);
  const tot = doc.shots.reduce((a, s) => a + s.dur, 0); console.log(`${doc.shots.length} shots, ${tot.toFixed(1)} s`); console.log(bad.length ? bad.map(b => 'SHOT LINT ' + b).join('\n') : 'shot lint OK'); process.exit(bad.length ? 1 : 0); }
