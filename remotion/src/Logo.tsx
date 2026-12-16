import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MONT} from './fonts';

// Stockwalo logo options, 1080x1080 (profile pictures are shown as a circle, so the mark stays inside the centre circle).
const C = {bg: '#111312', bg2: '#22252a', gold: '#f2c94c', green: '#2bd48f', red: '#ff5d5d', txt: '#f4f1ea'};

const Candle: React.FC<{x: number; o: number; c: number; h: number; l: number; w: number; col: string}> = ({x, o, c, h, l, w, col}) => (
  <g>
    <rect x={x - 5} y={h} width={10} height={l - h} rx={5} fill={col} />
    <rect x={x - w / 2} y={Math.min(o, c)} width={w} height={Math.abs(c - o)} rx={14} fill={col} />
  </g>
);

export const Logo: React.FC<{variant: number}> = ({variant}) => {
  const bg = <AbsoluteFill style={{background: `radial-gradient(circle at 50% 40%, ${C.bg2} 0%, ${C.bg} 70%)`}} />;
  if (variant === 1) {
    // Three rising candles + an arrow: chart = growth
    return (
      <AbsoluteFill style={{fontFamily: MONT}}>
        {bg}
        <svg width={1080} height={1080} viewBox="0 0 1080 1080" style={{position: 'absolute', inset: 0}}>
          <Candle x={380} o={700} c={600} h={560} l={740} w={90} col={C.red} />
          <Candle x={540} o={640} c={480} h={430} l={680} w={90} col={C.green} />
          <Candle x={700} o={520} c={340} h={290} l={560} w={90} col={C.green} />
          <polyline points="300,760 470,610 600,660 800,330" fill="none" stroke={C.gold} strokeWidth={26} strokeLinecap="round" strokeLinejoin="round" />
          <polygon points="800,330 735,345 790,395" fill={C.gold} stroke={C.gold} strokeWidth={14} strokeLinejoin="round" />
          <text x={540} y={880} textAnchor="middle" fill={C.txt} fontWeight={900} fontSize={96} letterSpacing={4}>STOCK<tspan fill={C.gold}>WALO</tspan></text>
        </svg>
      </AbsoluteFill>
    );
  }
  if (variant === 2) {
    // "S" monogram built from a candlestick chart line
    return (
      <AbsoluteFill style={{fontFamily: MONT}}>
        {bg}
        <svg width={1080} height={1080} viewBox="0 0 1080 1080" style={{position: 'absolute', inset: 0}}>
          <circle cx={540} cy={540} r={330} fill="none" stroke={C.gold} strokeWidth={18} />
          <text x={540} y={690} textAnchor="middle" fill={C.txt} fontWeight={900} fontSize={440}>S</text>
          <Candle x={700} o={470} c={360} h={320} l={500} w={46} col={C.green} />
          <Candle x={380} o={640} c={720} h={610} l={760} w={46} col={C.red} />
        </svg>
      </AbsoluteFill>
    );
  }
  // variant 3: "SW" monogram, the W drawn as a zig-zag price line ending in a green candle
  return (
    <AbsoluteFill style={{fontFamily: MONT}}>
      {bg}
      <svg width={1080} height={1080} viewBox="0 0 1080 1080" style={{position: 'absolute', inset: 0}}>
        <text x={330} y={660} textAnchor="middle" fill={C.txt} fontWeight={900} fontSize={330}>S</text>
        <polyline points="470,420 560,660 650,500 740,660 830,400" fill="none" stroke={C.gold} strokeWidth={56} strokeLinecap="round" strokeLinejoin="round" />
        <Candle x={830} o={360} c={250} h={200} l={390} w={60} col={C.green} />
        <text x={540} y={830} textAnchor="middle" fill={C.txt} fontWeight={800} fontSize={64} letterSpacing={18}>STOCKWALO</text>
      </svg>
    </AbsoluteFill>
  );
};
