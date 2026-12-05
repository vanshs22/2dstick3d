// SEMANTIC PLANNER: narration -> events (agent, verb frame, patient, cause) -> micro-beats (each one a visible, animatable moment with a shot type, subject, clip and duration) -> plan for director.js.
// Rule based (shortcut: verb frames + clause grammar, no language model; swap parseEvents for an LLM that returns the same event objects).
import { SIZES } from './director.js';
// verb frames: stem -> what it means visually. cls decides the expansion; agent = body clip for the doer; emo = face; contagious = spreads through a group
export const FRAMES = [
  { id: 'speak', re: /\bsaid\b|\basked\b|\breplied\b|\banswered\b|\btold\b|whisper|explained|\bspoke\b|talked|greeted|\bsays\b|\basks\b|\btells\b|argued|offered|warned|\bsaid\b/, cls: 'dialogue', agent: 'talk', emo: 'talk' },
  { id: 'point', re: /point(ed|s)?\b|indicat/, cls: 'single', agent: 'point', emo: 'focused' },
  { id: 'laugh', re: /laugh|giggl|chuckl|snicker|mock|scoff|jeer/, cls: 'react', agent: 'laughBody', emo: 'laugh', contagious: true },
  { id: 'gasp', re: /gasp|stunn|amaz|astonish|marvel|stared in awe/, cls: 'react', agent: 'startle', emo: 'awe', contagious: true },
  { id: 'cheer', re: /cheer|applaud|celebrat/, cls: 'react', agent: 'cheer', emo: 'excited', contagious: true },
  { id: 'notice', re: /\bsaw\b|\bsee\b|\bseeing\b|notic|spott|discover|\bfound\b|stared|watch|\blooked\b/, cls: 'notice', agent: 'doubleTake', emo: 'shocked' },
  { id: 'lift', re: /\blift|hoist|\braise|\bheave|\bheaved/, cls: 'effort', agent: 'liftHeavy', emo: 'strain' },
  { id: 'pull', re: /pull|haul|drag|tug/, cls: 'effort', agent: 'pullHeavy', emo: 'strain' },
  { id: 'push', re: /\bpush|shov|\brolled\b/, cls: 'effort', agent: 'pushHeavy', emo: 'strain' },
  { id: 'carry', re: /carr(y|ied)|haul(ed)? away|took away/, cls: 'effort', agent: 'carryWalk', emo: 'strain' },
  { id: 'put', re: /\bput\b|\bplace[d]?\b|set (it |the \w+ )?down|\blowered\b|\bset\b.*\bdown/, cls: 'effort', agent: 'putDown', emo: 'focused' },
  { id: 'signal', re: /signal|wave[d]?\b|beckon|motioned|gestur/, cls: 'single', agent: 'signal', emo: 'happy' },
  { id: 'follow', re: /follow/, cls: 'move', agent: 'walk', emo: 'worried' },
  { id: 'hide', re: /hid\b|hide|hiding|duck|dropped behind|crouch|took cover/, cls: 'hide', agent: 'hide', emo: 'scared' },
  { id: 'peek', re: /peek|peer|glanced out/, cls: 'peek', agent: 'peek', emo: 'worried' },
  { id: 'cry', re: /cry|cried|weep|wept|sob/, cls: 'single', agent: 'cry', emo: 'sad' },
  { id: 'angry', re: /shout|yell|angry|furious|rage/, cls: 'single', agent: 'angry', emo: 'angry' },
  { id: 'nervous', re: /nervous|hesitat|afraid|fright|anxious|trembl/, cls: 'single', agent: 'nervous', emo: 'nervous' },
  { id: 'fall', re: /fell|fall|trip|stumbl|slip/, cls: 'single', agent: 'stumble', emo: 'shocked' },
  { id: 'freeze', re: /froze|freeze|frozen|held (their|his|her) breath/, cls: 'single', agent: 'stand', emo: 'scared' },
  { id: 'search', re: /turn(ed)?|search|scan|look(ed)? around|patrol/, cls: 'single', agent: 'lookAround', emo: 'worried' },
  { id: 'walk', re: /walk|crept|creep|enter|arriv|came|approach|strode|passed|past/, cls: 'move', agent: 'walk', emo: 'neutral' },
  { id: 'touch', re: /touch|inspect|examin|knock|lick|poke/, cls: 'single', agent: 'touch', emo: 'awe' },
  { id: 'calm', re: /calm|waited|stayed|stood|smiled|grinned/, cls: 'single', agent: 'stand', emo: 'smugger' },
];
const PROFILE_WORDS = { nervous: 'nervous', timid: 'nervous', confident: 'confident', bold: 'confident', funny: 'funny', serious: 'serious', angry: 'angry', grumpy: 'angry' };
const SPLIT = /(,?\s*\b(?:when|as soon as|after|because|while|so|then|and then)\b\s*)/i;
const CAUSE_MARK = /when|as soon as|after|because|while/i;
export function parseEvents(text, world, { wps = 3.4 } = {}) {
  const ev = []; let prevAgents = [];
  for (const sent of text.split(/(?<=[.!?])\s+/).filter(Boolean)) {
    const parts = sent.split(SPLIT), clauses = []; let mark = '';
    for (const p of parts) { if (SPLIT.test(p) && /^[,\s]*(when|as soon as|after|because|while|so|then|and then)/i.test(p)) { mark = p.trim().replace(/^,/, '').trim(); continue; } if (p.trim()) clauses.push({ text: p.trim(), mark }), mark = ''; }
    for (let i = clauses.length - 1; i >= 0; i--) { const sp = clauses[i].text.split(/\s+and\s+/); if (sp.length === 2 && FRAMES.some(f => f.re.test(sp[0].toLowerCase())) && FRAMES.some(f => f.re.test(sp[1].toLowerCase())) && FRAMES.find(f => f.re.test(sp[0].toLowerCase())) !== FRAMES.find(f => f.re.test(sp[1].toLowerCase()))) clauses.splice(i, 1, { text: sp[0], mark: clauses[i].mark }, { text: sp[1], mark: '' }); }
    const local = clauses.map((c) => {
      const low = c.text.toLowerCase(), words = low.split(/\s+/).length; let agents = world.actors.filter((a) => new RegExp('\\b' + a.toLowerCase() + '\\b').test(low) || (world.alias && world.alias[a] && world.alias[a].test(low)));
      for (const [g, m] of Object.entries(world.groups || {})) if (new RegExp('\\b' + g + '\\b').test(low)) agents = agents.concat(m.filter((x) => !agents.includes(x)));
      if (!agents.length) agents = /\b(he|she)\b/.test(low) ? prevAgents.slice(0, 1) : prevAgents.slice();
      const frame = FRAMES.find((f) => f.re.test(low)) || { id: 'generic', cls: 'single', agent: 'stand', emo: 'neutral' };
      const object = (world.objects || []).find((o) => new RegExp('\\b' + o.toLowerCase() + '\\b').test(low) || (world.objAlias && world.objAlias[o] && world.objAlias[o].test(low)));
      const pw = Object.keys(PROFILE_WORDS).find((w) => low.includes(w));
      if (agents.length) prevAgents = agents; return { text: c.text, mark: c.mark, frame, agents, object, profile: pw ? PROFILE_WORDS[pw] : null, dur: Math.max(1.2, words / wps) };
    });
    // causal order: a clause introduced by when/after/because/while is the CAUSE: it is shown first and linked to the main clause
    const main = local.filter((c) => !CAUSE_MARK.test(c.mark)), causes = local.filter((c) => CAUSE_MARK.test(c.mark));
    causes.forEach((c) => { c.isCause = true; }); [...causes, ...main].forEach((c, i, all) => { if (!c.isCause && causes.length) c.cause = causes[0]; ev.push(c); });
  }
  return ev;
}
// ---- micro-beat expansion. Each micro-beat: { shot, subject, object, clip, emo, dur, pri, agents (who performs `clip`), stagger }
// pri 3 = essential, 1 = optional (dropped first when the narration budget is short).
const M = (shot, subject, clip, emo, dur, pri, extra = {}) => Object.assign({ shot, subject, clip, emo, dur, pri }, extra);
export function expandEvent(e, world, first) {
  const a = e.agents.length ? e.agents : world.actors.slice(0, 1), inst = a[0], obj = e.object, f = e.frame, out = [];
  const others = world.actors.filter((x) => !a.includes(x)), sec = a[1] || others[0], third = a[2] || others[1];
  if (first) out.push(M('establish', null, null, null, 1.3, 3, { agents: [] }));
  if (f.cls === 'react' && f.contagious && a.length >= 2) {
    out.push(M('action', inst, 'doubleTake', 'shocked', 0.9, 2, { agents: [inst] }), M('reaction', inst, 'stand', 'confused', 0.8, 2, { agents: [inst] }),
      M('twoShot', inst, 'lookAround', 'suspicious', 0.9, 1, { agents: [inst] }), M('reaction', sec, 'doubleTake', 'shocked', 0.8, 2, { agents: [sec] }),
      M('reaction', inst, f.agent, f.emo, 1.0, 3, { agents: [inst] }), third ? M('action', third, f.agent, f.emo, 0.9, 2, { agents: [third] }) : null,
      M('reveal', null, f.agent, f.emo, 1.4, 3, { agents: a, stagger: 0.28 }));
  } else if (f.cls === 'react') out.push(M('reaction', inst, f.agent, f.emo, 1.1, 3, { agents: a, stagger: 0.2 }), M('action', inst, f.agent, f.emo, 0.9, 2, { agents: a, stagger: 0.2 }));
  else if (f.cls === 'effort') out.push(M('insert', null, f.agent, f.emo, 0.9, 2, { agents: a, stagger: 0.15 }), M('action', inst, f.agent, f.emo, 1.4, 3, { agents: a, stagger: 0.15 }), M('insert', null, f.agent, f.emo, 0.9, 3, { agents: a, stagger: 0.15 }), sec ? M('reaction', sec, 'stand', 'worried', 0.8, 1, { agents: [] }) : null);
  else if (f.cls === 'dialogue') out.push(M('action', inst, 'talk', 'talk', 1.7, 3, { agents: [inst] }), sec ? M('reaction', sec, 'listen', 'focused', 1.1, 2, { agents: [sec] }) : null, M('action', inst, 'talk', 'talk', 1.1, 1, { agents: [inst] }));
  else if (f.cls === 'hide') out.push(M('action', inst, 'lookAround', 'worried', 0.9, 2, { agents: a }), M('action', inst, f.agent, f.emo, 1.4, 3, { agents: a, stagger: 0.25, wide: true }), M('reaction', inst, 'hide', 'scared', 0.8, 1, { agents: a }));
  else if (f.cls === 'peek') out.push(M('reaction', inst, f.agent, f.emo, 1.3, 3, { agents: a }), M('insert', null, null, null, 0.8, 1, { agents: [] }));
  else if (f.cls === 'notice') out.push(M('action', inst, f.agent, f.emo, 0.9, 3, { agents: a, stagger: 0.2 }), M('reaction', inst, 'stand', f.emo, 0.9, 3, { agents: a }), obj ? M('insert', null, null, null, 0.8, 2, { agents: [] }) : null);
  else if (f.cls === 'move') out.push(M('action', inst, f.agent, 'neutral', e.dur, 3, { agents: a, walk: true }));
  else out.push(M('action', inst, f.agent, f.emo, Math.max(1, e.dur * 0.6), 3, { agents: a, stagger: 0.15 }), M('reaction', inst, f.agent, f.emo, 0.9, 2, { agents: a }));
  return out.filter(Boolean).map((m) => Object.assign(m, { object: obj, profile: e.profile, event: e, cause: e.cause || null }));
}
// fit micro-beats to the narration budget (sum of event durations, scaled by pace). Optional (low priority) beats are dropped until it fits; the rest keep their relative lengths within the shot bounds.
export function planMicro(events, world, { pace = 1, bearings = [-35, 28, -12, 40, -50, 15], t0 = 0, cast = world.actors } = {}) {
  const MIN = { dialogue: 3.4, react: 4.2, effort: 3.4, hide: 2.8, peek: 1.8, notice: 2.4, move: 1.5, single: 1.6 }, beats = []; events.forEach((e, i) => { const bs = expandEvent(e, world, i === 0), budget = (Math.max(e.dur, MIN[e.frame.cls] || 1.5) + (i === 0 ? 1.3 : 0)) * pace; let tot = bs.reduce((s, b) => s + b.dur, 0);
    for (const pri of [1, 2]) while (tot > budget * 1.15 && bs.some((b) => b.pri === pri && b.shot !== 'establish')) { const k = bs.findIndex((b) => b.pri === pri && b.shot !== 'establish'); tot -= bs[k].dur; bs.splice(k, 1); }
    const sc = Math.max(0.75, Math.min(1.3, budget / tot)); bs.forEach((b) => { b.dur = b.dur * sc; beats.push(b); }); });
  const plan = []; let t = t0, bi = 0;
  // a long walk is covered by several shots of ~2 s from different angles (continuous travel, new picture every ~2 s), never one long hold or one clipped shot
  const pieces = []; for (const b of beats) { if (b.walk && b.dur > 2.3) { const n = Math.ceil(b.dur / 2.0); for (let i = 0; i < n; i++) pieces.push(Object.assign({}, b, { dur: b.dur / n, piece: i })); } else pieces.push(b); }
  for (const b of pieces) { const G = SIZES[b.shot] || SIZES.action, len = b.walk ? b.dur : Math.min(G.len[1] * 1.15, Math.max(G.len[0], b.dur)); let bearing = bearings[bi++ % bearings.length], prev = plan[plan.length - 1];
    if (prev && Math.abs(bearing - prev.bearing) < 30) bearing = bearings[bi++ % bearings.length];
    let kind = b.shot; if (prev && prev.kind === kind && prev.subject === b.subject && !b.wide && !b.walk) kind = kind === 'action' ? 'reaction' : 'action';
    plan.push({ id: `S${plan.length + 1}`, kind, size: SIZES[kind].size, move: SIZES[kind].move, subject: kind === 'insert' ? null : b.subject, object: b.object, bearing, t0: t, t1: t + len, emotion: b.emo,
      beat: { actors: b.agents.length ? b.agents : (b.subject ? [b.subject] : cast.slice(0, 1)), micro: b, kind: b.event.frame.cls } }); t += len; }
  return plan;
}
// tracks for motion.perform from the plan: agents get the micro-beat's clip (staggered), everybody else keeps a profile-appropriate idle (a nervous character fidgets). Clip starts slightly BEFORE its shot (the cut lands on motion already under way).
export function tracksFromPlan(plan, world, { profiles = {}, lead = 0.12 } = {}) {
  const tr = {}; world.actors.forEach((n) => { const p = profiles[n] || 'neutral'; tr[n] = [{ t: -10, action: p === 'nervous' ? 'nervous' : 'stand', emotion: p === 'nervous' ? 'nervous' : 'neutral', profile: p }]; });
  for (const s of plan) { const m = s.beat.micro; if (!m || !m.clip) continue; m.agents.forEach((n, i) => { const d = (m.stagger || 0) * i; tr[n].push({ t: Math.max(0, s.t0 - lead + d), action: m.clip, emotion: m.emo || 'neutral', dur: 0.45 + 0.08 * i, profile: m.profile || profiles[n] || 'neutral', phase: i * 0.17, hideDrop: world.hideDrop && world.hideDrop[n], peekDrop: world.peekDrop && world.peekDrop[n] }); }); }
  for (const k of Object.keys(tr)) tr[k].sort((a, b) => a.t - b.t); return tr;
}
