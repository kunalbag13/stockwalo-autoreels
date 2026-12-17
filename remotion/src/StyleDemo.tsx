import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {MONT} from './fonts';
import {COL} from './Episode';

// 9:16 demo of 4 animation styles seen on top Indian finance reels (Dec 2026 research). Review sample only.
const KALAM = 'Kalam';
loadFont({family: KALAM, url: staticFile('fonts/kalam-latin-700-normal.woff2'), weight: '700'});
loadFont({family: KALAM, url: staticFile('fonts/kalam-latin-400-normal.woff2'), weight: '400'});

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const p = (f: number, a: number, d: number) => interpolate(f, [a, a + d], [0, 1], {...cl, easing: ease});
const useSpring = (f: number, at: number, damping = 11) => spring({frame: f - at, fps: 30, config: {damping, stiffness: 170, mass: 0.7}});

export const SEG = {intro: 75, seg: 270, outro: 90};
export const DEMO_FRAMES = SEG.intro + 4 * SEG.seg + SEG.outro;

const Label: React.FC<{n: number; name: string; ref_: string}> = ({n, name, ref_}) => {
  const f = useCurrentFrame();
  const k = p(f, 0, 12);
  return (
    <div style={{position: 'absolute', top: 70, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10,
      opacity: k, transform: `translateY(${(1 - k) * -30}px)`, zIndex: 50}}>
      <div style={{background: COL.gold, color: '#111', fontFamily: MONT, fontWeight: 900, fontSize: 30, padding: '8px 22px', borderRadius: 12, letterSpacing: 3}}>
        STYLE {n} / 4 · {name}
      </div>
      <div style={{fontFamily: MONT, fontWeight: 600, fontSize: 24, color: 'rgba(244,241,234,.75)', background: 'rgba(0,0,0,.55)', padding: '4px 14px', borderRadius: 8}}>{ref_}</div>
    </div>
  );
};

// caption lines that switch at given frames; *word* = highlight
const Cap: React.FC<{lines: [number, string][]; dark?: boolean}> = ({lines, dark}) => {
  const f = useCurrentFrame();
  const cur = [...lines].reverse().find(([at]) => f >= at);
  if (!cur) return null;
  const k = p(f, cur[0], 6);
  const parts = cur[1].split('*');
  return (
    <div style={{position: 'absolute', bottom: 250, left: 70, right: 70, textAlign: 'center', fontFamily: MONT, fontWeight: 800, fontSize: 52, lineHeight: 1.25,
      color: dark ? '#1b2a4a' : COL.txt, opacity: k, transform: `translateY(${(1 - k) * 16}px)`, textShadow: dark ? 'none' : '0 4px 18px rgba(0,0,0,.9)', zIndex: 40}}>
      {parts.map((s, i) => <span key={i} style={i % 2 ? {color: dark ? '#d6452f' : COL.gold} : undefined}>{s}</span>)}
    </div>
  );
};

const Grid: React.FC<{light?: boolean}> = ({light}) => (
  <AbsoluteFill style={{backgroundImage: `linear-gradient(${light ? 'rgba(27,42,74,.06)' : 'rgba(255,255,255,.04)'} 2px, transparent 2px), linear-gradient(90deg, ${light ? 'rgba(27,42,74,.06)' : 'rgba(255,255,255,.04)'} 2px, transparent 2px)`,
    backgroundSize: '60px 60px'}} />
);

// ---------------------------------------------------------------- 1. character story
const Stick: React.FC<{f: number; look: number; scared: number; scratch: number}> = ({f, look, scared, scratch}) => {
  const arm = scratch > 0 ? -150 + Math.sin(f / 2.5) * 8 * scratch : -40 + Math.sin(f / 20) * 4;
  return (
    <svg width={360} height={720} viewBox="0 0 360 720" style={{overflow: 'visible'}}>
      <g stroke="#f4f1ea" strokeWidth={14} strokeLinecap="round" fill="none">
        <line x1={180} y1={250} x2={180} y2={500} />
        <line x1={180} y1={500} x2={120} y2={700} />
        <line x1={180} y1={500} x2={240} y2={700} />
        <line x1={180} y1={320} x2={90} y2={440} />
        <g transform={`rotate(${arm} 180 320)`}><line x1={180} y1={320} x2={290} y2={330} /></g>
      </g>
      <circle cx={180} cy={150} r={100} fill="#f4f1ea" />
      {[140, 220].map((x) => (
        <g key={x}>
          <circle cx={x} cy={140} r={24 + 8 * scared} fill="#fff" stroke="#111" strokeWidth={5} />
          <circle cx={x + look * 10} cy={142} r={11} fill="#111" />
        </g>
      ))}
      <path d={scared > 0.5 ? 'M150 205 Q180 190 210 205' : 'M150 200 Q180 222 210 200'} stroke="#111" strokeWidth={6} fill="none" strokeLinecap="round" />
      {scared > 0 && [0, 1, 2].map((i) => (
        <path key={i} d={`M${280 + i * 14} ${60 + ((f * 3 + i * 20) % 60)} q6 12 0 18 q-6 -6 0 -18`} fill="#7cc8ff" opacity={scared} />
      ))}
    </svg>
  );
};

const CandleGuy: React.FC<{f: number; col: string; walking: boolean; talk: number; h?: number; low?: number}> = ({f, col, walking, talk, h = 260, low = 50}) => {
  const step = walking ? Math.sin(f / 3) : 0;
  return (
    <svg width={200} height={h + 240} viewBox={`0 0 200 ${h + 240}`} style={{overflow: 'visible'}}>
      <line x1={100} y1={0} x2={100} y2={60} stroke={col} strokeWidth={10} />
      <line x1={100} y1={h + 60} x2={100} y2={h + 60 + low} stroke={col} strokeWidth={10} />
      <rect x={30} y={60} width={140} height={h} rx={18} fill={col} />
      {[75, 125].map((x) => (
        <g key={x}><circle cx={x} cy={130} r={22} fill="#fff" /><circle cx={x - 5} cy={133} r={10} fill="#111" /></g>
      ))}
      <ellipse cx={100} cy={190} rx={26} ry={6 + 14 * talk} fill="#0b3b25" />
      <g stroke={col} strokeWidth={10} strokeLinecap="round">
        <line x1={70} y1={h + 60} x2={70 + step * 22} y2={h + 200} />
        <line x1={130} y1={h + 60} x2={130 - step * 22} y2={h + 200} />
      </g>
    </svg>
  );
};

const Bubble: React.FC<{f: number; at: number; text: string; x: number; y: number; w?: number; tail?: 'left' | 'right'}> = ({f, at, text, x, y, w = 560, tail = 'left'}) => {
  const s = useSpring(f, at);
  if (f < at) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, transform: `scale(${s})`, transformOrigin: tail === 'left' ? 'bottom left' : 'bottom right',
      background: '#fff', color: '#111', fontFamily: MONT, fontWeight: 800, fontSize: 44, padding: '26px 32px', borderRadius: 34, lineHeight: 1.2,
      boxShadow: '0 20px 50px rgba(0,0,0,.5)'}}>
      {text.split('*').map((s2, i) => <span key={i} style={i % 2 ? {color: '#0a9a5f'} : undefined}>{s2}</span>)}
      <div style={{position: 'absolute', bottom: -26, [tail]: 60, width: 0, height: 0, borderLeft: '22px solid transparent', borderRight: '22px solid transparent',
        borderTop: '30px solid #fff'} as any} />
    </div>
  );
};

const BgCandles: React.FC<{light?: boolean}> = () => {
  const vals = [70, 64, 66, 58, 55, 57, 49, 45, 47, 40, 36, 38, 31, 28];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.32}}>
      {vals.map((v, i) => {
        const y = 300 + (100 - v) * 9;
        return <g key={i}><line x1={60 + i * 72} x2={60 + i * 72} y1={y - 40} y2={y + 150} stroke={COL.red} strokeWidth={5} />
          <rect x={40 + i * 72} y={y} width={40} height={110} fill={COL.red} /></g>;
      })}
    </svg>
  );
};

const Story: React.FC = () => {
  const f = useCurrentFrame();
  const walkIn = interpolate(f, [15, 70], [1150, 600], {...cl, easing: ease});
  const talk = (a: number, b: number) => (f > a && f < b ? Math.abs(Math.sin(f / 3)) : 0);
  const conf = useSpring(f, 205);
  return (
    <AbsoluteFill style={{background: '#0a0d12'}}>
      <Grid />
      <BgCandles />
      <div style={{position: 'absolute', left: 90, top: 840}}>
        <Stick f={f} look={f > 20 ? 1 : 0} scared={p(f, 120, 10) * (f < 200 ? 1 : 0)} scratch={f > 125 && f < 200 ? 1 : 0} />
      </div>
      <div style={{position: 'absolute', left: walkIn, top: 970 - (f > 70 ? Math.abs(Math.sin(f / 6)) * 12 : 0)}}>
        <CandleGuy f={f} col={COL.green} walking={f < 70} talk={talk(75, 118) + talk(180, 230)} h={120} low={170} />
      </div>
      {f > 200 && (
        <div style={{position: 'absolute', left: 820, top: 900, transform: `scale(${conf})`, transformOrigin: 'bottom center'}}>
          <CandleGuy f={f} col={COL.green} walking={false} talk={0} h={240} />
          <Img src={staticFile('emoji/check.png')} style={{position: 'absolute', left: 120, top: -60, width: 110}} />
        </div>
      )}
      {f < 120 && <Bubble f={f} at={75} text="Main *HAMMER* hoon! Neeche se wapas aaya 🔨" x={430} y={620} w={560} tail="left" />}
      {f >= 120 && f < 180 && <Bubble f={f} at={125} text="Toh trend palat gaya?! 😳" x={140} y={600} w={520} tail="left" />}
      {f >= 180 && <Bubble f={f} at={180} text="Ruko! Pehle *confirmation* candle aane do." x={360} y={600} w={640} tail="right" />}
      <Cap lines={[[10, 'Market gir raha tha…'], [75, 'Tabhi aaya ek *hammer*'], [125, 'Sab ko laga: *reversal!*'], [180, 'Par asli signal = *confirmation*']]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2. data animation (cards + calendar)
const WINS = new Set([2, 5, 6, 10, 13, 15, 18, 21, 22, 25, 27, 29]); // 12 wins, 18 losses
const inr = (n: number) => '₹' + Math.round(n).toLocaleString('en-IN');

const Data: React.FC = () => {
  const f = useCurrentFrame();
  const cap = interpolate(f, [12, 50], [0, 100000], {...cl, easing: ease});
  const card = useSpring(f, 6, 14);
  const risk = useSpring(f, 60);
  const filled = Math.max(0, Math.min(30, Math.floor((f - 95) / 3)));
  const losses = [...Array(filled).keys()].filter((i) => !WINS.has(i)).length;
  const wins = filled - losses;
  const res = useSpring(f, 200);
  return (
    <AbsoluteFill style={{background: '#07090d'}}>
      <Grid />
      <div style={{position: 'absolute', top: 250, left: 140, right: 140, height: 230, borderRadius: 32, transform: `scale(${card})`,
        background: 'linear-gradient(135deg, rgba(255,255,255,.10), rgba(255,255,255,.02))', border: '2px solid rgba(255,255,255,.18)',
        boxShadow: `0 30px 80px rgba(0,0,0,.6), 0 0 60px ${COL.green}22`, display: 'flex', flexDirection: 'column', justifyContent: 'center', paddingLeft: 60}}>
        <div style={{fontFamily: MONT, fontWeight: 600, fontSize: 28, letterSpacing: 6, color: COL.mut}}>TRADING CAPITAL</div>
        <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 110, color: COL.txt}}>{inr(cap)}</div>
        <Img src={staticFile('emoji/money_bag.png')} style={{position: 'absolute', right: -40, top: -60, width: 140, transform: 'rotate(12deg)'}} />
      </div>
      <div style={{position: 'absolute', top: 530, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 20, transform: `scale(${risk})`}}>
        <div style={{fontFamily: MONT, fontWeight: 800, fontSize: 46, color: COL.txt}}>Har trade: <span style={{color: COL.gold}}>1% risk</span></div>
        <div style={{fontFamily: MONT, fontWeight: 800, fontSize: 40, color: COL.red, border: `3px solid ${COL.red}`, background: `${COL.red}22`, borderRadius: 14, padding: '2px 16px'}}>= {inr(1000)}</div>
      </div>
      <div style={{position: 'absolute', top: 640, left: 0, right: 0, textAlign: 'center', fontFamily: MONT, fontWeight: 900, fontSize: 64, color: COL.txt, opacity: p(f, 85, 10)}}>
        <span style={{color: COL.gold}}>30</span> TRADING DAYS
      </div>
      <div style={{position: 'absolute', top: 760, left: 165, width: 750, display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 18, opacity: p(f, 85, 10)}}>
        {[...Array(30).keys()].map((i) => {
          const on = i < filled;
          const s = on ? spring({frame: f - (95 + i * 3), fps: 30, config: {damping: 10, stiffness: 200}}) : 0;
          const c = WINS.has(i) ? COL.green : COL.red;
          return (
            <div key={i} style={{height: 100, borderRadius: 16, position: 'relative', background: 'rgba(255,255,255,.06)', border: '2px solid rgba(255,255,255,.1)'}}>
              <div style={{position: 'absolute', inset: 0, borderRadius: 16, background: c, transform: `scale(${s})`, boxShadow: on ? `0 0 24px ${c}88` : undefined,
                display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONT, fontWeight: 800, fontSize: 32, color: '#0a0d12'}}>{i + 1}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', top: 1400, left: 100, right: 100, display: 'flex', justifyContent: 'space-between', fontFamily: MONT, fontWeight: 900, fontSize: 44}}>
        <div style={{color: COL.red}}>{losses} LOSS<br /><span style={{fontSize: 56}}>−{inr(losses * 1000)}</span></div>
        <div style={{color: COL.green, textAlign: 'right'}}>{wins} WIN (1:3)<br /><span style={{fontSize: 56}}>+{inr(wins * 3000)}</span></div>
      </div>
      {f > 200 && (
        <div style={{position: 'absolute', top: 1560, left: 0, right: 0, display: 'flex', justifyContent: 'center', transform: `scale(${res})`}}>
          <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 60, color: '#0a0d12', background: COL.green, borderRadius: 20, padding: '10px 34px',
            boxShadow: `0 0 50px ${COL.green}aa`}}>NET +{inr(18000)} ✓</div>
        </div>
      )}
      <div style={{position: 'absolute', bottom: 120, left: 0, right: 0, textAlign: 'center', fontFamily: MONT, fontWeight: 600, fontSize: 24, color: COL.mut}}>
        Example sirf samjhane ke liye · koi tip nahi
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3. whiteboard hand-drawn
type Stroke = {d: string; len: number; at: number; dur: number; w?: number; col?: string; tip: [number, number][]};
const STROKES: Stroke[] = [
  {d: 'M540 560 L540 700', len: 140, at: 40, dur: 14, tip: [[540, 560], [540, 700]]},
  {d: 'M450 700 L630 700 L630 1060 L450 1060 Z', len: 1080, at: 56, dur: 34, tip: [[450, 700], [630, 700], [630, 1060], [450, 1060], [450, 700]]},
  {d: 'M540 1060 L540 1220', len: 160, at: 92, dur: 14, tip: [[540, 1060], [540, 1220]]},
  {d: 'M560 560 L740 560', len: 180, at: 120, dur: 12, w: 5, col: '#2c7a4b', tip: [[560, 560], [740, 560]]},
  {d: 'M650 700 L800 700', len: 150, at: 150, dur: 10, w: 5, col: '#2c7a4b', tip: [[650, 700], [800, 700]]},
  {d: 'M430 1060 L280 1060', len: 150, at: 175, dur: 10, w: 5, col: '#d6452f', tip: [[430, 1060], [280, 1060]]},
  {d: 'M520 1220 L340 1220', len: 180, at: 200, dur: 12, w: 5, col: '#d6452f', tip: [[520, 1220], [340, 1220]]},
];
const NOTES: {t: string; x: number; y: number; at: number; col: string; right?: boolean}[] = [
  {t: 'HIGH', x: 760, y: 528, at: 132, col: '#2c7a4b'},
  {t: 'CLOSE', x: 815, y: 668, at: 160, col: '#2c7a4b'},
  {t: 'OPEN', x: 90, y: 1028, at: 185, col: '#d6452f'},
  {t: 'LOW', x: 160, y: 1188, at: 212, col: '#d6452f'},
];
const along = (pts: [number, number][], k: number): [number, number] => {
  const n = pts.length - 1, x = Math.min(n - 1e-6, k * n), i = Math.floor(x), r = x - i;
  return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r];
};

const Whiteboard: React.FC = () => {
  const f = useCurrentFrame();
  const title = p(f, 6, 26);
  const active = [...STROKES].reverse().find((s) => f >= s.at);
  let tip: [number, number] = [740, 430];
  if (f < 32) tip = [140 + 800 * title, 430];
  else if (active) tip = along(active.tip, Math.min(1, (f - active.at) / active.dur));
  const note = [...NOTES].reverse().find((n) => f >= n.at && f < n.at + 14);
  if (note) tip = [note.x + 130 * p(f, note.at, 12), note.y + 40];
  return (
    <AbsoluteFill style={{background: '#fbfaf6'}}>
      <Grid light />
      <div style={{position: 'absolute', top: 360, left: 140, width: 800, overflow: 'hidden', whiteSpace: 'nowrap', clipPath: `inset(0 ${100 - title * 100}% 0 0)`,
        fontFamily: KALAM, fontWeight: 700, fontSize: 76, color: '#1b2a4a'}}>Har candle batati hai…</div>
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <path d="M150 470 Q540 490 930 466" stroke="#d6452f" strokeWidth={6} fill="none" strokeLinecap="round" strokeDasharray={800}
          strokeDashoffset={800 * (1 - p(f, 30, 12))} />
        {STROKES.map((s, i) => (
          <path key={i} d={s.d} stroke={s.col || '#1b2a4a'} strokeWidth={s.w || 9} strokeLinecap="round" strokeLinejoin="round" fill={i === 1 && f > s.at + s.dur ? '#3fb57722' : 'none'}
            strokeDasharray={s.len} strokeDashoffset={s.len * (1 - Math.max(0, Math.min(1, (f - s.at) / s.dur)))} />
        ))}
      </svg>
      {NOTES.map((n) => (
        <div key={n.t} style={{position: 'absolute', left: n.x, top: n.y, fontFamily: KALAM, fontWeight: 700, fontSize: 60, color: n.col,
          clipPath: `inset(0 ${100 - 100 * p(f, n.at, 12)}% 0 0)`}}>{n.t}</div>
      ))}
      <Img src={staticFile('emoji/writing_hand.png')} style={{position: 'absolute', width: 230, left: tip[0] - 40, top: tip[1] - 30,
        transform: 'scaleX(-1) rotate(-10deg)', filter: 'drop-shadow(0 18px 18px rgba(0,0,0,.25))', opacity: f > 235 ? 1 - p(f, 235, 10) : 1}} />
      <Cap dark lines={[[8, 'Har candle batati hai *4 cheezein*'], [130, '*High*, *Close*, *Open*, *Low*'], [230, 'Ek candle = *ek din ki kahani*']]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. neon steps + checklist
const STEPS: [number, string, string][] = [[0, 'STEP 1', '5 MIN KA CHART'], [80, 'STEP 2', 'HIGH-LOW MARK KARO'], [150, 'STEP 3', 'BREAK KA WAIT'], [205, 'CHECKLIST', 'TRADE SE PEHLE']];
const NEON = [[0, 60, 40, 80], [1, 80, 20, 60], [1, 70, 10, 40], [0, 40, 50, 70], [0, 60, 50, 90], [1, 95, 60, 90]];

const Neon: React.FC = () => {
  const f = useCurrentFrame();
  const st = [...STEPS].reverse().find(([at]) => f >= at)!;
  const si = STEPS.indexOf(st);
  const hk = p(f, st[0], 10);
  const y = (v: number) => 1350 - v * 7;
  const dash = p(f, 90, 18);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #13161d, #050608 70%)'}}>
      <div style={{position: 'absolute', top: 230, left: 120, right: 120, display: 'flex', gap: 10}}>
        {STEPS.map((_, i) => <div key={i} style={{flex: 1, height: 8, borderRadius: 4, background: i <= si ? COL.gold : 'rgba(255,255,255,.15)', boxShadow: i <= si ? `0 0 12px ${COL.gold}` : undefined}} />)}
      </div>
      <div style={{position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: MONT, opacity: hk, transform: `translateY(${(1 - hk) * 30}px)`}}>
        <div style={{fontWeight: 900, fontSize: 76, color: COL.gold, textShadow: `0 0 30px ${COL.gold}88`}}>{st[1]}</div>
        <div style={{fontWeight: 900, fontSize: 64, color: COL.txt}}>{st[2]}</div>
      </div>
      {f < 205 && (
        <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
          {NEON.map(([up, o, c, h], i) => {
            const k = useSpring(f, 10 + i * 9, 13);
            const col = up ? COL.green : COL.red;
            const top = y(Math.max(o, c)), bot = y(Math.min(o, c));
            const mid = (top + bot) / 2;
            return (
              <g key={i} transform={`translate(0 ${mid}) scale(1 ${k}) translate(0 ${-mid})`} style={{filter: `drop-shadow(0 0 12px ${col})`}}>
                <line x1={250 + i * 120} x2={250 + i * 120} y1={y(h)} y2={y(Math.min(o, c) - 10)} stroke={col} strokeWidth={6} />
                <rect x={220 + i * 120} y={top} width={60} height={Math.max(8, bot - top)} rx={6} fill={col} />
              </g>
            );
          })}
          <line x1={180} x2={180 + 760 * dash} y1={y(80)} y2={y(80)} stroke={COL.gold} strokeWidth={5} strokeDasharray="18 12" />
          <line x1={180} x2={180 + 760 * dash} y1={y(10)} y2={y(10)} stroke={COL.gold} strokeWidth={5} strokeDasharray="18 12" />
          {f > 150 && <circle cx={850} cy={y(90)} r={60 + 10 * Math.sin(f / 4)} fill="none" stroke={COL.green} strokeWidth={6} opacity={p(f, 150, 10)} />}
        </svg>
      )}
      {f >= 205 && (
        <div style={{position: 'absolute', top: 600, left: 150, right: 150, display: 'flex', flexDirection: 'column', gap: 34}}>
          {['Trend kis taraf?', 'Stop loss kahan?', 'Risk 1% se kam?'].map((t, i) => {
            const s = useSpring(f, 210 + i * 14);
            const tick = useSpring(f, 222 + i * 14);
            return (
              <div key={t} style={{display: 'flex', alignItems: 'center', gap: 30, padding: '26px 34px', borderRadius: 26, border: `2px solid ${COL.green}66`,
                background: 'rgba(43,212,143,.08)', transform: `translateX(${(1 - s) * 400}px)`, opacity: s, boxShadow: `0 0 30px ${COL.green}22`}}>
                <div style={{width: 70, height: 70, borderRadius: 35, background: COL.green, display: 'flex', alignItems: 'center', justifyContent: 'center',
                  transform: `scale(${tick})`, fontSize: 46, fontWeight: 900, color: '#07090d', fontFamily: MONT}}>✓</div>
                <div style={{fontFamily: MONT, fontWeight: 800, fontSize: 50, color: COL.txt}}>{t}</div>
              </div>
            );
          })}
        </div>
      )}
      <Cap lines={[[5, 'Pehle *5 minute* ka chart kholo'], [80, 'Range ka *high-low* mark karo'], [150, 'Break hone ka *wait* karo'], [205, 'Aur ye *3 sawaal* zaroor poocho']]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- wrapper
const Intro: React.FC = () => {
  const f = useCurrentFrame();
  const s = useSpring(f, 4);
  return (
    <AbsoluteFill style={{background: '#07090d', justifyContent: 'center', alignItems: 'center', fontFamily: MONT, textAlign: 'center'}}>
      <Grid />
      <div style={{transform: `scale(${s})`}}>
        <div style={{fontWeight: 600, fontSize: 34, letterSpacing: 10, color: COL.mut}}>INSTAGRAM RESEARCH</div>
        <div style={{fontWeight: 900, fontSize: 96, color: COL.txt, lineHeight: 1.05, marginTop: 20}}>4 ANIMATION<br /><span style={{color: COL.gold}}>STYLES</span></div>
        <div style={{fontWeight: 700, fontSize: 40, color: COL.txt, opacity: 0.8, marginTop: 24}}>jo abhi finance reels pe chal rahe hain</div>
      </div>
    </AbsoluteFill>
  );
};

const Outro: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#07090d', justifyContent: 'center', alignItems: 'center', fontFamily: MONT, textAlign: 'center'}}>
      <Grid />
      <div style={{fontWeight: 900, fontSize: 80, color: COL.txt, opacity: p(f, 0, 10)}}>Kaunsa style?</div>
      <div style={{display: 'flex', gap: 30, marginTop: 50}}>
        {['1 Story', '2 Data', '3 Board', '4 Neon'].map((t, i) => {
          const s = useSpring(f, 10 + i * 6);
          return <div key={t} style={{transform: `scale(${s})`, fontWeight: 800, fontSize: 40, color: COL.gold, border: `3px solid ${COL.gold}`, borderRadius: 18, padding: '14px 22px'}}>{t}</div>;
        })}
      </div>
    </AbsoluteFill>
  );
};

export const StyleDemo: React.FC = () => {
  const {fps} = useVideoConfig();
  void fps;
  const a = SEG.intro, b = SEG.seg;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={a}><Intro /></Sequence>
      <Sequence from={a} durationInFrames={b}><Story /><Label n={1} name="CHARACTER STORY" ref_="jaise @stixo_n (33K likes) · @trademako (31K)" /></Sequence>
      <Sequence from={a + b} durationInFrames={b}><Data /><Label n={2} name="DATA ANIMATION" ref_="jaise @capitalgains_sebi_registered (66K likes)" /></Sequence>
      <Sequence from={a + 2 * b} durationInFrames={b}><Whiteboard /><Label n={3} name="WHITEBOARD" ref_="jaise @dollarswithprasad (32K likes)" /></Sequence>
      <Sequence from={a + 3 * b} durationInFrames={b}><Neon /><Label n={4} name="NEON STEPS" ref_="jaise @tradinggaintg (25K) · @decodingnq (14K)" /></Sequence>
      <Sequence from={a + 4 * b} durationInFrames={SEG.outro}><Outro /></Sequence>
    </AbsoluteFill>
  );
};
