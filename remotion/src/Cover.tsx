import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MONT} from './fonts';
import {Chart, ChartShot} from './chart';
import {Background, COL} from './Episode';

// Reel cover (1080x1920). The profile grid shows the middle 3:4 (y 240..1680), so everything important sits inside it.
export type CoverProps = {day: number; of: number; topic: string; hook?: string; series?: string; chart?: ChartShot & {f?: number}; story?: boolean};

export const Cover: React.FC<CoverProps> = ({day, of, topic, hook, chart, story}) => {
  const big = topic.length > 12 ? 118 : 150;
  return (
    <AbsoluteFill style={{fontFamily: MONT}}>
      <Background f={40} accent={COL.gold} />
      <div style={{position: 'absolute', left: 90, top: 290, lineHeight: 1}}>
        <div style={{color: COL.txt, fontWeight: 800, fontSize: 46, letterSpacing: 6}}>DAY</div>
        <div style={{color: COL.gold, fontWeight: 800, fontSize: 150, textShadow: `0 0 40px ${COL.gold}66`}}>{String(day).padStart(2, '0')}</div>
      </div>
      <div style={{position: 'absolute', right: 90, top: 300, textAlign: 'right', color: COL.mut, fontWeight: 600, fontSize: 24, letterSpacing: 6, lineHeight: 1.6}}>
        STOCKWALO<br />CHART PADHNA SEEKHO
      </div>
      <div style={{position: 'absolute', left: 60, right: 60, top: 560, textAlign: 'center'}}>
        <div style={{color: COL.mut, fontWeight: 600, fontSize: 26, letterSpacing: 12}}>AAJ KA CONCEPT</div>
        <div style={{color: COL.txt, fontWeight: 800, fontSize: big, lineHeight: 1.02, marginTop: 18, textShadow: '0 10px 50px rgba(0,0,0,.8)'}}>{topic}</div>
        <div style={{width: 90, height: 6, borderRadius: 3, background: COL.gold, margin: '26px auto 0', boxShadow: `0 0 24px ${COL.gold}`}} />
        {hook && <div style={{color: COL.gold, fontWeight: 600, fontSize: 44, marginTop: 30, letterSpacing: 1}}>{hook}</div>}
      </div>
      {chart && <AbsoluteFill style={{transform: 'translateY(420px) scale(0.86)', transformOrigin: 'top center'}}>
        <Chart shot={chart} f={chart.f ?? 300} dur={240} bare />
      </AbsoluteFill>}
      <div style={{position: 'absolute', left: 90, right: 90, top: 1590}}>
        <div style={{display: 'flex', gap: 8}}>
          {Array.from({length: of}).map((_, i) => <div key={i} style={{flex: 1, height: 8, borderRadius: 4,
            background: i < day ? COL.gold : 'rgba(255,255,255,.14)', boxShadow: i === day - 1 ? `0 0 14px ${COL.gold}` : undefined}} />)}
        </div>
        <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 18, color: COL.mut, fontWeight: 600, fontSize: 22, letterSpacing: 5}}>
          <span>@STOCKWALO</span><span>{of} DIN · {of} CONCEPTS</span>
        </div>
      </div>
      {story && <>
        <div style={{position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center'}}>
          <span style={{display: 'inline-block', padding: '14px 34px', borderRadius: 40, background: COL.red, color: '#fff', fontWeight: 800,
            fontSize: 32, letterSpacing: 5, boxShadow: `0 0 40px ${COL.red}88`}}>● NAYA REEL LIVE</span>
        </div>
        <div style={{position: 'absolute', left: 60, right: 60, top: 1730, textAlign: 'center', color: COL.txt, fontWeight: 700, fontSize: 36}}>
          Profile pe jao · <span style={{color: COL.gold}}>Day {String(day).padStart(2, '0')}</span> dekho
        </div>
      </>}
    </AbsoluteFill>
  );
};
