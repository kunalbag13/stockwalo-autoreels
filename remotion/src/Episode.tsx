import React from 'react';
import {AbsoluteFill, interpolate, Easing, useCurrentFrame, useVideoConfig, random} from 'remotion';
import {MONT} from './fonts';
import {Chart, ChartShot} from './chart';


export const COL = {
  bg: '#05070a', txt: '#f4f1ea', mut: '#8e8a82', gold: '#f6b73c', green: '#2bd48f', red: '#ff4d5a', blue: '#4ea8ff',
};

export type Line = {t: string; s?: 'thin' | 'big' | 'huge' | 'red' | 'acc' | 'label' | 'green'; size?: number; delay?: number; strike?: number};
export type Shot = {at: number; type: string; lines?: Line[]; heading?: string; sub?: string; y?: number} & Partial<ChartShot> & Record<string, any>;
export type Scene = {start: number; dur: number; shots: Shot[]};
export type Word = {w: string; hi: boolean; t0: number};
export type Group = {t0: number; t1: number; words: Word[]};
export type Timeline = {fps: number; total: number; day: number; of: number; series: string; topic: string; next: string; accent: string;
  scenes: Scene[]; groups: Group[]};

const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const prog = (f: number, a: number, d: number) => interpolate(f, [a, a + d], [0, 1], {...clamp, easing: ease});

// ------------------------------------------------------------------ text with per-word reveal; *word* = accent
const STYLE: Record<string, React.CSSProperties> = {
  thin: {fontWeight: 300, fontSize: 52, letterSpacing: 14, color: COL.mut},
  label: {fontWeight: 600, fontSize: 30, letterSpacing: 8, color: COL.mut},
  big: {fontWeight: 800, fontSize: 104, letterSpacing: 2, color: COL.txt},
  acc: {fontWeight: 800, fontSize: 104, letterSpacing: 2, color: COL.gold},
  green: {fontWeight: 800, fontSize: 104, letterSpacing: 2, color: COL.green},
  red: {fontWeight: 900, fontSize: 190, letterSpacing: 4, color: COL.red},
  huge: {fontWeight: 300, fontSize: 260, letterSpacing: 0, color: COL.txt},
};

export const Words: React.FC<{text: string; f: number; style?: string; size?: number; delay?: number; color?: string; strike?: number; align?: string}> = ({text, f, style = 'big', size, delay = 0, color, strike, align = 'center'}) => {
  const st = STYLE[style];
  const parts: {w: string; hi: boolean}[] = [];
  let hi = false;
  text.split('*').forEach((seg, i) => {
    if (i > 0) hi = !hi;
    seg.split(' ').filter(Boolean).forEach((w) => parts.push({w, hi}));
  });
  const fs = size || (st.fontSize as number);
  const shake = style === 'red' ? Math.sin(f * 2.2) * interpolate(f - delay, [0, 10], [16, 0], clamp) : 0;
  const sk = strike !== undefined ? prog(f, strike, 9) : 0;
  return (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: align, gap: `0 ${fs * 0.28}px`, transform: `translateX(${shake}px)`,
      position: 'relative', textTransform: style === 'body' ? 'none' : 'uppercase', fontFamily: MONT, lineHeight: 1.08}}>
      {parts.map((p, i) => {
        const k = prog(f, delay + i * 2.5, 11);
        const col = p.hi ? COL.gold : color || (st.color as string);
        const glow = p.hi || style === 'red' || style === 'acc' || style === 'green';
        return (
          <span key={i} style={{...st, fontSize: fs, color: col, opacity: k, display: 'inline-block',
            transform: `translateY(${(1 - k) * fs * 0.35}px)`, filter: `blur(${(1 - k) * 10}px)`,
            textShadow: glow ? `0 0 ${fs * 0.35}px ${col}88` : '0 4px 30px rgba(0,0,0,.6)'}}>{p.w}</span>
        );
      })}
      {sk > 0 && <div style={{position: 'absolute', left: '-2%', top: '52%', height: Math.max(6, fs * 0.07), width: `${104 * sk}%`,
        background: COL.red, boxShadow: `0 0 18px ${COL.red}`, borderRadius: 6}} />}
    </div>
  );
};

// ------------------------------------------------------------------ background: dark stage, light beams, dust, grain
export const Background: React.FC<{f: number; accent: string; w?: number; h?: number}> = ({f, accent, w: W = 1080, h: H = 1920}) => {
  const beams = Array.from({length: Math.round(6 * W / 1080)}).map((_, i) => {
    const x = 80 + i * 190 + Math.sin(f / 70 + i * 1.7) * 60;
    const op = 0.05 + 0.05 * (0.5 + 0.5 * Math.sin(f / 45 + i * 2.1));
    const w = 120 + (i % 3) * 70;
    return <div key={i} style={{position: 'absolute', left: x, top: -200, width: w, height: H * 0.78, opacity: op,
      background: `linear-gradient(180deg, ${accent}aa 0%, ${accent}22 45%, transparent 85%)`, filter: 'blur(28px)',
      transform: `skewX(${-12 + i * 4}deg)`, transformOrigin: 'top'}} />;
  });
  const dust = Array.from({length: 46}).map((_, i) => {
    const x = random(`dx${i}`) * W, y0 = random(`dy${i}`) * H, v = 0.3 + random(`dv${i}`) * 0.9, s = 1.5 + random(`ds${i}`) * 3.5;
    const y = ((y0 - f * v) % H + H) % H;
    const a = 0.15 + 0.5 * random(`da${i}`) * (0.6 + 0.4 * Math.sin(f / 20 + i));
    return <div key={i} style={{position: 'absolute', left: x + Math.sin(f / 50 + i) * 12, top: y, width: s, height: s, borderRadius: s,
      background: i % 4 ? '#fff' : accent, opacity: a, filter: s > 3.5 ? 'blur(1.5px)' : undefined}} />;
  });
  return (
    <AbsoluteFill style={{background: COL.bg, overflow: 'hidden'}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 45% at 50% 0%, ${accent}30 0%, ${accent}10 40%, transparent 75%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 70% 35% at ${50 + Math.sin(f / 90) * 15}% 75%, #1b3a4a40 0%, transparent 70%)`}} />
      {beams}
      {dust}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 70% at 50% 45%, transparent 45%, rgba(0,0,0,.78) 100%)'}} />
      <svg width={W} height={H} style={{position: 'absolute', opacity: 0.07, mixBlendMode: 'overlay'}}>
        <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 30} /></filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ shots
export const ShotView: React.FC<{shot: Shot; f: number; dur: number; tl: Timeline}> = ({shot, f, dur, tl}) => {
  const lines = shot.lines || [];
  const heading = shot.heading ? (
    <div style={{position: 'absolute', top: 300, left: 60, right: 60}}>
      <Words text={shot.heading} f={f} style={shot.hstyle || "big"} size={shot.hsize || 78} />
      {shot.sub && <div style={{marginTop: 22}}><Words text={shot.sub} f={f} style="thin" size={38} delay={6} /></div>}
    </div>
  ) : null;
  if (shot.type === 'title') {
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: '0 60px', top: shot.y ?? -120}}>
        {lines.map((l, i) => (
          <div key={i} style={{marginTop: i ? (l.s === 'thin' || l.s === 'label' ? 26 : 10) : 0}}>
            <Words text={l.t} f={f} style={l.s || 'big'} size={l.size} delay={l.delay ?? i * 6} strike={l.strike} />
          </div>
        ))}
      </AbsoluteFill>
    );
  }
  if (shot.type === 'chart') {
    return (<>
      {heading}
      <Chart shot={shot as any} f={f} dur={dur} />
    </>);
  }
  if (shot.type === 'roadmap') {
    const items: {w: string; t: string; d: string}[] = shot.items || [];
    return (<>
      {heading}
      <div style={{position: 'absolute', left: 90, right: 90, top: 560, fontFamily: MONT}}>
        <div style={{position: 'absolute', left: 30, top: 20, bottom: 40, width: 4, background: 'rgba(255,255,255,.12)', borderRadius: 2}}>
          <div style={{width: 4, height: `${100 * prog(f, 6, Math.max(30, dur * 0.82))}%`, background: COL.gold, boxShadow: `0 0 16px ${COL.gold}`, borderRadius: 2}} />
        </div>
        {items.map((it, i) => {
          const gap = Math.max(14, (dur * 0.82 - 10) / items.length), st = 6 + i * gap;
          const k = prog(f, st, 14), act = f >= st && (i === items.length - 1 || f < st + gap);
          const pulse = act ? 1 + 0.03 * Math.sin((f - st) / 5) : 1;
          return <div key={i} style={{position: 'relative', marginBottom: 46, paddingLeft: 90, opacity: k * (act ? 1 : 0.45),
            transform: `translateX(${(1 - k) * 60}px) scale(${pulse * (act ? 1.04 : 0.97)})`, transformOrigin: 'left center',
            filter: act ? `drop-shadow(0 0 18px ${COL.gold}55)` : undefined}}>
            <div style={{position: 'absolute', left: 14, top: 18, width: 36, height: 36, borderRadius: 18, background: k > 0.9 ? COL.gold : '#222',
              boxShadow: k > 0.9 ? `0 0 24px ${COL.gold}` : undefined}} />
            <div style={{color: COL.gold, fontWeight: 700, fontSize: 26, letterSpacing: 8}}>{it.w}</div>
            <div style={{color: COL.txt, fontWeight: 800, fontSize: 64, lineHeight: 1.1}}>{it.t}</div>
            <div style={{color: COL.mut, fontWeight: 500, fontSize: 32, marginTop: 6}}>{it.d}</div>
          </div>;
        })}
      </div>
    </>);
  }
  if (shot.type === 'day') {
    const k = prog(f, 4, 14);
    const sweep = interpolate(f, [10, 34], [-30, 130], clamp);
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', top: -140, fontFamily: MONT}}>
        <Words text="Learning" f={f} style="thin" size={46} />
        <div style={{position: 'relative', fontWeight: 800, fontSize: 200, letterSpacing: 4, color: COL.txt, opacity: k,
          transform: `scale(${0.85 + 0.15 * k})`, filter: `blur(${(1 - k) * 12}px)`, marginTop: 14,
          textShadow: `0 0 ${30 + 40 * Math.max(0, 1 - Math.abs(sweep - 50) / 50)}px rgba(255,236,190,.45)`}}>
          DAY {String(tl.day).padStart(2, '0')}
        </div>
        <div style={{height: 5, width: 300 * prog(f, 12, 14), background: COL.gold, boxShadow: `0 0 20px ${COL.gold}`, borderRadius: 3, margin: '10px 0 40px'}} />
        <Words text={`*${tl.topic}*`} f={f} style="acc" size={96} delay={16} />
        <div style={{marginTop: 26}}><Words text={tl.series} f={f} style="label" size={26} delay={22} /></div>
      </AbsoluteFill>
    );
  }
  if (shot.type === 'pdf') {
    const k = prog(f, 4, 16);
    const word: string = shot.keyword || 'CANDLE';
    const n = Math.floor(interpolate(f, [26, 46], [0, word.length], clamp));
    const sent = f > 52;
    return (<>
      <div style={{position: 'absolute', top: 280, left: 60, right: 60}}>
        <Words text={shot.question || 'Comment'} f={f} style="thin" size={46} />
        <div style={{marginTop: 18}}><Words text={shot.options ? '*Comment karo*' : `*"${word}"*`} f={f} style="acc" size={shot.options ? 96 : 120} delay={5} /></div>
      </div>
      {shot.options ? <div style={{position: 'absolute', left: 90, right: 90, top: 640, display: 'flex', flexDirection: 'column', gap: 30, fontFamily: MONT}}>
        {(shot.options as string[]).map((o, i) => {
          const kk = prog(f, 8 + i * 6, 12), hit = i === (shot.pick ?? 0) && sent;
          return <div key={i} style={{opacity: kk, transform: `translateY(${(1 - kk) * 40}px) scale(${hit ? interpolate(f, [52, 58, 66], [1, 1.06, 1], clamp) : 1})`,
            borderRadius: 26, padding: '30px 44px', border: `3px solid ${hit ? COL.gold : 'rgba(255,255,255,.2)'}`, background: hit ? '#f6b73c22' : 'rgba(255,255,255,.05)',
            boxShadow: hit ? `0 0 50px ${COL.gold}55` : undefined, color: COL.txt, fontWeight: 800, fontSize: 64, letterSpacing: 2, textAlign: 'center'}}>{o}</div>;
        })}
      </div> : <>
        <div style={{position: 'absolute', left: 540 - 210, top: 650, width: 420, height: 540, perspective: 1200}}>
        <div style={{width: '100%', height: '100%', borderRadius: 22, background: 'linear-gradient(160deg,#1d1810,#0c0a07)',
          border: `2px solid ${COL.gold}`, boxShadow: `0 0 90px ${COL.gold}55, 0 40px 80px rgba(0,0,0,.7)`, opacity: k,
          transform: `translateY(${(1 - k) * 120 + Math.sin(f / 18) * 8}px) rotateY(${-18 + Math.sin(f / 40) * 6}deg) rotateX(6deg)`,
          padding: 34, boxSizing: 'border-box', fontFamily: MONT}}>
          <div style={{display: 'inline-block', background: COL.gold, color: '#120d04', fontWeight: 800, fontSize: 24, padding: '6px 16px', borderRadius: 8}}>PDF</div>
          <div style={{color: COL.txt, fontWeight: 800, fontSize: 50, lineHeight: 1.05, marginTop: 28, textTransform: 'uppercase'}}>{shot.title || 'Cheat Sheet'}</div>
          <svg width={350} height={150} style={{marginTop: 26}}>
            {[[100, 104, 98.5, 103], [103, 104, 98.5, 100], [100.4, 104.5, 100, 101], [101, 101.4, 98, 101.2]].map(([o, h, l, c], i) => {
              const m = (p: number) => 140 - (p - 97.5) / 7.5 * 130, x = 40 + i * 90, col = c >= o ? COL.green : COL.red;
              return <g key={i}><line x1={x} x2={x} y1={m(h)} y2={m(l)} stroke={col} strokeWidth={4} />
                <rect x={x - 18} y={m(Math.max(o, c))} width={36} height={Math.max(4, Math.abs(m(o) - m(c)))} fill={col} rx={4} /></g>;
            })}
          </svg>
          {[300, 240, 180].map((w, i) => <div key={i} style={{height: 12, width: w, background: '#ffffff22', borderRadius: 6, marginTop: 18}} />)}
        </div>
      </div>
      </>}
      <div style={{position: 'absolute', left: 140, right: 140, top: 1240, height: 96, borderRadius: 48, background: 'rgba(255,255,255,.06)',
        border: '2px solid rgba(255,255,255,.2)', display: 'flex', alignItems: 'center', padding: '0 20px 0 44px', fontFamily: MONT,
        opacity: prog(f, 18, 10)}}>
        <div style={{flex: 1, fontSize: 40, fontWeight: 600, color: n ? COL.txt : COL.mut}}>{n ? word.slice(0, n) : 'Add a comment…'}
          {n < word.length && Math.floor(f / 8) % 2 === 0 && <span style={{color: COL.gold}}>|</span>}</div>
        <div style={{background: sent ? COL.gold : '#f6b73c55', color: '#120d04', fontWeight: 800, fontSize: 30, padding: '12px 28px',
          borderRadius: 30, transform: `scale(${sent ? interpolate(f, [52, 56, 60], [1, 0.9, 1], clamp) : 1})`}}>Post</div>
      </div>
    </>);
  }
  if (shot.type === 'done') {
    const ck = prog(f, 8, 12);
    const out = prog(f, 40, 12);
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', top: -180, fontFamily: MONT}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 30, opacity: 1 - out * 0.7, transform: `scale(${1 - out * 0.25}) translateY(${-out * 120}px)`}}>
          <Words text={tl.day === 0 ? 'Kal se' : `Day ${String(tl.day).padStart(2, '0')}`} f={f} style="huge" size={150} />
          {tl.day > 0 && <svg width={120} height={110} viewBox="0 0 120 110">
            <path d="M10 58 L45 92 L110 12" fill="none" stroke={COL.gold} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round"
              pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ck} style={{filter: `drop-shadow(0 0 12px ${COL.gold})`}} />
          </svg>}
        </div>
        {f > 40 && <div style={{marginTop: -10, textAlign: 'center'}}>
          <Words text={tl.day === 0 ? 'Day 01 shuru' : tl.day >= tl.of ? 'Chart Padhna Seekho' : `Learning Day ${String(tl.day + 1).padStart(2, '0')}`} f={f - 44} style="thin" size={46} />
          <div style={{marginTop: 18}}><Words text={`*${tl.next}*`} f={f - 44} style="acc" size={130} delay={4} /></div>
          <div style={{marginTop: 22}}><Words text={`${tl.of} din · ${tl.of} concepts`} f={f - 44} style="label" size={26} delay={10} /></div>
        </div>}
      </AbsoluteFill>
    );
  }
  return null;
};

// ------------------------------------------------------------------ captions
const Captions: React.FC<{tl: Timeline; t: number}> = ({tl, t}) => {
  const g = tl.groups.find((q) => t >= q.t0 && t < q.t1);
  if (!g) return null;
  const k = interpolate(t - g.t0, [0, 0.12], [0, 1], clamp);
  return (
    <div style={{position: 'absolute', top: 1385, left: 40, right: 40, display: 'flex', justifyContent: 'center', gap: 14, fontFamily: MONT,
      opacity: k, transform: `translateY(${(1 - k) * 12}px)`}}>
      {g.words.map((w, i) => {
        const on = t >= w.t0;
        return w.hi ? (
          <span key={i} style={{background: on ? COL.gold : '#f6b73c66', color: '#140e03', fontWeight: 800, fontSize: 50, padding: '2px 16px',
            borderRadius: 12, transform: `scale(${on ? interpolate(t - w.t0, [0, 0.1], [1.15, 1], clamp) : 1})`}}>{w.w}</span>
        ) : (
          <span key={i} style={{color: on ? COL.txt : 'rgba(244,241,234,.45)', fontWeight: 800, fontSize: 50, textShadow: '0 3px 16px rgba(0,0,0,.95)'}}>{w.w}</span>
        );
      })}
    </div>
  );
};

// ------------------------------------------------------------------ episode
export const Episode: React.FC<{tl: Timeline}> = ({tl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const shots: {s: Shot; start: number; end: number}[] = [];
  tl.scenes.forEach((sc) => sc.shots.forEach((s) => shots.push({s, start: sc.start + s.at * sc.dur, end: 0})));
  shots.forEach((x, i) => (x.end = i < shots.length - 1 ? shots[i + 1].start : tl.total));
  let i = shots.findIndex((x) => t >= x.start && t < x.end);
  if (i < 0) i = shots.length - 1;
  const TR = 9; // transition frames
  const view = (idx: number, mode: 'in' | 'out') => {
    const x = shots[idx];
    const f = frame - Math.round(x.start * fps);
    const dur = Math.round((x.end - x.start) * fps);
    let op = 1, sc = 1 + 0.035 * f / Math.max(1, dur), bl = 0;
    if (mode === 'in' && idx > 0) { const k = prog(f, 0, TR); op = k; sc *= 0.965 + 0.035 * k; bl = (1 - k) * 14; }
    if (mode === 'out') { const k = prog(frame - Math.round(x.end * fps), 0, TR); op = 1 - k; sc *= 1 + 0.06 * k; bl = k * 16; }
    return (
      <AbsoluteFill key={`${idx}${mode}`} style={{opacity: op, transform: `scale(${sc})`, filter: bl > 0.2 ? `blur(${bl}px)` : undefined}}>
        <ShotView shot={x.s} f={f} dur={dur} tl={tl} />
      </AbsoluteFill>
    );
  };
  const prevOut = i > 0 && frame - Math.round(shots[i].start * fps) < TR;
  const progress = Math.min(1, t / tl.total);
  return (
    <AbsoluteFill style={{fontFamily: MONT}}>
      <Background f={frame} accent={COL.gold} />
      {prevOut && view(i - 1, 'out')}
      {view(i, 'in')}
      <div style={{position: 'absolute', top: 0, left: 0, height: 5, width: 1080 * progress, background: COL.gold, boxShadow: `0 0 14px ${COL.gold}`}} />
      <div style={{position: 'absolute', top: 168, left: 70, right: 70, display: 'flex', justifyContent: 'space-between', fontFamily: MONT,
        fontWeight: 600, fontSize: 22, letterSpacing: 8, color: 'rgba(244,241,234,.32)'}}>
        <span>STOCKWALO</span><span>DAY {String(tl.day).padStart(2, '0')} / {tl.of}</span>
      </div>
      <Captions tl={tl} t={t} />
    </AbsoluteFill>
  );
};
