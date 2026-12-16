import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MONT} from './fonts';
import {Chart, ChartShot} from './chart';
import {Background, COL} from './Episode';

// Carousel slide 1080x1350 (4:5). One cheat-sheet per concept: cover, 3-5 points, a danger slide, a CTA slide.
export type SlideProps = {
  kind: 'cover' | 'point' | 'danger' | 'cta';
  day: number; topic: string; idx: number; of: number;
  title?: string; hook?: string; points?: string[]; num?: number;
  keyword?: string; remember?: string; chart?: (ChartShot & {f?: number; y?: number; scale?: number}) | null;
};

const Footer: React.FC<{idx: number; of: number; accent: string; swipe?: boolean}> = ({idx, of, accent, swipe}) => (
  <div style={{position: 'absolute', left: 70, right: 70, bottom: 56, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
    color: COL.mut, fontWeight: 600, fontSize: 22, letterSpacing: 5}}>
    <span>@STOCKWALO</span>
    <div style={{display: 'flex', gap: 10}}>
      {Array.from({length: of}).map((_, i) => <div key={i} style={{width: i === idx ? 34 : 12, height: 12, borderRadius: 6,
        background: i === idx ? accent : 'rgba(255,255,255,.2)'}} />)}
    </div>
    <span style={{color: swipe ? accent : COL.mut}}>{swipe ? 'SWIPE →' : `${idx + 1}/${of}`}</span>
  </div>
);

const Header: React.FC<{day: number; topic: string; accent: string}> = ({day, topic, accent}) => (
  <div style={{position: 'absolute', left: 70, right: 70, top: 60, display: 'flex', justifyContent: 'space-between',
    color: COL.mut, fontWeight: 600, fontSize: 22, letterSpacing: 5}}>
    <span><span style={{color: accent}}>DAY {String(day).padStart(2, '0')}</span> · {topic.toUpperCase()}</span>
    <span>CHEAT SHEET</span>
  </div>
);

// The chart draws at y 560..1352 of a 1080-wide frame; place its top edge at `top` with `scale`.
const ChartBox: React.FC<{chart: NonNullable<SlideProps['chart']>; top: number; scale: number}> = ({chart, top, scale}) => {
  const k = chart.scale ?? scale, t = chart.y ?? top;
  return <AbsoluteFill style={{transform: `translateY(${t - 560 * k}px) scale(${k})`, transformOrigin: 'top center'}}>
    <Chart shot={chart} f={chart.f ?? 300} dur={240} bare />
  </AbsoluteFill>;
};

export const Slide: React.FC<SlideProps> = (p) => {
  const danger = p.kind === 'danger';
  const accent = danger ? COL.red : COL.gold;
  return (
    <AbsoluteFill style={{fontFamily: MONT}}>
      <Background f={50 + p.idx * 17} accent={accent} />

      {p.kind === 'cover' && <>
        <div style={{position: 'absolute', left: 70, top: 70, lineHeight: 1}}>
          <div style={{color: COL.txt, fontWeight: 800, fontSize: 36, letterSpacing: 6}}>DAY</div>
          <div style={{color: accent, fontWeight: 800, fontSize: 120, textShadow: `0 0 40px ${accent}66`}}>{String(p.day).padStart(2, '0')}</div>
        </div>
        <div style={{position: 'absolute', right: 70, top: 80, textAlign: 'right', color: COL.mut, fontWeight: 600, fontSize: 22, letterSpacing: 6, lineHeight: 1.6}}>
          STOCKWALO<br />CHEAT SHEET
        </div>
        <div style={{position: 'absolute', left: 60, right: 60, top: 300, textAlign: 'center'}}>
          <div style={{color: COL.txt, fontWeight: 800, fontSize: p.topic.length > 12 ? 104 : 132, lineHeight: 1.02, textShadow: '0 10px 50px rgba(0,0,0,.8)'}}>{p.title || p.topic}</div>
          <div style={{width: 90, height: 6, borderRadius: 3, background: accent, margin: '24px auto 0', boxShadow: `0 0 24px ${accent}`}} />
          {p.hook && <div style={{color: accent, fontWeight: 600, fontSize: 40, marginTop: 26}}>{p.hook}</div>}
        </div>
        {p.chart && <ChartBox chart={p.chart} top={560} scale={0.86} />}
      </>}

      {(p.kind === 'point' || danger) && <>
        <Header day={p.day} topic={p.topic} accent={accent} />
        <div style={{position: 'absolute', left: 70, right: 70, top: 150}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
            <div style={{minWidth: 84, height: 84, borderRadius: 24, border: `3px solid ${accent}`, color: accent, fontWeight: 800, fontSize: danger ? 52 : 44,
              display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 30px ${accent}44`}}>{danger ? '!' : String(p.num ?? p.idx).padStart(2, '0')}</div>
            <div style={{color: COL.txt, fontWeight: 800, fontSize: (p.title || '').length > 22 ? 56 : 66, lineHeight: 1.05}}>{p.title}</div>
          </div>
          <div style={{marginTop: 44}}>
            {(p.points || []).map((t, i) => (
              <div key={i} style={{display: 'flex', gap: 22, marginBottom: 26, alignItems: 'flex-start'}}>
                <div style={{width: 14, height: 14, borderRadius: 7, background: accent, marginTop: 18, flexShrink: 0, boxShadow: `0 0 12px ${accent}`}} />
                <div style={{color: COL.txt, fontWeight: 600, fontSize: 40, lineHeight: 1.3}}
                  dangerouslySetInnerHTML={{__html: t.replace(/\*(.+?)\*/g, `<span style="color:${accent};font-weight:800">$1</span>`)}} />
              </div>
            ))}
          </div>
        </div>
        {p.chart && <ChartBox chart={p.chart} top={500} scale={0.9} />}
        {p.remember && <div style={{position: 'absolute', left: 70, right: 70, bottom: 150, padding: '40px 44px', borderRadius: 30,
          border: `3px solid ${accent}`, background: danger ? 'rgba(255,77,90,.08)' : 'rgba(246,183,60,.08)', boxShadow: `0 0 40px ${accent}33`}}>
          <div style={{color: accent, fontWeight: 700, fontSize: 26, letterSpacing: 8}}>{danger ? 'YAAD RAKHO' : 'EK LINE MEIN'}</div>
          <div style={{color: COL.txt, fontWeight: 800, fontSize: 52, lineHeight: 1.2, marginTop: 14}}>{p.remember}</div>
        </div>}
      </>}

      {p.kind === 'cta' && <div style={{position: 'absolute', left: 70, right: 70, top: 170, textAlign: 'center'}}>
        <div style={{color: COL.mut, fontWeight: 600, fontSize: 28, letterSpacing: 10}}>KAAM KI CHEEZ?</div>
        <div style={{color: COL.txt, fontWeight: 800, fontSize: 92, lineHeight: 1.05, marginTop: 20}}>Save karo.<br /><span style={{color: accent}}>Chart pe</span> kaam aayega.</div>
        {p.keyword && <div style={{margin: '70px auto 0', padding: '34px 30px', borderRadius: 30, border: `3px solid ${accent}`,
          background: 'rgba(246,183,60,.08)', boxShadow: `0 0 40px ${accent}33`}}>
          <div style={{color: COL.mut, fontWeight: 600, fontSize: 30, letterSpacing: 4}}>FREE PDF CHAHIYE?</div>
          <div style={{color: COL.txt, fontWeight: 800, fontSize: 52, marginTop: 12}}>Comment karo <span style={{color: accent}}>"{p.keyword}"</span></div>
          <div style={{color: COL.mut, fontWeight: 600, fontSize: 28, marginTop: 12}}>DM mein aa jayegi · follow zaroori</div>
        </div>}
        <div style={{color: COL.txt, fontWeight: 700, fontSize: 38, marginTop: 64, lineHeight: 1.5}}>
          Us dost ko bhejo jo <span style={{color: accent}}>bina chart dekhe</span> trade karta hai
        </div>
        <div style={{color: COL.mut, fontWeight: 600, fontSize: 30, marginTop: 40, letterSpacing: 2}}>Roz 7:30 PM · naya concept · @stockwalo</div>
      </div>}

      <Footer idx={p.idx} of={p.of} accent={accent} swipe={p.kind === 'cover'} />
    </AbsoluteFill>
  );
};
