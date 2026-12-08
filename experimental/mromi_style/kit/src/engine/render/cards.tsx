// ENGINE render/cards: full-frame motion-graphic cards (a calendar page, a document, a map route, a number counter) with GSAP entry
// and exit. @remotion/gsap's useGsapTimeline builds one paused timeline and seeks it from the frame, so every frame is a pure function
// of useCurrentFrame() (Remotion rule). A story lists its cards in takes.ts: export const CARDS: CardSpec[].
// Motion rules from Herk Edit Kit (MOTION_PHILOSOPHY) and Bang Motion (techniques.md), see skill references/MOTION_GRAPHICS.md:
// the card arrives from depth turning (rotateY -35 -> 0), leaves by flying past the lens with a directional blur (never a plain fade),
// the background breathes (never still), every tween ends on a frame boundary, numbers use tabular digits.
import React from 'react';
import {Sequence, useVideoConfig, useCurrentFrame} from 'remotion';
import {useGsapTimeline} from '@remotion/gsap';
export type CardSpec = {t0: number; t1: number; kind: 'calendar' | 'document' | 'map' | 'counter'; title?: string; label?: string;
  text?: string[]; value?: number; from?: number; unit?: string; places?: [string, string]};
import {fitPx} from './fit';
const INK = '#1d1b22', PAPER = '#f3ead8', RED = '#c8402e';
export {fitPx};
const Card: React.FC<{c: CardSpec; dur: number}> = ({c, dur}) => {
  const {width, height} = useVideoConfig(), k = width / 1080, IN = 12 / 30, OUT = 9 / 30, F = (t: number) => Math.round(t * 30) / 30;
  const ref = useGsapTimeline<HTMLDivElement>(({timeline: tl, selector: q}) => {
    const body = F(Math.max(0.3, dur - IN - OUT - 0.2));
    tl.set(q('.panel'), {yPercent: -50}, 0);   // centring lives in GSAP's transform (a CSS transform would be overwritten)
    tl.fromTo(q('.bg'), {opacity: 0}, {opacity: 1, duration: 4 / 30, ease: 'none'}, 0);
    tl.fromTo(q('.bg'), {scale: 1}, {scale: 1.06, duration: F(dur), ease: 'sine.inOut'}, 0);                 // the background breathes
    tl.fromTo(q('.panel'), {z: -420 * k, rotationY: -35, opacity: 0}, {z: 0, rotationY: 0, opacity: 1, duration: IN, ease: 'power3.out'}, 0);   // from depth, turning
    tl.fromTo(q('.line'), {scaleX: 0}, {scaleX: 1, duration: 8 / 30, stagger: 3 / 30, ease: 'power2.out'}, F(IN * 0.6));
    tl.fromTo(q('.route'), {strokeDashoffset: 1}, {strokeDashoffset: 0, duration: body, ease: 'power1.inOut'}, IN);
    tl.fromTo(q('.pin'), {scale: 0}, {scale: 1, duration: 6 / 30, stagger: body, ease: 'back.out(3)', transformOrigin: '50% 100%'}, F(IN * 0.7));
    tl.to(q('.panel'), {scale: 2.2, filter: `blur(${18 * k}px)`, opacity: 0, duration: OUT, ease: 'power2.in'}, F(dur - OUT));   // flies past the lens
    tl.to(q('.bg'), {opacity: 0, duration: 4 / 30, ease: 'none'}, F(dur - 4 / 30));
  }, {dependencies: [c, dur, width, height]});
  // counter: the number is derived from the frame (useGsapTimeline forbids onUpdate side effects): power2.out over the card's body
  const t = useCurrentFrame() / 30, body = F(Math.max(0.3, dur - IN - OUT - 0.2)), x = Math.min(1, Math.max(0, (t - IN) / body));
  const num = Math.round((c.from ?? 0) + ((c.value ?? 0) - (c.from ?? 0)) * (1 - (1 - x) * (1 - x)));
  const big = {fontFamily: '"Archivo Black", Impact, sans-serif', color: INK, lineHeight: 1, fontVariantNumeric: 'tabular-nums' as const};
  const panel: React.CSSProperties = {position: 'absolute', left: '50%', top: '42%', width: 760 * k, marginLeft: -380 * k,
    background: PAPER, borderRadius: 18 * k, boxShadow: `0 ${24 * k}px ${60 * k}px rgba(0,0,0,.45)`, overflow: 'hidden', textAlign: 'center'};
  return (<div ref={ref} style={{position: 'absolute', inset: 0, perspective: 1400 * k}}>
    <div className="bg" style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 40%, rgba(59,74,107,.45) 0%, rgba(20,24,38,.7) 75%)'}}>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at center, transparent 35%, rgba(0,0,0,.75) 100%)'}} /></div>
    {c.kind === 'calendar' && <div className="panel" style={panel}>
      <div style={{background: RED, padding: `${26 * k}px 0`, ...big, color: '#fff', fontSize: 64 * k}}>{(c.label ?? 'MONTH').toUpperCase()}</div>
      <div className="num" style={{...big, fontSize: fitPx(String(c.value ?? 1), 680 * k, 330 * k), padding: `${40 * k}px 0 ${30 * k}px`}}>{c.value ?? 1}</div>
      {c.title && <div style={{...big, fontSize: fitPx(c.title, 680 * k, 48 * k, 0.7), paddingBottom: 46 * k, color: '#5a5350'}}>{c.title}</div>}</div>}
    {c.kind === 'document' && <div className="panel" style={{...panel, textAlign: 'left', padding: 60 * k, width: 680 * k, marginLeft: -340 * k}}>
      <div style={{...big, fontSize: 58 * k, marginBottom: 36 * k}}>{c.title}</div>
      {(c.text ?? ['', '', '', '']).map((t, i) => <div key={i} className="line" style={{transformOrigin: '0 50%', fontFamily: 'Georgia, serif', fontSize: 38 * k, color: '#3a352f',
        minHeight: 18 * k, margin: `${18 * k}px 0`, borderBottom: t ? undefined : `${14 * k}px solid #cfc3ac`}}>{t}</div>)}</div>}
    {c.kind === 'map' && <div className="panel" style={{...panel, background: '#e8dcbd'}}>
      <svg viewBox="0 0 760 760" width={760 * k} height={760 * k}>
        <path d="M60 520 C160 470 220 560 330 500 S520 380 700 430 L700 760 L60 760Z" fill="#9db7c8" />
        <path className="route" d="M170 600 C260 420 420 470 560 230" pathLength={1} strokeDasharray="1" fill="none" stroke={RED} strokeWidth={14} strokeLinecap="round" />
        {[[170, 600], [560, 230]].map(([x, y], i) => <g key={i} className="pin"><circle cx={x} cy={y - 34} r={26} fill={RED} /><circle cx={x} cy={y - 34} r={9} fill="#fff" /></g>)}
        {c.places && <><text x={170} y={680} textAnchor="middle" fontSize={44} fontFamily="Archivo Black" fill={INK}>{c.places[0]}</text>
          <text x={560} y={150} textAnchor="middle" fontSize={44} fontFamily="Archivo Black" fill={INK}>{c.places[1]}</text></>}
      </svg></div>}
    {c.kind === 'counter' && <div className="panel" style={{...panel, padding: `${60 * k}px 0`}}>
      <div className="num" style={{...big, fontSize: fitPx((c.value ?? 0).toLocaleString('en-US'), 680 * k, 200 * k)}}>{num.toLocaleString('en-US')}</div>
      <div style={{...big, fontSize: 56 * k, color: RED, marginTop: 20 * k}}>{c.unit ?? ''}</div>
      {c.title && <div style={{...big, fontSize: 44 * k, color: '#5a5350', marginTop: 24 * k}}>{c.title}</div>}</div>}
  </div>);
};
/** every card of the story, each in its own Sequence (its timeline starts at 0 on its first frame) */
export const Cards: React.FC<{cards: CardSpec[]}> = ({cards}) => <>{cards.map((c, i) => { const from = Math.round(c.t0 * 30), n = Math.max(1, Math.round((c.t1 - c.t0) * 30));
  return <Sequence key={i} from={from} durationInFrames={n} layout="none"><Card c={c} dur={n / 30} /></Sequence>; })}</>;
