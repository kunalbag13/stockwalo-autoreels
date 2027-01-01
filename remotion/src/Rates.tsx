import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {MONT} from './fonts';

// Daily gold & silver rate post. Numbers and words come only from rates.py (IBJA).
//   "Rates"     still 1080x1350 (Facebook, Telegram, Threads)
//   "RatesReel" 1080x1920, 8 s seamless loop (Instagram reel). Frame 0 is already the complete poster, so it is also the
//               cover. The grid crops a reel to its middle 3:4 and the reel UI hides the bottom, so everything that must be
//               read sits between y=240 and y=1680.
type R = {g24: number; g22: number; g18?: number | null; silver?: number | null};
export type RatesProps = {date: string; weekday: string; session: string; cur: R; last?: R | null; since?: string;
  hook?: {top: string; big: string; dir: number}; ask?: {top: string; big: string}};

export const REEL_FRAMES = 240;
const OK = '#0a8f3c', BAD = '#d3121f', FLAT = '#7a5a10';
const tone = (d: number) => (d < 0 ? OK : d > 0 ? BAD : FLAT); // buyer's view: cheaper = green, costlier = red

const inr = (n: number) => {
  const s = String(Math.round(n));
  if (s.length <= 3) return s;
  const last3 = s.slice(-3), rest = s.slice(0, -3);
  return rest.replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + last3;
};
const goldText: React.CSSProperties = {background: 'linear-gradient(180deg,#fffbe0 8%,#ffd84a 42%,#f09a08 64%,#ffe682 92%)',
  WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent'};
const silverText: React.CSSProperties = {...goldText, background: 'linear-gradient(180deg,#fff 10%,#e4e9f0 42%,#98a4b5 64%,#f6f8fb 92%)', WebkitBackgroundClip: 'text'};

// Every motion below uses whole cycles per REEL_FRAMES, so the last frame runs into the first.
const wave = (f: number, cycles: number, ph = 0) => Math.sin((2 * Math.PI * cycles * f) / REEL_FRAMES + ph);
const Arrow: React.FC<{d: number; size: number; col?: string}> = ({d, size, col = '#fff'}) => (d === 0 ? null :
  <svg width={size} height={size} viewBox="0 0 20 20" style={{transform: d < 0 ? 'rotate(180deg)' : undefined, flex: 'none'}}>
    <path d="M10 1 L19 11 H13.6 V19 H6.4 V11 H1 Z" fill={col} />
  </svg>);

const Star: React.FC<{x: number; y: number; s: number; o: number}> = ({x, y, s, o}) => (
  <svg width={s} height={s} viewBox="-10 -10 20 20" style={{position: 'absolute', left: x - s / 2, top: y - s / 2, opacity: Math.max(0, o)}}>
    <path d="M0 -10 Q1 -1 10 0 Q1 1 0 10 Q-1 1 -10 0 Q-1 -1 0 -10Z" fill="#fffbe6" />
  </svg>);

const Backdrop: React.FC<{f: number; cy: number}> = ({f, cy}) => (
  <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 30%, #b3141c 0%, #6d0710 42%, #2b0206 100%)', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 540 - 1500, top: cy - 1500, width: 3000, height: 3000, transform: `rotate(${(f / REEL_FRAMES) * 20}deg)`,
      background: 'repeating-conic-gradient(rgba(255,196,60,.20) 0deg 10deg, transparent 10deg 20deg)',
      maskImage: 'radial-gradient(circle, #000 0%, transparent 52%)', WebkitMaskImage: 'radial-gradient(circle, #000 0%, transparent 52%)'}} />
  </AbsoluteFill>);

const Row: React.FC<{img: string; name: string; sub: string; v: number; prev?: number | null; bg: string; h: number; lit: number; i: number}> =
  ({img, name, sub, v, prev, bg, h, lit, i}) => {
    const d = prev ? v - prev : 0;
    return (
      <div style={{position: 'relative', height: h, borderRadius: 26, display: 'flex', alignItems: 'center', overflow: 'hidden', boxSizing: 'border-box',
        background: bg, border: '5px solid #ffcf4d', boxShadow: `0 8px 18px rgba(0,0,0,.45), 0 0 ${Math.round(46 * lit)}px rgba(255,214,90,${lit})`,
        transform: `scale(${1 + 0.02 * lit})`, zIndex: lit > 0 ? 2 : 1}}>
        <div style={{width: 176, height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <Img src={staticFile(`gold/${img}.png`)} style={{maxWidth: 156, maxHeight: h - 24, objectFit: 'contain'}} />
        </div>
        <div style={{width: 262, color: '#fff'}}>
          <div style={{display: 'inline-block', paddingRight: 8, fontWeight: 900, fontSize: 48, lineHeight: 1, letterSpacing: -1, whiteSpace: 'nowrap', ...(i === 3 ? silverText : goldText)}}>{name}</div>
          <div style={{fontWeight: 800, fontSize: 25, marginTop: 8, whiteSpace: 'nowrap'}}>{sub}</div>
        </div>
        <div style={{flex: 1, alignSelf: 'stretch', margin: 9, borderRadius: 17, background: 'linear-gradient(180deg,#fff,#fff3cf)', display: 'flex',
          alignItems: 'center', justifyContent: 'space-between', padding: '0 10px 0 14px'}}>
          <div style={{fontWeight: 900, fontSize: 79, letterSpacing: -4, color: '#8f0510', whiteSpace: 'nowrap'}}>₹{inr(v)}</div>
          {prev ? (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 3, background: tone(d), color: '#fff',
              borderRadius: 13, minWidth: 104, height: h - 48, padding: '0 6px', fontWeight: 900, fontSize: 27, letterSpacing: -0.5}}>
              <Arrow d={d} size={30} /><span>{d === 0 ? 'same' : `₹${inr(Math.abs(d))}`}</span>
            </div>) : null}
        </div>
        <div style={{position: 'absolute', top: -20, bottom: -20, width: 120, left: -200 + 1500 * lit, transform: 'skewX(-18deg)', opacity: lit > 0 ? 1 : 0,
          background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.65),transparent)'}} />
      </div>);
  };

const Poster: React.FC<RatesProps & {f: number; reel: boolean}> = ({f, reel, date, weekday, session, cur, last, since = 'kal se', hook, ask}) => {
  const [day, mon, year] = date.split(' ');
  const dir = hook ? hook.dir : Math.sign(last ? cur.g24 - last.g24 : 0);
  const rows = [
    {img: 'bar', name: '24K GOLD', sub: '10 gram · 999', v: cur.g24, prev: last?.g24, bg: 'linear-gradient(90deg,#7d0a12,#3f0308)'},
    {img: 'bangles', name: '22K GOLD', sub: '10 gram · 916', v: cur.g22, prev: last?.g22, bg: 'linear-gradient(90deg,#0b5a2b,#04270f)'},
    {img: 'ring', name: '18K GOLD', sub: '10 gram · 750', v: cur.g18, prev: last?.g18, bg: 'linear-gradient(90deg,#4b1673,#1f0533)'},
    {img: 'silver', name: 'SILVER', sub: '1 kg · 999', v: cur.silver, prev: last?.silver, bg: 'linear-gradient(90deg,#1d3a66,#0a1730)'},
  ].filter((r) => r.v);
  const y0 = reel ? 236 : 26;
  const T = reel ? {head: 224, hook: 168, hero: 300, row: 150, ask: 122} : {head: 196, hook: 146, hero: 252, row: 130, ask: 104};
  const heroTop = y0 + T.head + T.hook + (reel ? 2 : -4);
  const rowsTop = heroTop + T.hero - (reel ? 12 : 16);
  const gap = 10;
  const rh = rows.length === 4 ? T.row : Math.floor((4 * T.row + 3 * gap - (rows.length - 1) * gap) / rows.length);
  const askTop = rowsTop + 4 * T.row + 3 * gap + 14;
  const heroW = Math.round(T.hero * (1197 / 366));
  const shine = ((f * 2) % REEL_FRAMES) / REEL_FRAMES; // two sweeps per loop
  const sweep = (t: number) => `linear-gradient(105deg, transparent ${t * 160 - 50}%, rgba(255,255,255,.85) ${t * 160 - 38}%, transparent ${t * 160 - 26}%)`;
  return (
    <AbsoluteFill style={{fontFamily: MONT}}>
      <Backdrop f={f} cy={heroTop + T.hero / 2} />
      {reel ? (
        <div style={{position: 'absolute', top: 130, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 18}}>
          <Img src={staticFile('logo.jpg')} style={{width: 76, height: 76, borderRadius: 38, border: '3px solid #ffcf4d'}} />
          <span style={{color: '#fff', fontWeight: 900, fontSize: 40, letterSpacing: 5}}>STOCKWALO</span>
        </div>) : null}

      {/* date card + title */}
      <div style={{position: 'absolute', left: 44, top: y0, width: 206, height: T.head - 18, borderRadius: 20, background: '#fff', overflow: 'hidden', textAlign: 'center',
        transform: 'rotate(-4deg)', boxShadow: '0 10px 24px rgba(0,0,0,.5)', border: '4px solid #ffcf4d', boxSizing: 'border-box'}}>
        <div style={{background: BAD, color: '#fff', fontWeight: 900, fontSize: 28, padding: '6px 0'}}>{weekday.toUpperCase().slice(0, 3)}</div>
        <div style={{fontWeight: 900, fontSize: reel ? 98 : 84, lineHeight: 1.02, color: '#1c1206', letterSpacing: -3}}>{Number(day)}</div>
        <div style={{fontWeight: 900, fontSize: 29, color: BAD}}>{mon.toUpperCase()} {year}</div>
      </div>
      <div style={{position: 'absolute', left: 272, right: 30, top: y0 - 6}}>
        <div style={{display: 'inline-block', background: '#ffcf4d', color: '#5c0208', fontWeight: 900, fontSize: 34, padding: '5px 22px', borderRadius: 10, letterSpacing: 1}}>AAJ KA TAAZA BHAV</div>
        <div style={{display: 'flex', alignItems: 'baseline', fontWeight: 900, lineHeight: 1, marginTop: 6, whiteSpace: 'nowrap', filter: 'drop-shadow(0 6px 0 #3a0105)'}}>
          <span style={{...goldText, fontSize: reel ? 124 : 108, letterSpacing: -5, paddingRight: 10}}>SONA</span>
          <span style={{...silverText, fontSize: reel ? 90 : 80, letterSpacing: -4, paddingRight: 8, marginLeft: 12}}>CHANDI</span>
        </div>
      </div>

      {/* the day's hook */}
      <div style={{position: 'absolute', left: 30, right: 30, top: y0 + T.head, height: T.hook - 8, borderRadius: 22, background: tone(dir), border: '6px solid #fff', boxSizing: 'border-box',
        display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 26, transform: `scale(${1 + 0.012 * wave(f, 6)})`, boxShadow: '0 12px 26px rgba(0,0,0,.5)', zIndex: 4}}>
        {dir ? <div style={{transform: `translateY(${10 * wave(f, 6)}px)`}}><Arrow d={dir} size={reel ? 96 : 84} col="#ffe14d" /></div> : null}
        <div style={{color: '#fff', textAlign: dir ? 'left' : 'center'}}>
          <div style={{fontWeight: 800, fontSize: reel ? 38 : 34, whiteSpace: 'nowrap'}}>{hook?.top}</div>
          <div style={{fontWeight: 900, fontSize: Math.min(reel ? 78 : 68, 1240 / Math.max((hook?.big || '').length, 1)), lineHeight: 1.05, letterSpacing: -2, whiteSpace: 'nowrap', color: '#ffe14d'}}>{hook?.big}</div>
        </div>
      </div>

      {/* art */}
      <div style={{position: 'absolute', left: 540 - heroW / 2, top: heroTop + 4 * wave(f, 2), width: heroW, height: T.hero, zIndex: 3}}>
        <div style={{position: 'absolute', left: 40, right: 40, bottom: -10, height: 60, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(0,0,0,.6), transparent)'}} />
        <Img src={staticFile('gold/hero.png')} style={{position: 'absolute', width: '100%', height: '100%'}} />
        {reel ? <div style={{position: 'absolute', inset: 0, background: sweep(shine), maskImage: `url(${staticFile('gold/hero.png')})`, maskSize: '100% 100%',
          WebkitMaskImage: `url(${staticFile('gold/hero.png')})`, WebkitMaskSize: '100% 100%'}} /> : null}
        {[[.09, .3, 74], [.33, .05, 92], [.6, .42, 60], [.8, .16, 84], [.96, .62, 66], [.45, .7, 58]].map(([x, y, s], i) =>
          <Star key={i} x={x * heroW} y={y * T.hero} s={s} o={reel ? wave(f, 3, i * 1.05 + 1) : i % 2 ? 0.9 : 0} />)}
      </div>

      {/* rates */}
      <div style={{position: 'absolute', left: 30, right: 30, top: rowsTop, display: 'flex', flexDirection: 'column', gap, zIndex: 5}}>
        {rows.map((r, i) => {
          const t = (f - 24 - i * 34) / 34; // light runs down the table once per loop
          return <Row key={r.name} {...r} v={r.v as number} h={rh} i={r.img === 'silver' ? 3 : i} lit={reel && t > 0 && t < 1 ? Math.sin(Math.PI * t) : 0} />;
        })}
      </div>

      {/* question */}
      <div style={{position: 'absolute', left: 30, right: 30, top: askTop, height: T.ask, borderRadius: 22, background: 'linear-gradient(180deg,#ffe88a,#ffbf1f)', zIndex: 5,
        display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: '#4a0207', boxShadow: '0 8px 18px rgba(0,0,0,.45)',
        transform: `scale(${1 + 0.012 * wave(f, 4, 1.5) * (reel ? 1 : 0)})`}}>
        <div style={{fontWeight: 800, fontSize: 32, whiteSpace: 'nowrap'}}>{ask?.top}</div>
        <div style={{fontWeight: 900, fontSize: reel ? 46 : 42, letterSpacing: -1, whiteSpace: 'nowrap'}}>{ask?.big}</div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: askTop + T.ask + (reel ? 12 : 9), textAlign: 'center', color: '#ffe9c4', fontWeight: 800, fontSize: 24}}>
        IBJA {session === 'PM' ? 'closing' : 'opening'} rate · farak {since} · GST aur making alag · @stockwalo
      </div>
    </AbsoluteFill>);
};

export const Rates: React.FC<RatesProps> = (p) => <Poster {...p} f={0} reel={false} />;
export const RatesReel: React.FC<RatesProps> = (p) => {
  const f = useCurrentFrame();
  return <Poster {...p} f={f} reel />;
};
