import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MONT} from './fonts';
import {Chart} from './chart';

// YouTube banner 2560x1440. Safe area for all devices = centre 1546x423.
const K = {bg1: '#2b2d2c', bg2: '#121413', chalk: '#f3f1e8', mut: '#a9a79e', yel: '#f2d95c'};
export const Banner: React.FC = () => (
  <AbsoluteFill style={{fontFamily: MONT, background: `radial-gradient(ellipse 70% 60% at 50% 50%, ${K.bg1} 0%, ${K.bg2} 100%)`}}>
    <div style={{position: 'absolute', left: 1600, top: 330, width: 1080, height: 1352, opacity: 0.9, transform: 'scale(0.44)', transformOrigin: 'top left'}}>
      <Chart shot={{mode: 'many'}} f={300} dur={240} bare />
    </div>
    <div style={{position: 'absolute', left: 560, top: 508, width: 1000, height: 423, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
      <div style={{color: K.chalk, fontWeight: 900, fontSize: 150, letterSpacing: 6, lineHeight: 1}}>STOCK<span style={{color: K.yel}}>WALO</span></div>
      <div style={{color: K.chalk, fontWeight: 600, fontSize: 56, marginTop: 26}}>Chart padhna seekho · zero se</div>
      <div style={{color: K.mut, fontWeight: 600, fontSize: 38, marginTop: 18, letterSpacing: 2}}>Roz naya concept · Shorts 7:30 PM · Sirf education</div>
    </div>
  </AbsoluteFill>
);
