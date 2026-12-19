import React from 'react';
import {AbsoluteFill, Img, spring, staticFile, interpolate} from 'remotion';
import {MONT} from './fonts';
import {COL, Words, prog, clamp} from './Episode';

// Kinetic-infographic layer for long videos: things that pop in on the spoken word.
// Scene JSON: "pops": [{"on": "bus", "icon": "bus", "chip": "MA = BUS", "col": "gold"}, {"on": "...", "arrow": true}]
// cine.py turns "on" into "t" (seconds, same estimate the captions use) and adds a click sound there.
export type Pop = {on?: string; t: number; icon?: string; chip?: string; col?: string; strike?: boolean; arrow?: boolean; big?: boolean};

const C = (c?: string) => (COL as any)[c || 'gold'] || c || COL.gold;

const usePop = (t: number, now: number, fps: number) => {
  const f = Math.round((now - t) * fps);
  const s = spring({frame: f, fps, config: {damping: 11, stiffness: 170, mass: 0.7}});
  return {f, s, on: f >= 0};
};

const Chip: React.FC<{text: string; col: string; f: number; strike?: boolean; size?: number}> = ({text, col, f, strike, size = 34}) => {
  const k = prog(f, 10, 10);
  return (
    <div style={{position: 'relative', display: 'inline-flex', alignItems: 'center', gap: 10, padding: `${size * 0.32}px ${size * 0.7}px`,
      borderRadius: size * 0.45, background: `${col}22`, border: `3px solid ${col}`, color: col, fontFamily: MONT, fontWeight: 800,
      fontSize: size, letterSpacing: 2, whiteSpace: 'nowrap', boxShadow: `0 0 ${24 + 10 * Math.sin(f / 9)}px ${col}55, inset 0 0 18px ${col}22`}}>
      {text}
      {strike && <div style={{position: 'absolute', left: '6%', top: '50%', height: 5, width: `${88 * k}%`, background: COL.red,
        boxShadow: `0 0 12px ${COL.red}`, borderRadius: 3, transform: 'rotate(-4deg)'}} />}
    </div>
  );
};

const Icon: React.FC<{name: string; f: number; size: number; col: string}> = ({name, f, size, col}) => (
  <div style={{position: 'relative', width: size, height: size}}>
    <div style={{position: 'absolute', left: '10%', right: '10%', bottom: -size * 0.08, height: size * 0.16, borderRadius: '50%',
      background: `radial-gradient(${col}66, transparent 70%)`, filter: 'blur(6px)'}} />
    <Img src={staticFile(`emoji/${name}.png`)} style={{width: size, height: size, transform: `translateY(${Math.sin(f / 14) * size * 0.035}px)`,
      filter: `drop-shadow(0 ${size * 0.06}px ${size * 0.12}px rgba(0,0,0,.6))`}} />
  </div>
);

// one pop, with its spring entrance
const PopItem: React.FC<{p: Pop; now: number; fps: number; iconSize: number; chipSize: number; dir?: 'row' | 'column'}> = ({p, now, fps, iconSize, chipSize}) => {
  const {f, s, on} = usePop(p.t, now, fps);
  if (!on) return null;
  const col = C(p.col);
  if (p.arrow) {
    const k = prog(f, 0, 10);
    return <div style={{fontFamily: MONT, fontWeight: 900, fontSize: iconSize * 0.45, color: COL.mut, opacity: k, transform: `translateX(${(1 - k) * -30}px)`}}>→</div>;
  }
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, opacity: interpolate(s, [0, 0.4], [0, 1], clamp),
      transform: `translateY(${(1 - s) * 60}px) scale(${0.4 + 0.6 * s}) rotate(${(1 - s) * -8}deg)`}}>
      {p.icon && <Icon name={p.icon} f={f} size={p.big ? iconSize * 1.35 : iconSize} col={col} />}
      {p.chip && <Chip text={p.chip} col={col} f={f} strike={p.strike} size={chipSize} />}
    </div>
  );
};

// full-frame explainer: label + heading at the top, pops in a row in the middle
export const Explain: React.FC<{f: number; label?: string; heading: string; hstyle?: string; pops: Pop[]; now: number; fps: number}> = ({f, label, heading, hstyle, pops, now, fps}) => {
  const ul = prog(f, 8, 14);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top: 120, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {label && <div style={{color: COL.gold, fontFamily: MONT, fontWeight: 700, fontSize: 24, letterSpacing: 8, marginBottom: 16, opacity: prog(f, 0, 10),
          textTransform: 'uppercase'}}>{label}</div>}
        <Words text={heading} f={f} style={hstyle || 'big'} size={hstyle === 'red' ? 96 : 84} />
        <div style={{height: 6, width: 260 * ul, marginTop: 14, borderRadius: 3, background: hstyle === 'red' ? COL.red : COL.gold,
          boxShadow: `0 0 18px ${hstyle === 'red' ? COL.red : COL.gold}`}} />
      </div>
      <div style={{position: 'absolute', top: 370, bottom: 170, left: 100, right: 100, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 56}}>
        {pops.map((p, i) => <PopItem key={i} p={p} now={now} fps={fps} iconSize={230} chipSize={38} />)}
      </div>
    </AbsoluteFill>
  );
};

// over a chart: pops stack in the left panel under the heading
export const SidePops: React.FC<{pops: Pop[]; now: number; fps: number}> = ({pops, now, fps}) => (
  <div style={{position: 'absolute', left: 90, width: 760, top: 610, display: 'flex', flexWrap: 'wrap', alignItems: 'flex-end', gap: 20}}>
    {/* side panel keeps one row: the two latest pops; an older one makes room for the next */}
    {pops.filter((p) => !p.arrow && p.t <= now + 0.01).slice(-2).map((p) => <PopItem key={`${p.t}-${p.chip}`} p={{...p, big: false}} now={now} fps={fps} iconSize={120} chipSize={30} />)}
  </div>
);
