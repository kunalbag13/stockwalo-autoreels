import React from 'react';
import {AbsoluteFill} from 'remotion';
import {HI} from './fonts';
import {Chart} from './chart';

// Carousel v2 (1080x1350): "kaam ki cheez" style that worked best on Stockwalo before:
// dark chalkboard, big Hindi + English text, number promise on the cover, one idea per slide, swipe cue.
const K = {bg1: '#2b2d2c', bg2: '#151716', chalk: '#f3f1e8', mut: '#a9a79e', yel: '#f2d95c', grn: '#3ecf6e', red: '#ff5d5d', line: 'rgba(243,241,232,.18)'};

export type TipItem = {name: string; what?: string; use?: string; wrong?: string; right?: string; mock?: 'chart' | 'quote' | 'bars' | 'scan' | 'calendar'; chart?: string; bars?: 'up' | 'down'; tag?: string};
export type TipsProps = {
  kind: 'cover' | 'item' | 'cta';
  idx: number; of: number;
  title?: string; hl?: string; sub?: string; num?: number; item?: TipItem;
  question?: string; share?: string; note?: string; count?: number;
};

const Board: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{fontFamily: HI, background: `radial-gradient(ellipse 120% 90% at 50% 35%, ${K.bg1} 0%, ${K.bg2} 100%)`, overflow: 'hidden'}}>
    <svg width={1080} height={1350} style={{position: 'absolute', opacity: 0.16, mixBlendMode: 'overlay'}}>
      <filter id="chalk"><feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves={3} seed={7} /></filter>
      <rect width="100%" height="100%" filter="url(#chalk)" />
    </svg>
    {children}
  </AbsoluteFill>
);

const Brand: React.FC<{idx: number; of: number}> = ({idx, of}) => (
  <>
    <div style={{position: 'absolute', left: 60, top: 50, color: K.chalk, fontWeight: 800, fontSize: 30, letterSpacing: 3}}>STOCKWALO</div>
    <div style={{position: 'absolute', right: 60, top: 54, color: K.mut, fontWeight: 600, fontSize: 26}}>{idx + 1}/{of}</div>
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 44, display: 'flex', justifyContent: 'center', gap: 10}}>
      {Array.from({length: of}).map((_, i) => <div key={i} style={{width: i === idx ? 30 : 11, height: 11, borderRadius: 6, background: i === idx ? K.yel : 'rgba(243,241,232,.28)'}} />)}
    </div>
  </>
);

const Swipe: React.FC<{size?: number}> = ({size = 120}) => (
  <div style={{width: size, height: size, borderRadius: size, border: `4px solid ${K.chalk}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    <svg width={size * 0.55} height={size * 0.4} viewBox="0 0 66 48">
      {[0, 20, 40].map((x) => <polyline key={x} points={`${x + 4},6 ${x + 20},24 ${x + 4},42`} fill="none" stroke={K.chalk} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />)}
    </svg>
  </div>
);

// Generic tool-window mock: shapes only, no made-up numbers.
const Window: React.FC<{title: string; mock?: TipItem['mock']; chart?: string; bars?: 'up' | 'down'}> = ({title, mock, chart, bars}) => {
  const body = (() => {
    if (mock === 'chart') return (
      <div style={{position: 'absolute', left: -80, width: 1080, top: 0, height: 1352, transform: `translateY(${10 - 560 * 0.67}px) scale(0.67)`, transformOrigin: 'top center'}}>
        <Chart shot={chart === 'sr' ? {mode: 'sr', to: 26, notes: ['zone', 'touches']} : {mode: chart || 'many'}} f={chart === 'sr' ? 400 : 300} dur={240} bare />
      </div>);
    if (mock === 'bars') return (
      <div style={{position: 'absolute', left: 50, right: 50, bottom: 40, top: 40, display: 'flex', alignItems: 'flex-end', gap: 18}}>
        {(bars === 'down' ? [90, 82, 84, 70, 64, 66, 52, 45, 38, 30] : [30, 38, 35, 46, 52, 50, 63, 70, 78, 90]).map((h, i) => <div key={i} style={{flex: 1, height: `${h}%`, borderRadius: 8, background: bars === 'down' ? (i > 6 ? K.red : 'rgba(255,93,93,.45)') : (i > 6 ? K.grn : 'rgba(62,207,110,.45)')}} />)}
      </div>);
    if (mock === 'scan') return (
      <div style={{position: 'absolute', inset: 36}}>
        <div style={{display: 'flex', gap: 14, marginBottom: 26}}>
          {['Volume > 2x', 'Close > 20 DMA'].map((t) => <div key={t} style={{padding: '10px 20px', borderRadius: 30, border: `2px solid ${K.yel}`, color: K.yel, fontWeight: 700, fontSize: 26}}>{t}</div>)}
        </div>
        {[0, 1, 2, 3].map((i) => <div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, height: 52, borderBottom: `2px solid ${K.line}`}}>
          <div style={{width: 200 - i * 20, height: 16, borderRadius: 8, background: 'rgba(243,241,232,.45)'}} />
          <div style={{flex: 1}} />
          <div style={{width: 90, height: 16, borderRadius: 8, background: K.grn}} />
        </div>)}
      </div>);
    if (mock === 'calendar') return (
      <div style={{position: 'absolute', inset: 36}}>
        {[['RBI', 3], ['US', 3], ['GDP', 2], ['CPI', 2]].map(([t, n], i) => <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, height: 66, borderBottom: `2px solid ${K.line}`}}>
          <div style={{width: 74, height: 46, borderRadius: 10, border: `2px solid ${K.chalk}`, color: K.chalk, fontWeight: 700, fontSize: 22, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{t}</div>
          <div style={{flex: 1, height: 16, borderRadius: 8, background: 'rgba(243,241,232,.35)'}} />
          <div style={{display: 'flex', gap: 6}}>{[0, 1, 2].map((d) => <div key={d} style={{width: 18, height: 18, borderRadius: 9, background: d < (n as number) ? K.red : 'rgba(243,241,232,.2)'}} />)}</div>
        </div>)}
      </div>);
    return ( // quote board
      <div style={{position: 'absolute', inset: 36}}>
        {[K.grn, K.red, K.grn, K.grn].map((c, i) => <div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, height: 66, borderBottom: `2px solid ${K.line}`}}>
          <div style={{width: 180 - i * 15, height: 18, borderRadius: 9, background: 'rgba(243,241,232,.5)'}} />
          <div style={{flex: 1}} />
          <div style={{width: 120, height: 18, borderRadius: 9, background: 'rgba(243,241,232,.3)'}} />
          <div style={{width: 80, height: 34, borderRadius: 8, background: c, opacity: 0.85}} />
        </div>)}
      </div>);
  })();
  return (
    <div style={{position: 'absolute', left: 80, right: 80, top: 640, height: 570, borderRadius: 26, overflow: 'hidden',
      background: '#0e100f', border: `3px solid ${K.line}`, boxShadow: '0 30px 60px rgba(0,0,0,.5)'}}>
      <div style={{height: 56, display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px', borderBottom: `2px solid ${K.line}`, background: '#1b1d1c'}}>
        {['#ff5f57', '#febc2e', '#28c840'].map((c) => <div key={c} style={{width: 16, height: 16, borderRadius: 8, background: c}} />)}
        <div style={{marginLeft: 14, color: K.mut, fontWeight: 600, fontSize: 24}}>{title}</div>
      </div>
      <div style={{position: 'absolute', top: 56, left: 0, right: 0, bottom: 0}}>{body}</div>
    </div>
  );
};

export const Tips: React.FC<TipsProps> = (p) => (
  <Board>
    {p.kind === 'cover' && <>
      <div style={{position: 'absolute', left: 60, right: 60, top: 230, textAlign: 'center'}}>
        <div style={{display: 'inline-block', padding: '10px 30px', borderRadius: 40, border: `3px solid ${K.yel}`, color: K.yel, fontWeight: 700, fontSize: 34}}>{p.sub}</div>
        <div style={{color: K.chalk, fontWeight: 800, fontSize: 110, lineHeight: 1.1, marginTop: 40}}
          dangerouslySetInnerHTML={{__html: (p.title || '').replace(/\*(.+?)\*/g, `<span style="color:${K.yel}">$1</span>`)}} />
        <div style={{color: K.chalk, fontWeight: 600, fontSize: 40, marginTop: 30, opacity: 0.85}}>{p.hl}</div>
      </div>
      <div style={{position: 'absolute', left: 90, right: 90, top: 880, display: 'flex', gap: 22}}>
        {Array.from({length: p.count || 5}, (_, i) => i + 1).map((n) => <div key={n} style={{flex: 1, height: 150, borderRadius: 22, border: `3px solid ${K.line}`, background: 'rgba(243,241,232,.05)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', color: K.yel, fontWeight: 800, fontSize: 70}}>{n}</div>)}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1090, display: 'flex', justifyContent: 'center'}}><Swipe /></div>
      <div style={{position: 'absolute', left: 60, top: 50, color: K.chalk, fontWeight: 800, fontSize: 30, letterSpacing: 3}}>STOCKWALO</div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 40, textAlign: 'center', color: K.mut, fontWeight: 600, fontSize: 28}}>{p.note}</div>
    </>}

    {p.kind === 'item' && p.item && <>
      <Brand idx={p.idx} of={p.of} />
      <div style={{position: 'absolute', left: 80, right: 80, top: 150}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 24}}>
          <div style={{color: K.yel, fontWeight: 800, fontSize: 120, lineHeight: 1}}>{p.num}.</div>
          <div style={{color: K.chalk, fontWeight: 800, fontSize: p.item.name.length > 14 ? 76 : 92, lineHeight: 1}}>{p.item.name}</div>
        </div>
        {p.item.tag && <div style={{display: 'inline-block', marginTop: 22, padding: '6px 20px', borderRadius: 10, background: K.grn, color: '#06140b', fontWeight: 800, fontSize: 28}}>{p.item.tag}</div>}
        {p.item.what && <div style={{color: K.chalk, fontWeight: 600, fontSize: 48, lineHeight: 1.3, marginTop: 26}}>{p.item.what}</div>}
        {p.item.use && <div style={{color: K.yel, fontWeight: 700, fontSize: 40, lineHeight: 1.3, marginTop: 20}}>➜ {p.item.use}</div>}
      </div>
      {p.item.mock && <Window title={p.item.name} mock={p.item.mock} chart={p.item.chart} bars={p.item.bars} />}
      {p.item.wrong && <div style={{position: 'absolute', left: 80, right: 80, top: 400}}>
        {[['GALAT', p.item.wrong, K.red, '✕'], ['SAHI', p.item.right, K.grn, '✓']].map(([lbl, txt, c, ic]) => (
          <div key={lbl} style={{display: 'flex', gap: 30, alignItems: 'flex-start', padding: '50px 44px', borderRadius: 28, marginBottom: 44,
            border: `3px solid ${c}`, background: `${c}14`}}>
            <div style={{minWidth: 84, height: 84, borderRadius: 42, background: c, color: '#111', fontSize: 52, fontWeight: 800,
              display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{ic}</div>
            <div>
              <div style={{color: c, fontWeight: 800, fontSize: 30, letterSpacing: 6}}>{lbl}</div>
              <div style={{color: K.chalk, fontWeight: 700, fontSize: 50, lineHeight: 1.25, marginTop: 8}}>{txt}</div>
            </div>
          </div>))}
      </div>}
    </>}

    {p.kind === 'cta' && <>
      <Brand idx={p.idx} of={p.of} />
      <div style={{position: 'absolute', left: 80, right: 80, top: 230, textAlign: 'center'}}>
        <div style={{color: K.chalk, fontWeight: 800, fontSize: 84, lineHeight: 1.2}}
          dangerouslySetInnerHTML={{__html: (p.question || '').replace(/\*(.+?)\*/g, `<span style="color:${K.yel}">$1</span>`)}} />
        <div style={{color: K.mut, fontWeight: 600, fontSize: 40, marginTop: 24}}>Neeche comment mein batao</div>
        <div style={{margin: '80px auto 0', padding: '36px 40px', borderRadius: 28, border: `3px dashed ${K.chalk}`, color: K.chalk, fontWeight: 700, fontSize: 44, lineHeight: 1.35}}>{p.share}</div>
        <div style={{display: 'flex', justifyContent: 'center', gap: 40, marginTop: 70, color: K.chalk, fontWeight: 800, fontSize: 40}}>
          <span>Save</span><span style={{color: K.mut}}>·</span><span>Share</span><span style={{color: K.mut}}>·</span><span>Follow</span>
        </div>
        <div style={{color: K.mut, fontWeight: 600, fontSize: 26, marginTop: 70, lineHeight: 1.5}}>{p.note}</div>
      </div>
    </>}
  </Board>
);
