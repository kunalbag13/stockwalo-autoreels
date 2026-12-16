import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MONT} from './fonts';
import {Background, COL} from './Episode';

// Daily gold & silver rate post, 1080x1350 (4:5 feed). Numbers come only from rates.py (IBJA).
type R = {g24: number; g22: number; silver?: number};
export type RatesProps = {date: string; weekday: string; session: string; cur: R; last?: R | null; lastDate?: string | null};

const inr = (n: number) => {
  const s = String(Math.round(n));
  if (s.length <= 3) return s;
  const last3 = s.slice(-3), rest = s.slice(0, -3);
  return rest.replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + last3;
};

const Row: React.FC<{name: string; sub: string; unit: string; v?: number; prev?: number; col: string}> = ({name, sub, unit, v, prev, col}) => {
  if (!v) return null;
  const d = prev ? v - prev : 0;
  const dc = d > 0 ? COL.green : d < 0 ? COL.red : COL.mut;
  return (
    <div style={{display: 'flex', alignItems: 'center', padding: '34px 40px', borderRadius: 28, marginBottom: 26,
      background: 'linear-gradient(135deg, rgba(255,255,255,.07), rgba(255,255,255,.02))', border: '2px solid rgba(255,255,255,.1)'}}>
      <div style={{width: 70, height: 70, borderRadius: 35, background: `radial-gradient(circle at 35% 30%, #fff8, ${col} 45%, #0006)`,
        boxShadow: `0 0 30px ${col}66`, marginRight: 30}} />
      <div style={{flex: 1}}>
        <div style={{color: COL.txt, fontWeight: 800, fontSize: 44}}>{name}</div>
        <div style={{color: COL.mut, fontWeight: 600, fontSize: 24, letterSpacing: 3, marginTop: 4}}>{sub}</div>
      </div>
      <div style={{textAlign: 'right'}}>
        <div style={{color: COL.txt, fontWeight: 800, fontSize: 62, letterSpacing: 1}}>₹{inr(v)}<span style={{fontSize: 26, color: COL.mut, fontWeight: 600}}> {unit}</span></div>
        {prev ? <div style={{color: dc, fontWeight: 700, fontSize: 30, marginTop: 4}}>{d > 0 ? '▲' : d < 0 ? '▼' : '•'} ₹{inr(Math.abs(d))} <span style={{color: COL.mut, fontWeight: 600, fontSize: 22}}>kal se</span></div> : null}
      </div>
    </div>
  );
};

export const Rates: React.FC<RatesProps> = ({date, weekday, session, cur, last}) => (
  <AbsoluteFill style={{fontFamily: MONT}}>
    <Background f={60} accent={COL.gold} />
    <div style={{position: 'absolute', left: 70, right: 70, top: 70}}>
      <div style={{display: 'flex', justifyContent: 'space-between', color: COL.mut, fontWeight: 600, fontSize: 24, letterSpacing: 6}}>
        <span>STOCKWALO</span><span>{weekday.toUpperCase()}</span>
      </div>
      <div style={{marginTop: 60, color: COL.mut, fontWeight: 600, fontSize: 28, letterSpacing: 10}}>AAJ KA RATE</div>
      <div style={{color: COL.txt, fontWeight: 800, fontSize: 96, lineHeight: 1.05, marginTop: 10}}>Gold <span style={{color: COL.gold}}>&amp;</span> Silver</div>
      <div style={{display: 'inline-block', marginTop: 22, padding: '10px 24px', borderRadius: 14, background: '#f6b73c22', border: `2px solid ${COL.gold}`,
        color: COL.gold, fontWeight: 800, fontSize: 32, letterSpacing: 2}}>{date}</div>
      <div style={{marginTop: 54}}>
        <Row name="24K Gold" sub="999 · PER 10 GRAM" unit="/10g" v={cur.g24} prev={last?.g24} col={COL.gold} />
        <Row name="22K Gold" sub="916 · PER 10 GRAM" unit="/10g" v={cur.g22} prev={last?.g22} col="#e0a43a" />
        <Row name="Silver" sub="999 · PER KG" unit="/kg" v={cur.silver} prev={last?.silver} col="#c9d1d9" />
      </div>
      <div style={{display: 'flex', justifyContent: 'space-around', marginTop: 8, color: COL.txt, fontWeight: 700, fontSize: 30}}>
        <span><span style={{color: COL.mut, fontWeight: 600}}>1 gram 24K </span>₹{inr(cur.g24 / 10)}</span>
        <span><span style={{color: COL.mut, fontWeight: 600}}>1 gram 22K </span>₹{inr(cur.g22 / 10)}</span>
      </div>
    </div>
    <div style={{position: 'absolute', left: 70, right: 70, bottom: 60, color: COL.mut, fontWeight: 600, fontSize: 22, letterSpacing: 2, lineHeight: 1.6}}>
      Source: IBJA {session === 'PM' ? 'closing' : 'opening'} rate · GST aur making charges alag<br />
      Sirf jaankari ke liye · @STOCKWALO
    </div>
  </AbsoluteFill>
);
